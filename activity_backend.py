def get_session_settings():
    """Ask for duration in hours or minutes, then validate the part count."""
    while True:
        unit = input("Enter duration unit: hours (h) or minutes (m): ").strip().lower()

        if unit not in ("h", "m"):
            print("Please enter h for hours or m for minutes.")
            continue

        try:
            amount = Decimal(input(f"Enter duration in {unit}: ").strip())

            if amount <= 0:
                print("Duration must be greater than zero.")
                continue

            if unit == "h":
                total_minutes = amount * 60
            else:
                total_minutes = amount

            # Version 1 uses whole-minute durations.
            if total_minutes != total_minutes.to_integral_value():
                print("Please enter a duration that results in whole minutes.")
                continue

            total_minutes = int(total_minutes)
            part_count = int(input("How many parts should the session have? "))

            if part_count <= 0:
                print("The number of parts must be greater than zero.")
                continue

            if total_minutes % part_count != 0:
                print(
                    "The duration must divide evenly into whole-minute parts. "
                    "Please choose another duration or part count."
                )
                continue

            return total_minutes, part_count

        except (ValueError, InvalidOperation):
            print("Please enter valid numbers.")

def create_session(connection, start_time, duration_minutes, part_count):
    """Save the new session and return its ID."""
    planned_end_time = start_time + timedelta(minutes=duration_minutes)

    cursor = connection.cursor()
    cursor.execute(
        """
        INSERT INTO sessions
            (start_time, planned_end_time, duration_minutes, part_count, status)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (
            start_time,
            planned_end_time,
            duration_minutes,
            part_count,
            "active",
        ),
    )

    session_id = cursor.lastrowid
    connection.commit()
    cursor.close()

    return session_id, planned_end_time


def save_part(
    connection,
    session_id,
    part_number,
    planned_start,
    planned_end,
    notes,
    status,
):
    """Save one part's notes and status to MySQL."""
    cursor = connection.cursor()
    cursor.execute(
        """
        INSERT INTO session_parts
            (session_id, part_number, planned_start, planned_end,
             notes, status, saved_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            session_id,
            part_number,
            planned_start,
            planned_end,
            notes,
            status,
            datetime.now(),
        ),
    )
    connection.commit()
    cursor.close()


def finish_session(connection, session_id, status):
    """Update the session when it finishes or is interrupted."""
    cursor = connection.cursor()
    cursor.execute(
        """
        UPDATE sessions
        SET status = %s, end_time = %s
        WHERE session_id = %s
        """,
        (status, datetime.now(), session_id),
    )
    connection.commit()
    cursor.close()


def wait_until(deadline):
    """Wait until a planned interval boundary."""
    seconds_left = deadline - time.monotonic()
    if seconds_left > 0:
        time.sleep(seconds_left)


def run_session():
    # The start time is recorded as soon as this program starts.
    session_start = datetime.now()
    program_start_clock = time.monotonic()

    connection = None
    session_id = None
    current_part = None

    try:
        connection = connect_to_database()
        create_tables(connection)

        duration_minutes, part_count = get_session_settings()
        minutes_per_part = duration_minutes // part_count

        session_id, planned_end = create_session(
            connection,
            session_start,
            duration_minutes,
            part_count,
        )

        print(f"\nSession started: {session_start:%H:%M:%S}")
        print(f"Planned session end: {planned_end:%H:%M:%S}")
        print(f"Each part is {minutes_per_part} minutes.")
        print("Press Ctrl+C to stop the session early.\n")

        for part_number in range(1, part_count + 1):
            current_part = part_number

            part_start = session_start + timedelta(
                minutes=(part_number - 1) * minutes_per_part
            )
            part_end = session_start + timedelta(
                minutes=part_number * minutes_per_part
            )

            # Use a monotonic clock for waiting, so clock changes do not
            # affect the interval timer.
            part_end_offset = part_number * minutes_per_part * 60
            deadline = program_start_clock + part_end_offset

            print(
                f"Part {part_number}/{part_count}: "
                f"{part_start:%H:%M} to {part_end:%H:%M}"
            )

            wait_until(deadline)

            notes = input(
                f"Part {part_number} ended. Enter your notes, then press Enter: "
            ).strip()

            if not notes:
                notes = "No notes entered."

            save_part(
                connection,
                session_id,
                part_number,
                part_start,
                part_end,
                notes,
                "completed",
            )

            print("Saved this part to MySQL.\n")
            current_part = None

        finish_session(connection, session_id, "completed")
        print("Session completed and saved to MySQL.")

    except KeyboardInterrupt:
        print("\nSession stopped early.")

        if connection is not None and session_id is not None:
            if current_part is not None:
                part_start = session_start + timedelta(
                    minutes=(current_part - 1) * minutes_per_part
                )
                part_end = session_start + timedelta(
                    minutes=current_part * minutes_per_part
                )

                save_part(
                    connection,
                    session_id,
                    current_part,
                    part_start,
                    part_end,
                    "Session stopped before this part was completed.",
                    "interrupted",
                )

            finish_session(connection, session_id, "stopped_early")
            print("Session status saved to MySQL.")

    except mysql.connector.Error as error:
        print(f"MySQL error: {error}")

    finally:
        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    run_session()