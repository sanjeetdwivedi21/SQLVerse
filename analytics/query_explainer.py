
"""Explain SQL queries in simple, readable language."""

import sqlglot
from sqlglot import exp


def explain_sql(sql: str) -> str:
    """
    Convert a SQL query into a simple structural explanation.

    The explanation is based on the parsed SQL structure.
    It does not invent business meaning.
    """

    if not sql or not sql.strip():
        raise ValueError("SQL query cannot be empty.")

    try:
        statements = sqlglot.parse(sql, read="sqlite")
    except Exception:
        raise ValueError("Could not parse the SQL query.") from None

    if len(statements) != 1 or statements[0] is None:
        raise ValueError("Exactly one SQL statement is required.")

    tree = statements[0]

    if not isinstance(tree, exp.Query):
        raise ValueError("Only SELECT queries can be explained.")

    explanation = []

    # Selected columns and calculations
    selected = []

    select_node = tree if isinstance(tree, exp.Select) else tree.find(exp.Select)

    if select_node:
        for item in select_node.expressions:
            selected.append(item.sql(dialect="sqlite"))

    if selected:
        explanation.append(
            "**1. Selected data:** The query retrieves "
            + ", ".join(f"`{item}`" for item in selected)
            + "."
        )

    # Tables
    tables = list(dict.fromkeys(
        table.name for table in tree.find_all(exp.Table)
    ))

    if tables:
        explanation.append(
            "**2. Data sources:** The query uses these tables: "
            + ", ".join(f"`{table}`" for table in tables)
            + "."
        )

    # Joins
    joins = tree.args.get("joins") if isinstance(tree, exp.Select) else None

    if joins:
        join_details = []

        for join in joins:
            join_type = join.args.get("side") or join.args.get("kind")
            join_name = f"{join_type} JOIN" if join_type else "JOIN"
            join_details.append(join_name)

        explanation.append(
            "**3. Table relationships:** The query combines "
            + ", ".join(join_details)
            + " operations to bring related data together."
        )

    # Filters
    where_clause = tree.args.get("where") if isinstance(tree, exp.Select) else None

    if where_clause:
        explanation.append(
            "**4. Filtering:** The query applies this condition: "
            f"`{where_clause.this.sql(dialect='sqlite')}`."
        )

    # Grouping
    group_clause = tree.args.get("group") if isinstance(tree, exp.Select) else None

    if group_clause:
        group_columns = [
            item.sql(dialect="sqlite")
            for item in group_clause.expressions
        ]

        explanation.append(
            "**5. Grouping:** The results are grouped by "
            + ", ".join(f"`{item}`" for item in group_columns)
            + "."
        )

    # Sorting
    order_clause = tree.args.get("order") if isinstance(tree, exp.Select) else None

    if order_clause:
        sort_details = [
            item.sql(dialect="sqlite")
            for item in order_clause.expressions
        ]

        explanation.append(
            "**6. Sorting:** The results are ordered by "
            + ", ".join(f"`{item}`" for item in sort_details)
            + "."
        )

    # Limit
    limit_clause = tree.args.get("limit") if isinstance(tree, exp.Select) else None

    if limit_clause:
        explanation.append(
            "**7. Result limit:** The query returns at most "
            f"`{limit_clause.expression.sql(dialect='sqlite')}` rows."
        )

    return "\n\n".join(explanation)
