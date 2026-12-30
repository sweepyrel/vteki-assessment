
def calculate_risk_score(feature):
    """
    Menghitung risk score customer dari 0 sampai 100.

    Skor digunakan untuk memprioritaskan investigasi,
    bukan menentukan apakah customer melakukan fraud.
    """

    score = 0
    reasons = []

    # 1. Failed login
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

    # 2. Jumlah perangkat yang digunakan
    unique_devices = feature["unique_device_count"]

    if unique_devices >= 4:
        score += 20
        reasons.append("many_unique_devices")
    elif unique_devices >= 2:
        score += 10
        reasons.append("multiple_unique_devices")

    # 3. Perangkat yang digunakan bersama customer lain
    shared_accounts = feature["shared_device_account_count"]

    if shared_accounts >= 5:
        score += 10
        reasons.append("high_shared_device_usage")
    elif shared_accounts >= 2:
        score += 5
        reasons.append("moderate_shared_device_usage")

    # 4. Total nilai transaksi
    total_amount = feature["total_transaction_amount"]

    if total_amount >= 50_000_000:
        score += 20
        reasons.append("very_high_transaction_amount")
    elif total_amount >= 35_000_000:
        score += 10
        reasons.append("high_transaction_amount")
    # 5. Usia akun
    account_age = feature["account_age_days"]

    if account_age <= 7:
        score += 15
        reasons.append("very_new_account")
    elif account_age <= 30:
        score += 10
        reasons.append("new_account")

    # Pastikan skor tidak melebihi 100
    score = min(score, 100)

    return {
        "customer_id": feature["customer_id"],
        "risk_score": score,
        "risk_reasons": reasons,
        "method_version": "rule_v1"
    }


def rank_customers(features):
    """
    Menghitung skor seluruh customer dan mengurutkannya
    dari skor tertinggi ke terendah.
    """

    results = []

    for feature in features:
        result = calculate_risk_score(feature)
        results.append(result)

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

    result = calculate_risk_score(sample_feature)

    print("Sample risk score:")
    print(result)
