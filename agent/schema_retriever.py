
"""Retrieve database schema context for the SQL generation agent."""

from pathlib import Path

from database.intelligence import build_schema_context


def retrieve_schema_context(
    db_path: str | Path,
    selected_tables: list[str] | None = None,
) -> str:
    """
    Build schema context using the existing database intelligence module.

    Args:
        db_path: Path to the SQLite database.
        selected_tables: Optional list of tables to include.

    Returns:
        Formatted schema context for the LLM.
    """

    db_path = Path(db_path).resolve()

    if not db_path.exists():
        raise FileNotFoundError(
            f"Database file not found: {db_path}"
        )

    context = build_schema_context(
        db_path=db_path,
        selected_tables=selected_tables,
    )

    if not context.strip():
        raise RuntimeError(
            "Could not retrieve database schema."
        )

    return context
