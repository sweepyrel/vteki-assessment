import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from governance import classify_column, evaluate_policy


def test_explicit_email_column():
    result = classify_column(
        "email",
        ["andi@example.test", "bunga@example.test"]
    )
    assert len(result) == 1
    assert result[0]["pii_type"] == "email"
    assert result[0]["confidence"] == "high"


def test_phone_column():
    result = classify_column(
        "phone",
        ["081234567890", "081298765432"]
    )
    assert len(result) == 1
    assert result[0]["pii_type"] == "phone"


def test_nik_column():
    result = classify_column(
        "nik",
        ["3174010101900001"]
    )
    assert len(result) == 1
    assert result[0]["pii_type"] == "national_id"
    assert result[0]["sensitivity"] == "restricted"


def test_sixteen_digit_order_reference_is_not_nik():
    result = classify_column(
        "reference_code",
        ["1234567890123456", "9876543210987654"]
    )
    assert result == []


def test_ambiguous_email_confidence():
    result = classify_column(
        "notes",
        ["Contact bunga.alt@example.test", "No additional information"]
    )
    assert len(result) == 1
    assert result[0]["pii_type"] == "possible_email"
    assert result[0]["confidence"] == "low"


def test_restricted_data_in_public_source():
    source = {
        "source_id": "TEST-001",
        "access_level": "public"
    }
    profiles = [{
        "column_name": "nik",
        "findings": [{
            "pii_type": "national_id",
            "sensitivity": "restricted"
        }]
    }]

    issues = evaluate_policy(source, profiles)

    assert len(issues) == 1
    assert issues[0]["severity"] == "high"
