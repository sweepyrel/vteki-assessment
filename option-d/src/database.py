import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "governance.db"

VALID_DECISIONS = {
    "confirmed",
    "false_positive",
    "needs_investigation",
}


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS sources (
            source_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            file_path TEXT NOT NULL,
            owner TEXT,
            description TEXT,
            access_level TEXT NOT NULL
                CHECK(access_level IN (
                    'public','internal','confidential','restricted'
                ))
        );

        CREATE TABLE IF NOT EXISTS findings (
            finding_id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_id TEXT NOT NULL,
            column_name TEXT NOT NULL,
            pii_type TEXT NOT NULL,
            confidence TEXT NOT NULL,
            sensitivity TEXT NOT NULL,
            evidence_count INTEGER NOT NULL,
            reason TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending'
                CHECK(status IN (
                    'pending','confirmed','false_positive',
                    'needs_investigation'
                )),
            remediation_action TEXT,
            UNIQUE(source_id, column_name, pii_type),
            FOREIGN KEY(source_id) REFERENCES sources(source_id)
        );

        CREATE TABLE IF NOT EXISTS policy_issues (
            issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_id TEXT NOT NULL,
            column_name TEXT NOT NULL,
            issue TEXT NOT NULL,
            severity TEXT NOT NULL,
            recommended_action TEXT NOT NULL,
            UNIQUE(source_id, column_name, issue),
            FOREIGN KEY(source_id) REFERENCES sources(source_id)
        );

        CREATE TABLE IF NOT EXISTS audit_logs (
            audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
            finding_id INTEGER,
            decision TEXT NOT NULL,
            review_notes TEXT,
            action TEXT,
            reviewer TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(finding_id) REFERENCES findings(finding_id)
        );
        """)

        columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(audit_logs)")
        }
        if "review_notes" not in columns:
            conn.execute(
                "ALTER TABLE audit_logs ADD COLUMN review_notes TEXT"
            )

        finding_columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(findings)")
        }
        if "status" in finding_columns:
            conn.execute("""
                UPDATE findings
                SET status = 'pending'
                WHERE status NOT IN (
                    'pending','confirmed','false_positive',
                    'needs_investigation'
                )
            """)


def save_scan(results):
    initialize_database()

    with get_connection() as conn:
        for result in results:
            source = result["source"]
            source_id = source["source_id"]
            current_keys = set()

            conn.execute("""
                INSERT INTO sources
                (source_id, name, file_path, owner, description, access_level)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(source_id) DO UPDATE SET
                    name=excluded.name,
                    file_path=excluded.file_path,
                    owner=excluded.owner,
                    description=excluded.description,
                    access_level=excluded.access_level
            """, (
                source_id,
                source["name"],
                source["file_path"],
                source.get("owner", ""),
                source.get("description", ""),
                source["access_level"]
            ))

            for profile in result["profiles"]:
                for finding in profile["findings"]:
                    key = (
                        source_id,
                        profile["column_name"],
                        finding["pii_type"]
                    )
                    current_keys.add(key)

                    conn.execute("""
                        INSERT INTO findings (
                            source_id, column_name, pii_type,
                            confidence, sensitivity, evidence_count, reason
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(source_id, column_name, pii_type)
                        DO UPDATE SET
                            confidence=excluded.confidence,
                            sensitivity=excluded.sensitivity,
                            evidence_count=excluded.evidence_count,
                            reason=excluded.reason
                    """, (
                        source_id,
                        profile["column_name"],
                        finding["pii_type"],
                        finding["confidence"],
                        finding["sensitivity"],
                        finding["evidence_count"],
                        finding["reason"]
                    ))

            existing = conn.execute("""
                SELECT finding_id, column_name, pii_type, status
                FROM findings WHERE source_id = ?
            """, (source_id,)).fetchall()

            for row in existing:
                key = (source_id, row["column_name"], row["pii_type"])
                if key not in current_keys and row["status"] == "pending":
                    conn.execute(
                        "DELETE FROM findings WHERE finding_id = ?",
                        (row["finding_id"],)
                    )

            conn.execute(
                "DELETE FROM policy_issues WHERE source_id = ?",
                (source_id,)
            )

            for issue in result["policy_issues"]:
                conn.execute("""
                    INSERT INTO policy_issues (
                        source_id, column_name, issue,
                        severity, recommended_action
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    source_id,
                    issue["column_name"],
                    issue["issue"],
                    issue["severity"],
                    issue["recommended_action"]
                ))


def get_findings():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT f.*, s.name AS source_name
            FROM findings f
            JOIN sources s ON s.source_id = f.source_id
            ORDER BY f.finding_id
        """).fetchall()
        return [dict(row) for row in rows]


def review_finding(
    finding_id, decision, review_notes, action, reviewer
):
    if decision not in VALID_DECISIONS:
        raise ValueError("Invalid review decision.")
    if not reviewer.strip():
        raise ValueError("Reviewer identifier is required.")
    if not review_notes.strip():
        raise ValueError("Review notes are required.")

    if decision == "confirmed" and not action.strip():
        raise ValueError(
            "A remediation action is required for confirmed findings."
        )

    with get_connection() as conn:
        finding = conn.execute(
            "SELECT finding_id FROM findings WHERE finding_id = ?",
            (finding_id,)
        ).fetchone()

        if finding is None:
            raise ValueError("Finding not found.")

        remediation = action.strip() or None

        conn.execute("""
            UPDATE findings
            SET status = ?, remediation_action = ?
            WHERE finding_id = ?
        """, (decision, remediation, finding_id))

        conn.execute("""
            INSERT INTO audit_logs (
                finding_id, decision, review_notes, action, reviewer
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            finding_id,
            decision,
            review_notes.strip(),
            remediation,
            reviewer.strip()
        ))


def get_policy_issues():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT p.*, s.name AS source_name
            FROM policy_issues p
            JOIN sources s ON s.source_id = p.source_id
            ORDER BY p.issue_id
        """).fetchall()
        return [dict(row) for row in rows]


def get_audit_logs():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM audit_logs ORDER BY audit_id DESC
        """).fetchall()
        return [dict(row) for row in rows]


if __name__ == "__main__":
    initialize_database()
    print(f"Database initialized: {DB_PATH}")
