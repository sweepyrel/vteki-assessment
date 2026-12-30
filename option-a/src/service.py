
from features import generate_features
from scoring import rank_customers
from anomaly_detection import detect_anomalies
from customer_detail import get_customer_detail


def get_review_queue(as_of, limit=20):
    """
    Menghasilkan daftar customer yang diprioritaskan
    untuk investigasi.
    """

    features = generate_features(as_of)

    rule_results = rank_customers(features)
    anomaly_results = detect_anomalies(features)

    anomaly_lookup = {
        item["customer_id"]: item
        for item in anomaly_results
    }

    review_queue = []

    for customer in rule_results[:limit]:
        customer_id = customer["customer_id"]
        anomaly = anomaly_lookup[customer_id]

        review_queue.append({
            **customer,
            "is_anomaly": anomaly["is_anomaly"],
            "anomaly_score": anomaly["anomaly_score"]
        })

    return review_queue


def get_customer_investigation(customer_id, as_of):
    """
    Mengambil detail investigasi satu customer.
    """

    return get_customer_detail(customer_id, as_of)
