
import pytest

from analytics.query_explainer import explain_sql


def test_empty_sql_raises_value_error():
    with pytest.raises(ValueError, match="cannot be empty"):
        explain_sql("")


def test_whitespace_sql_raises_value_error():
    with pytest.raises(ValueError, match="cannot be empty"):
        explain_sql("   ")



def test_invalid_sql_raises_value_error():
    with pytest.raises(ValueError):
        explain_sql("THIS IS NOT VALID SQL")

def test_multiple_statements_are_rejected():
    sql = "SELECT * FROM orders; SELECT * FROM customers"

    with pytest.raises(ValueError, match="Exactly one"):
        explain_sql(sql)


def test_non_select_query_is_rejected():
    with pytest.raises(ValueError, match="Only SELECT"):
        explain_sql("DELETE FROM orders")


def test_simple_select_explanation():
    sql = "SELECT customer_id FROM customers"

    explanation = explain_sql(sql)

    assert "Selected data" in explanation
    assert "customer_id" in explanation
    assert "Data sources" in explanation
    assert "customers" in explanation


def test_grouping_sorting_and_limit_explanation():
    sql = """
    SELECT category, SUM(price) AS revenue
    FROM order_items
    GROUP BY category
    ORDER BY revenue DESC
    LIMIT 10
    """

    explanation = explain_sql(sql)

    assert "Selected data" in explanation
    assert "Data sources" in explanation
    assert "Grouping" in explanation
    assert "Sorting" in explanation
    assert "Result limit" in explanation
    assert "10" in explanation


def test_join_and_filter_explanation():
    sql = """
    SELECT o.order_id
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    """

    explanation = explain_sql(sql)

    assert "Table relationships" in explanation
    assert "JOIN" in explanation
    assert "Filtering" in explanation
    assert "delivered" in explanation


def test_cte_query_can_be_explained():
    sql = """
    WITH recent_orders AS (
        SELECT order_id FROM orders
    )
    SELECT order_id FROM recent_orders
    """

    explanation = explain_sql(sql)

    assert "Selected data" in explanation
    assert "Data sources" in explanation
    assert "orders" in explanation
