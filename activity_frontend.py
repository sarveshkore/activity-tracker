
import streamlit as st
import time
import math

from datetime import datetime, timedelta

import activity_backend as backend


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Activity Tracker",
    page_icon="⏱️",
    layout="wide"
)


# ==================================================
# DATABASE HELPER
# ==================================================

def database_action(function, *args):

    connection = None

    try:

        connection = backend.connect_to_database()

        backend.create_tables(connection)

        return function(connection, *args)

    finally:

        if connection is not None and connection.is_connected():
            connection.close()


# ==================================================
# DATABASE INITIALIZATION
# ==================================================

try:

    database_action(lambda connection: True)

except Exception as error:

    st.error(f"Database connection failed: {error}")
    st.stop()


# ==================================================
# SESSION STATE
# ==================================================

defaults = {

    "active": False,
    "completed": False,

    "session_id": None,
    "session_name": None,

    "duration": 0,
    "parts": 0,

    "minutes_per_part": 0,
    "current_part": 1,

    "part_start": None,
    "part_end": None,

    "deadline": None

}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# LOAD HISTORY
# ==================================================

def load_history(include_deleted=False):

    return database_action(
        backend.get_session_history,
        include_deleted
    )


# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.title("⏱️ Activity Tracker")

st.sidebar.divider()

st.sidebar.subheader("Session History")

include_deleted = st.sidebar.checkbox(
    "Show Deleted Records",
    value=False
)

if st.sidebar.button(
    "🔄 Refresh History",
    use_container_width=True
):
    st.rerun()


try:

    history = load_history(include_deleted)

except Exception as error:

    st.sidebar.error(f"Unable to load history: {error}")
    history = []


history_lookup = {
    session["session_id"]: session
    for session in history
}


if history:

    st.sidebar.metric(
        "Total Sessions",
        len(history)
    )

    selected_session_id = st.sidebar.selectbox(

        "Select Session",

        options=list(history_lookup.keys()),

        format_func=lambda sid: (

            f"#{sid} | "

            f"{history_lookup[sid].get('session_name') or 'Unnamed'} | "

            f"{history_lookup[sid]['start_time']:%d %b %Y}"

            + (
                " | DELETED"
                if history_lookup[sid]["is_deleted"]
                else ""
            )

        ),

        key="history_selection"

    )

else:

    selected_session_id = None

    st.sidebar.info("No sessions available.")


st.sidebar.divider()

st.sidebar.caption(
    "Select a session to view its complete activity history."
)


# ==================================================
# MAIN PAGE
# ==================================================

st.title("Activity Tracker")

st.write(
    "Plan your sessions, track your time and record your activities."
)

st.divider()


# ==================================================
# CREATE NEW SESSION
# ==================================================

if not st.session_state.active and not st.session_state.completed:

    st.subheader("Create New Session")

    session_name = st.text_input(
        "Session Name (Optional)",
        placeholder="e.g. Python Learning, Project Work"
    )

    col1, col2 = st.columns(2)

    with col1:

        duration = st.number_input(
            "Duration (minutes)",
            min_value=1,
            value=30,
            step=1
        )

    with col2:

        parts = st.number_input(
            "Number of parts",
            min_value=1,
            value=2,
            step=1
        )

    if duration % parts == 0:

        st.info(
            f"Each part: {duration // parts} minutes"
        )

    else:

        st.warning(
            "Duration must divide evenly into whole-minute parts."
        )


    if st.button("Start Session", type="primary"):

        if duration % parts != 0:

            st.error(
                "Please select a valid duration and number of parts."
            )

        else:

            try:

                start_time = datetime.now()

                session_id, planned_end = database_action(

                    backend.create_session,

                    start_time,

                    int(duration),

                    int(parts),

                    session_name.strip() or None

                )

                st.session_state.active = True
                st.session_state.completed = False

                st.session_state.session_id = session_id

                st.session_state.session_name = (
                    session_name.strip() or None
                )

                st.session_state.duration = int(duration)
                st.session_state.parts = int(parts)

                st.session_state.minutes_per_part = (
                    int(duration) // int(parts)
                )

                st.session_state.current_part = 1

                st.session_state.part_start = start_time

                st.session_state.part_end = (
                    start_time
                    + timedelta(
                        minutes=st.session_state.minutes_per_part
                    )
                )

                st.session_state.deadline = (
                    time.monotonic()
                    + st.session_state.minutes_per_part * 60
                )

                st.success(
                    f"Session #{session_id} created successfully!"
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"Unable to start session: {error}"
                )


