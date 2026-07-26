"""DuckDB raw, staging, and cohort layers."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd


def build_database(
    source_csv: str | Path,
    database_path: str | Path = ":memory:",
) -> duckdb.DuckDBPyConnection:
    """Execute the checked-in SQL layer and return an open DuckDB connection."""
    source = Path(source_csv).resolve()
    sql_path = Path(__file__).resolve().parents[2] / "sql" / "01_build_layers.sql"
    escaped_source = str(source).replace("\\", "/").replace("'", "''")
    sql = sql_path.read_text(encoding="utf-8").replace("{{SOURCE_CSV}}", escaped_source)
    connection = duckdb.connect(str(database_path))
    connection.execute(sql)
    return connection


def fetch_cohort(connection: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Return the typed analytical cohort created by DuckDB SQL."""
    return connection.execute(
        "SELECT * FROM mart.customer_cohort ORDER BY customer_id"
    ).fetchdf()
