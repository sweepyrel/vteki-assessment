
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


random.seed(42)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

NUM_CUSTOMERS = 200
NUM_DEVICES = 100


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
            "status": random.choice(["active", "inactive"])
        })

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
    """
    Menentukan perangkat yang digunakan setiap customer.

    Sebagian besar customer menggunakan perangkat pribadi.
    Sebagian lainnya berbagi perangkat keluarga atau kelompok.
    """

    customer_devices = {}

    device_ids = [device["device_id"] for device in devices]

    # Sebagian besar customer mendapatkan perangkat pribadi.
    for index, customer in enumerate(customers):
        customer_devices[customer["customer_id"]] = {
            device_ids[index % 70]
        }

    # Beberapa kelompok keluarga berbagi perangkat.
    family_groups = [
        range(70, 74),
        range(74, 78),
        range(78, 82),
        range(82, 86),
        range(86, 90)
    ]

    for group in family_groups:
        shared_device = device_ids[90 + family_groups.index(group)]

        for index in group:
            customer_id = customers[index]["customer_id"]
            customer_devices[customer_id].add(shared_device)

    # Beberapa customer memiliki perangkat tambahan.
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

    # Customer dengan skenario aktivitas mencurigakan.
    suspicious_customers = {
        "CUST0001",
        "CUST0002",
        "CUST0003",
        "CUST0004",
        "CUST0005"
    }

    for customer in customers:
        customer_id = customer["customer_id"]

        num_logins = random.randint(5, 15)

        for _ in range(num_logins):
            login_time = start_date + timedelta(
                seconds=random.randint(
                    0, int((end_date - start_date).total_seconds())
                )
            )

            available_devices = list(customer_devices[customer_id])

            # Beberapa customer mencurigakan mencoba perangkat tambahan.
            if customer_id in suspicious_customers:
                device = random.choice(
                    [device for device in available_devices]
                )

                login_status = random.choices(
                    ["success", "failed"],
                    weights=[50, 50]
                )[0]

            else:
                device = random.choice(available_devices)

                login_status = random.choices(
                    ["success", "failed"],
                    weights=[90, 10]
                )[0]

            login_events.append({
                "event_id": f"LOGIN{event_id:05d}",
                "customer_id": customer_id,
                "device_id": device,
                "timestamp": login_time.strftime("%Y-%m-%d %H:%M:%S"),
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
        customer_id = customer["customer_id"]

        num_transactions = random.randint(2, 20)

        for _ in range(num_transactions):
            transaction_time = start_date + timedelta(
                seconds=random.randint(
                    0, int((end_date - start_date).total_seconds())
                )
            )

            amount = random.uniform(10_000, 5_000_000)

            # Beberapa customer memiliki transaksi bernilai tinggi.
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
                "timestamp": transaction_time.strftime("%Y-%m-%d %H:%M:%S"),
                "amount": round(amount, 2)
            })

            transaction_id += 1

    return transactions


def add_data_quality_issues(customers, login_events, transactions):

    login_events.append({
        "event_id": "LOGIN99999",
        "customer_id": "",
        "device_id": "DEV0001",
        "timestamp": "2026-11-10 10:00:00",
        "login_status": "failed"
    })

    login_events.append({
        "event_id": "LOGIN99998",
        "customer_id": "CUST9999",
        "device_id": "DEV0002",
        "timestamp": "2026-11-10 11:00:00",
        "login_status": "success"
    })

    duplicate_login = login_events[0].copy()
    login_events.append(duplicate_login)

    transactions.append({
        "transaction_id": "TRX99999",
        "customer_id": "",
        "timestamp": "2026-11-10 12:00:00",
        "amount": 50000
    })

    transactions.append({
        "transaction_id": "TRX99998",
        "customer_id": customers[0]["customer_id"],
        "timestamp": "2026-11-10 13:00:00",
        "amount": -100000
    })

    return login_events, transactions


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

    save_to_csv(customers, "customers.csv")
    save_to_csv(devices, "devices.csv")
    save_to_csv(login_events, "login_events.csv")
    save_to_csv(transactions, "transactions.csv")

    print(f"{len(customers)} pelanggan berhasil dibuat.")
    print(f"{len(devices)} perangkat berhasil dibuat.")
    print(f"{len(login_events)} login events berhasil dibuat.")
    print(f"{len(transactions)} transaksi berhasil dibuat.")
    print("Data quality issues berhasil ditambahkan.")
    print("Shared-device scenarios berhasil dibuat.")
    print("Suspicious activity scenarios berhasil dibuat.")


if __name__ == "__main__":
    main()
