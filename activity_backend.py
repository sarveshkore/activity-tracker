# # # # # # # # # This is a sample Python script.
# # # # # # # #
# # # # # # # # # Press Shift+F10 to execute it or replace it with your code.
# # # # # # # # # Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.
# # # # # # # #
# # # # # # # #
# # # # # # # # def print_hi(name):
# # # # # # # #     # Use a breakpoint in the code line below to debug your script.
# # # # # # # #     print(f'Hi, {name}')  # Press Ctrl+F8 to toggle the breakpoint.
# # # # # # # #
# # # # # # # #
# # # # # # # # # Press the green button in the gutter to run the script.
# # # # # # # # if __name__ == '__main__':
# # # # # # # #     print_hi('PyCharm')
# # # # # # # #
# # # # # # # # # See PyCharm help at https://www.jetbrains.com/help/pycharm/
# # # # # # #
# # # # # # #
# # # # # # # import streamlit as st
# # # # # # # # st.write("hello")
# # # # # # # st.title("My first Streamlit App")
# # # # # # # st.header("header")
# # # # # # # st.subheader("A subheader")
# # # # # # # st.write("Plain text, and **markdown** works too.")
# # # # # # # st.caption("Small grey caption text")
# # # # # #
# # # # # #
# # # # # # import streamlit as st
# # # # # #
# # # # # # st.title("Sales Explorer")
# # # # # #
# # # # # # sales = [
# # # # # #     {"city": "Mumbai",    "payment": "UPI",  "amount": 1200},
# # # # # #     {"city": "Delhi",     "payment": "COD",  "amount": 850},
# # # # # #     {"city": "Bengaluru", "payment": "Card", "amount": 3100},
# # # # # #     {"city": "Pune",      "payment": "UPI",  "amount": 640},
# # # # # #     {"city": "Mumbai",    "payment": "COD",  "amount": 2200},
# # # # # #     {"city": "Delhi",     "payment": "UPI",  "amount": 1500},
# # # # # #     {"city": "Pune",      "payment": "Card", "amount": 4200},
# # # # # #     {"city": "Bengaluru", "payment": "UPI",  "amount": 980},
# # # # # # ]
# # # # # #
# # # # # # st.dataframe(sales)    # shows an interactive table
# # # # # #
# # # # # # city = st.sidebar.selectbox("City", ["All", "Mumbai", "Delhi", "Bengaluru", "Pune"])
# # # # # # min_amount = st.sidebar.slider("Minimum amount (₹)", 0, 5000, 0)
# # # # # #
# # # # # # # plain Python filtering with a loop
# # # # # # filtered = []
# # # # # # for row in sales:
# # # # # #     if row["amount"] >= min_amount and (city == "All" or row["city"] == city):
# # # # # #         filtered.append(row)
# # # # #
# # # # #
# # # # # import streamlit as st
# # # # #
# # # # # # ---------- Page setup ----------
# # # # # st.set_page_config(page_title="My First App", page_icon="📊", layout="wide")
# # # # #
# # # # # # ---------- Text ----------
# # # # # st.title("📊 Sales Dashboard")
# # # # # st.header("This is a header")
# # # # # st.subheader("This is a subheader")
# # # # # st.write("Normal text. **Bold**, *italic*, and `code` all work (markdown).")
# # # # # st.caption("Small caption text")
# # # # # st.divider()
# # # # #
# # # # # # ---------- Sidebar ----------
# # # # # st.sidebar.title("Filters")
# # # # # st.sidebar.selectbox("City", ["All", "Mumbai", "Delhi", "Bengaluru", "Pune"])
# # # # # st.sidebar.slider("Minimum amount (₹)", 0, 5000, 500)
# # # # # st.sidebar.multiselect("Payment mode", ["UPI", "COD", "Card"], default=["UPI"])
# # # # # st.sidebar.date_input("Date")
# # # # #
# # # # # # ---------- Columns + metrics ----------
# # # # # col1, col2, col3 = st.columns(3)
# # # # # col1.metric("Orders", "1,240", "+5%")
# # # # # col2.metric("Revenue", "₹4,50,000", "+12%")
# # # # # col3.metric("Returns", "32", "-3%")
# # # # #
# # # # # st.divider()
# # # # #
# # # # # # ---------- Input widgets ----------
# # # # # st.subheader("Input widgets")
# # # # #
# # # # # left, right = st.columns(2)
# # # # #
# # # # # with left:
# # # # #     st.text_input("Your name")
# # # # #     st.number_input("Age", min_value=1, max_value=100, value=25)
# # # # #     st.text_area("Feedback")
# # # # #     st.checkbox("I agree to the terms")
# # # # #
# # # # # with right:
# # # # #     st.radio("Choose one", ["Option A", "Option B", "Option C"])
# # # # #     st.toggle("Dark mode")
# # # # #     st.select_slider("Rating", options=["Poor", "OK", "Good", "Great"])
# # # # #     st.file_uploader("Upload a file")
# # # # #
# # # # # st.button("Submit")
# # # # #
# # # # # st.divider()
# # # # #
# # # # # # ---------- Messages ----------
# # # # # st.subheader("Message boxes")
# # # # # st.success("Success message")
# # # # # st.info("Info message")
# # # # # st.warning("Warning message")
# # # # # st.error("Error message")
# # # # #
# # # # # st.divider()
# # # # #
# # # # # # ---------- Table + chart (hardcoded) ----------
# # # # # st.subheader("Table and chart")
# # # # #
# # # # # data = {
# # # # #     "City": ["Mumbai", "Delhi", "Bengaluru", "Pune"],
# # # # #     "Revenue": [120000, 95000, 150000, 85000],
# # # # # }
# # # # #
# # # # # st.table(data)                       # static table
# # # # # st.bar_chart(data, x="City", y="Revenue")
# # # # #
# # # # # st.divider()
# # # # #
# # # # # # ---------- Tabs and expander ----------
# # # # # tab1, tab2 = st.tabs(["Overview", "Details"])
# # # # #
# # # # # with tab1:
# # # # #     st.write("Content of the first tab")
# # # # #
# # # # # with tab2:
# # # # #     st.write("Content of the second tab")
# # # # #
# # # # # with st.expander("Click to expand"):
# # # # #     st.write("Hidden content shown on click")
# # # #
# # # #
# # # # import streamlit as st
# # # # import pandas as pd
# # # # from datetime import datetime
# # # #
# # # # st.title("Activity Tracker")
# # # #
# # # # # Remember activity entries while this app session is open
# # # # if "activities" not in st.session_state:
# # # #     st.session_state.activities = []
# # # #
# # # # # Frontend: let the user choose an update interval
# # # # interval = st.selectbox(
# # # #     "How often would you like to update your activity?",
# # # #     ["15 minutes", "1 hour", "2 hours", "3 hours"]
# # # # )
# # # #
# # # # st.write("Selected interval:", interval)
# # # #
# # # # # Frontend: let the user type an activity
# # # # activity = st.text_input("What are you working on?")
# # # #
# # # # # Add the activity when the button is clicked
# # # # if st.button("Add Activity"):
# # # #     if activity.strip():
# # # #         current_time = datetime.now().strftime("%I:%M %p")
# # # #
# # # #         st.session_state.activities.append({
# # # #             "Time": current_time,
# # # #             "Activity": activity
# # # #         })
# # # #
# # # #         st.success("Activity added.")
# # # #     else:
# # # #         st.warning("Please enter an activity first.")
# # # #
# # # # # Convert the saved entries into a pandas DataFrame
# # # # activity_table = pd.DataFrame(
# # # #     st.session_state.activities,
# # # #     columns=["Time", "Activity"]
# # # # )
# # # #
# # # # st.subheader("Your Activity Log")
# # # # st.dataframe(activity_table, use_container_width=True)
# # #
# # #
# # # from datetime import datetime
# # #
# # #
# # # def start_session():
# # #     session = {
# # #         "login_time": datetime.now(),
# # #         "logout_time": None,
# # #         "activities": []
# # #     }
# # #
# # #     return session
# # #
# # #
# # # def add_activity(session, description):
# # #     activity_entry = {
# # #         "time": datetime.now(),
# # #         "activity": description
# # #     }
# # #
# # #     session["activities"].append(activity_entry)
# # #
# # #
# # # # Start a session and record one activity
# # # my_session = start_session()
# # # add_activity(my_session, "Learning the activity tracker backend")
# # #
# # # print(my_session)
# #
# #
# # from datetime import datetime, timedelta
# #
# #
# # def start_session(interval_minutes):
# #     """Create a session and calculate its first update time."""
# #     login_time = datetime.now()
# #
# #     return {
# #         "login_time": login_time,
# #         "logout_time": None,
# #         "interval_minutes": interval_minutes,
# #         "next_update_time": login_time + timedelta(minutes=interval_minutes),
# #         "activities": []
# #     }
# #
# #
# # def add_activity(session, description):
# #     """Save an activity and calculate the next update time."""
# #     activity_time = datetime.now()
# #
# #     activity_entry = {
# #         "time": activity_time,
# #         "activity": description
# #     }
# #
# #     session["activities"].append(activity_entry)
# #
# #     session["next_update_time"] = (
# #         activity_time + timedelta(minutes=session["interval_minutes"])
# #     )
# #
# #
# # def is_update_due(session):
# #     """Return True if the next update time has arrived."""
# #     return datetime.now() >= session["next_update_time"]
# #
# #
# # def end_session(session):
# #     """Record the logout time and return the session duration."""
# #     session["logout_time"] = datetime.now()
# #
# #     return session["logout_time"] - session["login_time"]
# #
# #
# # def format_time(time_value):
# #     """Display a time in a readable format, such as 08:45 AM."""
# #     return time_value.strftime("%I:%M %p")
# #
# #
# # def show_summary(session, duration):
# #     """Display the session times and activity entries."""
# #     total_minutes = int(duration.total_seconds() // 60)
# #     hours = total_minutes // 60
# #     minutes = total_minutes % 60
# #
# #     print("\n--- Session Summary ---")
# #     print("Login time:", format_time(session["login_time"]))
# #     print("Logout time:", format_time(session["logout_time"]))
# #     print(f"Duration: {hours} hour(s), {minutes} minute(s)")
# #
# #     print("\nActivities:")
# #     for entry in session["activities"]:
# #         print(f'{format_time(entry["time"])} — {entry["activity"]}')
# #
# #
# # # Start a session with updates scheduled every 60 minutes
# # my_session = start_session(interval_minutes=60)
# #
# # print("Session started at:", format_time(my_session["login_time"]))
# # print("Next update is due at:", format_time(my_session["next_update_time"]))
# # print("Is an update due now?", is_update_due(my_session))
# #
# # # Add one example activity
# # add_activity(my_session, "Learning the activity tracker backend")
# #
# # # End the example session and display its summary
# # session_duration = end_session(my_session)
# # show_summary(my_session, session_duration)
#
#
# import getpass
# import mysql.connector
# from mysql.connector import Error
#
#
# def test_database_connection():
#     connection = None
#     cursor = None
#
#     username = input("MySQL username: ").strip()
#     password = getpass.getpass("MySQL password: ")
#
#     try:
#         connection = mysql.connector.connect(
#             host="localhost",
#             user=username,
#             password=password,
#             database="activity_tracker_db"
#         )
#
#         cursor = connection.cursor()
#         cursor.execute("SELECT DATABASE(), VERSION()")
#         database_name, mysql_version = cursor.fetchone()
#
#         print("Connection successful.")
#         print("Database:", database_name)
#         print("MySQL version:", mysql_version)
#
#     except Error as error:
#         print("Could not connect to MySQL.")
#         print("MySQL error:", error)
#
#     finally:
#         if cursor is not None:
#             cursor.close()
#
#         if connection is not None and connection.is_connected():
#             connection.close()
#
#
# if __name__ == "__main__":
#     test_database_connection()


