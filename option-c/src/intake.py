
import json
from pathlib import Path
from datetime import datetime, timezone

from database import get_connection, create_tables
from classification import classify_request


BASE_DIR = Path(__file__).resolve().parent.parent
EMPLOYEES_PATH = BASE_DIR / "data" / "employees.json"


CATEGORY_PREFIXES = {
    "invoice": "INVOICE",
    "system_access": "ACCESS",
    "leave": "LEAVE",
    "equipment": "EQUIPMENT",
    "ambiguous": "REQUEST"
}


def load_employees():
    with open(EMPLOYEES_PATH, "r", encoding="utf-8-sig") as file:
        return json.load(file)


def validate_request(request):
    required_fields = ["employee_id", "text"]

    for field in required_fields:
        if not request.get(field):
            raise ValueError(f"Missing required field: {field}")

    employees = load_employees()
    employee_ids = {
        employee["employee_id"] for employee in employees
    }

    if request["employee_id"] not in employee_ids:
        raise ValueError("Employee ID is not registered.")

    if not isinstance(request["text"], str):
        raise ValueError("Request text must be a string.")

    if not request["text"].strip():
        raise ValueError("Request text cannot be empty.")

    return True


def generate_request_id(category, connection, now=None):
    prefix = CATEGORY_PREFIXES.get(category, "REQUEST")

    if now is None:
        now = datetime.now().astimezone()

    month_year = now.strftime("%m%y")

    connection.execute("""
        INSERT INTO request_sequences (
            category,
            month_year,
            last_number
        )
        VALUES (?, ?, 0)
        ON CONFLICT(category, month_year) DO NOTHING
    """, (prefix, month_year))

    while True:
        connection.execute("""
            UPDATE request_sequences
            SET last_number = last_number + 1
            WHERE category = ? AND month_year = ?
        """, (prefix, month_year))

        row = connection.execute("""
            SELECT last_number
            FROM request_sequences
            WHERE category = ? AND month_year = ?
        """, (prefix, month_year)).fetchone()

        sequence_number = row["last_number"]

        request_id = (
            f"{prefix}-{month_year}-{sequence_number:03d}"
        )

        existing = connection.execute(
            "SELECT request_id FROM requests WHERE request_id = ?",
            (request_id,)
        ).fetchone()

        if existing is None:
            return request_id


def submit_request(request):
    validate_request(request)

    classification = classify_request(request["text"])
    category = classification["category"]

    create_tables()

    with get_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")

        request_id = generate_request_id(category, connection)

        connection.execute("""
            INSERT INTO requests (
                request_id,
                employee_id,
                request_text,
                category,
                extracted_data,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            request_id,
            request["employee_id"],
            request["text"],
            None,
            None,
            "received",
            datetime.now(timezone.utc).isoformat()
        ))

    return request_id
