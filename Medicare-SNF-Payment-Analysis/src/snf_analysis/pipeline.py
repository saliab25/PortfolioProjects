"""DuckDB-first execution pipeline for the Medicare SNF analysis."""

from __future__ import annotations

import csv
from dataclasses import asdict
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from snf_analysis.contract import ContractResult, validate_raw_table


YEARS = (2019, 2020, 2021, 2022, 2023)


def _relation_name(year: int) -> str:
    return f"raw.snf_{year}"


def _load_source(
    connection: duckdb.DuckDBPyConnection,
    csv_path: Path,
    year: int,
) -> ContractResult:
    if not csv_path.is_file():
        raise FileNotFoundError(f"Missing {year} source file: {csv_path}")
    relation = _relation_name(year)
    connection.execute(
        f"CREATE OR REPLACE TABLE {relation} AS "
        "SELECT * FROM read_csv(?, header = true, all_varchar = true)",
        [str(csv_path)],
    )
    result = validate_raw_table(connection, relation, year)
    connection.execute(
        f"""
        CREATE OR REPLACE TABLE staging.provider_{year} AS
        SELECT
            {year}::INTEGER AS year,
            TRIM(PRVDR_ID) AS provider_id,
            UPPER(TRIM(STATE)) AS state,
            TRY_CAST(REPLACE(TOT_MDCR_STDZD_PYMT_AMT, ',', '') AS DOUBLE)
                AS total_standardized_payment,
            TRY_CAST(REPLACE(BENE_DUAL_PCT, '%', '') AS DOUBLE) AS dual_eligible_pct,
            TRIM(BENE_DUAL_PCT) = '*' AS dual_value_suppressed
        FROM {relation}
        WHERE UPPER(TRIM(SMRY_CTGRY)) = 'PROVIDER'
        """
    )
    return result


def _build_marts(connection: duckdb.DuckDBPyConnection) -> None:
    union = " UNION ALL ".join(f"SELECT * FROM staging.provider_{year}" for year in YEARS)
    connection.execute(f"CREATE OR REPLACE TABLE mart.provider_all AS {union}")
    connection.execute(
        """
        CREATE OR REPLACE TABLE mart.provider_balanced_panel AS
        SELECT p.*
        FROM mart.provider_all AS p
        INNER JOIN (
            SELECT provider_id
            FROM mart.provider_all
            GROUP BY provider_id
            HAVING COUNT(DISTINCT year) = 5
        ) AS balanced USING (provider_id)
        """
    )


def _analysis_tables(connection: duckdb.DuckDBPyConnection) -> dict[str, pd.DataFrame]:
    summary = connection.execute(
        """
        SELECT
            COUNT(*) AS provider_count,
            AVG(total_standardized_payment) AS mean_payment,
            MEDIAN(total_standardized_payment) AS median_payment,
            STDDEV_SAMP(total_standardized_payment) AS std_payment,
            MIN(total_standardized_payment) AS min_payment,
            MAX(total_standardized_payment) AS max_payment
        FROM staging.provider_2023
        """
    ).fetchdf()
    state = connection.execute(
        """
        SELECT state, COUNT(*) AS provider_count,
               AVG(total_standardized_payment) AS mean_payment
        FROM staging.provider_2023
        GROUP BY state
        ORDER BY mean_payment DESC
        """
    ).fetchdf()
    dual = connection.execute(
        """
        SELECT
            CASE WHEN dual_eligible_pct >= 50 THEN '50% or more' ELSE 'Below 50%' END
                AS dual_group,
            COUNT(*) AS provider_count,
            AVG(total_standardized_payment) AS mean_payment
        FROM staging.provider_2023
        WHERE dual_eligible_pct IS NOT NULL
        GROUP BY dual_group
        ORDER BY dual_group
        """
    ).fetchdf()
    trend = connection.execute(
        """
        SELECT year, COUNT(DISTINCT provider_id) AS provider_count,
               AVG(total_standardized_payment) AS mean_payment
        FROM mart.provider_balanced_panel
        GROUP BY year
        ORDER BY year
        """
    ).fetchdf()
    return {"summary": summary, "state": state, "dual": dual, "trend": trend}


def _write_outputs(tables: dict[str, pd.DataFrame], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, frame in tables.items():
        frame.to_csv(output_dir / f"{name}.csv", index=False, quoting=csv.QUOTE_MINIMAL)

    sns.set_theme(style="whitegrid")
    state_plot = pd.concat([tables["state"].head(5), tables["state"].tail(5)])
    figure, axis = plt.subplots(figsize=(10, 6))
    sns.barplot(data=state_plot, x="mean_payment", y="state", ax=axis, color="#386cb0")
    axis.set(title="Highest and lowest provider means, 2023", xlabel="Mean standardized payment")
    figure.tight_layout()
    figure.savefig(output_dir / "state_comparison.png", dpi=160)
    plt.close(figure)

    figure, axis = plt.subplots(figsize=(9, 5))
    sns.lineplot(data=tables["trend"], x="year", y="mean_payment", marker="o", ax=axis)
    axis.set(title="Balanced-provider mean standardized payment", ylabel="Mean payment")
    figure.tight_layout()
    figure.savefig(output_dir / "trend_chart.png", dpi=160)
    plt.close(figure)


def run_pipeline(
    data_dir: str | Path,
    output_dir: str | Path,
    database_path: str | Path = ":memory:",
) -> dict[str, object]:
    """Validate five CMS files, build DuckDB layers, and write analytical outputs."""
    data_path = Path(data_dir)
    output_path = Path(output_dir)
    connection = duckdb.connect(str(database_path))
    try:
        for schema in ("raw", "staging", "mart"):
            connection.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
        checks = [
            _load_source(connection, data_path / f"mcpac-snf_{year}.csv", year)
            for year in YEARS
        ]
        _build_marts(connection)
        tables = _analysis_tables(connection)
        balanced_count = int(tables["trend"]["provider_count"].min())
        if not (tables["trend"]["provider_count"] == balanced_count).all():
            raise RuntimeError("Balanced-panel provider counts differ across years")
        _write_outputs(tables, output_path)
        return {
            "contract_checks": [asdict(check) for check in checks],
            "balanced_provider_count": balanced_count,
            "output_dir": str(output_path.resolve()),
        }
    finally:
        connection.close()
