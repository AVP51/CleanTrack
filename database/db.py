import sqlite3
import os

# Database location
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DB_PATH = os.path.join(BASE_DIR, "instance", "cleantrack.db")


# Connect to database
def get_db_connection():

    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    conn = sqlite3.connect(DB_PATH)

    # Allows accessing columns using their names
    conn.row_factory = sqlite3.Row

    return conn


# Create database tables
def init_db():

    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL,

            email TEXT UNIQUE NOT NULL,

            phone TEXT NOT NULL,

            password_hash TEXT NOT NULL,

            role TEXT NOT NULL DEFAULT 'citizen'
                CHECK(role IN ('citizen', 'admin', 'worker')),

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS complaints (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            complaint_id TEXT UNIQUE NOT NULL,

            user_id INTEGER NOT NULL,

            category TEXT NOT NULL,

            description TEXT NOT NULL,

            photo TEXT NOT NULL,

            latitude REAL NOT NULL,

            longitude REAL NOT NULL,

            address TEXT,

            status TEXT DEFAULT 'Pending',

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (user_id) REFERENCES users(id)

        )
    """)

    conn.commit()
    conn.close()

    print("CleanTrack database initialized successfully!")


if __name__ == "__main__":
    init_db()
