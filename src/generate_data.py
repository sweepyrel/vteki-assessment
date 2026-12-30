
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


random.seed(42)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

NUM_CUSTOMERS = 200
NUM_DEVICES = 100


def format_timestamp(value, index):
    """Generate timestamps in two different formats."""
    if index % 2 == 0:
        return value.strftime("%Y-%m-%d %H:%M:%S")

    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


def generate_customers():
    customers = []

    start_date = datetime(2026, 9, 15)
    end_date = datetime(2026, 11, 15)

    for i in range(1, NUM_CUSTOMERS + 1):
        registration_date = start_date + timedelta(
            days=random.randint(0, (end_date - start_date).days)
        )

        customers.append({
            "customer_id": f"CUST{i:04d}",
            "registration_date": registration_date.strftime("%Y-%m-%d"),
            "status": random.choice(["active", "inactive"]),
            "legacy_blocked": random.choice([0, 0, 0, 0, 1])
        })

    customers[5]["customer_id"] = " cust0006 "
    customers[10]["customer_id"] = "cust0011"

    return customers


def generate_devices():
    devices = []

    device_types = ["mobile", "tablet", "desktop"]

    for i in range(1, NUM_DEVICES + 1):
        devices.append({
            "device_id": f"DEV{i:04d}",
            "device_type": random.choice(device_types)
        })

    return devices


def assign_devices(customers, devices):
    customer_devices = {}

    device_ids = [device["device_id"] for device in devices]

    for index, customer in enumerate(customers):
        customer_devices[customer["customer_id"]] = {
            device_ids[index % 70]
        }

    family_groups = [
        range(70, 74),
        range(74, 78),
        range(78, 82),
        range(82, 86),
        range(86, 90)
    ]

    for group_index, group in enumerate(family_groups):
        shared_device = device_ids[90 + group_index]

        for index in group:
            customer_id = customers[index]["customer_id"]
            customer_devices[customer_id].add(shared_device)

    for index in range(20):
        customer_id = customers[index]["customer_id"]
        extra_device = device_ids[95 + (index % 5)]
        customer_devices[customer_id].add(extra_device)

    return customer_devices


def generate_login_events(customers, customer_devices):
    login_events = []

    start_date = datetime(2026, 10, 1)
    end_date = datetime(2026, 11, 15)

    event_id = 1

    suspicious_customers = {
        "CUST0001",
        "CUST0002",
        "CUST0003",
        "CUST0004",
        "CUST0005"
    }

    for customer in customers:
        customer_id = customer["customer_id"]
        normalized_id = customer_id.strip().upper()

        num_logins = random.randint(5, 15)

        for _ in range(num_logins):
            login_time = start_date + timedelta(
                seconds=random.randint(
                    0, int((end_date - start_date).total_seconds())
                )
            )

            available_devices = list(customer_devices[customer_id])
            device = random.choice(available_devices)

            if normalized_id in suspicious_customers:
                login_status = random.choices(
                    ["success", "failed"],
                    weights=[50, 50]
                )[0]
            else:
                login_status = random.choices(
                    ["success", "failed"],
                    weights=[90, 10]
                )[0]

            login_events.append({
                "event_id": f"LOGIN{event_id:05d}",
                "customer_id": normalized_id,
                "device_id": device,
                "timestamp": format_timestamp(login_time, event_id),
                "login_status": login_status
            })

            event_id += 1

    return login_events


def generate_transactions(customers):
    transactions = []

    start_date = datetime(2026, 10, 1)
    end_date = datetime(2026, 11, 15)

    transaction_id = 1

    for customer in customers:
        customer_id = customer["customer_id"].strip().upper()

        num_transactions = random.randint(2, 20)

        for _ in range(num_transactions):
            transaction_time = start_date + timedelta(
                seconds=random.randint(
                    0, int((end_date - start_date).total_seconds())
                )
            )

            amount = random.uniform(10_000, 5_000_000)

            if customer_id in {
                "CUST0001",
                "CUST0002",
                "CUST0003",
                "CUST0004",
                "CUST0005"
            }:
                amount = random.uniform(5_000_000, 10_000_000)

            transactions.append({
                "transaction_id": f"TRX{transaction_id:05d}",
                "customer_id": customer_id,
                "timestamp": format_timestamp(
                    transaction_time, transaction_id
                ),
                "amount": round(amount, 2)
            })

            transaction_id += 1

    return transactions


