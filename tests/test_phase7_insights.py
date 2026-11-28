
import pandas as pd
import pytest

from analytics.insights import generate_insights


def test_empty_dataframe_returns_empty_list():
    assert generate_insights(pd.DataFrame()) == []


def test_invalid_input_raises_type_error():
    with pytest.raises(TypeError):
        generate_insights([1, 2, 3])


def test_category_numeric_generates_four_insights():
    df = pd.DataFrame({
        "category": ["A", "B", "C"],
        "revenue": [100, 300, 200],
    })

    insights = generate_insights(df)

    assert len(insights) == 4
    assert "B has the highest revenue at 300.00." in insights
    assert "A has the lowest revenue at 100.00." in insights
    assert "200.00" in insights[2]
    assert "50.00%" in insights[3]


def test_numeric_only_generates_three_insights():
    df = pd.DataFrame({
        "revenue": [100, 200, 300],
    })

    insights = generate_insights(df)

    assert len(insights) == 3
    assert "highest revenue is 300.00" in insights[0]
    assert "lowest revenue is 100.00" in insights[1]
    assert "average revenue is 200.00" in insights[2]


def test_categorical_only_finds_most_frequent_value():
    df = pd.DataFrame({
        "category": ["A", "B", "A", "C", "A", "B"],
    })

    insights = generate_insights(df)

    assert len(insights) == 1
    assert "A is the most frequent value" in insights[0]
    assert "3 times" in insights[0]


def test_single_category_generates_only_highest_insight():
    df = pd.DataFrame({
        "category": ["A"],
        "revenue": [500],
    })

    insights = generate_insights(df)

    assert len(insights) == 1
    assert "A has the highest revenue at 500.00." in insights[0]


def test_all_missing_numeric_values_return_empty_list():
    df = pd.DataFrame({
        "category": ["A", "B"],
        "revenue": [None, None],
    })

    assert generate_insights(df) == []


def test_all_missing_numeric_values_return_empty_list():
    df = pd.DataFrame({
        "category": ["A", "B"],
        "revenue": [float("nan"), float("nan")],
    })

    assert generate_insights(df) == []

