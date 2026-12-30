
import csv
from pathlib import Path

from features import generate_features
from scoring import rank_customers
from anomaly_detection import detect_anomalies


AS_OF = "2026-11-15T00:00:00"
TOP_N = 10

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "outputs"
OUTPUT_FILE = OUTPUT_DIR / "method_comparison.csv"


def main():
    features = generate_features(AS_OF)

    if not features:
        print("No customer features available.")
        return

    rule_results = rank_customers(features)
    anomaly_results = detect_anomalies(features)

    rule_lookup = {
        item["customer_id"]: {
            **item,
            "rule_rank": rank
        }
        for rank, item in enumerate(rule_results, start=1)
    }

    anomaly_lookup = {
        item["customer_id"]: {
            **item,
            "anomaly_rank": rank
        }
        for rank, item in enumerate(anomaly_results, start=1)
    }

    comparison_results = []

    for customer_id, rule_item in rule_lookup.items():
        anomaly_item = anomaly_lookup.get(customer_id)

        if anomaly_item is None:
            continue

        comparison_results.append({
            "customer_id": customer_id,
            "rule_rank": rule_item["rule_rank"],
            "risk_score": rule_item["risk_score"],
            "risk_reasons": "|".join(rule_item["risk_reasons"]),
            "anomaly_rank": anomaly_item["anomaly_rank"],
            "is_anomaly": anomaly_item["is_anomaly"],
            "anomaly_score": anomaly_item["anomaly_score"],
            "rule_method_version": rule_item["method_version"],
            "anomaly_method": anomaly_item["method"],
            "as_of": AS_OF
        })

    comparison_results.sort(key=lambda item: item["rule_rank"])

    rule_top = {
        item["customer_id"]
        for item in rule_results[:TOP_N]
    }

    anomaly_top = {
        item["customer_id"]
        for item in anomaly_results[:TOP_N]
    }

    overlap = rule_top & anomaly_top
    rule_only = rule_top - anomaly_top
    anomaly_only = anomaly_top - rule_top

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "customer_id",
        "rule_rank",
        "risk_score",
        "risk_reasons",
        "anomaly_rank",
        "is_anomaly",
        "anomaly_score",
        "rule_method_version",
        "anomaly_method",
        "as_of"
    ]

    with OUTPUT_FILE.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(comparison_results)

    print("=== RULE-BASED VS ISOLATION FOREST ===")
    print(f"As of: {AS_OF}")
    print(f"Total customers: {len(features)}")
    print(f"Compared customers: {len(comparison_results)}")

    print(f"\nTop {TOP_N} Rule-Based Customers:")

    for item in rule_results[:TOP_N]:
        print(
            f"{rule_lookup[item['customer_id']]['rule_rank']}. "
            f"{item['customer_id']} | "
            f"Risk Score: {item['risk_score']}"
        )

    print(f"\nTop {TOP_N} Isolation Forest Customers:")

    for item in anomaly_results[:TOP_N]:
        print(
            f"{anomaly_lookup[item['customer_id']]['anomaly_rank']}. "
            f"{item['customer_id']} | "
            f"Anomaly: {item['is_anomaly']} | "
            f"Anomaly Score: {item['anomaly_score']}"
        )

    print(f"\n=== TOP {TOP_N} OVERLAP ANALYSIS ===")
    print(f"Overlap: {len(overlap)} customers")
    print(f"Rule-based only: {len(rule_only)} customers")
    print(f"Isolation Forest only: {len(anomaly_only)} customers")

    print("\nShared customers:")
    print(", ".join(sorted(overlap)) if overlap else "None")

    print("\nRule-based only:")
    print(", ".join(sorted(rule_only)) if rule_only else "None")

    print("\nIsolation Forest only:")
    print(", ".join(sorted(anomaly_only)) if anomaly_only else "None")

    print(f"\nComparison evidence saved to: {OUTPUT_FILE}")

    print("\nNote:")
    print(
        "Isolation Forest identifies unusual patterns, not confirmed fraud. "
        "Results are exploratory and do not represent predictive performance "
        "on unseen data."
    )


if __name__ == "__main__":
    main()
