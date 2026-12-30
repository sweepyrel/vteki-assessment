import pytest
import database

from workflow import (
    process_request,
    approve_request,
    reject_request,
    execute_approved_request,
    review_classification
)

from policy import evaluate_policy
from classification import classify_request
from extraction import extract_invoice_details, extract_leave_details


def test_classify_invoice_request():
    result = classify_request(
        "Please pay invoice INV-1002 for IDR 12.500.000"
    )

    assert result["category"] == "invoice"
    assert result["confidence"] == 1.0


def test_classify_ambiguous_request():
    result = classify_request(
        "Please handle my request as soon as possible."
    )

    assert result["category"] == "ambiguous"


def test_extract_invoice_details():
    result = extract_invoice_details(
        "Please pay invoice INV-1002 for IDR 12.500.000"
    )

    assert result["invoice_number"] == "INV-1002"
    assert result["amount"] == 12500000


def test_extract_leave_dates():
    result = extract_leave_details(
        "I want annual leave from 2027-01-05 to 2027-01-07"
    )

    assert result["dates"] == ["2027-01-05", "2027-01-07"]


def test_invoice_requires_finance_approval():
    result = evaluate_policy(
        "invoice",
        {"invoice_number": "INV-1002", "amount": 12500000}
    )

    assert result["status"] == "pending_approval"
    assert result["approval_required"] is True
    assert result["approver_role"] == "finance_approver"


def test_invoice_below_threshold_still_requires_approval():
    result = evaluate_policy(
        "invoice",
        {"invoice_number": "INV-1003", "amount": 8000000}
    )

    assert result["status"] == "pending_approval"
    assert result["approval_required"] is True


def test_invoice_without_amount_needs_clarification():
    result = evaluate_policy(
        "invoice",
        {"invoice_number": "INV-1004", "amount": None}
    )

    assert result["status"] == "needs_clarification"
    assert result["approval_required"] is False


@pytest.fixture
def isolated_database(tmp_path, monkeypatch):
    test_database = tmp_path / "test_workflow.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_database)
    database.create_tables()


def test_requester_cannot_approve_own_request(isolated_database):
    result = process_request({
        "employee_id": "EMP-001",
        "text": "Please pay invoice INV-1001 for IDR 15000000"
    })

    request_id = result["request_id"]

    with pytest.raises(ValueError):
        approve_request(
            request_id,
            "EMP-001",
            reason="Attempted self-approval."
        )


def test_unauthorized_employee_cannot_approve(isolated_database):
    result = process_request({
        "employee_id": "EMP-001",
        "text": "Please pay invoice INV-1002 for IDR 15000000"
    })

    request_id = result["request_id"]

    with pytest.raises(ValueError):
        approve_request(
            request_id,
            "EMP-002",
            reason="Attempted approval without authorization."
        )


def test_request_cannot_execute_before_approval(isolated_database):
    result = process_request({
        "employee_id": "EMP-001",
        "text": "Please pay invoice INV-1003 for IDR 15000000"
    })

    request_id = result["request_id"]

    with pytest.raises(ValueError):
        execute_approved_request(request_id)


def test_approved_request_executes_only_once(isolated_database):
    result = process_request({
        "employee_id": "EMP-001",
        "text": "Please pay invoice INV-1004 for IDR 15000000"
    })

    request_id = result["request_id"]

    approve_request(
        request_id,
        "EMP-004",
        reason="Invoice details verified and approved."
    )

    first_result = execute_approved_request(request_id)
    second_result = execute_approved_request(request_id)

    assert first_result["status"] == "completed"
    assert second_result["status"] == "already_executed"


def test_failed_execution_can_be_retried(isolated_database):
    result = process_request({
        "employee_id": "EMP-001",
        "text": "Please pay invoice INV-1005 for IDR 15000000"
    })

    request_id = result["request_id"]

    approve_request(
        request_id,
        "EMP-004",
        reason="Invoice details verified and approved."
    )

    failed_result = execute_approved_request(
        request_id,
        simulate_failure=True
    )

    retry_result = execute_approved_request(request_id)

    assert failed_result["status"] == "execution_failed"
    assert retry_result["status"] == "completed"


def test_rejected_request_cannot_execute(isolated_database):
    result = process_request({
        "employee_id": "EMP-001",
        "text": "Please pay invoice INV-1006 for IDR 15000000"
    })

    request_id = result["request_id"]

    rejection = reject_request(
        request_id,
        "EMP-004",
        reason="Invoice supporting documents are incomplete."
    )

    assert rejection["status"] == "rejected"

    with pytest.raises(ValueError):
        execute_approved_request(request_id)


def test_ambiguous_request_enters_human_review(isolated_database):
    result = process_request({
        "employee_id": "EMP-001",
        "text": "Please handle my request as soon as possible."
    })

    request_id = result["request_id"]

    assert result["category"] == "ambiguous"
    assert result["status"] == "pending_classification_review"

    with database.get_connection() as connection:
        row = connection.execute(
            "SELECT status FROM requests WHERE request_id = ?",
            (request_id,)
        ).fetchone()

    assert row["status"] == "pending_classification_review"


def test_authorized_reviewer_can_classify_request(isolated_database):
    result = process_request({
        "employee_id": "EMP-001",
        "text": (
            "Please pay invoice INV-2001 for IDR 12000000 "
            "and I need annual leave from 2027-01-05 to 2027-01-07."
        )
    })

    request_id = result["request_id"]

    review_result = review_classification(
        request_id,
        "EMP-004",
        category="invoice",
        notes="Invoice category confirmed."
    )

    assert review_result["category"] == "invoice"
    assert review_result["status"] == "pending_approval"
    assert review_result["approval_required"] is True
    assert review_result["approver_role"] == "finance_approver"

    with database.get_connection() as connection:
        row = connection.execute(
            """
            SELECT actor_id, event
            FROM audit_logs
            WHERE request_id = ?
            AND event = 'classification_reviewed'
            """,
            (request_id,)
        ).fetchone()

    assert row["actor_id"] == "EMP-004"


def test_unauthorized_reviewer_cannot_classify_request(isolated_database):
    result = process_request({
        "employee_id": "EMP-001",
        "text": "Please handle my request as soon as possible."
    })

    request_id = result["request_id"]

    with pytest.raises(ValueError):
        review_classification(
            request_id,
            "EMP-002",
            category="invoice"
        )


def test_requester_cannot_review_own_request(isolated_database):
    result = process_request({
        "employee_id": "EMP-001",
        "text": "Please handle my request as soon as possible."
    })

    request_id = result["request_id"]

    with pytest.raises(ValueError):
        review_classification(
            request_id,
            "EMP-001",
            category="invoice"
        )