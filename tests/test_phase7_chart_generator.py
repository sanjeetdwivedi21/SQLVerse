
import pandas as pd
import pytest
import plotly.graph_objects as go

from analytics.chart_generator import generate_chart


def test_empty_dataframe_returns_none():
    assert generate_chart(pd.DataFrame()) is None


def test_invalid_input_raises_type_error():
    with pytest.raises(TypeError):
        generate_chart([1, 2, 3])


def test_category_and_numeric_generates_bar_chart():
    df = pd.DataFrame({
        "category": ["A", "B", "C"],
        "revenue": [100, 200, 150],
    })

    chart = generate_chart(df)

    assert isinstance(chart, go.Figure)
    assert chart.data[0].type == "bar"
    assert chart.layout.xaxis.title.text == "category"
    assert chart.layout.yaxis.title.text == "revenue"


def test_date_and_numeric_generates_line_chart():
    df = pd.DataFrame({
        "order_date": ["2025-01-01", "2025-01-03", "2025-01-02"],
        "revenue": [100, 300, 200],
    })

    chart = generate_chart(df)

    assert isinstance(chart, go.Figure)
    assert chart.data[0].type == "scatter"
    assert chart.data[0].mode == "lines+markers"


def test_numeric_only_generates_histogram():
    df = pd.DataFrame({
        "revenue": [100, 200, 300, 400],
    })

    chart = generate_chart(df)

    assert isinstance(chart, go.Figure)
    assert chart.data[0].type == "histogram"


def test_categorical_only_generates_count_chart():
    df = pd.DataFrame({
        "category": ["A", "B", "A", "C", "A"],
    })

    chart = generate_chart(df)

    assert isinstance(chart, go.Figure)
    assert chart.data[0].type == "bar"
    assert list(chart.data[0].y) == [3, 1, 1]


def test_bar_chart_limits_large_results_to_15_rows():
    df = pd.DataFrame({
        "category": [f"Category_{i}" for i in range(25)],
        "revenue": list(range(25)),
    })

    chart = generate_chart(df)

    assert isinstance(chart, go.Figure)
    assert len(chart.data[0].x) == 15
    assert chart.data[0].y[0] == 24


def test_dataframe_is_not_modified():
    df = pd.DataFrame({
        "category": ["A", "B"],
        "revenue": [100, 200],
    })
    original = df.copy(deep=True)

    generate_chart(df)

    pd.testing.assert_frame_equal(df, original)
