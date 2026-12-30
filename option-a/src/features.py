
from datetime import datetime, timezone
from collections import defaultdict
import math

from database import get_connection


def parse_timestamp(value, field_name):
    """
    Parse ISO timestamp and normalize it to UTC.

    Naive timestamps are interpreted as UTC.
    """

    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Invalid timestamp in {field_name}.")

    try:
        parsed = datetime.fromisoformat(
            value.strip().replace("Z", "+00:00")
        )
    except ValueError:
        raise ValueError(
            f"Invalid timestamp format in {field_name}: {value}"
        )

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)

    return parsed.astimezone(timezone.utc)


def generate_features(as_of):
    """
    Generate point-in-time customer features.

    Only events strictly before the as_of timestamp are included.
    Customers registered after as_of are excluded.
    Naive timestamps are interpreted as UTC.
    """

    cutoff = parse_timestamp(as_of, "as_of")

    connection = get_connection()

    try:
        customers = connection.execute(
            """
            SELECT customer_id, registration_date
            FROM customers
            ORDER BY customer_id
            """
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

        customer_registration = {}

        for customer_id, registration_date in customers:
            registration_time = parse_timestamp(
                registration_date,
                f"registration_date for {customer_id}"
            )

            customer_registration[customer_id] = registration_time

        # Exclude customers who did not exist at the cutoff.
        eligible_customers = {
            customer_id: registration_time
            for customer_id, registration_time
            in customer_registration.items()
            if registration_time <= cutoff
        }

        customer_devices = defaultdict(set)
        failed_logins = defaultdict(int)
        transaction_counts = defaultdict(int)
        transaction_amounts = defaultdict(float)

        # Process login events strictly before cutoff.
        for customer_id, device_id, timestamp, login_status in login_events:
            event_time = parse_timestamp(
                timestamp,
                "login event timestamp"
            )

            if event_time >= cutoff:
                continue

            if customer_id not in eligible_customers:
                continue

            if not device_id:
                raise ValueError(
                    f"Invalid device_id in login event for {customer_id}."
                )

            customer_devices[customer_id].add(device_id)

            if login_status == "failed":
                failed_logins[customer_id] += 1

        # Process transactions strictly before cutoff.
        for customer_id, timestamp, amount in transactions:
            transaction_time = parse_timestamp(
                timestamp,
                "transaction timestamp"
            )

            if transaction_time >= cutoff:
                continue

            if customer_id not in eligible_customers:
                continue

            if (
                isinstance(amount, bool)
                or not isinstance(amount, (int, float))
                or not math.isfinite(amount)
                or amount < 0
            ):
                raise ValueError(
                    f"Invalid transaction amount for {customer_id}."
                )

            transaction_counts[customer_id] += 1
            transaction_amounts[customer_id] += amount

        # Map devices to eligible customers.
        device_customers = defaultdict(set)

        for customer_id, devices in customer_devices.items():
            for device_id in devices:
                device_customers[device_id].add(customer_id)

        # Generate customer features.
        features = []

        for customer_id, registration_time in eligible_customers.items():
            account_age_days = (
                cutoff.date() - registration_time.date()
            ).days

            unique_device_count = len(
                customer_devices[customer_id]
            )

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
