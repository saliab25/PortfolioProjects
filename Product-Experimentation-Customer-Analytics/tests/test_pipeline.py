from experiment_analytics.pipeline import run_analysis


def test_pipeline_writes_decision_artifacts(experiment_csv, tmp_path) -> None:
    output = tmp_path / "reports"
    result = run_analysis(experiment_csv, output)
    assert result["rows"] == 300
    assert result["recommended_treatment"] in {"Mens E-Mail", "Womens E-Mail"}
    assert (output / "metrics" / "itt_results.csv").is_file()
    assert (output / "figures" / "arm_outcomes.png").is_file()
    assert (output / "recommendation_memo.md").is_file()
