
import sqlite3
import pytest

import features

def create_test_database():
    connection = sqlite3.connect(":memory:")

    connection.executescript("""
        CREATE TABLE customers (
            customer_id TEXT PRIMARY KEY,
            registration_date TEXT,
            status TEXT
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
            login_status TEXT
        );

        CREATE TABLE transactions (
            transaction_id TEXT PRIMARY KEY,
            customer_id TEXT,
            timestamp TEXT,
            amount REAL
        );
    """)

    connection.executemany(
        "INSERT INTO customers VALUES (?, ?, ?)",
        [
            ("CUST0001", "2026-11-10T00:00:00", "active"),
            ("CUST0002", "2026-11-01T00:00:00", "active"),
            ("CUST0003", "2026-11-12T00:00:00", "active"),
        ]
    )

    connection.executemany(
        "INSERT INTO devices VALUES (?, ?)",
        [
            ("DEV001", "mobile"),
            ("DEV002", "desktop"),
            ("DEV003", "tablet"),
        ]
    )

    connection.executemany(
        "INSERT INTO login_events VALUES (?, ?, ?, ?, ?)",
        [
            ("EVT001", "CUST0001", "DEV001",
             "2026-11-14T10:00:00", "success"),

            ("EVT002", "CUST0001", "DEV002",
             "2026-11-14T11:00:00", "failed"),

            ("EVT003", "CUST0001", "DEV003",
             "2026-11-15T00:00:00", "failed"),

            ("EVT004", "CUST0002", "DEV001",
             "2026-11-14T12:00:00", "failed"),

            ("EVT005", "CUST0003", "DEV002",
             "2026-11-16T10:00:00", "success"),
        ]
    )

    connection.executemany(
        "INSERT INTO transactions VALUES (?, ?, ?, ?)",
        [
            ("TRX001", "CUST0001",
             "2026-11-14T10:00:00", 100.00),

            ("TRX002", "CUST0001",
             "2026-11-15T00:00:00", 999.00),

            ("TRX003", "CUST0002",
             "2026-11-16T10:00:00", 500.00),
        ]
    )

    return connection


def test_generate_features_calculates_customer_features(monkeypatch):
    connection = create_test_database()

    monkeypatch.setattr(
        features,
        "get_connection",
        lambda: connection
    )

    result = features.generate_features(
        "2026-11-15T00:00:00"
    )

    customer = next(
        item for item in result
        if item["customer_id"] == "CUST0001"
    )

    assert customer["account_age_days"] == 5
    assert customer["failed_login_count"] == 1
    assert customer["unique_device_count"] == 2
    assert customer["shared_device_account_count"] == 1
    assert customer["transaction_count"] == 1
    assert customer["total_transaction_amount"] == 100.00


def test_generate_features_excludes_events_at_or_after_cutoff(monkeypatch):
    connection = create_test_database()

    monkeypatch.setattr(
        features,
        "get_connection",
        lambda: connection
    )

    result = features.generate_features(
        "2026-11-15T00:00:00"
    )

    customer = next(
        item for item in result
        if item["customer_id"] == "CUST0003"
    )

    assert customer["failed_login_count"] == 0
    assert customer["unique_device_count"] == 0
    assert customer["transaction_count"] == 0
    assert customer["total_transaction_amount"] == 0.00


def test_generate_features_returns_all_customers(monkeypatch):
    connection = create_test_database()

    monkeypatch.setattr(
        features,
        "get_connection",
        lambda: connection
    )

    result = features.generate_features(
        "2026-11-15T00:00:00"
    )

    assert len(result) == 3

    customer_ids = [
        item["customer_id"] for item in result
    ]

    assert customer_ids == [
        "CUST0001",
        "CUST0002",
        "CUST0003"
    ]


def test_customers_registered_after_cutoff_are_excluded(monkeypatch):
    connection = create_test_database()

    connection.execute(
        """
        INSERT INTO customers VALUES (?, ?, ?)
        """,
        ("CUST0004", "2026-11-20T00:00:00", "active")
    )

    monkeypatch.setattr(
        features,
        "get_connection",
        lambda: connection
    )

    result = features.generate_features(
        "2026-11-15T00:00:00"
    )

    customer_ids = [
        item["customer_id"] for item in result
    ]

    assert "CUST0004" not in customer_ids
    assert len(result) == 3


def test_future_events_do_not_change_existing_features(monkeypatch):

    def create_database_with_future_events(include_future):
        connection = create_test_database()

        if include_future:
            connection.execute(
                """
                INSERT INTO login_events VALUES (?, ?, ?, ?, ?)
                """,
                (
                    "EVT006",
                    "CUST0001",
                    "DEV003",
                    "2026-11-20T10:00:00",
                    "failed"
                )
            )

            connection.execute(
                """
                INSERT INTO transactions VALUES (?, ?, ?, ?)
                """,
                (
                    "TRX004",
                    "CUST0001",
                    "2026-11-20T10:00:00",
                    999999.00
                )
            )

        return connection

    monkeypatch.setattr(
        features,
        "get_connection",
        lambda: create_database_with_future_events(False)
    )

    original_result = features.generate_features(
        "2026-11-15T00:00:00"
    )

    monkeypatch.setattr(
        features,
        "get_connection",
        lambda: create_database_with_future_events(True)
    )

    updated_result = features.generate_features(
        "2026-11-15T00:00:00"
    )

    assert original_result == updated_result


def test_events_exactly_at_cutoff_are_excluded(monkeypatch):
    connection = create_test_database()

    monkeypatch.setattr(
        features,
        "get_connection",
        lambda: connection
    )

    result = features.generate_features(
        "2026-11-15T00:00:00"
    )

    customer = next(
        item for item in result
        if item["customer_id"] == "CUST0001"
    )

    assert customer["failed_login_count"] == 1
    assert customer["transaction_count"] == 1
    assert customer["total_transaction_amount"] == 100.00


def test_timezone_equivalent_timestamps_are_compared_correctly(
    monkeypatch
):
    connection = create_test_database()

    connection.execute(
        """
        INSERT INTO transactions VALUES (?, ?, ?, ?)
        """,
        (
            "TRX005",
            "CUST0001",
            "2026-11-14T18:00:00-06:00",
            500.00
        )
    )

    monkeypatch.setattr(
        features,
        "get_connection",
        lambda: connection
    )

    result = features.generate_features(
        "2026-11-15T00:00:00Z"
    )

    customer = next(
        item for item in result
        if item["customer_id"] == "CUST0001"
    )

    # 18:00 UTC-06:00 = 00:00 UTC.
    # An event exactly at cutoff must be excluded.
    assert customer["transaction_count"] == 1
    assert customer["total_transaction_amount"] == 100.00

def test_malformed_timestamp_raises_clear_error(monkeypatch):
    connection = create_test_database()

    connection.execute(
        """
        INSERT INTO login_events VALUES (?, ?, ?, ?, ?)
        """,
        (
            "EVT_INVALID",
            "CUST0001",
            "DEV001",
            "not-a-valid-timestamp",
            "failed"
        )
    )

    monkeypatch.setattr(
        features,
        "get_connection",
        lambda: connection
    )

    import pytest

    with pytest.raises(
        ValueError,
        match="Invalid timestamp format"
    ):
        features.generate_features(
            "2026-11-15T00:00:00"
        )