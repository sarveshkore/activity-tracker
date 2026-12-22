
import mysql.connector
from datetime import datetime, timedelta


# ==================================================
# DATABASE CONFIGURATION
# ==================================================

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "root",  # Change to your MySQL password
    "database": "activity_tracker"
}


# ==================================================
# DATABASE CONNECTION
# ==================================================

def connect_to_database():

    server = mysql.connector.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"]
    )

    cursor = server.cursor()

    cursor.execute(
        f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}`"
    )

    cursor.close()
    server.close()

    return mysql.connector.connect(**DB_CONFIG)


# ==================================================
# CREATE TABLES AND MIGRATIONS
# ==================================================

def create_tables(connection):

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            session_id INT AUTO_INCREMENT PRIMARY KEY,
            session_name VARCHAR(255) NULL,
            start_time DATETIME NOT NULL,
            planned_end_time DATETIME NOT NULL,
            duration_minutes INT NOT NULL,
            part_count INT NOT NULL,
            status VARCHAR(30) NOT NULL,
            end_time DATETIME NULL,
            is_deleted TINYINT(1) NOT NULL DEFAULT 0,
            deleted_at DATETIME NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS session_parts (
            part_id INT AUTO_INCREMENT PRIMARY KEY,
            session_id INT NOT NULL,
            part_number INT NOT NULL,
            activity_name VARCHAR(255) NULL,
            planned_start DATETIME NOT NULL,
            planned_end DATETIME NOT NULL,
            notes TEXT,
            status VARCHAR(30) NOT NULL,
            saved_at DATETIME NOT NULL,
            is_deleted TINYINT(1) NOT NULL DEFAULT 0,
            deleted_at DATETIME NULL,

            UNIQUE (session_id, part_number),

            FOREIGN KEY (session_id)
                REFERENCES sessions(session_id)
        )
    """)

    connection.commit()

    # Migrate existing sessions table
    cursor.execute("SHOW COLUMNS FROM sessions LIKE 'session_name'")

    if cursor.fetchone() is None:
        cursor.execute("""
            ALTER TABLE sessions
            ADD COLUMN session_name VARCHAR(255) NULL
        """)

    cursor.execute("SHOW COLUMNS FROM sessions LIKE 'is_deleted'")

    if cursor.fetchone() is None:
        cursor.execute("""
            ALTER TABLE sessions
            ADD COLUMN is_deleted TINYINT(1) NOT NULL DEFAULT 0
        """)

    cursor.execute("SHOW COLUMNS FROM sessions LIKE 'deleted_at'")

    if cursor.fetchone() is None:
        cursor.execute("""
            ALTER TABLE sessions
            ADD COLUMN deleted_at DATETIME NULL
        """)

    # Migrate existing session_parts table
    cursor.execute("SHOW COLUMNS FROM session_parts LIKE 'activity_name'")

    if cursor.fetchone() is None:
        cursor.execute("""
            ALTER TABLE session_parts
            ADD COLUMN activity_name VARCHAR(255) NULL
        """)

    cursor.execute("SHOW COLUMNS FROM session_parts LIKE 'is_deleted'")

    if cursor.fetchone() is None:
        cursor.execute("""
            ALTER TABLE session_parts
            ADD COLUMN is_deleted TINYINT(1) NOT NULL DEFAULT 0
        """)

    cursor.execute("SHOW COLUMNS FROM session_parts LIKE 'deleted_at'")

    if cursor.fetchone() is None:
        cursor.execute("""
            ALTER TABLE session_parts
            ADD COLUMN deleted_at DATETIME NULL
        """)

    connection.commit()
    cursor.close()


# ==================================================
# CREATE SESSION
# ==================================================

def create_session(
    connection,
    start_time,
    duration_minutes,
    part_count,
    session_name=None
):

    planned_end_time = start_time + timedelta(
        minutes=duration_minutes
    )

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO sessions (
            session_name,
            start_time,
            planned_end_time,
            duration_minutes,
            part_count,
            status
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        session_name or None,
        start_time,
        planned_end_time,
        duration_minutes,
        part_count,
        "active"
    ))

    session_id = cursor.lastrowid

    connection.commit()
    cursor.close()

    return session_id, planned_end_time


# ==================================================
# SAVE ACTIVITY / PART
# ==================================================

def save_part(
    connection,
    session_id,
    part_number,
    planned_start,
    planned_end,
    notes,
    status,
    activity_name=None
):

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO session_parts (
            session_id,
            part_number,
            activity_name,
            planned_start,
            planned_end,
            notes,
            status,
            saved_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        session_id,
        part_number,
        activity_name or None,
        planned_start,
        planned_end,
        notes,
        status,
        datetime.now()
    ))

    connection.commit()
    cursor.close()


# ==================================================
# FINISH SESSION
# ==================================================

def finish_session(connection, session_id, status):

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE sessions
        SET status = %s,
            end_time = %s
        WHERE session_id = %s
          AND is_deleted = 0
    """, (
        status,
        datetime.now(),
        session_id
    ))

    connection.commit()
    cursor.close()


# ==================================================
# GET SESSION HISTORY
# ==================================================

def get_session_history(connection, include_deleted=False):

    cursor = connection.cursor(dictionary=True)

    if include_deleted:

        cursor.execute("""
            SELECT *
            FROM sessions
            ORDER BY session_id DESC
        """)

    else:

        cursor.execute("""
            SELECT *
            FROM sessions
            WHERE is_deleted = 0
            ORDER BY session_id DESC
        """)

    sessions = cursor.fetchall()

    if include_deleted:

        cursor.execute("""
            SELECT *
            FROM session_parts
            ORDER BY session_id DESC, part_number ASC
        """)

    else:

        cursor.execute("""
            SELECT p.*
            FROM session_parts p
            INNER JOIN sessions s
                ON p.session_id = s.session_id
            WHERE p.is_deleted = 0
              AND s.is_deleted = 0
            ORDER BY p.session_id DESC, p.part_number ASC
        """)

    parts = cursor.fetchall()

    cursor.close()

    parts_by_session = {}

    for part in parts:

        session_id = part["session_id"]

        if session_id not in parts_by_session:
            parts_by_session[session_id] = []

        parts_by_session[session_id].append(part)

    for session in sessions:

        session["parts"] = parts_by_session.get(
            session["session_id"],
            []
        )

    return sessions


# ==================================================
# UPDATE SESSION NAME
# ==================================================

def update_session_name(connection, session_id, session_name):

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE sessions
        SET session_name = %s
        WHERE session_id = %s
          AND is_deleted = 0
    """, (
        session_name.strip() or None,
        session_id
    ))

    connection.commit()
    cursor.close()


# ==================================================
# UPDATE ACTIVITY NAME
# ==================================================

def update_activity_name(connection, part_id, activity_name):

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE session_parts
        SET activity_name = %s
        WHERE part_id = %s
          AND is_deleted = 0
    """, (
        activity_name.strip() or None,
        part_id
    ))

    connection.commit()
    cursor.close()


# ==================================================
# UPDATE ACTIVITY NOTES
# ==================================================

def update_activity_notes(connection, part_id, notes):

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE session_parts
        SET notes = %s,
            saved_at = %s
        WHERE part_id = %s
          AND is_deleted = 0
    """, (
        notes,
        datetime.now(),
        part_id
    ))

    connection.commit()
    cursor.close()


# ==================================================
# SOFT DELETE SESSION
# ==================================================

def delete_session(connection, session_id):

    cursor = connection.cursor()

    try:

        connection.start_transaction()

        now = datetime.now()

        # Mark session as deleted
        cursor.execute("""
            UPDATE sessions
            SET is_deleted = 1,
                deleted_at = %s
            WHERE session_id = %s
              AND is_deleted = 0
        """, (
            now,
            session_id
        ))

        # Mark all its activities as deleted
        cursor.execute("""
            UPDATE session_parts
            SET is_deleted = 1,
                deleted_at = %s
            WHERE session_id = %s
              AND is_deleted = 0
        """, (
            now,
            session_id
        ))

        connection.commit()

    except Exception:

        connection.rollback()
        raise

    finally:

        cursor.close()


# ==================================================
# SOFT DELETE INDIVIDUAL ACTIVITY
# ==================================================

def delete_activity(connection, part_id):

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE session_parts
        SET is_deleted = 1,
            deleted_at = %s
        WHERE part_id = %s
          AND is_deleted = 0
          AND session_id IN (
              SELECT session_id
              FROM sessions
              WHERE is_deleted = 0
          )
    """, (
        datetime.now(),
        part_id
    ))

    connection.commit()
    cursor.close()


# ==================================================
# RESTORE SESSION
# ==================================================

def restore_session(connection, session_id):

    cursor = connection.cursor()

    try:

        connection.start_transaction()

        # Restore session
        cursor.execute("""
            UPDATE sessions
            SET is_deleted = 0,
                deleted_at = NULL
            WHERE session_id = %s
        """, (session_id,))

        # Restore activities deleted along with this session
        cursor.execute("""
            UPDATE session_parts
            SET is_deleted = 0,
                deleted_at = NULL
            WHERE session_id = %s
        """, (session_id,))

        connection.commit()

    except Exception:

        connection.rollback()
        raise

    finally:

        cursor.close()


# ==================================================
# RESTORE INDIVIDUAL ACTIVITY
# ==================================================

def restore_activity(connection, part_id):

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE session_parts p
        INNER JOIN sessions s
            ON p.session_id = s.session_id
        SET p.is_deleted = 0,
            p.deleted_at = NULL
        WHERE p.part_id = %s
          AND s.is_deleted = 0
    """, (part_id,))

    connection.commit()
    cursor.close()


# ==================================================
# BACKEND TEST
# ==================================================

if __name__ == "__main__":

    connection = None

    try:

        connection = connect_to_database()

        create_tables(connection)

        print("Database connected successfully!")
        print("Tables checked successfully!")
        print("Soft-delete flags checked successfully!")

    except mysql.connector.Error as error:

        print("MySQL Error:", error)

    finally:

        if connection and connection.is_connected():
            connection.close()
