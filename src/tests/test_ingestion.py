
import sqlite3
import pytest
import ingestion

def create_test_database():
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")

    connection.executescript("""
        CREATE TABLE customers (
            customer_id TEXT PRIMARY KEY,
            registration_date TEXT,
            status TEXT,
            legacy_blocked INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE devices (
            device_id TEXT PRIMARY KEY,
            device_type TEXT
        );

        CREATE TABLE login_events (
            event_id TEXT PRIMARY KEY,
            customer_id TEXT,
            device_id TEXT,
            timestamp TEXT,
            login_status TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
            FOREIGN KEY (device_id) REFERENCES devices(device_id)
        );

        CREATE TABLE transactions (
            transaction_id TEXT PRIMARY KEY,
            customer_id TEXT,
            timestamp TEXT,
            amount REAL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        );

        CREATE TABLE quarantine (
            quarantine_id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_type TEXT,
            record_data TEXT,
            reason TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
    """)

    return connection


def insert_base_records(connection):
    connection.execute(
        """
        INSERT INTO customers
        (customer_id, registration_date, status, legacy_blocked)
        VALUES (?, ?, ?, ?)
        """,
        ("CUST0001", "2026-10-01", "active", 0)
    )

    connection.execute(
        "INSERT INTO devices VALUES (?, ?)",
        ("DEV001", "mobile")
    )


def test_valid_customers_are_inserted():
    connection = create_test_database()

    customers = [
        {
            "customer_id": "CUST0001",
            "registration_date": "2026-10-01",
            "status": "active",
            "legacy_blocked": "0"
        },
        {
            "customer_id": "CUST0002",
            "registration_date": "2026-10-02T10:00:00",
            "status": "inactive",
            "legacy_blocked": "1"
        }
    ]

    valid_ids, counts = ingestion.validate_and_save_customers(
        connection, customers
    )

    assert valid_ids == {"CUST0001", "CUST0002"}
    assert counts == {
        "inserted": 2,
        "duplicate": 0,
        "quarantined": 0
    }

    saved_values = connection.execute(
        """
        SELECT customer_id, legacy_blocked
        FROM customers
        ORDER BY customer_id
        """
    ).fetchall()

    assert saved_values == [
        ("CUST0001", 0),
        ("CUST0002", 1)
    ]

    connection.close()


def test_customer_id_is_normalized():
    connection = create_test_database()

    customers = [
        {
            "customer_id": " cust0006 ",
            "registration_date": "2026-10-01",
            "status": "active",
            "legacy_blocked": "0"
        },
        {
            "customer_id": "cust0011",
            "registration_date": "2026-10-02",
            "status": "inactive",
            "legacy_blocked": "1"
        }
    ]

    valid_ids, counts = ingestion.validate_and_save_customers(
        connection, customers
    )

    assert valid_ids == {"CUST0006", "CUST0011"}
    assert counts["inserted"] == 2

    saved_ids = {
        row[0]
        for row in connection.execute(
            "SELECT customer_id FROM customers"
        ).fetchall()
    }

    assert saved_ids == {"CUST0006", "CUST0011"}

    connection.close()


def test_normalized_duplicate_customer_id_is_quarantined():
    connection = create_test_database()

    customers = [
        {
            "customer_id": "CUST0001",
            "registration_date": "2026-10-01",
            "status": "active",
            "legacy_blocked": "0"
        },
        {
            "customer_id": " cust0001 ",
            "registration_date": "2026-10-02",
            "status": "inactive",
            "legacy_blocked": "0"
        }
    ]

    _, counts = ingestion.validate_and_save_customers(
        connection, customers
    )

    assert counts["inserted"] == 1
    assert counts["quarantined"] == 1

    reason = connection.execute(
        "SELECT reason FROM quarantine"
    ).fetchone()[0]

    assert reason == "duplicate_id_conflict"

    connection.close()


def test_missing_customer_id_is_quarantined():
    connection = create_test_database()

    customers = [
        {
            "customer_id": "",
            "registration_date": "2026-10-01",
            "status": "active",
            "legacy_blocked": "0"
        }
    ]

    valid_ids, counts = ingestion.validate_and_save_customers(
        connection, customers
    )

    assert valid_ids == set()
    assert counts["quarantined"] == 1

    reason = connection.execute(
        "SELECT reason FROM quarantine"
    ).fetchone()[0]

    assert reason == "missing_required_field:customer_id"

    connection.close()


