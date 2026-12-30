
import math
from numbers import Real


METHOD_VERSION = "rule_v1"

REQUIRED_FIELDS = [
    "customer_id",
    "account_age_days",
    "failed_login_count",
    "unique_device_count",
    "shared_device_account_count",
    "total_transaction_amount"
]

COUNT_FIELDS = [
    "account_age_days",
    "failed_login_count",
    "unique_device_count",
    "shared_device_account_count"
]


def validate_feature(feature):
    """Validate feature fields before calculating risk score."""

    if not isinstance(feature, dict):
        raise ValueError("Feature must be a dictionary.")

    missing_fields = [
        field for field in REQUIRED_FIELDS
        if field not in feature
    ]

    if missing_fields:
        raise ValueError(
            f"Missing required fields: {', '.join(missing_fields)}"
        )

    customer_id = feature["customer_id"]

    if not isinstance(customer_id, str) or not customer_id.strip():
        raise ValueError("customer_id must be a non-empty string.")

    for field in COUNT_FIELDS:
        value = feature[field]

        if isinstance(value, bool) or not isinstance(value, Real):
            raise ValueError(f"{field} must be a numeric value.")

        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{field} must be finite and non-negative.")

        if not float(value).is_integer():
            raise ValueError(f"{field} must be an integer.")

    amount = feature["total_transaction_amount"]

    if isinstance(amount, bool) or not isinstance(amount, Real):
        raise ValueError(
            "total_transaction_amount must be numeric."
        )

    if not math.isfinite(amount) or amount < 0:
        raise ValueError(
            "total_transaction_amount must be finite and non-negative."
        )


def calculate_risk_score(feature):
    """
    Calculate a deterministic risk score from 0 to 100.

    The score prioritizes customer investigations.
    It does not establish whether a customer committed fraud.
    """

    validate_feature(feature)

    score = 0
    reasons = []

    # 1. Failed login attempts
    failed_logins = feature["failed_login_count"]

    if failed_logins >= 8:
        score += 25
        reasons.append("high_failed_login_count")
    elif failed_logins >= 4:
        score += 15
        reasons.append("moderate_failed_login_count")
    elif failed_logins >= 2:
        score += 5
        reasons.append("some_failed_login_attempts")

    # 2. Number of unique devices
    unique_devices = feature["unique_device_count"]

    if unique_devices >= 4:
        score += 20
        reasons.append("many_unique_devices")
    elif unique_devices >= 2:
        score += 10
        reasons.append("multiple_unique_devices")

    # 3. Shared device usage
    shared_accounts = feature["shared_device_account_count"]

    if shared_accounts >= 5:
        score += 10
        reasons.append("high_shared_device_usage")
    elif shared_accounts >= 2:
        score += 5
        reasons.append("moderate_shared_device_usage")

    # 4. Total transaction amount
    total_amount = feature["total_transaction_amount"]

    if total_amount >= 50_000_000:
        score += 20
        reasons.append("very_high_transaction_amount")
    elif total_amount >= 35_000_000:
        score += 10
        reasons.append("high_transaction_amount")

    # 5. Account age
    account_age = feature["account_age_days"]

    if account_age <= 7:
        score += 15
        reasons.append("very_new_account")
    elif account_age <= 30:
        score += 10
        reasons.append("new_account")

    score = min(score, 100)

    return {
        "customer_id": feature["customer_id"],
        "risk_score": score,
        "risk_reasons": reasons,
        "method_version": METHOD_VERSION
    }


def rank_customers(features):
    """
    Rank customers by risk score, highest first.
    Customer ID provides deterministic tie-breaking.
    """

    if not isinstance(features, list):
        raise ValueError("features must be a list.")

    results = [
        calculate_risk_score(feature)
        for feature in features
    ]

    results.sort(
        key=lambda item: (
            -item["risk_score"],
            item["customer_id"]
        )
    )

    return results


if __name__ == "__main__":
    sample_feature = {
        "customer_id": "CUST0001",
        "account_age_days": 5,
        "failed_login_count": 8,
        "unique_device_count": 4,
        "shared_device_account_count": 3,
        "transaction_count": 10,
        "total_transaction_amount": 25_000_000
    }

    print("Sample risk score:")
    print(calculate_risk_score(sample_feature))