# ==================================================
# ACTIVE SESSION
# ==================================================

if st.session_state.active:

    st.divider()

    st.subheader("Current Session")

    st.write(
        f"**Session:** "
        f"{st.session_state.session_name or 'Unnamed Session'}"
    )

    st.write(
        f"**Session ID:** {st.session_state.session_id}"
    )

    current_part = st.session_state.current_part
    total_parts = st.session_state.parts

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Current Part",
            f"{current_part} / {total_parts}"
        )

    with col2:

        st.metric(
            "Part Duration",
            f"{st.session_state.minutes_per_part} minutes"
        )

    st.progress(
        (current_part - 1) / total_parts
    )

    st.write(
        f"**Part Start:** {st.session_state.part_start:%H:%M:%S}"
    )

    st.write(
        f"**Planned Part End:** {st.session_state.part_end:%H:%M:%S}"
    )


    # ==================================================
    # TIMER AND ACTIVITY INPUT
    # ==================================================

    @st.fragment(run_every="1s")
    def activity_section():

        remaining = max(
            0,
            math.ceil(
                st.session_state.deadline - time.monotonic()
            )
        )

        minutes, seconds = divmod(remaining, 60)

        st.subheader("Activity Timer")

        st.title(
            f"{minutes:02d}:{seconds:02d}"
        )

        if remaining > 0:

            st.info(
                "Timer running. You can enter your activity below."
            )

        else:

            st.success(
                "Time completed! Save your activity."
            )


        activity_name = st.text_input(
            "Activity Name (Optional)",
            placeholder="e.g. Python Functions, SQL Joins",
            key=f"activity_name_{current_part}"
        )

        notes = st.text_area(
            "Activity Notes",
            placeholder=(
                "What did you work on?\n\n"
                "- Topics studied\n"
                "- Tasks completed\n"
                "- Practical work performed"
            ),
            height=160,
            key=f"activity_notes_{current_part}"
        )


        # SAVE PART

        if st.button(
            "Save Part",
            type="primary",
            disabled=(remaining > 0),
            key=f"save_part_{current_part}"
        ):

            if not notes.strip():

                st.warning(
                    "Please enter your activity notes."
                )

            else:

                try:

                    database_action(
                        backend.save_part,
                        st.session_state.session_id,
                        current_part,
                        st.session_state.part_start,
                        st.session_state.part_end,
                        notes.strip(),
                        "completed",
                        activity_name.strip() or None
                    )

                    if current_part == total_parts:

                        database_action(
                            backend.finish_session,
                            st.session_state.session_id,
                            "completed"
                        )

                        st.session_state.active = False
                        st.session_state.completed = True

                        st.rerun()

                    else:

                        st.session_state.current_part += 1

                        new_start = datetime.now()

                        st.session_state.part_start = new_start

                        st.session_state.part_end = (
                            new_start
                            + timedelta(
                                minutes=st.session_state.minutes_per_part
                            )
                        )

                        st.session_state.deadline = (
                            time.monotonic()
                            + st.session_state.minutes_per_part * 60
                        )

                        st.rerun()

                except Exception as error:

                    st.error(
                        f"Unable to save activity: {error}"
                    )


        # STOP SESSION

        if st.button(
            "Stop Session",
            key=f"stop_session_{current_part}"
        ):

            try:

                database_action(
                    backend.save_part,
                    st.session_state.session_id,
                    current_part,
                    st.session_state.part_start,
                    st.session_state.part_end,
                    notes.strip() or "Session stopped early.",
                    "interrupted",
                    activity_name.strip() or None
                )

                database_action(
                    backend.finish_session,
                    st.session_state.session_id,
                    "stopped_early"
                )

                st.session_state.active = False
                st.session_state.completed = False

                st.success(
                    "Session stopped and saved successfully!"
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"Unable to stop session: {error}"
                )


    activity_section()