def test_invalid_registration_date_is_quarantined():
    connection = create_test_database()

    customers = [
        {
            "customer_id": "CUST0001",
            "registration_date": "not-a-date",
            "status": "active",
            "legacy_blocked": "0"
        }
    ]

    valid_ids, counts = ingestion.validate_and_save_customers(
        connection, customers
    )

    assert valid_ids == set()
    assert counts["quarantined"] == 1

    reason = connection.execute(
        "SELECT reason FROM quarantine"
    ).fetchone()[0]

    assert reason == "invalid_registration_date"

    connection.close()


def test_invalid_legacy_blocked_is_quarantined():
    connection = create_test_database()

    customers = [
        {
            "customer_id": "CUST0001",
            "registration_date": "2026-10-01",
            "status": "active",
            "legacy_blocked": "yes"
        }
    ]

    valid_ids, counts = ingestion.validate_and_save_customers(
        connection, customers
    )

    assert valid_ids == set()
    assert counts["quarantined"] == 1

    reason = connection.execute(
        "SELECT reason FROM quarantine"
    ).fetchone()[0]

    assert reason == "invalid_legacy_blocked"

    connection.close()


def test_missing_legacy_blocked_defaults_to_zero():
    connection = create_test_database()

    customers = [
        {
            "customer_id": "CUST0001",
            "registration_date": "2026-10-01",
            "status": "active"
        }
    ]

    valid_ids, counts = ingestion.validate_and_save_customers(
        connection, customers
    )

    assert valid_ids == {"CUST0001"}
    assert counts["inserted"] == 1

    saved_value = connection.execute(
        """
        SELECT legacy_blocked
        FROM customers
        WHERE customer_id = ?
        """,
        ("CUST0001",)
    ).fetchone()[0]

    assert saved_value == 0

    connection.close()


def test_identical_records_are_not_inserted_twice():
    connection = create_test_database()

    customers = [
        {
            "customer_id": "CUST0001",
            "registration_date": "2026-10-01",
            "status": "active",
            "legacy_blocked": "0"
        }
    ]

    _, first_counts = ingestion.validate_and_save_customers(
        connection, customers
    )

    _, second_counts = ingestion.validate_and_save_customers(
        connection, customers
    )

    assert first_counts["inserted"] == 1
    assert second_counts["duplicate"] == 1

    total = connection.execute(
        "SELECT COUNT(*) FROM customers"
    ).fetchone()[0]

    assert total == 1

    connection.close()


def test_conflicting_duplicate_id_is_quarantined():
    connection = create_test_database()

    customers = [
        {
            "customer_id": "CUST0001",
            "registration_date": "2026-10-01",
            "status": "active",
            "legacy_blocked": "0"
        },
        {
            "customer_id": "CUST0001",
            "registration_date": "2026-10-02",
            "status": "inactive",
            "legacy_blocked": "0"
        }
    ]

    _, counts = ingestion.validate_and_save_customers(
        connection, customers
    )

    assert counts["inserted"] == 1
    assert counts["quarantined"] == 1

    reason = connection.execute(
        "SELECT reason FROM quarantine"
    ).fetchone()[0]

    assert reason == "duplicate_id_conflict"

    connection.close()


def test_unknown_customer_and_device_are_quarantined():
    connection = create_test_database()
    insert_base_records(connection)

    events = [
        {
            "event_id": "EVT001",
            "customer_id": "UNKNOWN",
            "device_id": "DEV001",
            "timestamp": "2026-10-10T10:00:00",
            "login_status": "success"
        },
        {
            "event_id": "EVT002",
            "customer_id": "CUST0001",
            "device_id": "UNKNOWN",
            "timestamp": "2026-10-10T10:00:00",
            "login_status": "success"
        }
    ]

    counts = ingestion.validate_and_save_login_events(
        connection,
        events,
        {"CUST0001"},
        {"DEV001"}
    )

    assert counts["quarantined"] == 2

    reasons = {
        row[0]
        for row in connection.execute(
            "SELECT reason FROM quarantine"
        ).fetchall()
    }

    assert reasons == {
        "unknown_customer_id",
        "unknown_device_id"
    }

    connection.close()


def test_login_customer_id_is_normalized():
    connection = create_test_database()
    insert_base_records(connection)

    events = [
        {
            "event_id": "EVT001",
            "customer_id": " cust0001 ",
            "device_id": "DEV001",
            "timestamp": "2026-10-10T10:00:00Z",
            "login_status": "success"
        }
    ]

    counts = ingestion.validate_and_save_login_events(
        connection,
        events,
        {"CUST0001"},
        {"DEV001"}
    )

    assert counts["inserted"] == 1

    saved_customer = connection.execute(
        "SELECT customer_id FROM login_events"
    ).fetchone()[0]

    assert saved_customer == "CUST0001"

    connection.close()


