
from features import generate_features
from scoring import rank_customers


def main():
    # Waktu penilaian: hanya gunakan data sebelum tanggal ini.
    as_of = "2026-11-15T00:00:00"

    # Mengambil fitur seluruh customer dari database.
    features = generate_features(as_of)

    # Menghitung dan mengurutkan risk score.
    ranked_customers = rank_customers(features)

    print("=== CUSTOMER RISK REVIEW QUEUE ===")
    print(f"Total customers: {len(ranked_customers)}")
    print(f"As of: {as_of}")

    print("\nTop 10 customers for investigation:")

    for index, customer in enumerate(ranked_customers[:10], start=1):
        print(f"\nRank: {index}")
        print(f"Customer ID: {customer['customer_id']}")
        print(f"Risk Score: {customer['risk_score']}/100")
        print(f"Reasons: {', '.join(customer['risk_reasons'])}")
        print(f"Method Version: {customer['method_version']}")


if __name__ == "__main__":
    main()
