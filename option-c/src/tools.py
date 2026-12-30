
from datetime import datetime, timezone


def execute_action(category, request_id, extracted_data=None):
    extracted_data = extracted_data or {}

    if category == "invoice":
        result = {
            "tool": "mock_erp",
            "action": "invoice_payment_simulated",
            "invoice_number": extracted_data.get("invoice_number"),
            "amount": extracted_data.get("amount")
        }

    elif category == "system_access":
        result = {
            "tool": "mock_access_management",
            "action": "access_grant_simulated"
        }

    elif category == "leave":
        result = {
            "tool": "mock_hr_system",
            "action": "leave_registration_simulated",
            "dates": extracted_data.get("dates", [])
        }

    elif category == "equipment":
        result = {
            "tool": "mock_equipment_system",
            "action": "equipment_request_recorded"
        }

    else:
        raise ValueError("Unsupported action category.")

    result["request_id"] = request_id
    result["executed_at"] = datetime.now(timezone.utc).isoformat()
    result["status"] = "success"

    return result
