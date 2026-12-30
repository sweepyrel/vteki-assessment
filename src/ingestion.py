
import csv
import json
from pathlib import Path

from database import get_connection, create_tables


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def read_csv(filename):
    file_path = DATA_DIR / filename

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)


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


def save_unique_record(connection, table, id_column, record_id, record, values):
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

    save_quarantine(connection, table, record, "duplicate_id_conflict")
    return "conflict"


def validate_and_save_customers(connection, customers):
    valid_ids = set()
    counts = {"inserted": 0, "duplicate": 0, "quarantined": 0}

    for customer in customers:
        customer_id = customer["customer_id"].strip()

        if not customer_id:
            save_quarantine(
                connection, "customers", customer, "missing_customer_id"
            )
            counts["quarantined"] += 1
            continue

        if customer_id in valid_ids:
            save_quarantine(
                connection, "customers", customer, "duplicate_customer_id"
            )
            counts["quarantined"] += 1
            continue

        valid_ids.add(customer_id)

        result = save_unique_record(
            connection,
            "customers",
            "customer_id",
            customer_id,
            customer,
            {
                "customer_id": customer_id,
                "registration_date": customer["registration_date"],
                "status": customer["status"]
            }
        )

        if result == "conflict":
            counts["quarantined"] += 1
        else:
            counts[result] += 1

    return valid_ids, counts


def validate_and_save_devices(connection, devices):
    valid_ids = set()
    counts = {"inserted": 0, "duplicate": 0, "quarantined": 0}

    for device in devices:
        device_id = device["device_id"].strip()
        device_type = device["device_type"].strip()

        if not device_id:
            save_quarantine(
                connection, "devices", device, "missing_device_id"
            )
            counts["quarantined"] += 1
            continue

        if not device_type:
            save_quarantine(
                connection, "devices", device, "missing_device_type"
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
        event_id = event["event_id"].strip()
        customer_id = event["customer_id"].strip()
        device_id = event["device_id"].strip()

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
        else:
            reason = None

        if reason:
            save_quarantine(connection, "login_events", event, reason)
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
                "timestamp": event["timestamp"],
                "login_status": event["login_status"]
            }
        )

        if result == "conflict":
            counts["quarantined"] += 1
        else:
            counts[result] += 1

    return counts


def validate_and_save_transactions(connection, transactions, valid_customer_ids):
    counts = {"inserted": 0, "duplicate": 0, "quarantined": 0}

    for transaction in transactions:
        transaction_id = transaction["transaction_id"].strip()
        customer_id = transaction["customer_id"].strip()

        if not transaction_id:
            reason = "missing_transaction_id"
        elif not customer_id:
            reason = "missing_customer_id"
        elif customer_id not in valid_customer_ids:
            reason = "unknown_customer_id"
        else:
            try:
                amount = float(transaction["amount"])

                if amount < 0:
                    reason = "invalid_amount"
                else:
                    reason = None

            except (ValueError, TypeError):
                reason = "invalid_amount"

        if reason:
            save_quarantine(
                connection, "transactions", transaction, reason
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
                "timestamp": transaction["timestamp"],
                "amount": amount
            }
        )

        if result == "conflict":
            counts["quarantined"] += 1
        else:
            counts[result] += 1

    return counts


def main():
    create_tables()

    customers = read_csv("customers.csv")
    devices = read_csv("devices.csv")
    events = read_csv("login_events.csv")
    transactions = read_csv("transactions.csv")

    connection = get_connection()

    try:
        valid_customer_ids, customer_counts = validate_and_save_customers(
            connection, customers
        )

        valid_device_ids, device_counts = validate_and_save_devices(
            connection, devices
        )

        event_counts = validate_and_save_login_events(
            connection, events, valid_customer_ids, valid_device_ids
        )

        transaction_counts = validate_and_save_transactions(
            connection, transactions, valid_customer_ids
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
