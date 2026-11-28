
import sqlite3
import time
from pathlib import Path

import pandas as pd

from database.security import validate_sql


DEFAULT_MAX_ROWS = 1000
DEFAULT_TIMEOUT_SECONDS = 10


class QueryExecutionError(Exception):
    """Safe query execution error."""


def execute_readonly_query(
    sql: str,
    db_path: str | Path,
    max_rows: int = DEFAULT_MAX_ROWS,
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
) -> pd.DataFrame:

    validation = validate_sql(sql)

    if not validation.valid:
        raise QueryExecutionError(validation.message)

    if not 1 <= max_rows <= 10000:
        raise QueryExecutionError("Invalid row limit.")

    if not 1 <= timeout_seconds <= 60:
        raise QueryExecutionError("Invalid timeout.")

    db_path = Path(db_path).resolve()

    if not db_path.exists():
        raise QueryExecutionError("Database file not found.")

    # Open SQLite in read-only mode.
    db_uri = db_path.as_uri() + "?mode=ro"

    connection = None
    start_time = time.monotonic()

    try:
        connection = sqlite3.connect(
            db_uri,
            uri=True,
            timeout=2,
        )

        connection.execute("PRAGMA query_only = ON")

        # Abort long-running queries using SQLite's VM progress callback.
        def progress_handler():
            elapsed = time.monotonic() - start_time
            return int(elapsed >= timeout_seconds)

        connection.set_progress_handler(
            progress_handler,
            1000,
        )

        cursor = connection.execute(validation.sql)

        # Fetch one extra row to detect truncation.
        rows = cursor.fetchmany(max_rows + 1)

        columns = [
            description[0]
            for description in cursor.description
        ]

        truncated = len(rows) > max_rows

        rows = rows[:max_rows]

        result = pd.DataFrame(
            rows,
            columns=columns,
        )

        # Metadata for the application layer.
        result.attrs["truncated"] = truncated
        result.attrs["row_limit"] = max_rows

        return result

    except sqlite3.OperationalError as exc:
        message = str(exc).lower()

        if "interrupted" in message:
            raise QueryExecutionError(
                "Query execution exceeded its time limit."
            ) from None

        raise QueryExecutionError(
            "SQL execution failed."
        ) from None

    except QueryExecutionError:
        raise

    except Exception:
        raise QueryExecutionError(
            "Unexpected query execution error."
        ) from None

    finally:
        if connection is not None:
            connection.close()
