from experiment_analytics.database import build_database, fetch_cohort
from experiment_analytics.power import design_audit


def test_design_audit_returns_positive_mdes(experiment_csv) -> None:
    connection = build_database(experiment_csv)
    try:
        results = design_audit(fetch_cohort(connection))
    finally:
        connection.close()
    assert len(results) == 4
    assert results.mde_absolute.gt(0).all()
    assert results.target_power.eq(0.8).all()