# ==================================================
# SESSION COMPLETED
# ==================================================

if st.session_state.completed:

    st.divider()

    st.success(
        "Session completed successfully!"
    )

    st.write(
        f"Session ID: {st.session_state.session_id}"
    )

    if st.button(
        "Create New Session",
        type="primary"
    ):

        st.session_state.completed = False

        st.session_state.session_id = None
        st.session_state.session_name = None

        st.rerun()


# ==================================================
# SELECTED SESSION DETAILS
# ==================================================

if selected_session_id is not None:

    selected_session = history_lookup[selected_session_id]

    is_session_deleted = bool(
        selected_session["is_deleted"]
    )

    st.divider()

    st.header("Session Details")

    session_name = (
        selected_session.get("session_name")
        or "Unnamed Session"
    )

    st.subheader(
        f"Session #{selected_session_id} - {session_name}"
    )

    if is_session_deleted:

        st.error(
            "This session is deleted. It is retained in the database."
        )

    # SESSION OVERVIEW

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Duration",
            f"{selected_session['duration_minutes']} min"
        )

    with col2:

        st.metric(
            "Total Parts",
            selected_session["part_count"]
        )

    with col3:

        st.metric(
            "Status",
            selected_session["status"].replace("_", " ").title()
        )

    st.write(
        "**Started:**",
        selected_session["start_time"]
    )

    st.write(
        "**Planned End:**",
        selected_session["planned_end_time"]
    )

    st.write(
        "**Actual End:**",
        selected_session["end_time"] or "Not finished"
    )


    # ==================================================
    # DELETE / RESTORE SESSION
    # ==================================================

    st.divider()

    if not is_session_deleted:

        with st.expander("Delete Session"):

            st.warning(
                "Deleting this session will also mark all its activities "
                "as deleted. Nothing will be permanently removed from MySQL."
            )

            confirm_session_delete = st.checkbox(
                "I confirm that I want to delete this session.",
                key=f"confirm_session_delete_{selected_session_id}"
            )

            if st.button(
                "Delete Session",
                type="primary",
                disabled=not confirm_session_delete,
                key=f"delete_session_{selected_session_id}"
            ):

                if (
                    st.session_state.active
                    and st.session_state.session_id == selected_session_id
                ):

                    st.error(
                        "Stop the active session before deleting it."
                    )

                else:

                    try:

                        database_action(
                            backend.delete_session,
                            selected_session_id
                        )

                        st.success(
                            "Session and its activities moved to deleted records."
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Unable to delete session: {error}"
                        )

    else:

        st.warning(
            f"Deleted on: {selected_session.get('deleted_at')}"
        )

        confirm_restore = st.checkbox(
            "I want to restore this session and its activities.",
            key=f"confirm_restore_session_{selected_session_id}"
        )

        if st.button(
            "Restore Session",
            disabled=not confirm_restore,
            key=f"restore_session_{selected_session_id}"
        ):

            try:

                database_action(
                    backend.restore_session,
                    selected_session_id
                )

                st.success("Session restored successfully!")

                st.rerun()

            except Exception as error:

                st.error(
                    f"Unable to restore session: {error}"
                )


    # ==================================================
    # EDIT SESSION NAME
    # ==================================================

    st.divider()

    st.subheader("Edit Session Name")

    if is_session_deleted:

        st.caption("Restore this session before editing its name.")

    else:

        new_session_name = st.text_input(
            "Session Name",
            value=selected_session.get("session_name") or "",
            key=f"edit_session_{selected_session_id}"
        )

        if st.button(
            "Update Session Name",
            key=f"update_session_{selected_session_id}"
        ):

            try:

                database_action(
                    backend.update_session_name,
                    selected_session_id,
                    new_session_name
                )

                st.success("Session name updated successfully!")

                st.rerun()

            except Exception as error:

                st.error(
                    f"Unable to update session name: {error}"
                )


    # ==================================================
    # PART-WISE ACTIVITY HISTORY
    # ==================================================

    st.divider()

    st.subheader("Part-wise Activity History")

    if not selected_session["parts"]:

        st.info(
            "No activities available for this session."
        )

    for part in selected_session["parts"]:

        part_id = part["part_id"]

        is_activity_deleted = bool(
            part["is_deleted"]
        )

        activity_name = (
            part.get("activity_name")
            or "Unnamed Activity"
        )

        with st.expander(
            f"Part {part['part_number']} - {activity_name}"
            + (" [DELETED]" if is_activity_deleted else ""),
            expanded=False
        ):

            if is_activity_deleted:

                st.error(
                    "This activity is deleted but retained in MySQL."
                )

                st.caption(
                    f"Deleted at: {part.get('deleted_at')}"
                )

            st.write(
                "**Status:**",
                part["status"].replace("_", " ").title()
            )

            st.write(
                "**Start Time:**",
                part["planned_start"]
            )

            st.write(
                "**End Time:**",
                part["planned_end"]
            )

            st.write(
                "**Saved At:**",
                part["saved_at"]
            )


            # ==================================================
            # ACTIVITY RESTORE
            # ==================================================

            if is_activity_deleted and not is_session_deleted:

                confirm_activity_restore = st.checkbox(
                    "Confirm activity restoration",
                    key=f"confirm_restore_activity_{part_id}"
                )

                if st.button(
                    "Restore Activity",
                    disabled=not confirm_activity_restore,
                    key=f"restore_activity_{part_id}"
                ):

                    try:

                        database_action(
                            backend.restore_activity,
                            part_id
                        )

                        st.success(
                            "Activity restored successfully!"
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Unable to restore activity: {error}"
                        )


            # ==================================================
            # EDIT ACTIVITY
            # ==================================================

            if not is_activity_deleted and not is_session_deleted:

                st.divider()

                st.write("### Edit Activity Name")

                new_activity_name = st.text_input(
                    "Activity Name",
                    value=part.get("activity_name") or "",
                    key=f"edit_activity_{part_id}"
                )

                if st.button(
                    "Update Activity Name",
                    key=f"update_activity_{part_id}"
                ):

                    try:

                        database_action(
                            backend.update_activity_name,
                            part_id,
                            new_activity_name
                        )

                        st.success(
                            "Activity name updated successfully!"
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Unable to update activity name: {error}"
                        )


                # EDIT NOTES

                st.write("### Activity Notes")

                new_notes = st.text_area(
                    "Update Notes",
                    value=part.get("notes") or "",
                    height=120,
                    key=f"edit_notes_{part_id}"
                )

                if st.button(
                    "Update Notes",
                    key=f"update_notes_{part_id}"
                ):

                    try:

                        database_action(
                            backend.update_activity_notes,
                            part_id,
                            new_notes
                        )

                        st.success(
                            "Activity notes updated successfully!"
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Unable to update notes: {error}"
                        )


                # ==================================================
                # DELETE INDIVIDUAL ACTIVITY
                # ==================================================

                st.divider()

                st.write("### Delete Activity")

                st.warning(
                    "Only this activity will be marked as deleted. "
                    "The parent session will remain unchanged."
                )

                confirm_activity_delete = st.checkbox(
                    "I confirm that I want to delete this activity.",
                    key=f"confirm_delete_activity_{part_id}"
                )

                if st.button(
                    "Delete Activity",
                    type="primary",
                    disabled=not confirm_activity_delete,
                    key=f"delete_activity_{part_id}"
                ):

                    try:

                        database_action(
                            backend.delete_activity,
                            part_id
                        )

                        st.success(
                            "Activity moved to deleted records."
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Unable to delete activity: {error}"
                        )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "Activity Tracker | Python + Streamlit + MySQL"
)