@pytest.mark.parametrize(
    "timestamp",
    [
        "",
        "invalid-date",
        "2026-99-99T10:00:00"
    ]
)
def test_invalid_login_timestamps_are_quarantined(timestamp):
    connection = create_test_database()
    insert_base_records(connection)

    events = [
        {
            "event_id": "EVT001",
            "customer_id": "CUST0001",
            "device_id": "DEV001",
            "timestamp": timestamp,
            "login_status": "success"
        }
    ]

    counts = ingestion.validate_and_save_login_events(
        connection,
        events,
        {"CUST0001"},
        {"DEV001"}
    )

    assert counts["quarantined"] == 1

    reason = connection.execute(
        "SELECT reason FROM quarantine"
    ).fetchone()[0]

    assert reason == "invalid_timestamp"

    connection.close()


def test_invalid_login_status_is_quarantined():
    connection = create_test_database()
    insert_base_records(connection)

    events = [
        {
            "event_id": "EVT001",
            "customer_id": "CUST0001",
            "device_id": "DEV001",
            "timestamp": "2026-10-10T10:00:00",
            "login_status": "unknown"
        }
    ]

    counts = ingestion.validate_and_save_login_events(
        connection,
        events,
        {"CUST0001"},
        {"DEV001"}
    )

    assert counts["quarantined"] == 1

    reason = connection.execute(
        "SELECT reason FROM quarantine"
    ).fetchone()[0]

    assert reason == "invalid_login_status"

    connection.close()


@pytest.mark.parametrize(
    "amount",
    [
        "-100",
        "nan",
        "inf",
        "-inf",
        "not-a-number",
        ""
    ]
)
def test_invalid_transaction_amounts_are_quarantined(amount):
    connection = create_test_database()
    insert_base_records(connection)

    transactions = [
        {
            "transaction_id": "TRX001",
            "customer_id": "CUST0001",
            "timestamp": "2026-10-10T10:00:00",
            "amount": amount
        }
    ]

    counts = ingestion.validate_and_save_transactions(
        connection,
        transactions,
        {"CUST0001"}
    )

    assert counts["quarantined"] == 1

    reason = connection.execute(
        "SELECT reason FROM quarantine"
    ).fetchone()[0]

    assert reason == "invalid_amount"

    connection.close()


def test_unknown_transaction_customer_is_quarantined():
    connection = create_test_database()

    transactions = [
        {
            "transaction_id": "TRX001",
            "customer_id": "UNKNOWN",
            "timestamp": "2026-10-10T10:00:00",
            "amount": "1000"
        }
    ]

    counts = ingestion.validate_and_save_transactions(
        connection,
        transactions,
        set()
    )

    assert counts["quarantined"] == 1

    reason = connection.execute(
        "SELECT reason FROM quarantine"
    ).fetchone()[0]

    assert reason == "unknown_customer_id"

    connection.close()


def test_transaction_customer_id_is_normalized():
    connection = create_test_database()
    insert_base_records(connection)

    transactions = [
        {
            "transaction_id": "TRX001",
            "customer_id": " cust0001 ",
            "timestamp": "2026-10-10T10:00:00Z",
            "amount": "150000.50"
        }
    ]

    counts = ingestion.validate_and_save_transactions(
        connection,
        transactions,
        {"CUST0001"}
    )

    assert counts["inserted"] == 1

    saved_customer = connection.execute(
        "SELECT customer_id FROM transactions"
    ).fetchone()[0]

    assert saved_customer == "CUST0001"

    connection.close()


def test_valid_transactions_are_inserted():
    connection = create_test_database()
    insert_base_records(connection)

    transactions = [
        {
            "transaction_id": "TRX001",
            "customer_id": "CUST0001",
            "timestamp": "2026-10-10T10:00:00",
            "amount": "150000.50"
        }
    ]

    counts = ingestion.validate_and_save_transactions(
        connection,
        transactions,
        {"CUST0001"}
    )

    assert counts["inserted"] == 1
    assert counts["quarantined"] == 0

    saved_amount = connection.execute(
        "SELECT amount FROM transactions WHERE transaction_id = ?",
        ("TRX001",)
    ).fetchone()[0]

    assert saved_amount == 150000.50

    connection.close()


def test_quarantine_does_not_duplicate_identical_records():
    connection = create_test_database()

    record = {
        "customer_id": "",
        "registration_date": "2026-10-01",
        "status": "active"
    }

    ingestion.save_quarantine(
        connection,
        "customers",
        record,
        "missing_customer_id"
    )

    ingestion.save_quarantine(
        connection,
        "customers",
        record,
        "missing_customer_id"
    )

    total = connection.execute(
        "SELECT COUNT(*) FROM quarantine"
    ).fetchone()[0]

    assert total == 1

    connection.close()
