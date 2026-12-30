
from src.database import get_connection


def main():
    connection = get_connection()

    try:
        tables = [
            "customers",
            "devices",
            "login_events",
            "transactions",
            "quarantine"
        ]

        for table in tables:
            result = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()

            print(f"{table}: {result[0]} records")

        print("\nSample customers:")
        customers = connection.execute(
            "SELECT * FROM customers LIMIT 5"
        ).fetchall()

        for customer in customers:
            print(customer)

        print("\nSample quarantine records:")
        quarantine = connection.execute(
            """
            SELECT record_type, reason
            FROM quarantine
            LIMIT 5
            """
        ).fetchall()

        for record in quarantine:
            print(record)

    finally:
        connection.close()


if __name__ == "__main__":
    main()
