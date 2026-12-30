
import service


def test_review_queue_respects_limit(monkeypatch):
    fake_features = [
        {"customer_id": "CUST0001"},
        {"customer_id": "CUST0002"},
        {"customer_id": "CUST0003"},
    ]

    fake_rank_results = [
        {"customer_id": "CUST0001", "risk_score": 80},
        {"customer_id": "CUST0002", "risk_score": 60},
        {"customer_id": "CUST0003", "risk_score": 30},
    ]

    fake_anomaly_results = [
        {
            "customer_id": "CUST0001",
            "is_anomaly": True,
            "anomaly_score": -0.15
        },
        {
            "customer_id": "CUST0002",
            "is_anomaly": False,
            "anomaly_score": 0.08
        },
        {
            "customer_id": "CUST0003",
            "is_anomaly": False,
            "anomaly_score": 0.12
        },
    ]

    monkeypatch.setattr(
        service,
        "generate_features",
        lambda as_of: fake_features
    )

    monkeypatch.setattr(
        service,
        "rank_customers",
        lambda features: fake_rank_results
    )

    monkeypatch.setattr(
        service,
        "detect_anomalies",
        lambda features: fake_anomaly_results
    )

    result = service.get_review_queue(
        "2026-11-15T00:00:00",
        limit=2
    )

    assert len(result) == 2
    assert result[0]["customer_id"] == "CUST0001"
    assert result[0]["is_anomaly"] is True
    assert result[1]["customer_id"] == "CUST0002"
    assert result[1]["is_anomaly"] is False


def test_customer_investigation_delegates_to_detail(monkeypatch):
    expected_result = {
        "customer_id": "CUST0001",
        "risk_assessment": {
            "risk_score": 75
        }
    }

    monkeypatch.setattr(
        service,
        "get_customer_detail",
        lambda customer_id, as_of: expected_result
    )

    result = service.get_customer_investigation(
        "CUST0001",
        "2026-11-15T00:00:00"
    )

    assert result == expected_result
