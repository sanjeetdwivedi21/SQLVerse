
"""Automatically select and generate charts from SQL query results."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def generate_chart(results: pd.DataFrame) -> go.Figure | None:
    """
    Generate a suitable chart based on the query result structure.

    Rules:
    - Categorical + numeric columns: Bar chart
    - Date + numeric columns: Line chart
    - Numeric-only data: Histogram
    - Categorical-only data: Count bar chart
    - Empty or unsupported data: Return None
    """

    if not isinstance(results, pd.DataFrame):
        raise TypeError("Results must be a pandas DataFrame.")

    if results.empty or len(results.columns) == 0:
        return None

    df = results.copy()

    # Identify column types.
    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    datetime_columns = df.select_dtypes(
        include=["datetime", "datetimetz"]
    ).columns.tolist()

    categorical_columns = [
        column
        for column in df.columns
        if column not in numeric_columns
        and column not in datetime_columns
    ]

    # Detect date-like columns from their names.
    date_keywords = ("date", "time", "month", "year")

    if not datetime_columns:
        for column in categorical_columns:
            if any(
                keyword in str(column).lower()
                for keyword in date_keywords
            ):
                converted = pd.to_datetime(
                    df[column],
                    errors="coerce",
                )

                if converted.notna().sum() >= max(
                    1, int(len(df) * 0.7)
                ):
                    df[column] = converted
                    datetime_columns.append(column)
                    categorical_columns.remove(column)
                    break

    # Case 1: Date and numeric data -> Line chart.
    if datetime_columns and numeric_columns:
        x_column = datetime_columns[0]
        y_column = numeric_columns[0]

        chart = px.line(
            df.sort_values(x_column),
            x=x_column,
            y=y_column,
            markers=True,
            title=f"{y_column} over {x_column}",
        )

        chart.update_layout(
            xaxis_title=x_column,
            yaxis_title=y_column,
        )
        return chart

    # Case 2: Category and numeric data -> Bar chart.
    if categorical_columns and numeric_columns:
        x_column = categorical_columns[0]
        y_column = numeric_columns[0]

        chart_data = df[[x_column, y_column]].copy()

        if len(chart_data) > 20:
            chart_data = chart_data.nlargest(
                15,
                y_column,
            )

        chart_data = chart_data.sort_values(
            y_column,
            ascending=False,
        )

        chart = px.bar(
            chart_data,
            x=x_column,
            y=y_column,
            title=f"{y_column} by {x_column}",
            text_auto=".2s",
        )

        chart.update_layout(
            xaxis_title=x_column,
            yaxis_title=y_column,
        )
        return chart

    # Case 3: Numeric-only data -> Histogram.
    if numeric_columns:
        column = numeric_columns[0]

        return px.histogram(
            df,
            x=column,
            title=f"Distribution of {column}",
        )

    # Case 4: Categorical-only data -> Count chart.
    if categorical_columns:
        column = categorical_columns[0]

        counts = (
            df[column]
            .value_counts()
            .head(15)
            .rename_axis(column)
            .reset_index(name="count")
        )

        return px.bar(
            counts,
            x=column,
            y="count",
            title=f"Records by {column}",
            text_auto=True,
        )

    return None
