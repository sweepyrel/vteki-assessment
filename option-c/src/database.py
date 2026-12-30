
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "workflow.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                request_id TEXT PRIMARY KEY,
                employee_id TEXT NOT NULL,
                request_text TEXT NOT NULL,
                category TEXT,
                extracted_data TEXT,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS actions (
                action_id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id TEXT NOT NULL UNIQUE,
                action_type TEXT NOT NULL,
                result TEXT NOT NULL,
                executed_at TEXT NOT NULL,
                FOREIGN KEY (request_id) REFERENCES requests(request_id)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id TEXT NOT NULL,
                actor_id TEXT NOT NULL,
                event TEXT NOT NULL,
                details TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (request_id) REFERENCES requests(request_id)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS request_sequences (
                category TEXT NOT NULL,
                month_year TEXT NOT NULL,
                last_number INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (category, month_year)
            )
        """)


if __name__ == "__main__":
    create_tables()
    print("Database and tables created successfully.")
