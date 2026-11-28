
import sqlite3

import pytest

from database.executor import (
    execute_readonly_query,
    QueryExecutionError,
)
from database.security import validate_sql


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM orders",
        "SELECT COUNT(*) FROM customers",
        "SELECT customer_id FROM customers LIMIT 10",
        """
        WITH recent AS (
            SELECT order_id FROM orders
        )
        SELECT * FROM recent
        """,
        """
        SELECT o.order_id
        FROM orders o
        JOIN customers c
        ON o.customer_id = c.customer_id
        """,
    ],
)
def test_valid_queries(sql):
    result = validate_sql(sql)
    assert result.valid


@pytest.mark.parametrize(
    "sql",
    [
        "",
        "DROP TABLE orders",
        "DELETE FROM orders",
        "UPDATE orders SET order_status = 'x'",
        "INSERT INTO orders VALUES (1)",
        "CREATE TABLE test (id INT)",
        "ALTER TABLE orders ADD COLUMN x INT",
        "SELECT * FROM orders; SELECT * FROM customers",
        "SELECT * FROM unknown_table",
        "SELECT * FROM main.orders",
        "PRAGMA table_info(orders)",
        "ATTACH DATABASE 'x.db' AS x",
    ],
)
def test_invalid_queries(sql):
    result = validate_sql(sql)
    assert not result.valid


def test_executor_returns_dataframe(tmp_path):
    db_path = tmp_path / "test.sqlite"

    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE orders (order_id INTEGER)"
    )
    conn.executemany(
        "INSERT INTO orders VALUES (?)",
        [(1,), (2,), (3,)],
    )
    conn.commit()
    conn.close()

    result = execute_readonly_query(
        "SELECT * FROM orders",
        db_path,
    )

    assert len(result) == 3
    assert list(result.columns) == ["order_id"]


def test_executor_rejects_write_query(tmp_path):
    db_path = tmp_path / "test.sqlite"

    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE orders (order_id INTEGER)"
    )
    conn.commit()
    conn.close()

    with pytest.raises(QueryExecutionError):
        execute_readonly_query(
            "DELETE FROM orders",
            db_path,
        )


def test_row_limit(tmp_path):
    db_path = tmp_path / "test.sqlite"

    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE orders (order_id INTEGER)"
    )
    conn.executemany(
        "INSERT INTO orders VALUES (?)",
        [(1,), (2,), (3,), (4,), (5,)],
    )
    conn.commit()
    conn.close()

    result = execute_readonly_query(
        "SELECT * FROM orders",
        db_path,
        max_rows=2,
    )

    assert len(result) == 2
    assert result.attrs["truncated"] is True
