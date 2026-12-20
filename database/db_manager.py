# Import SQLite library for database operations
import sqlite3

# Import the centralized database path from config.py
from config import DATABASE_PATH, DATABASE_NAME

# Create the bookings table if it does not exist
def create_table():

    # Ensure the database directory exists
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Establish a connection to the SQLite database
    with sqlite3.connect(DATABASE_NAME) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                booking_id TEXT PRIMARY KEY,
                requester TEXT,
                resource TEXT,
                booking_date TEXT,
                start_time TEXT,
                end_time TEXT,
                participants INTEGER,
                priority TEXT,
                energy REAL
            )
        """)

# Save a confirmed booking in the database
def save_booking(booking):

    create_table()

    try:
        with sqlite3.connect(DATABASE_NAME) as connection:

            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO bookings (
                    booking_id,
                    requester,
                    resource,
                    booking_date,
                    start_time,
                    end_time,
                    participants,
                    priority,
                    energy
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                booking["booking_id"],
                booking["requester"],
                booking["resource"],
                booking["date"],
                booking["start_time"],
                booking["end_time"],
                booking["participants"],
                booking["priority"],
                booking["energy"]
            ))
        return True

    except sqlite3.IntegrityError:
        print(
            f"Booking ID {booking['booking_id']} already exists."
        )
        return False

# Retrieve all confirmed bookings from the database
def get_bookings():

    create_table()

    with sqlite3.connect(DATABASE_NAME) as connection:

        cursor = connection.cursor()

        # Retrieve all booking records
        cursor.execute("""
            SELECT *
            FROM bookings
            ORDER BY booking_id
        """)

        rows = cursor.fetchall()

    bookings = []

    for row in rows:

        bookings.append({
            "booking_id": row[0],
            "requester": row[1],
            "resource": row[2],
            "date": row[3],
            "start_time": row[4],
            "end_time": row[5],
            "participants": row[6],
            "priority": row[7],
            "energy": row[8]
        })
    return bookings

# Retrieve a specific booking using its booking ID
def get_booking_by_id(booking_id):

    create_table()

    with sqlite3.connect(DATABASE_NAME) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM bookings
            WHERE booking_id = ?
        """, (booking_id,))

        row = cursor.fetchone()

    if row is None:
        return None

    # Convert the database record into a dictionary
    booking = {
        "booking_id": row[0],
        "requester": row[1],
        "resource": row[2],
        "date": row[3],
        "start_time": row[4],
        "end_time": row[5],
        "participants": row[6],
        "priority": row[7],
        "energy": row[8]
    }
    return booking