
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agent.schema_retriever import retrieve_schema_context
from agent.sql_generator import generate_sql
from database.security import validate_sql
from database.executor import (
    execute_readonly_query,
    QueryExecutionError,
)


DB_PATH = PROJECT_ROOT / "data" / "olist.sqlite"


def main():
    print("=" * 60)
    print("SQLVERSE - LIVE SQL INTEGRATION TEST")
    print("=" * 60)

    # 1. Retrieve database schema
    print("\n[1/4] Retrieving database schema...")

    schema_context = retrieve_schema_context(DB_PATH)

    print("Schema retrieved successfully.")
    print("Schema context length:", len(schema_context))

    # 2. Generate SQL using Gemini
    question = (
        "What are the top 10 product categories "
        "by total sales revenue?"
    )

    print("\n[2/4] Generating SQL with Gemini...")
    print("Business question:", question)

    generated_sql = generate_sql(
        question=question,
        schema_context=schema_context,
    )

    print("\nGenerated SQL:")
    print(generated_sql)

    # 3. Validate generated SQL
    print("\n[3/4] Validating generated SQL...")

    validation = validate_sql(generated_sql)

    if not validation.valid:
        print("SQL validation failed:", validation.message)
        return

    print("SQL validation passed.")

    # 4. Execute validated SQL
    print("\n[4/4] Executing SQL on read-only database...")

    try:
        results = execute_readonly_query(
            sql=validation.sql,
            db_path=DB_PATH,
            max_rows=100,
            timeout_seconds=10,
        )

        print("\nQuery executed successfully.")
        print("Rows returned:", len(results))

        print("\nResults:")
        print(results.to_string(index=False))

    except QueryExecutionError as error:
        print("Query execution failed:", error)
        return

    print("\n" + "=" * 60)
    print("LIVE INTEGRATION TEST COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()

