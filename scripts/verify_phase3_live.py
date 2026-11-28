
from pathlib import Path

from database.executor import (
    execute_readonly_query,
    QueryExecutionError,
)
from database.security import validate_sql


DB_PATH = Path("data/olist.sqlite")


def run_live_checks():

    if not DB_PATH.exists():
        raise FileNotFoundError(DB_PATH)

    print("1. Testing real database queries...")

    queries = [
        (
            "Total orders",
            "SELECT COUNT(*) AS total_orders FROM orders",
        ),
        (
            "Order status breakdown",
            """
            SELECT order_status, COUNT(*) AS total
            FROM orders
            GROUP BY order_status
            ORDER BY total DESC
            """,
        ),
        (
            "Customer count",
            "SELECT COUNT(*) AS total_customers FROM customers",
        ),
        (
            "CTE query",
            """
            WITH recent AS (
                SELECT order_id
                FROM orders
                LIMIT 10
            )
            SELECT COUNT(*) AS total
            FROM recent
            """,
        ),
    ]

    for label, sql in queries:

        result = execute_readonly_query(
            sql,
            DB_PATH,
        )

        print(f"\n{label}")
        print(result.to_string(index=False))

    print("\n2. Testing rejected queries...")

    malicious_queries = [
        "DELETE FROM orders",
        "DROP TABLE customers",
        "UPDATE orders SET order_status = 'x'",
        "SELECT * FROM unknown_table",
        "SELECT * FROM orders; SELECT * FROM customers",
    ]

    for sql in malicious_queries:

        validation = validate_sql(sql)

        if validation.valid:
            raise AssertionError(
                f"Unsafe query was accepted: {sql}"
            )

        print(f"BLOCKED: {sql.splitlines()[0]}")

    print("\n3. Testing read-only execution...")

    try:
        execute_readonly_query(
            "DELETE FROM orders",
            DB_PATH,
        )
    except QueryExecutionError:
        print("Write query blocked successfully.")
    else:
        raise AssertionError("Write query was not blocked.")

    print("\nALL LIVE CHECKS PASSED.")


if __name__ == "__main__":
    run_live_checks()
