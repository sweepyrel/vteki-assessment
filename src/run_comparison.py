
from features import generate_features
from scoring import rank_customers
from anomaly_detection import detect_anomalies


def main():
    as_of = "2026-11-15T00:00:00"

    # Menghasilkan fitur customer
    features = generate_features(as_of)

    # Menjalankan rule-based scoring
    rule_results = rank_customers(features)

    # Menjalankan Isolation Forest
    anomaly_results = detect_anomalies(features)

    # Membuat lookup hasil anomaly berdasarkan customer ID
    anomaly_lookup = {
        item["customer_id"]: item
        for item in anomaly_results
    }

    print("=== RULE-BASED VS ISOLATION FOREST ===")
    print(f"As of: {as_of}")
    print(f"Total customers: {len(features)}")

    print("\nTop 10 Rule-Based Customers:")

    for rank, customer in enumerate(rule_results[:10], start=1):
        anomaly = anomaly_lookup[customer["customer_id"]]

        print(
            f"{rank}. {customer['customer_id']} | "
            f"Risk Score: {customer['risk_score']} | "
            f"Anomaly: {anomaly['is_anomaly']} | "
            f"Anomaly Score: {anomaly['anomaly_score']}"
        )

    print("\nTop 10 Isolation Forest Customers:")

    for rank, customer in enumerate(anomaly_results[:10], start=1):
        print(
            f"{rank}. {customer['customer_id']} | "
            f"Anomaly: {customer['is_anomaly']} | "
            f"Anomaly Score: {customer['anomaly_score']}"
        )


if __name__ == "__main__":
    main()
