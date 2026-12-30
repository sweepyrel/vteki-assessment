
from service import get_review_queue, get_customer_investigation


def main():
    as_of = "2026-11-15T00:00:00"

    # Test review queue
    queue = get_review_queue(as_of, limit=10)

    print("=== SERVICE TEST: REVIEW QUEUE ===")
    print(f"Total customers returned: {len(queue)}")

    for rank, customer in enumerate(queue, start=1):
        print(
            f"{rank}. {customer['customer_id']} | "
            f"Risk Score: {customer['risk_score']} | "
            f"Anomaly: {customer['is_anomaly']}"
        )

    # Test customer investigation
    print("\n=== SERVICE TEST: CUSTOMER DETAIL ===")

    detail = get_customer_investigation("CUST0001", as_of)

    if detail is None:
        print("Customer not found.")
    else:
        print(f"Customer ID: {detail['customer_id']}")
        print(f"Risk Score: {detail['risk_assessment']['risk_score']}")
        print(f"Login evidence: {len(detail['login_evidence'])} records")
        print(f"Transaction evidence: {len(detail['transaction_evidence'])} records")


if __name__ == "__main__":
    main()
