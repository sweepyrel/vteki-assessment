
import anomaly_detection


def test_detect_anomalies_returns_empty_list_for_empty_input():
    result = anomaly_detection.detect_anomalies([])

    assert result == []


def test_detect_anomalies_returns_expected_structure():
    features = [
        {
            "customer_id": f"CUST{i:04d}",
            "account_age_days": 30 + i,
            "failed_login_count": i % 3,
            "unique_device_count": 1 + (i % 2),
            "shared_device_account_count": 1,
            "transaction_count": 10 + i,
            "total_transaction_amount": 1_000_000 + (i * 100_000)
        }
        for i in range(1, 21)
    ]

    result = anomaly_detection.detect_anomalies(features)

    assert len(result) == len(features)

    for item in result:
        assert "customer_id" in item
        assert isinstance(item["is_anomaly"], bool)
        assert isinstance(item["anomaly_score"], float)
        assert item["method"] == "isolation_forest_v1"


def test_detect_anomalies_sorts_anomalies_first():
    features = [
        {
            "customer_id": f"CUST{i:04d}",
            "account_age_days": 30 + i,
            "failed_login_count": i % 3,
            "unique_device_count": 1 + (i % 2),
            "shared_device_account_count": 1,
            "transaction_count": 10 + i,
            "total_transaction_amount": 1_000_000 + (i * 100_000)
        }
        for i in range(1, 21)
    ]

    result = anomaly_detection.detect_anomalies(features)

    anomaly_flags = [
        item["is_anomaly"] for item in result
    ]

    # Semua anomaly harus berada sebelum non-anomaly.
    first_normal_index = next(
        (
            index
            for index, is_anomaly in enumerate(anomaly_flags)
            if not is_anomaly
        ),
        len(anomaly_flags)
    )

    assert all(anomaly_flags[:first_normal_index])
    assert not any(anomaly_flags[first_normal_index:])
