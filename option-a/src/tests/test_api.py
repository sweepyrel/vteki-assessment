
import pytest
from fastapi.testclient import TestClient

import api


client = TestClient(api.app)

API_HEADERS = {"X-API-Key": "test-secret"}


@pytest.fixture(autouse=True)
def configured_api_key(monkeypatch):
    monkeypatch.setattr(api, "API_KEY", "test-secret")


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["version"] == "1.0.0"


def test_review_queue_endpoint(monkeypatch):
    fake_results = [
        {
            "customer_id": "CUST0001",
            "risk_score": 75
        }
    ]

    monkeypatch.setattr(
        api,
        "get_review_queue",
        lambda as_of, limit: fake_results
    )

    response = client.get(
        "/review-queue?as_of=2026-11-15T00:00:00&limit=10",
        headers=API_HEADERS
    )

    assert response.status_code == 200
    assert response.json()["total_customers"] == 1
    assert response.json()["review_queue"] == fake_results


def test_review_queue_rejects_missing_api_key():
    response = client.get("/review-queue")

    assert response.status_code == 401


def test_review_queue_rejects_invalid_api_key():
    response = client.get(
        "/review-queue",
        headers={"X-API-Key": "wrong-key"}
    )

    assert response.status_code == 401


def test_review_queue_rejects_invalid_datetime(monkeypatch):
    def raise_value_error(as_of, limit):
        raise ValueError("Invalid datetime")

    monkeypatch.setattr(
        api,
        "get_review_queue",
        raise_value_error
    )

    response = client.get(
        "/review-queue?as_of=invalid-date",
        headers=API_HEADERS
    )

    assert response.status_code == 400


def test_customer_detail_endpoint(monkeypatch):
    fake_result = {
        "customer_id": "CUST0001",
        "risk_assessment": {
            "risk_score": 75
        }
    }

    monkeypatch.setattr(
        api,
        "get_customer_investigation",
        lambda customer_id, as_of: fake_result
    )

    response = client.get(
        "/customers/CUST0001?as_of=2026-11-15T00:00:00",
        headers=API_HEADERS
    )

    assert response.status_code == 200
    assert response.json() == fake_result


def test_customer_detail_returns_404_when_not_found(monkeypatch):
    monkeypatch.setattr(
        api,
        "get_customer_investigation",
        lambda customer_id, as_of: None
    )

    response = client.get(
        "/customers/UNKNOWN",
        headers=API_HEADERS
    )

    assert response.status_code == 404
