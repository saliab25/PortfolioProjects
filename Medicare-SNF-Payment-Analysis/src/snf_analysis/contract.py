"""Data-contract checks for CMS SNF public-use files."""

from __future__ import annotations

from dataclasses import dataclass

import duckdb


REQUIRED_COLUMNS = {
    "PRVDR_ID",
    "STATE",
    "SMRY_CTGRY",
    "TOT_MDCR_STDZD_PYMT_AMT",
    "BENE_DUAL_PCT",
}


@dataclass(frozen=True)
class ContractResult:
    year: int
    provider_rows: int
    suppressed_dual_values: int


class DataContractError(ValueError):
    """Raised when a source file violates an explicit analytical assumption."""


def _single_value(connection: duckdb.DuckDBPyConnection, query: str) -> int:
    return int(connection.execute(query).fetchone()[0])


def validate_raw_table(
    connection: duckdb.DuckDBPyConnection,
    table_name: str,
    year: int,
) -> ContractResult:
    """Validate the columns and provider-level constraints used by the analysis."""
    columns = {
        row[0]
        for row in connection.execute(f"DESCRIBE SELECT * FROM {table_name}").fetchall()
    }
    missing = sorted(REQUIRED_COLUMNS - columns)
    if missing:
        raise DataContractError(f"{year}: missing required columns: {', '.join(missing)}")

    provider_filter = "UPPER(TRIM(SMRY_CTGRY)) = 'PROVIDER'"
    provider_rows = _single_value(
        connection,
        f"SELECT COUNT(*) FROM {table_name} WHERE {provider_filter}",
    )
    if provider_rows == 0:
        raise DataContractError(f"{year}: no PROVIDER rows were found")

    duplicate_ids = _single_value(
        connection,
        f"""
        SELECT COUNT(*)
        FROM (
            SELECT PRVDR_ID
            FROM {table_name}
            WHERE {provider_filter}
            GROUP BY PRVDR_ID
            HAVING COUNT(*) > 1
        )
        """,
    )
    if duplicate_ids:
        raise DataContractError(f"{year}: {duplicate_ids} duplicated provider identifiers")

    invalid_core = _single_value(
        connection,
        f"""
        SELECT COUNT(*)
        FROM {table_name}
        WHERE {provider_filter}
          AND (
              NULLIF(TRIM(PRVDR_ID), '') IS NULL
              OR NULLIF(TRIM(STATE), '') IS NULL
              OR TRY_CAST(REPLACE(TOT_MDCR_STDZD_PYMT_AMT, ',', '') AS DOUBLE) IS NULL
              OR TRY_CAST(REPLACE(TOT_MDCR_STDZD_PYMT_AMT, ',', '') AS DOUBLE) < 0
          )
        """,
    )
    if invalid_core:
        raise DataContractError(f"{year}: {invalid_core} provider rows have invalid core fields")

    invalid_dual = _single_value(
        connection,
        f"""
        SELECT COUNT(*)
        FROM {table_name}
        WHERE {provider_filter}
          AND NULLIF(TRIM(BENE_DUAL_PCT), '') IS NOT NULL
          AND TRIM(BENE_DUAL_PCT) <> '*'
          AND (
              TRY_CAST(REPLACE(BENE_DUAL_PCT, '%', '') AS DOUBLE) IS NULL
              OR TRY_CAST(REPLACE(BENE_DUAL_PCT, '%', '') AS DOUBLE) NOT BETWEEN 0 AND 100
          )
        """,
    )
    if invalid_dual:
        raise DataContractError(f"{year}: {invalid_dual} invalid dual-eligible percentages")

    suppressed = _single_value(
        connection,
        f"""
        SELECT COUNT(*)
        FROM {table_name}
        WHERE {provider_filter} AND TRIM(BENE_DUAL_PCT) = '*'
        """,
    )
    return ContractResult(year, provider_rows, suppressed)
