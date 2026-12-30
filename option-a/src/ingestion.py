
import csv
import json
import math
from datetime import datetime, timezone
from pathlib import Path

from database import get_connection, create_tables


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def read_csv(filename):
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"Input file not found: {file_path}")

    with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError(f"CSV file has no header: {filename}")

        return list(reader)


def get_field(record, field_name):
    value = record.get(field_name)

    if value is None:
        return ""

    return str(value).strip()


def normalize_id(value):
    """Normalize identifiers to uppercase without surrounding whitespace."""
    return value.strip().upper()


def validate_timestamp(value):
    if not isinstance(value, str) or not value.strip():
        return False

    try:
        parsed = datetime.fromisoformat(
            value.strip().replace("Z", "+00:00")
        )

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        parsed.astimezone(timezone.utc)
        return True

    except (ValueError, OverflowError):
        return False


def save_quarantine(connection, record_type, record, reason):
    record_json = json.dumps(record, sort_keys=True)

    existing_records = connection.execute(
        """
        SELECT record_data
        FROM quarantine
        WHERE record_type = ? AND reason = ?
        """,
        (record_type, reason)
    ).fetchall()

    for existing in existing_records:
        if json.loads(existing[0]) == record:
            return

    connection.execute(
        """
        INSERT INTO quarantine (record_type, record_data, reason)
        VALUES (?, ?, ?)
        """,
        (record_type, record_json, reason)
    )


def save_unique_record(
    connection, table, id_column, record_id, record, values
):
    existing = connection.execute(
        f"SELECT * FROM {table} WHERE {id_column} = ?",
        (record_id,)
    ).fetchone()

    if existing is None:
        columns = ", ".join(values.keys())
        placeholders = ", ".join(["?"] * len(values))

        connection.execute(
            f"INSERT INTO {table} ({columns}) VALUES ({placeholders})",
            tuple(values.values())
        )

        return "inserted"

    column_names = [
        description[0]
        for description in connection.execute(
            f"SELECT * FROM {table} LIMIT 0"
        ).description
    ]

    existing_values = dict(zip(column_names, existing))

    if all(
        str(existing_values.get(key)) == str(value)
        for key, value in values.items()
    ):
        return "duplicate"

    save_quarantine(
        connection,
        table,
        record,
        "duplicate_id_conflict"
    )

    return "conflict"


def validate_and_save_customers(connection, customers):
    valid_ids = set()
    counts = {"inserted": 0, "duplicate": 0, "quarantined": 0}

    required_fields = [
        "customer_id",
        "registration_date",
        "status"
    ]

    for customer in customers:
        missing_fields = [
            field for field in required_fields
            if not get_field(customer, field)
        ]

        if missing_fields:
            save_quarantine(
                connection,
                "customers",
                customer,
                "missing_required_field:" + ",".join(missing_fields)
            )
            counts["quarantined"] += 1
            continue

        original_customer_id = get_field(customer, "customer_id")
        customer_id = normalize_id(original_customer_id)

        registration_date = get_field(customer, "registration_date")
        status = get_field(customer, "status").lower()

        if not validate_timestamp(registration_date):
            reason = "invalid_registration_date"

        elif status not in {"active", "inactive"}:
            reason = "invalid_customer_status"

        else:
            legacy_blocked_text = get_field(
                customer, "legacy_blocked"
            )

            # Backward compatibility for older CSV files.
            if not legacy_blocked_text:
                legacy_blocked = 0
            elif legacy_blocked_text in {"0", "1"}:
                legacy_blocked = int(legacy_blocked_text)
            else:
                legacy_blocked = None

            if legacy_blocked is None:
                reason = "invalid_legacy_blocked"
            else:
                reason = None

        if reason:
            save_quarantine(
                connection,
                "customers",
                customer,
                reason
            )
            counts["quarantined"] += 1
            continue

        normalized_record = {
            **customer,
            "customer_id": customer_id
        }

        result = save_unique_record(
            connection,
            "customers",
            "customer_id",
            customer_id,
            normalized_record,
            {
                "customer_id": customer_id,
                "registration_date": registration_date,
                "status": status,
                "legacy_blocked": legacy_blocked
            }
        )

        if result == "conflict":
            counts["quarantined"] += 1
        else:
            valid_ids.add(customer_id)
            counts[result] += 1

    return valid_ids, counts