def add_data_quality_issues(customers, login_events, transactions):
    login_events.append({
        "event_id": "LOGIN99999",
        "customer_id": "",
        "device_id": "DEV0001",
        "timestamp": "2026-11-10T10:00:00Z",
        "login_status": "failed"
    })

    login_events.append({
        "event_id": "LOGIN99998",
        "customer_id": "CUST9999",
        "device_id": "DEV0002",
        "timestamp": "2026-11-10 11:00:00",
        "login_status": "success"
    })

    login_events.append(login_events[0].copy())

    transactions.append({
        "transaction_id": "TRX99999",
        "customer_id": "",
        "timestamp": "2026-11-10T12:00:00Z",
        "amount": 50000
    })

    transactions.append({
        "transaction_id": "TRX99998",
        "customer_id": "CUST0001",
        "timestamp": "2026-11-10 13:00:00",
        "amount": -100000
    })

    return login_events, transactions


def generate_reviewed_outcomes():
    """
    Generate synthetic investigation outcomes.

    These labels are independent of legacy_blocked and are
    intended only for illustrative evaluation.
    """

    outcomes = []

    reviewed_cases = [
        ("CUST0001", "confirmed_fraud",
         "Multiple suspicious login attempts and unusual transaction activity."),
        ("CUST0002", "confirmed_fraud",
         "Unusual transaction activity confirmed during investigation."),
        ("CUST0003", "confirmed_fraud",
         "Repeated failed logins and suspicious account activity."),
        ("CUST0004", "confirmed_fraud",
         "Unusual device and transaction patterns confirmed."),
        ("CUST0005", "confirmed_fraud",
         "Suspicious activity confirmed by synthetic investigation."),

        ("CUST0006", "legitimate",
         "Shared device activity matched an expected household pattern."),
        ("CUST0007", "legitimate",
         "Account activity was consistent with normal usage."),
        ("CUST0008", "legitimate",
         "No suspicious activity was found during review."),
        ("CUST0009", "legitimate",
         "Transaction activity was consistent with the customer profile."),
        ("CUST0011", "legitimate",
         "Device sharing was consistent with legitimate usage."),
        ("CUST0012", "legitimate",
         "Login activity was verified as normal."),
        ("CUST0013", "legitimate",
         "No evidence of suspicious account activity was identified."),
        ("CUST0014", "legitimate",
         "Observed transaction behavior was considered expected."),
        ("CUST0015", "legitimate",
         "Investigation found no indication of account compromise."),
        ("CUST0016", "legitimate",
         "Account behavior was consistent with normal activity."),

        ("CUST0017", "inconclusive",
         "Insufficient evidence to determine the outcome."),
        ("CUST0018", "inconclusive",
         "Additional investigation would be required."),
        ("CUST0019", "inconclusive",
         "Available activity records were insufficient."),
        ("CUST0020", "inconclusive",
         "Investigation could not establish a reliable conclusion."),
        ("CUST0021", "inconclusive",
         "Evidence was insufficient for a final determination.")
    ]

    review_start = datetime(2026, 11, 16)
    review_end = datetime(2026, 11, 30)

    for index, (customer_id, outcome, note) in enumerate(reviewed_cases):
        review_date = review_start + timedelta(
            days=index % ((review_end - review_start).days + 1)
        )

        outcomes.append({
            "customer_id": customer_id,
            "outcome": outcome,
            "review_date": review_date.strftime("%Y-%m-%d"),
            "review_note": note
        })

    return outcomes


def save_to_csv(data, filename):
    if not data:
        return

    file_path = DATA_DIR / filename

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)


def main():
    customers = generate_customers()
    devices = generate_devices()

    customer_devices = assign_devices(customers, devices)

    login_events = generate_login_events(
        customers, customer_devices
    )

    transactions = generate_transactions(customers)

    login_events, transactions = add_data_quality_issues(
        customers, login_events, transactions
    )

    reviewed_outcomes = generate_reviewed_outcomes()

    save_to_csv(customers, "customers.csv")
    save_to_csv(devices, "devices.csv")
    save_to_csv(login_events, "login_events.csv")
    save_to_csv(transactions, "transactions.csv")
    save_to_csv(reviewed_outcomes, "reviewed_outcomes.csv")

    print(f"{len(customers)} customers generated.")
    print(f"{len(devices)} devices generated.")
    print(f"{len(login_events)} login events generated.")
    print(f"{len(transactions)} transactions generated.")
    print(f"{len(reviewed_outcomes)} reviewed outcomes generated.")
    print("Data quality issues generated.")
    print("Shared-device scenarios generated.")
    print("Suspicious activity scenarios generated.")


if __name__ == "__main__":
    main()
