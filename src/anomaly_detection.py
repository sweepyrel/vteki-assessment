
from sklearn.ensemble import IsolationForest


def detect_anomalies(features):
    """
    Mendeteksi customer dengan pola aktivitas yang tidak biasa
    menggunakan Isolation Forest.

    Hasilnya digunakan sebagai pembanding rule-based scoring,
    bukan sebagai bukti bahwa customer melakukan fraud.
    """

    if not features:
        return []

    feature_columns = [
        "account_age_days",
        "failed_login_count",
        "unique_device_count",
        "shared_device_account_count",
        "transaction_count",
        "total_transaction_amount"
    ]

    customer_ids = [
        feature["customer_id"] for feature in features
    ]

    data = [
        [feature[column] for column in feature_columns]
        for feature in features
    ]

    model = IsolationForest(
        n_estimators=100,
        contamination=0.05,
        random_state=42
    )

    model.fit(data)

    predictions = model.predict(data)
    anomaly_scores = model.decision_function(data)

    results = []

    for index, customer_id in enumerate(customer_ids):
        results.append({
            "customer_id": customer_id,
            "is_anomaly": bool(predictions[index] == -1),
            "anomaly_score": round(
                float(anomaly_scores[index]), 4
            ),
            "method": "isolation_forest_v1"
        })

    results.sort(
        key=lambda item: (
            not item["is_anomaly"],
            item["anomaly_score"],
            item["customer_id"]
        )
    )

    return results
