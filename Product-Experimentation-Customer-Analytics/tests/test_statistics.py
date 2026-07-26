from experiment_analytics.database import build_database, fetch_cohort
from experiment_analytics.statistics import (
    covariate_balance,
    estimate_campaign_difference,
    estimate_itt,
    heterogeneous_effects,
)


def _cohort(path):
    connection = build_database(path)
    try:
        return fetch_cohort(connection)
    finally:
        connection.close()


def test_itt_contains_absolute_effects_and_adjusted_p_values(experiment_csv) -> None:
    results = estimate_itt(_cohort(experiment_csv))
    assert len(results) == 6
    assert {"ci_lower", "ci_upper", "holm_adjusted_p_value"} <= set(results.columns)
    assert results[results.metric == "conversion"].absolute_effect.gt(0).all()


def test_campaign_comparison_is_secondary_three_metric_table(experiment_csv) -> None:
    results = estimate_campaign_difference(_cohort(experiment_csv))
    assert results.metric.tolist() == ["spend", "conversion", "visit"]


def test_balance_uses_only_pre_treatment_covariates(experiment_csv) -> None:
    results = covariate_balance(_cohort(experiment_csv))
    assert not results.covariate.str.contains("conversion|visit|spend").any()


def test_heterogeneous_effects_are_segment_labeled(experiment_csv) -> None:
    results = heterogeneous_effects(_cohort(experiment_csv))
    assert {"segment", "level", "holm_adjusted_p_value"} <= set(results.columns)
    assert "customer_affinity" in set(results.segment)
