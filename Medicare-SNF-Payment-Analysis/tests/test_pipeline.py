from pathlib import Path

import pandas as pd

from snf_analysis.pipeline import run_pipeline


def test_pipeline_builds_balanced_panel_and_outputs(snf_data_dir: Path, tmp_path: Path) -> None:
    output_dir = tmp_path / "output"
    result = run_pipeline(snf_data_dir, output_dir)
    assert result["balanced_provider_count"] == 2
    trend = pd.read_csv(output_dir / "trend.csv")
    assert trend["provider_count"].tolist() == [2, 2, 2, 2, 2]
    assert (output_dir / "state_comparison.png").is_file()
    assert (output_dir / "trend_chart.png").is_file()


def test_pipeline_reports_2023_provider_count(snf_data_dir: Path, tmp_path: Path) -> None:
    output_dir = tmp_path / "output"
    run_pipeline(snf_data_dir, output_dir)
    summary = pd.read_csv(output_dir / "summary.csv")
    assert int(summary.loc[0, "provider_count"]) == 3
