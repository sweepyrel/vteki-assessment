
import json
from datetime import datetime, timezone

from database import get_connection
from intake import submit_request, load_employees
from classification import classify_request
from extraction import extract_invoice_details, extract_leave_details
from policy import evaluate_policy
from tools import execute_action


# Primary and fallback reviewers for classification review.
REVIEWER_ROLES = {
    "invoice": {
        "primary": "finance_approver",
        "fallback": "finance_supervisor",
    },
    "system_access": {
        "primary": "it_admin",
        "fallback": "it_supervisor",
    },
    "leave": {
        "primary": "manager",
        "fallback": "senior_manager",
    },
    "equipment": {
        "primary": "it_admin",
        "fallback": "it_supervisor",
    },
}

ALLOWED_CATEGORIES = set(REVIEWER_ROLES)


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def log_event(request_id, actor_id, event, details=""):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO audit_logs (
                request_id, actor_id, event, details, created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (request_id, actor_id, event, details, now_utc())
        )


def resolve_reviewer_role(category, requester_id):
    category_roles = REVIEWER_ROLES.get(category)

    if category_roles is None:
        return None

    employees = load_employees()

    requester = next(
        (
            employee for employee in employees
            if employee["employee_id"] == requester_id
        ),
        None
    )

    if requester is None:
        return None

    primary_role = category_roles["primary"]
    fallback_role = category_roles["fallback"]
    requester_role = requester["role"]

    if requester_role == primary_role:
        required_role = fallback_role
    elif requester_role == fallback_role:
        required_role = None
    else:
        required_role = primary_role

    if required_role is None:
        return None

    eligible = any(
        employee["role"] == required_role
        and employee["employee_id"] != requester_id
        for employee in employees
    )

    return required_role if eligible else None


def extract_request_data(category, request_text):
    if category == "invoice":
        return extract_invoice_details(request_text)

    if category == "leave":
        return extract_leave_details(request_text)

    return {}


def process_request(request):
    request_id = submit_request(request)

    classification = classify_request(request["text"])
    category = classification["category"]

    if category == "ambiguous":
        status = "pending_classification_review"
        extracted_data = {}
        reason = "Request category requires human review."

        with get_connection() as connection:
            connection.execute(
                """
                UPDATE requests
                SET category = ?, extracted_data = ?, status = ?
                WHERE request_id = ?
                """,
                (
                    category,
                    json.dumps(extracted_data),
                    status,
                    request_id
                )
            )

        log_event(
            request_id,
            request["employee_id"],
            "classification_review_required",
            reason
        )

        return {
            "request_id": request_id,
            "category": category,
            "extracted_data": extracted_data,
            "status": status,
            "approval_required": False,
            "approver_role": None,
            "reason": reason
        }

    extracted_data = extract_request_data(
        category,
        request["text"]
    )

    decision = evaluate_policy(
        category,
        extracted_data,
        requester_id=request["employee_id"]
    )

    with get_connection() as connection:
        connection.execute(
            """
            UPDATE requests
            SET category = ?, extracted_data = ?, status = ?
            WHERE request_id = ?
            """,
            (
                category,
                json.dumps(extracted_data),
                decision["status"],
                request_id
            )
        )

    log_event(
        request_id,
        request["employee_id"],
        "request_processed",
        decision["reason"]
    )

    return {
        "request_id": request_id,
        "category": category,
        "extracted_data": extracted_data,
        "status": decision["status"],
        "approval_required": decision["approval_required"],
        "approver_role": decision["approver_role"],
        "reason": decision["reason"]
    }


def review_classification(
    request_id,
    reviewer_id,
    category=None,
    notes="",
    request_clarification=False
):
    if not isinstance(notes, str) or not notes.strip():
        raise ValueError("Classification review notes are required.")

    employees = load_employees()

    reviewer = next(
        (
            employee for employee in employees
            if employee["employee_id"] == reviewer_id
        ),
        None
    )

    if reviewer is None:
        raise ValueError("Reviewer is not registered.")

    with get_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")

        request = connection.execute(
            "SELECT * FROM requests WHERE request_id = ?",
            (request_id,)
        ).fetchone()

        if request is None:
            raise ValueError("Request not found.")

        if request["status"] != "pending_classification_review":
            raise ValueError(
                "Request is not waiting for classification review."
            )

        if reviewer_id == request["employee_id"]:
            raise ValueError(
                "Requesters cannot review their own requests."
            )

        if request_clarification:
            allowed_roles = {
                role
                for role_pair in REVIEWER_ROLES.values()
                for role in role_pair.values()
            }

            if reviewer["role"] not in allowed_roles:
                raise ValueError("Reviewer role is not authorized.")

            new_status = "needs_clarification"

            details = (
                f"Reviewer: {reviewer_id}; "
                f"Role: {reviewer['role']}; "
                f"Notes: {notes.strip()}"
            )

            connection.execute(
                """
                UPDATE requests
                SET status = ?
                WHERE request_id = ?
                """,
                (new_status, request_id)
            )

            connection.execute(
                """
                INSERT INTO audit_logs (
                    request_id, actor_id, event, details, created_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    request_id,
                    reviewer_id,
                    "classification_clarification_requested",
                    details,
                    now_utc()
                )
            )

            return {
                "request_id": request_id,
                "status": new_status,
                "reviewed_by": reviewer_id,
                "reason": "Additional clarification is required."
            }

        if category not in ALLOWED_CATEGORIES:
            raise ValueError("Invalid request category.")

        required_role = resolve_reviewer_role(
            category,
            request["employee_id"]
        )

        if required_role is None:
            raise ValueError(
                "No eligible reviewer is available for this request."
            )

        if reviewer["role"] != required_role:
            raise ValueError(
                "Reviewer does not have the required role for this category."
            )

        extracted_data = extract_request_data(
            category,
            request["request_text"]
        )

        decision = evaluate_policy(
            category,
            extracted_data,
            requester_id=request["employee_id"]
        )

        connection.execute(
            """
            UPDATE requests
            SET category = ?, extracted_data = ?, status = ?
            WHERE request_id = ?
            """,
            (
                category,
                json.dumps(extracted_data),
                decision["status"],
                request_id
            )
        )

        details = (
            f"Category: {category}; "
            f"Reviewer role: {reviewer['role']}; "
            f"Policy result: {decision['status']}; "
            f"Notes: {notes.strip()}"
        )

        connection.execute(
            """
            INSERT INTO audit_logs (
                request_id, actor_id, event, details, created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                request_id,
                reviewer_id,
                "classification_reviewed",
                details,
                now_utc()
            )
        )

    return {
        "request_id": request_id,
        "category": category,
        "extracted_data": extracted_data,
        "status": decision["status"],
        "approval_required": decision["approval_required"],
        "approver_role": decision["approver_role"],
        "reviewed_by": reviewer_id,
        "reason": decision["reason"]
    }


