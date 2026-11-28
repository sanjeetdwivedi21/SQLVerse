
"""Generate factual business insights from query results."""

import pandas as pd


def generate_insights(results: pd.DataFrame) -> list[str]:
    """
    Generate simple, data-grounded insights from SQL results.

    Returns a list of insight strings.
    """

    if not isinstance(results, pd.DataFrame):
        raise TypeError("Results must be a pandas DataFrame.")

    if results.empty or len(results.columns) == 0:
        return []

    df = results.copy()

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = [
        column
        for column in df.columns
        if column not in numeric_columns
    ]

    insights = []

    # Category + numeric data
    if categorical_columns and numeric_columns:
        category_col = categorical_columns[0]
        value_col = numeric_columns[0]

        data = df[[category_col, value_col]].copy()
        data[value_col] = pd.to_numeric(
            data[value_col],
            errors="coerce",
        )
        data = data.dropna()

        if data.empty:
            return []

        highest = data.loc[data[value_col].idxmax()]
        lowest = data.loc[data[value_col].idxmin()]

        top_category = str(highest[category_col])
        bottom_category = str(lowest[category_col])

        top_value = float(highest[value_col])
        bottom_value = float(lowest[value_col])

        insights.append(
            f"{top_category} has the highest {value_col} "
            f"at {top_value:,.2f}."
        )

        if len(data) > 1 and top_category != bottom_category:
            insights.append(
                f"{bottom_category} has the lowest {value_col} "
                f"at {bottom_value:,.2f}."
            )

            difference = top_value - bottom_value

            insights.append(
                f"The difference between the highest and lowest "
                f"{value_col} is {difference:,.2f}."
            )

        total = data[value_col].sum()

        if len(data) > 1 and total > 0:
            share = (top_value / total) * 100

            insights.append(
                f"{top_category} contributes "
                f"{share:.2f}% of the total {value_col} "
                f"represented in these results."
            )

    # Numeric-only data
    elif numeric_columns:
        value_col = numeric_columns[0]

        values = pd.to_numeric(
            df[value_col],
            errors="coerce",
        ).dropna()

        if values.empty:
            return []

        insights.append(
            f"The highest {value_col} is {values.max():,.2f}."
        )

        insights.append(
            f"The lowest {value_col} is {values.min():,.2f}."
        )

        insights.append(
            f"The average {value_col} is {values.mean():,.2f}."
        )

    # Categorical-only data
    elif categorical_columns:
        column = categorical_columns[0]

        counts = df[column].dropna().value_counts()

        if not counts.empty:
            insights.append(
                f"{counts.index[0]} is the most frequent "
                f"value in {column}, appearing "
                f"{int(counts.iloc[0])} times."
            )

    return insights
