
import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent.parent / "data" / "fraud_intelligence.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    # Enable foreign key validation.
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def create_tables():
    connection = get_connection()

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id TEXT PRIMARY KEY,
                registration_date TEXT,
                status TEXT,
                legacy_blocked INTEGER NOT NULL DEFAULT 0
                    CHECK (legacy_blocked IN (0, 1))
            );

            CREATE TABLE IF NOT EXISTS devices (
                device_id TEXT PRIMARY KEY,
                device_type TEXT
            );

            CREATE TABLE IF NOT EXISTS login_events (
                event_id TEXT PRIMARY KEY,
                customer_id TEXT,
                device_id TEXT,
                timestamp TEXT,
                login_status TEXT,
                FOREIGN KEY (customer_id)
                    REFERENCES customers(customer_id),
                FOREIGN KEY (device_id)
                    REFERENCES devices(device_id)
            );

            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id TEXT PRIMARY KEY,
                customer_id TEXT,
                timestamp TEXT,
                amount REAL,
                FOREIGN KEY (customer_id)
                    REFERENCES customers(customer_id)
            );

            CREATE TABLE IF NOT EXISTS quarantine (
                quarantine_id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_type TEXT,
                record_data TEXT,
                reason TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Migrate existing databases that do not have legacy_blocked.
        customer_columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(customers)"
            ).fetchall()
        }

        if "legacy_blocked" not in customer_columns:
            connection.execute("""
                ALTER TABLE customers
                ADD COLUMN legacy_blocked INTEGER NOT NULL DEFAULT 0
            """)

        connection.commit()

    finally:
        connection.close()