def decide_request(request_id, approver_id, decision_type, reason):
    if decision_type not in {"approve", "reject"}:
        raise ValueError("Invalid approval decision.")

    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("A decision reason is required.")

    employees = load_employees()

    approver = next(
        (
            employee for employee in employees
            if employee["employee_id"] == approver_id
        ),
        None
    )

    if approver is None:
        raise ValueError("Approver is not registered.")

    with get_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")

        request = connection.execute(
            "SELECT * FROM requests WHERE request_id = ?",
            (request_id,)
        ).fetchone()

        if request is None:
            raise ValueError("Request not found.")

        if approver_id == request["employee_id"]:
            raise ValueError(
                "Requesters cannot approve or reject their own requests."
            )

        if request["status"] != "pending_approval":
            raise ValueError(
                "Request is not waiting for approval."
            )

        data = json.loads(request["extracted_data"] or "{}")

        policy_decision = evaluate_policy(
            request["category"],
            data,
            requester_id=request["employee_id"]
        )

        if policy_decision["status"] != "pending_approval":
            raise ValueError(policy_decision["reason"])

        if approver["role"] != policy_decision["approver_role"]:
            raise ValueError(
                "Approver does not have the required role."
            )

        if decision_type == "approve":
            new_status = "approved"
            event = "request_approved"
        else:
            new_status = "rejected"
            event = "request_rejected"

        connection.execute(
            "UPDATE requests SET status = ? WHERE request_id = ?",
            (new_status, request_id)
        )

        connection.execute(
            """
            INSERT INTO audit_logs (
                request_id, actor_id, event, details, created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                request_id,
                approver_id,
                event,
                (
                    f"Decision: {decision_type}; "
                    f"Approver role: {approver['role']}; "
                    f"Reason: {reason.strip()}"
                ),
                now_utc()
            )
        )

    return {
        "request_id": request_id,
        "status": new_status,
        "decided_by": approver_id,
        "decision": decision_type,
        "reason": reason.strip()
    }


def approve_request(request_id, approver_id, reason):
    return decide_request(
        request_id,
        approver_id,
        "approve",
        reason
    )


def reject_request(request_id, approver_id, reason):
    return decide_request(
        request_id,
        approver_id,
        "reject",
        reason
    )


def execute_approved_request(request_id, simulate_failure=False):
    with get_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")

        request = connection.execute(
            "SELECT * FROM requests WHERE request_id = ?",
            (request_id,)
        ).fetchone()

        if request is None:
            raise ValueError("Request not found.")

        existing_action = connection.execute(
            "SELECT * FROM actions WHERE request_id = ?",
            (request_id,)
        ).fetchone()

        if existing_action:
            return {
                "request_id": request_id,
                "status": "already_executed",
                "result": json.loads(existing_action["result"])
            }

        if request["status"] not in {"approved", "execution_failed"}:
            raise ValueError(
                "Request must be approved before execution."
            )

        if simulate_failure:
            connection.execute(
                """
                UPDATE requests
                SET status = 'execution_failed'
                WHERE request_id = ?
                """,
                (request_id,)
            )

            connection.execute(
                """
                INSERT INTO audit_logs (
                    request_id, actor_id, event, details, created_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    request_id,
                    "SYSTEM",
                    "execution_failed",
                    "Simulated tool failure.",
                    now_utc()
                )
            )

            return {
                "request_id": request_id,
                "status": "execution_failed"
            }

        extracted_data = json.loads(
            request["extracted_data"] or "{}"
        )

        result = execute_action(
            request["category"],
            request_id,
            extracted_data
        )

        connection.execute(
            """
            INSERT INTO actions (
                request_id, action_type, result, executed_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                request_id,
                result["action"],
                json.dumps(result),
                result["executed_at"]
            )
        )

        connection.execute(
            """
            UPDATE requests
            SET status = 'completed'
            WHERE request_id = ?
            """,
            (request_id,)
        )

        connection.execute(
            """
            INSERT INTO audit_logs (
                request_id, actor_id, event, details, created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                request_id,
                "SYSTEM",
                "action_executed",
                result["action"],
                now_utc()
            )
        )

    return {
        "request_id": request_id,
        "status": "completed",
        "result": result
    }