import getpass
import mysql.connector
from mysql.connector import Error


def connect_to_database():
    username = input("MySQL username: ").strip()
    password = getpass.getpass("MySQL password: ")

    return mysql.connector.connect(
        host="localhost",
        user=username,
        password=password,
        database="activity_tracker_db"
    )


def ask_for_interval():
    while True:
        try:
            minutes = int(input(
                "How often should the app ask for an update, in minutes? "
                "(Example: 15, 60, 120): "
            ))

            if minutes > 0:
                return minutes

            print("Enter a number greater than zero.")

        except ValueError:
            print("Please enter a whole number, such as 15 or 60.")


def start_session(connection, interval_minutes):
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO sessions (interval_minutes) VALUES (%s)",
        (interval_minutes,)
    )

    session_id = cursor.lastrowid
    connection.commit()
    cursor.close()

    return session_id


def get_session_details(connection, session_id):
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT session_id, started_at, interval_minutes, ended_at
        FROM sessions
        WHERE session_id = %s
        """,
        (session_id,)
    )

    session = cursor.fetchone()
    cursor.close()

    return session


def main():
    connection = None

    try:
        connection = connect_to_database()
        print("Connected to MySQL.")

        interval_minutes = ask_for_interval()
        session_id = start_session(connection, interval_minutes)
        session = get_session_details(connection, session_id)

        print("\nSession saved in MySQL.")
        print("Session ID:", session[0])
        print("Started at:", session[1])
        print("Update interval:", session[2], "minutes")
        print("Ended at:", session[3])

    except Error as error:
        print("MySQL error:", error)

    finally:
        if connection is not None and connection.is_connected():
            connection.close()
            print("MySQL connection closed.")


if __name__ == "__main__":
    main()