
from dataclasses import dataclass

import sqlglot
from sqlglot import exp


@dataclass
class ValidationResult:
    valid: bool
    message: str
    sql: str | None = None


ALLOWED_TABLES = {
    "customers",
    "orders",
    "order_items",
    "products",
    "sellers",
    "payments",
    "reviews",
    "geolocation",
    "product_category_translation",
}

BLOCKED_FUNCTIONS = {
    "LOAD_EXTENSION",
}

BLOCKED_NODES = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Drop,
    exp.Alter,
    exp.Create,
    exp.Merge,
    exp.Command,
)


def validate_sql(sql: str) -> ValidationResult:

    if not sql or not sql.strip():
        return ValidationResult(False, "SQL query is empty.")

    if len(sql) > 20_000:
        return ValidationResult(False, "SQL query is too long.")

    try:
        statements = sqlglot.parse(sql, read="sqlite")
    except Exception:
        return ValidationResult(False, "SQL parsing failed.")

    if len(statements) != 1 or statements[0] is None:
        return ValidationResult(
            False, "Only one SQL statement is permitted."
        )

    tree = statements[0]

    if not isinstance(tree, exp.Query):
        return ValidationResult(
            False, "Only SELECT or query-based SQL is permitted."
        )

    # Block write and administrative operations.
    for node in tree.walk():

        if isinstance(node, BLOCKED_NODES):
            return ValidationResult(
                False, "Write or administrative SQL is blocked."
            )

        if isinstance(node, exp.Into):
            return ValidationResult(
                False, "SELECT INTO is not permitted."
            )

        if isinstance(node, exp.Func):
            function_name = node.sql_name().upper()

            if function_name in BLOCKED_FUNCTIONS:
                return ValidationResult(
                    False, "Blocked SQL function detected."
                )

    # Collect CTE aliases.
    cte_names = {
        cte.alias_or_name.lower()
        for cte in tree.find_all(exp.CTE)
    }

    # Validate physical table references.
    for table in tree.find_all(exp.Table):

        table_name = table.name.lower()

        # Block table-valued functions.
        if not isinstance(table.this, exp.Identifier):
            return ValidationResult(
                False, "Table-valued functions are blocked."
            )

        # Allow CTE references.
        if table_name in cte_names:
            continue

        # Block qualified table references.
        if table.db or table.catalog:
            return ValidationResult(
                False, "Qualified database references are blocked."
            )

        if table_name not in ALLOWED_TABLES:
            return ValidationResult(
                False, f"Table is not permitted: {table_name}"
            )

    # IMPORTANT: Return the validated SQL.
    return ValidationResult(
        True,
        "Query passed validation.",
        tree.sql(dialect="sqlite"),
    )
