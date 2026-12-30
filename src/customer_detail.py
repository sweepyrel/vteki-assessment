
from datetime import datetime

from database import get_connection
from features import generate_features
from scoring import calculate_risk_score


def get_customer_detail(customer_id, as_of):
    """
    Mengambil fitur, risk assessment, dan bukti aktivitas customer.
    Hanya aktivitas sebelum waktu as_of yang ditampilkan.
    """

    cutoff = datetime.fromisoformat(as_of)

    features = generate_features(as_of)

    customer_feature = next(
        (
            feature for feature in features
            if feature["customer_id"] == customer_id
        ),
        None
    )

    if customer_feature is None:
        return None

    risk_result = calculate_risk_score(customer_feature)

    connection = get_connection()

    try:
        login_events = connection.execute(
            """
            SELECT event_id, device_id, timestamp, login_status
            FROM login_events
            WHERE customer_id = ?
            ORDER BY timestamp DESC
            """,
            (customer_id,)
        ).fetchall()

        transactions = connection.execute(
            """
            SELECT transaction_id, timestamp, amount
            FROM transactions
            WHERE customer_id = ?
            ORDER BY timestamp DESC
            """,
            (customer_id,)
        ).fetchall()

        login_evidence = [
            {
                "event_id": event_id,
                "device_id": device_id,
                "timestamp": timestamp,
                "login_status": login_status
            }
            for event_id, device_id, timestamp, login_status in login_events
            if datetime.fromisoformat(timestamp) < cutoff
        ]

        transaction_evidence = [
            {
                "transaction_id": transaction_id,
                "timestamp": timestamp,
                "amount": amount
            }
            for transaction_id, timestamp, amount in transactions
            if datetime.fromisoformat(timestamp) < cutoff
        ]

    finally:
        connection.close()

    return {
        "customer_id": customer_id,
        "as_of": as_of,
        "features": customer_feature,
        "risk_assessment": risk_result,
        "login_evidence": login_evidence,
        "transaction_evidence": transaction_evidence
    }


def main():
    customer_id = "CUST0001"
    as_of = "2026-11-15T00:00:00"

    detail = get_customer_detail(customer_id, as_of)

    if detail is None:
        print(f"Customer {customer_id} tidak ditemukan.")
        return

    print("=== CUSTOMER INVESTIGATION DETAIL ===")
    print(f"Customer ID: {detail['customer_id']}")
    print(f"As of: {detail['as_of']}")

    print("\nRisk Assessment:")
    print(f"Risk Score: {detail['risk_assessment']['risk_score']}/100")
    print(f"Reasons: {', '.join(detail['risk_assessment']['risk_reasons'])}")
    print(f"Method Version: {detail['risk_assessment']['method_version']}")

    print("\nCustomer Features:")
    for feature, value in detail["features"].items():
        if feature != "customer_id":
            print(f"- {feature}: {value}")

    print("\nRecent Login Evidence (up to 5):")
    for event in detail["login_evidence"][:5]:
        print(event)

    print("\nRecent Transaction Evidence (up to 5):")
    for transaction in detail["transaction_evidence"][:5]:
        print(transaction)


if __name__ == "__main__":
    main()
