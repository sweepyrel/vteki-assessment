
from datetime import datetime
from collections import defaultdict

from database import get_connection


def generate_features(as_of):
    """
    Menghitung customer features berdasarkan data sebelum waktu as_of.
    """

    cutoff = datetime.fromisoformat(as_of)

    connection = get_connection()

    try:
        customers = connection.execute(
            "SELECT customer_id, registration_date FROM customers"
        ).fetchall()

        login_events = connection.execute(
            """
            SELECT customer_id, device_id, timestamp, login_status
            FROM login_events
            """
        ).fetchall()

        transactions = connection.execute(
            """
            SELECT customer_id, timestamp, amount
            FROM transactions
            """
        ).fetchall()

        customer_devices = defaultdict(set)
        failed_logins = defaultdict(int)
        transaction_counts = defaultdict(int)
        transaction_amounts = defaultdict(float)

        # Memproses login events sebelum cutoff
        for customer_id, device_id, timestamp, login_status in login_events:
            event_time = datetime.fromisoformat(timestamp)

            if event_time >= cutoff:
                continue

            customer_devices[customer_id].add(device_id)

            if login_status == "failed":
                failed_logins[customer_id] += 1

        # Memproses transaksi sebelum cutoff
        for customer_id, timestamp, amount in transactions:
            transaction_time = datetime.fromisoformat(timestamp)

            if transaction_time >= cutoff:
                continue

            transaction_counts[customer_id] += 1
            transaction_amounts[customer_id] += amount

        # Menghubungkan perangkat dengan customer yang menggunakannya
        device_customers = defaultdict(set)

        for customer_id, devices in customer_devices.items():
            for device_id in devices:
                device_customers[device_id].add(customer_id)

        # Menghitung features setiap customer
        features = []

        for customer_id, registration_date in customers:
            registration_time = datetime.fromisoformat(registration_date)

            account_age_days = (
                cutoff.date() - registration_time.date()
            ).days

            unique_device_count = len(
                customer_devices[customer_id]
            )

            # Mengumpulkan akun lain yang berbagi perangkat
            other_customers = set()

            for device_id in customer_devices[customer_id]:
                other_customers.update(
                    device_customers[device_id]
                )

            other_customers.discard(customer_id)

            shared_device_account_count = len(other_customers)

            features.append({
                "customer_id": customer_id,
                "account_age_days": account_age_days,
                "failed_login_count": failed_logins[customer_id],
                "unique_device_count": unique_device_count,
                "shared_device_account_count": shared_device_account_count,
                "transaction_count": transaction_counts[customer_id],
                "total_transaction_amount": round(
                    transaction_amounts[customer_id], 2
                )
            })

        return features

    finally:
        connection.close()


def main():
    as_of = "2026-11-15T00:00:00"

    features = generate_features(as_of)

    print(f"Total customer features: {len(features)}")
    print("\nSample features:")

    for feature in features[:5]:
        print(feature)


if __name__ == "__main__":
    main()
