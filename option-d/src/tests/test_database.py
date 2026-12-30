import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_governance.db"
    )
    database.initialize_database()
    return database.DB_PATH


def sample_scan():
    return [{
        "source": {
            "source_id": "TEST-001",
            "name": "Test Source",
            "file_path": "data/test.csv",
            "owner": "Test Owner",
            "description": "Synthetic test source",
            "access_level": "restricted"
        },
        "profiles": [{
            "column_name": "nik",
            "findings": [{
                "pii_type": "national_id",
                "confidence": "high",
                "sensitivity": "restricted",
                "evidence_count": 1,
                "reason": "Test evidence."
            }]
        }],
        "policy_issues": []
    }]


def test_database_initialization(test_db):
    with database.get_connection() as conn:
        tables = {
            row["name"]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }

    assert {"sources", "findings", "policy_issues", "audit_logs"} <= tables


def test_save_scan(test_db):
    database.save_scan(sample_scan())

    findings = database.get_findings()

    assert len(findings) == 1
    assert findings[0]["pii_type"] == "national_id"
    assert findings[0]["status"] == "pending"


def test_repeated_scan_does_not_duplicate_findings(test_db):
    database.save_scan(sample_scan())
    database.save_scan(sample_scan())

    assert len(database.get_findings()) == 1


@pytest.mark.parametrize(
    "decision, action",
    [
        ("confirmed", "Restrict access"),
        ("false_positive", ""),
        ("needs_investigation", "Collect additional metadata")
    ]
)
def test_review_decisions(test_db, decision, action):
    database.save_scan(sample_scan())
    finding_id = database.get_findings()[0]["finding_id"]

    database.review_finding(
        finding_id,
        decision,
        "Test review notes.",
        action,
        "reviewer_test"
    )

    finding = database.get_findings()[0]
    logs = database.get_audit_logs()

    assert finding["status"] == decision
    assert len(logs) == 1
    assert logs[0]["decision"] == decision
    assert logs[0]["reviewer"] == "reviewer_test"


def test_invalid_decision_is_rejected(test_db):
    database.save_scan(sample_scan())
    finding_id = database.get_findings()[0]["finding_id"]

    with pytest.raises(ValueError, match="Invalid review decision"):
        database.review_finding(
            finding_id,
            "invalid",
            "Test notes",
            "",
            "reviewer_test"
        )


def test_review_requires_notes_and_action(test_db):
    database.save_scan(sample_scan())
    finding_id = database.get_findings()[0]["finding_id"]

    with pytest.raises(ValueError, match="Review notes are required"):
        database.review_finding(
            finding_id,
            "false_positive",
            "",
            "",
            "reviewer_test"
        )

    with pytest.raises(ValueError, match="remediation action is required"):
        database.review_finding(
            finding_id,
            "confirmed",
            "Test notes",
            "",
            "reviewer_test"
        )

    assert database.get_audit_logs() == []
