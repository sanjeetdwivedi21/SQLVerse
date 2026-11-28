
import sqlite3

import pytest

from database.intelligence import (
    get_schema,
    build_schema_context,
)


@pytest.fixture
def test_db(tmp_path):
    db_path = tmp_path / "test.sqlite"

    conn = sqlite3.connect(db_path)

    conn.execute(
        """
        CREATE TABLE orders (
            order_id TEXT PRIMARY KEY,
            customer_id TEXT,
            order_status TEXT
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE customers (
            customer_id TEXT PRIMARY KEY,
            customer_unique_id TEXT
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE unrelated (
            id INTEGER
        )
        """
    )

    conn.commit()
    conn.close()

    return db_path


def test_schema_inspection(test_db):
    schema = get_schema(test_db)

    assert "orders" in schema
    assert "customers" in schema

    order_columns = [
        column["name"]
        for column in schema["orders"]
    ]

    assert "order_status" in order_columns
    assert "customer_id" in order_columns


def test_schema_excludes_unknown_tables(test_db):
    schema = get_schema(test_db)

    assert "unrelated" not in schema


def test_context_contains_relationships(test_db):
    context = build_schema_context(test_db)

    assert "# Olist Database Schema" in context
    assert "# Relationships" in context
    assert "orders.customer_id" in context
    assert "customers.customer_id" in context


def test_context_contains_business_rules(test_db):
    context = build_schema_context(test_db)

    assert "# Business Rules" in context
    assert "Revenue proxy" in context
    assert "Payment" in context


def test_selected_tables(test_db):
    context = build_schema_context(
        test_db,
        selected_tables=["orders"],
    )

    assert "## Table: orders" in context
    assert "## Table: customers" not in context


def test_unknown_selected_table_rejected(test_db):

    with pytest.raises(ValueError):
        build_schema_context(
            test_db,
            selected_tables=["unknown"],
        )
