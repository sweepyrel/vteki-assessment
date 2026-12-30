
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
POLICY_PATH = BASE_DIR / "data" / "approval_policy.json"
EMPLOYEES_PATH = BASE_DIR / "data" / "employees.json"


def load_policy():
    with open(POLICY_PATH, "r", encoding="utf-8-sig") as file:
        return json.load(file)


def load_employees():
    with open(EMPLOYEES_PATH, "r", encoding="utf-8-sig") as file:
        return json.load(file)


def resolve_approver_role(category, requester_id):
    """
    Resolve the required approver role.

    If the requester is the primary approver, use the configured
    fallback role. If the requester is also the fallback approver,
    no eligible approver is available.
    """
    policy = load_policy()
    employees = load_employees()

    category_policy = policy.get(category)

    if category_policy is None:
        return None

    primary_role = category_policy["approver_role"]
    fallback_role = category_policy.get("fallback_approver_role")

    requester = next(
        (
            employee for employee in employees
            if employee["employee_id"] == requester_id
        ),
        None
    )

    if requester is None:
        return None

    requester_role = requester["role"]

    if requester_role == primary_role:
        required_role = fallback_role
    elif requester_role == fallback_role:
        required_role = None
    else:
        required_role = primary_role

    if required_role is None:
        return None

    # Confirm that an employee with the required role exists
    eligible_approver_exists = any(
        employee["role"] == required_role
        and employee["employee_id"] != requester_id
        for employee in employees
    )

    return required_role if eligible_approver_exists else None


def evaluate_policy(category, extracted_data=None, requester_id=None):
    policy = load_policy()
    extracted_data = extracted_data or {}

    if category == "ambiguous":
        return {
            "status": "needs_clarification",
            "approval_required": False,
            "approver_role": None,
            "reason": "Request category is unclear."
        }

    if category == "invoice":
        amount = extracted_data.get("amount")

        if amount is None:
            return {
                "status": "needs_clarification",
                "approval_required": False,
                "approver_role": None,
                "reason": "Invoice amount is missing."
            }

        invoice_policy = policy["invoice"]
        threshold = invoice_policy["amount_threshold"]

        if amount > threshold:
            reason = "High-value invoice requires finance approval."
        else:
            reason = "Invoice payment requires finance approval."

    else:
        category_policy = policy.get(category)

        if category_policy is None:
            return {
                "status": "needs_clarification",
                "approval_required": False,
                "approver_role": None,
                "reason": "No policy found for this request category."
            }

        reason = f"{category} request requires approval."

    if requester_id is None:
        required_role = policy[category]["approver_role"]
    else:
        required_role = resolve_approver_role(category, requester_id)

    if required_role is None:
        return {
            "status": "needs_clarification",
            "approval_required": False,
            "approver_role": None,
            "reason": (
                "No eligible approver is available. "
                "Additional authorization is required."
            )
        }

    return {
        "status": "pending_approval",
        "approval_required": True,
        "approver_role": required_role,
        "reason": reason
    }
