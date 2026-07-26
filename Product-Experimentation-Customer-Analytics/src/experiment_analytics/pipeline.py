"""Reproducible end-to-end Hillstrom experiment analysis."""

from __future__ import annotations

import hashlib
import json
from importlib.metadata import version
from pathlib import Path

import pandas as pd

from experiment_analytics.config import SEED
from experiment_analytics.contract import validate_experiment
from experiment_analytics.database import build_database, fetch_cohort
from experiment_analytics.power import design_audit
from experiment_analytics.reporting import write_figures, write_recommendation_memo
from experiment_analytics.statistics import (
    covariate_balance,
    estimate_campaign_difference,
    estimate_itt,
    heterogeneous_effects,
)


def _checksum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _arm_summary(frame: pd.DataFrame) -> pd.DataFrame:
    summary = (
        frame.groupby("exposure", observed=True)
        .agg(
            assigned_customers=("customer_id", "count"),
            visit_rate=("visit", "mean"),
            conversion_rate=("conversion", "mean"),
            mean_spend=("spend", "mean"),
            total_spend=("spend", "sum"),
        )
        .reset_index()
    )
    order = {"No E-Mail": 0, "Mens E-Mail": 1, "Womens E-Mail": 2}
    return summary.assign(_order=summary.exposure.map(order)).sort_values("_order").drop(
        columns="_order"
    )


def _policy_table(itt: pd.DataFrame, heterogeneous: pd.DataFrame) -> pd.DataFrame:
    global_spend = itt[itt.metric == "spend"].sort_values("absolute_effect", ascending=False)
    global_best = global_spend.iloc[0]
    rows: list[dict[str, object]] = [
        {
            "policy_scope": "all_eligible_customers",
            "level": "All eligible customers",
            "recommended_treatment": global_best.treatment,
            "incremental_spend_vs_control": global_best.absolute_effect,
            "ci_lower": global_best.ci_lower,
            "ci_upper": global_best.ci_upper,
            "evidence_status": "Primary randomized ITT evidence",
        }
    ]
    affinity = heterogeneous[heterogeneous.segment == "customer_affinity"]
    for level, group in affinity.groupby("level", observed=True):
        best = group.sort_values("absolute_effect", ascending=False).iloc[0]
        rows.append(
            {
                "policy_scope": "customer_affinity",
                "level": level,
                "recommended_treatment": best.treatment,
                "incremental_spend_vs_control": best.absolute_effect,
                "ci_lower": best.ci_lower,
                "ci_upper": best.ci_upper,
                "evidence_status": "Exploratory; validate in a new experiment",
            }
        )
    return pd.DataFrame(rows)


def run_analysis(
    source_csv: str | Path,
    output_dir: str | Path,
    database_path: str | Path = ":memory:",
) -> dict[str, object]:
    """Validate, model in DuckDB, estimate effects, and write decision artifacts."""
    source = Path(source_csv)
    destination = Path(output_dir)
    metrics_dir = destination / "metrics"
    figure_dir = destination / "figures"
    metrics_dir.mkdir(parents=True, exist_ok=True)

    raw = pd.read_csv(source)
    quality = validate_experiment(raw)
    connection = build_database(source, database_path)
    try:
        cohort = fetch_cohort(connection)
    finally:
        connection.close()
    if len(cohort) != quality.row_count:
        raise RuntimeError("DuckDB cohort row count does not match the validated source")

    arm_summary = _arm_summary(cohort)
    balance = covariate_balance(cohort)
    itt = estimate_itt(cohort)
    campaign = estimate_campaign_difference(cohort)
    heterogeneous = heterogeneous_effects(cohort)
    power = design_audit(cohort)
    policy = _policy_table(itt, heterogeneous)

    tables = {
        "arm_summary": arm_summary,
        "randomization_balance": balance,
        "itt_results": itt,
        "campaign_comparison": campaign,
        "heterogeneous_effects": heterogeneous,
        "power_analysis": power,
        "decision_policy": policy,
    }
    for name, table in tables.items():
        table.to_csv(metrics_dir / f"{name}.csv", index=False)

    (metrics_dir / "data_quality.json").write_text(
        json.dumps(quality.to_dict(), indent=2), encoding="utf-8"
    )
    manifest = {
        "seed": SEED,
        "source_file": source.name,
        "source_sha256": _checksum(source),
        "source_rows": quality.row_count,
        "versions": {
            package: version(package)
            for package in ("duckdb", "numpy", "pandas", "scipy", "statsmodels")
        },
    }
    (destination / "run_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    write_figures(arm_summary, itt, heterogeneous, balance, figure_dir)
    write_recommendation_memo(
        itt, campaign, policy, balance, destination / "recommendation_memo.md"
    )
    return {
        "rows": quality.row_count,
        "arm_counts": quality.arm_counts,
        "max_absolute_standardized_difference": float(
            balance.standardized_difference.abs().max()
        ),
        "recommended_treatment": policy.iloc[0].recommended_treatment,
        "output_dir": str(destination.resolve()),
    }
