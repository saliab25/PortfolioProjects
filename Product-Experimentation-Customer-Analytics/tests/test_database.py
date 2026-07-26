from experiment_analytics.database import build_database, fetch_cohort


def test_duckdb_layer_creates_customer_features(experiment_csv) -> None:
    connection = build_database(experiment_csv)
    try:
        cohort = fetch_cohort(connection)
    finally:
        connection.close()
    assert len(cohort) == 300
    assert set(cohort.customer_affinity) <= {
        "Mens only",
        "Womens only",
        "Both categories",
        "No category history",
    }
    assert "Suburban" in set(cohort.zip_code)
