from pathlib import Path


def test_reproducibility_files_exist() -> None:
    root = Path(__file__).resolve().parents[1]
    required = [
        root / "pyproject.toml",
        root / "requirements.lock",
        root / "scripts" / "run_pipeline.py",
        root / "src" / "snf_analysis" / "contract.py",
    ]
    assert all(path.is_file() for path in required)