def validate_and_save_devices(connection, devices):
    valid_ids = set()
    counts = {"inserted": 0, "duplicate": 0, "quarantined": 0}

    for device in devices:
        device_id = normalize_id(get_field(device, "device_id"))
        device_type = get_field(device, "device_type").lower()

        if not device_id:
            reason = "missing_device_id"
        elif not device_type:
            reason = "missing_device_type"
        elif device_type not in {"mobile", "tablet", "desktop"}:
            reason = "invalid_device_type"
        else:
            reason = None

        if reason:
            save_quarantine(
                connection,
                "devices",
                device,
                reason
            )
            counts["quarantined"] += 1
            continue

        result = save_unique_record(
            connection,
            "devices",
            "device_id",
            device_id,
            device,
            {
                "device_id": device_id,
                "device_type": device_type
            }
        )

        if result == "conflict":
            counts["quarantined"] += 1
        else:
            valid_ids.add(device_id)
            counts[result] += 1

    return valid_ids, counts


def validate_and_save_login_events(
    connection, events, valid_customer_ids, valid_device_ids
):
    counts = {"inserted": 0, "duplicate": 0, "quarantined": 0}

    for event in events:
        event_id = get_field(event, "event_id")
        customer_id = normalize_id(get_field(event, "customer_id"))
        device_id = normalize_id(get_field(event, "device_id"))
        timestamp = get_field(event, "timestamp")
        login_status = get_field(event, "login_status").lower()

        if not event_id:
            reason = "missing_event_id"
        elif not customer_id:
            reason = "missing_customer_id"
        elif customer_id not in valid_customer_ids:
            reason = "unknown_customer_id"
        elif not device_id:
            reason = "missing_device_id"
        elif device_id not in valid_device_ids:
            reason = "unknown_device_id"
        elif not validate_timestamp(timestamp):
            reason = "invalid_timestamp"
        elif login_status not in {"success", "failed"}:
            reason = "invalid_login_status"
        else:
            reason = None

        if reason:
            save_quarantine(
                connection,
                "login_events",
                event,
                reason
            )
            counts["quarantined"] += 1
            continue

        result = save_unique_record(
            connection,
            "login_events",
            "event_id",
            event_id,
            event,
            {
                "event_id": event_id,
                "customer_id": customer_id,
                "device_id": device_id,
                "timestamp": timestamp,
                "login_status": login_status
            }
        )

        if result == "conflict":
            counts["quarantined"] += 1
        else:
            counts[result] += 1

    return counts


def validate_and_save_transactions(
    connection, transactions, valid_customer_ids
):
    counts = {"inserted": 0, "duplicate": 0, "quarantined": 0}

    for transaction in transactions:
        transaction_id = get_field(transaction, "transaction_id")
        customer_id = normalize_id(get_field(transaction, "customer_id"))
        timestamp = get_field(transaction, "timestamp")
        amount_text = get_field(transaction, "amount")

        if not transaction_id:
            reason = "missing_transaction_id"
        elif not customer_id:
            reason = "missing_customer_id"
        elif customer_id not in valid_customer_ids:
            reason = "unknown_customer_id"
        elif not validate_timestamp(timestamp):
            reason = "invalid_timestamp"
        else:
            try:
                amount = float(amount_text)

                if not math.isfinite(amount) or amount < 0:
                    reason = "invalid_amount"
                else:
                    reason = None

            except (ValueError, TypeError):
                reason = "invalid_amount"

        if reason:
            save_quarantine(
                connection,
                "transactions",
                transaction,
                reason
            )
            counts["quarantined"] += 1
            continue

        result = save_unique_record(
            connection,
            "transactions",
            "transaction_id",
            transaction_id,
            transaction,
            {
                "transaction_id": transaction_id,
                "customer_id": customer_id,
                "timestamp": timestamp,
                "amount": amount
            }
        )

        if result == "conflict":
            counts["quarantined"] += 1
        else:
            counts[result] += 1

    return counts


def main():
    customers = read_csv("customers.csv")
    devices = read_csv("devices.csv")
    events = read_csv("login_events.csv")
    transactions = read_csv("transactions.csv")

    create_tables()

    connection = get_connection()

    try:
        valid_customer_ids, customer_counts = (
            validate_and_save_customers(connection, customers)
        )

        valid_device_ids, device_counts = (
            validate_and_save_devices(connection, devices)
        )

        event_counts = validate_and_save_login_events(
            connection,
            events,
            valid_customer_ids,
            valid_device_ids
        )

        transaction_counts = validate_and_save_transactions(
            connection,
            transactions,
            valid_customer_ids
        )

        connection.commit()

        print("=== INGESTION SUMMARY ===")
        print("Customers:", customer_counts)
        print("Devices:", device_counts)
        print("Login events:", event_counts)
        print("Transactions:", transaction_counts)

        for table in [
            "customers",
            "devices",
            "login_events",
            "transactions",
            "quarantine"
        ]:
            total = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"Total {table}: {total}")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    main()
