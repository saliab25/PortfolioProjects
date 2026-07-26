from __future__ import annotations

import duckdb
import pytest

from snf_analysis.contract import DataContractError, validate_raw_table


def test_contract_accepts_suppressed_dual_value() -> None:
    connection = duckdb.connect()
    connection.execute(
        """
        CREATE TABLE source(
            PRVDR_ID VARCHAR, STATE VARCHAR, SMRY_CTGRY VARCHAR,
            TOT_MDCR_STDZD_PYMT_AMT VARCHAR, BENE_DUAL_PCT VARCHAR
        )
        """
    )
    connection.execute("INSERT INTO source VALUES ('A', 'NY', 'PROVIDER', '1000', '*')")
    result = validate_raw_table(connection, "source", 2023)
    assert result.provider_rows == 1
    assert result.suppressed_dual_values == 1


def test_contract_rejects_duplicate_provider() -> None:
    connection = duckdb.connect()
    connection.execute(
        """
        CREATE TABLE source AS SELECT * FROM (VALUES
          ('A', 'NY', 'PROVIDER', '1000', '50'),
          ('A', 'NY', 'PROVIDER', '1200', '50')
        ) AS t(PRVDR_ID, STATE, SMRY_CTGRY, TOT_MDCR_STDZD_PYMT_AMT, BENE_DUAL_PCT)
        """
    )
    with pytest.raises(DataContractError, match="duplicated provider"):
        validate_raw_table(connection, "source", 2023)


def test_contract_rejects_missing_column() -> None:
    connection = duckdb.connect()
    connection.execute("CREATE TABLE source(PRVDR_ID VARCHAR)")
    with pytest.raises(DataContractError, match="missing required columns"):
        validate_raw_table(connection, "source", 2023)
