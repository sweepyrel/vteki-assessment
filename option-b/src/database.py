import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent.parent / "data" / "compliance.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def create_tables():
    connection = get_connection()

    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS documents (
                doc_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                issuer TEXT NOT NULL,
                document_type TEXT NOT NULL,
                access_level TEXT NOT NULL
                    CHECK (access_level IN ('public', 'internal', 'restricted')),
                effective_date TEXT,
                version TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS clauses (
                clause_id TEXT PRIMARY KEY,
                doc_id TEXT NOT NULL,
                section_ref TEXT NOT NULL,
                clause_text TEXT NOT NULL,
                source_start INTEGER NOT NULL,
                source_end INTEGER NOT NULL,

                UNIQUE (doc_id, section_ref),

                FOREIGN KEY (doc_id) REFERENCES documents(doc_id)
                    ON DELETE CASCADE
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS obligations (
                obligation_id TEXT PRIMARY KEY,
                clause_id TEXT NOT NULL,
                obligation_type TEXT NOT NULL
                    CHECK (
                        obligation_type IN (
                            'obligation',
                            'prohibition',
                            'permission',
                            'guidance'
                        )
                    ),
                obligation_text TEXT NOT NULL,
                responsible_party TEXT,
                action TEXT NOT NULL,
                deadline TEXT,
                confidence REAL NOT NULL
                    CHECK (confidence >= 0 AND confidence <= 1),
                uncertainty TEXT,
                source_start INTEGER NOT NULL,
                source_end INTEGER NOT NULL,

                FOREIGN KEY (clause_id) REFERENCES clauses(clause_id)
                    ON DELETE CASCADE
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS access_audit (
                audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                doc_id TEXT,
                decision TEXT NOT NULL
                    CHECK (decision IN ('allowed', 'denied')),
                reason TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (doc_id) REFERENCES documents(doc_id)
                    ON DELETE SET NULL
            )
            """
        )

        connection.commit()

    finally:
        connection.close()


if __name__ == "__main__":
    create_tables()
    print("Database and tables created successfully.")