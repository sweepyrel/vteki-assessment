import pytest
import scoring

def test_calculate_risk_score():
    feature = {
        "customer_id": "CUST0001",
        "account_age_days": 5,
        "failed_login_count": 8,
        "unique_device_count": 4,
        "shared_device_account_count": 3,
        "total_transaction_amount": 25_000_000
    }

    result = scoring.calculate_risk_score(feature)

    # 25 + 20 + 5 + 0 + 15 = 65
    assert result["risk_score"] == 65
    assert result["customer_id"] == "CUST0001"
    assert "high_failed_login_count" in result["risk_reasons"]
    assert "many_unique_devices" in result["risk_reasons"]
    assert result["method_version"] == "rule_v1"



def test_risk_score_does_not_exceed_100():
    feature = {
        "customer_id": "CUST0002",
        "account_age_days": 3,
        "failed_login_count": 10,
        "unique_device_count": 5,
        "shared_device_account_count": 6,
        "total_transaction_amount": 60_000_000
    }

    result = scoring.calculate_risk_score(feature)

    assert result["risk_score"] == 90
    assert result["risk_score"] <= 100



def test_rank_customers_orders_highest_score_first():
    features = [
        {
            "customer_id": "CUST0003",
            "account_age_days": 100,
            "failed_login_count": 0,
            "unique_device_count": 1,
            "shared_device_account_count": 1,
            "total_transaction_amount": 0
        },
        {
            "customer_id": "CUST0001",
            "account_age_days": 5,
            "failed_login_count": 8,
            "unique_device_count": 4,
            "shared_device_account_count": 3,
            "total_transaction_amount": 25_000_000
        },
        {
            "customer_id": "CUST0002",
            "account_age_days": 10,
            "failed_login_count": 4,
            "unique_device_count": 2,
            "shared_device_account_count": 2,
            "total_transaction_amount": 35_000_000
        }
    ]

    result = scoring.rank_customers(features)

    scores = [item["risk_score"] for item in result]

    assert scores == sorted(scores, reverse=True)
    assert result[0]["customer_id"] == "CUST0001"


def test_rank_customers_uses_customer_id_for_ties():
    features = [
        {
            "customer_id": "CUST0002",
            "account_age_days": 100,
            "failed_login_count": 0,
            "unique_device_count": 1,
            "shared_device_account_count": 1,
            "total_transaction_amount": 0
        },
        {
            "customer_id": "CUST0001",
            "account_age_days": 100,
            "failed_login_count": 0,
            "unique_device_count": 1,
            "shared_device_account_count": 1,
            "total_transaction_amount": 0
        }
    ]

    result = scoring.rank_customers(features)

    assert result[0]["customer_id"] == "CUST0001"
    assert result[1]["customer_id"] == "CUST0002"


def valid_feature():
    return {
        "customer_id": "CUST0001",
        "account_age_days": 5,
        "failed_login_count": 8,
        "unique_device_count": 4,
        "shared_device_account_count": 3,
        "total_transaction_amount": 25_000_000
    }


def test_missing_required_field_is_rejected():
    feature = valid_feature()
    del feature["failed_login_count"]

    with pytest.raises(ValueError, match="Missing required fields"):
        scoring.calculate_risk_score(feature)


@pytest.mark.parametrize(
    "field,value",
    [
        ("account_age_days", -1),
        ("failed_login_count", -1),
        ("unique_device_count", -1),
        ("shared_device_account_count", -1),
        ("total_transaction_amount", -100)
    ]
)
def test_negative_values_are_rejected(field, value):
    feature = valid_feature()
    feature[field] = value

    with pytest.raises(ValueError):
        scoring.calculate_risk_score(feature)


@pytest.mark.parametrize(
    "field,value",
    [
        ("account_age_days", "five"),
        ("failed_login_count", None),
        ("unique_device_count", True),
        ("shared_device_account_count", 2.5),
        ("total_transaction_amount", "25000000")
    ]
)
def test_invalid_data_types_are_rejected(field, value):
    feature = valid_feature()
    feature[field] = value

    with pytest.raises(ValueError):
        scoring.calculate_risk_score(feature)


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf")
    ]
)
def test_non_finite_transaction_amount_is_rejected(value):
    feature = valid_feature()
    feature["total_transaction_amount"] = value

    with pytest.raises(ValueError):
        scoring.calculate_risk_score(feature)


def test_empty_customer_id_is_rejected():
    feature = valid_feature()
    feature["customer_id"] = ""

    with pytest.raises(ValueError):
        scoring.calculate_risk_score(feature)


def test_non_dictionary_feature_is_rejected():
    with pytest.raises(ValueError):
        scoring.calculate_risk_score(None)


def test_non_list_features_are_rejected():
    with pytest.raises(ValueError):
        scoring.rank_customers(None)
