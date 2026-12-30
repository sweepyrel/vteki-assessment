
from features import generate_features


def main():
    as_of = "2026-11-15T00:00:00"
    features = generate_features(as_of)

    total = len(features)

    print("=== FEATURE DISTRIBUTION CHECK ===")
    print(f"Total customers: {total}")

    feature_checks = {
        "Failed login >= 4": lambda x: x["failed_login_count"] >= 4,
        "Unique devices >= 2": lambda x: x["unique_device_count"] >= 2,
        "Shared accounts >= 5": lambda x: x["shared_device_account_count"] >= 5,
        "Transaction amount >= 20 million": lambda x: x["total_transaction_amount"] >= 20_000_000,
        "Account age <= 30 days": lambda x: x["account_age_days"] <= 30
    }

    for label, condition in feature_checks.items():
        count = sum(1 for feature in features if condition(feature))
        percentage = count / total * 100

        print(
            f"{label}: {count}/{total} customers "
            f"({percentage:.1f}%)"
        )


if __name__ == "__main__":
    main()
