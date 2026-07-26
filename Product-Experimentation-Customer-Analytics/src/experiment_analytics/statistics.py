"""Intent-to-treat estimates, balance checks, and multiplicity adjustments."""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import confint_proportions_2indep, proportions_ztest
from statsmodels.stats.weightstats import CompareMeans, DescrStatsW

from experiment_analytics.config import ALPHA, CONTROL_ARM, TREATMENT_ARMS


def _mean_effect(treated: pd.Series, control: pd.Series, alpha: float) -> dict[str, float]:
    test = stats.ttest_ind(treated, control, equal_var=False)
    comparison = CompareMeans(DescrStatsW(treated), DescrStatsW(control))
    lower, upper = comparison.tconfint_diff(alpha=alpha, usevar="unequal")
    return {
        "treatment_mean": float(treated.mean()),
        "control_mean": float(control.mean()),
        "absolute_effect": float(treated.mean() - control.mean()),
        "relative_effect": float((treated.mean() / control.mean()) - 1),
        "ci_lower": float(lower),
        "ci_upper": float(upper),
        "p_value": float(test.pvalue),
    }


def _binary_effect(treated: pd.Series, control: pd.Series, alpha: float) -> dict[str, float]:
    treated_successes = int(treated.sum())
    control_successes = int(control.sum())
    statistic, p_value = proportions_ztest(
        [treated_successes, control_successes], [len(treated), len(control)]
    )
    lower, upper = confint_proportions_2indep(
        treated_successes,
        len(treated),
        control_successes,
        len(control),
        method="newcomb",
        compare="diff",
        alpha=alpha,
    )
    del statistic
    treated_mean = float(treated.mean())
    control_mean = float(control.mean())
    return {
        "treatment_mean": treated_mean,
        "control_mean": control_mean,
        "absolute_effect": treated_mean - control_mean,
        "relative_effect": (treated_mean / control_mean) - 1,
        "ci_lower": float(lower),
        "ci_upper": float(upper),
        "p_value": float(p_value),
    }


def estimate_itt(
    frame: pd.DataFrame,
    metrics: Iterable[str] = ("spend", "conversion", "visit"),
    alpha: float = ALPHA,
) -> pd.DataFrame:
    """Estimate treatment-control differences for every planned metric."""
    rows: list[dict[str, object]] = []
    for metric in metrics:
        metric_rows = []
        control = frame.loc[frame["exposure"] == CONTROL_ARM, metric]
        for arm in TREATMENT_ARMS:
            treated = frame.loc[frame["exposure"] == arm, metric]
            effect = (
                _binary_effect(treated, control, alpha)
                if metric in {"conversion", "visit"}
                else _mean_effect(treated, control, alpha)
            )
            metric_rows.append(
                {
                    "metric": metric,
                    "treatment": arm,
                    "control": CONTROL_ARM,
                    "n_treatment": len(treated),
                    "n_control": len(control),
                    **effect,
                }
            )
        adjusted = multipletests(
            [row["p_value"] for row in metric_rows], alpha=alpha, method="holm"
        )[1]
        for row, adjusted_p in zip(metric_rows, adjusted, strict=True):
            row["holm_adjusted_p_value"] = float(adjusted_p)
            rows.append(row)
    return pd.DataFrame(rows)


def estimate_campaign_difference(frame: pd.DataFrame, alpha: float = ALPHA) -> pd.DataFrame:
    """Compare the two active campaigns directly as a secondary analysis."""
    rows = []
    for metric in ("spend", "conversion", "visit"):
        mens = frame.loc[frame["exposure"] == "Mens E-Mail", metric]
        womens = frame.loc[frame["exposure"] == "Womens E-Mail", metric]
        effect = (
            _binary_effect(mens, womens, alpha)
            if metric in {"conversion", "visit"}
            else _mean_effect(mens, womens, alpha)
        )
        rows.append(
            {
                "metric": metric,
                "treatment": "Mens E-Mail",
                "control": "Womens E-Mail",
                "n_treatment": len(mens),
                "n_control": len(womens),
                **effect,
            }
        )
    return pd.DataFrame(rows)


def standardized_mean_difference(treated: pd.Series, control: pd.Series) -> float:
    pooled_variance = (treated.var(ddof=1) + control.var(ddof=1)) / 2
    if pooled_variance == 0:
        return 0.0
    return float((treated.mean() - control.mean()) / np.sqrt(pooled_variance))


def covariate_balance(frame: pd.DataFrame) -> pd.DataFrame:
    """Report standardized differences for pre-treatment covariates."""
    covariates = frame[
        ["recency", "history", "mens", "womens", "newbie", "channel", "zip_code"]
    ].copy()
    encoded = pd.get_dummies(covariates, columns=["channel", "zip_code"], dtype=float)
    encoded["exposure"] = frame["exposure"]
    rows = []
    for arm in TREATMENT_ARMS:
        for column in encoded.columns.drop("exposure"):
            treated = encoded.loc[encoded["exposure"] == arm, column]
            control = encoded.loc[encoded["exposure"] == CONTROL_ARM, column]
            rows.append(
                {
                    "treatment": arm,
                    "covariate": column,
                    "standardized_difference": standardized_mean_difference(treated, control),
                }
            )
    return pd.DataFrame(rows)


def heterogeneous_effects(
    frame: pd.DataFrame,
    segment_columns: Iterable[str] = ("customer_affinity", "channel", "recency_band", "newbie"),
    alpha: float = ALPHA,
) -> pd.DataFrame:
    """Estimate pre-specified spend effects and adjust within each segment family."""
    all_rows: list[dict[str, object]] = []
    for segment_column in segment_columns:
        family: list[dict[str, object]] = []
        for level, group in frame.groupby(segment_column, observed=True):
            control = group.loc[group["exposure"] == CONTROL_ARM, "spend"]
            for arm in TREATMENT_ARMS:
                treated = group.loc[group["exposure"] == arm, "spend"]
                family.append(
                    {
                        "segment": segment_column,
                        "level": str(level),
                        "treatment": arm,
                        "n_treatment": len(treated),
                        "n_control": len(control),
                        **_mean_effect(treated, control, alpha),
                    }
                )
        adjusted = multipletests(
            [row["p_value"] for row in family], alpha=alpha, method="holm"
        )[1]
        for row, adjusted_p in zip(family, adjusted, strict=True):
            row["holm_adjusted_p_value"] = float(adjusted_p)
            all_rows.append(row)
    return pd.DataFrame(all_rows)
