from pathlib import Path


def test_required_portfolio_artifacts_exist() -> None:
    root = Path(__file__).resolve().parents[1]
    required = [
        root / "README.md",
        root / "docs" / "pre_analysis_plan.md",
        root / "sql" / "01_build_layers.sql",
        root / "app" / "streamlit_app.py",
        root / "requirements.lock",
        root / "reports" / "experiment_card.md",
    ]
    assert all(path.is_file() for path in required)
