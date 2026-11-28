
import json
import sqlite3
from pathlib import Path


DB_TABLES = {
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

# Relationships documented manually because the Phase 2 loader
# did not create physical foreign-key constraints.
RELATIONSHIPS = [
    {
        "from_table": "orders",
        "from_column": "customer_id",
        "to_table": "customers",
        "to_column": "customer_id",
        "description": "Each order belongs to a customer.",
    },
    {
        "from_table": "order_items",
        "from_column": "order_id",
        "to_table": "orders",
        "to_column": "order_id",
        "description": "Order items belong to an order.",
    },
    {
        "from_table": "order_items",
        "from_column": "product_id",
        "to_table": "products",
        "to_column": "product_id",
        "description": "Order items reference products.",
    },
    {
        "from_table": "order_items",
        "from_column": "seller_id",
        "to_table": "sellers",
        "to_column": "seller_id",
        "description": "Order items reference sellers.",
    },
    {
        "from_table": "payments",
        "from_column": "order_id",
        "to_table": "orders",
        "to_column": "order_id",
        "description": "Payments are associated with orders.",
    },
    {
        "from_table": "reviews",
        "from_column": "order_id",
        "to_table": "orders",
        "to_column": "order_id",
        "description": "Reviews are associated with orders.",
    },
    {
        "from_table": "products",
        "from_column": "product_category_name",
        "to_table": "product_category_translation",
        "to_column": "product_category_name",
        "description": "Category names can be translated.",
    },
]

BUSINESS_RULES = [
    (
        "Revenue proxy",
        "For item-level sales value, SUM(order_items.price) "
        "is a commonly used revenue proxy. It excludes shipping "
        "unless shipping_value is explicitly included.",
    ),
    (
        "Shipping",
        "order_items.shipping_limit_date is not the actual "
        "delivery timestamp. Actual delivery analysis should "
        "use orders.order_delivered_customer_date.",
    ),
    (
        "Order status",
        "orders.order_status describes the order lifecycle. "
        "Cancelled and unavailable orders should be considered "
        "carefully in sales analysis.",
    ),
    (
        "Order value",
        "order_items.price is item price and "
        "order_items.freight_value is shipping cost. "
        "Do not silently mix them.",
    ),
    (
        "Customer identity",
        "customer_unique_id identifies a customer across "
        "multiple customer records, while customer_id is "
        "associated with an order record.",
    ),
    (
        "Product categories",
        "product_category_name may be NULL. The translation "
        "table maps Portuguese category names to English names.",
    ),
    (
        "Payment",
        "payments.payment_value can have multiple payment "
        "records for a single order. Avoid directly joining "
        "payments and order_items before aggregating when "
        "calculating revenue to prevent double counting.",
    ),
    (
        "Reviews",
        "An order may have review-related records. Review "
        "comments are optional and often NULL.",
    ),
    (
        "Delivery analysis",
        "Delivery time analysis requires valid purchase and "
        "customer-delivery timestamps. Exclude missing dates "
        "when calculating actual delivery duration.",
    ),
]


def get_schema(db_path: str | Path) -> dict:
    """Inspect physical tables and their columns."""

    db_path = Path(db_path).resolve()

    if not db_path.exists():
        raise FileNotFoundError(db_path)

    uri = db_path.as_uri() + "?mode=ro"

    with sqlite3.connect(uri, uri=True) as conn:

        cursor = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        )

        tables = sorted(
            row[0] for row in cursor.fetchall()
            if row[0] in DB_TABLES
        )

        schema = {}

        for table in tables:

            # Table names are restricted to our fixed whitelist.
            columns = conn.execute(
                f'PRAGMA table_info("{table}")'
            ).fetchall()

            schema[table] = [
                {
                    "name": column[1],
                    "type": column[2],
                    "not_null": bool(column[3]),
                    "primary_key": bool(column[5]),
                }
                for column in columns
            ]

    return schema


def get_schema_descriptions(
    project_root: str | Path | None = None,
) -> dict:

    if project_root is None:
        project_root = Path(__file__).resolve().parent.parent

    description_file = (
        Path(project_root)
        / "database"
        / "schema_descriptions.json"
    )

    if not description_file.exists():
        return {}

    try:
        with description_file.open(
            "r",
            encoding="utf-8",
        ) as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return {}


def build_schema_context(
    db_path: str | Path,
    selected_tables: list[str] | None = None,
) -> str:
    """Build structured context for a future SQL-generation LLM."""

    schema = get_schema(db_path)
    descriptions = get_schema_descriptions()

    # Validate requested table names.
    if selected_tables is not None:

        unknown = set(selected_tables) - DB_TABLES

        if unknown:
            raise ValueError(
                f"Unknown tables requested: {sorted(unknown)}"
            )

        schema = {
            name: columns
            for name, columns in schema.items()
            if name in selected_tables
        }

    parts = []

    parts.append("# Olist Database Schema")

    for table, columns in schema.items():

        parts.append(f"\n## Table: {table}")

        table_description = descriptions.get(table)

        if isinstance(table_description, dict):
            table_description = (
                table_description.get("description")
            )

        if isinstance(table_description, str):
            parts.append(
                f"Description: {table_description}"
            )

        parts.append("Columns:")

        for column in columns:

            parts.append(
                "- "
                + column["name"]
                + " ("
                + (column["type"] or "unknown")
                + ")"
            )

    parts.append("\n# Relationships")

    for relation in RELATIONSHIPS:

        if (
            relation["from_table"] in schema
            and relation["to_table"] in schema
        ):

            parts.append(
                f"- {relation['from_table']}."
                f"{relation['from_column']} -> "
                f"{relation['to_table']}."
                f"{relation['to_column']}: "
                f"{relation['description']}"
            )

    parts.append("\n# Business Rules")

    for name, rule in BUSINESS_RULES:
        parts.append(f"- {name}: {rule}")

    return "\n".join(parts)


if __name__ == "__main__":

    database_path = Path("data/olist.sqlite")

    context = build_schema_context(database_path)

    print(context)
