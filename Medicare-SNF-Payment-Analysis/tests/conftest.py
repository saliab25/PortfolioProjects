from __future__ import annotations

import csv
from pathlib import Path

import pytest


@pytest.fixture
def snf_data_dir(tmp_path: Path) -> Path:
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    fields = [
        "PRVDR_ID",
        "STATE",
        "SMRY_CTGRY",
        "TOT_MDCR_STDZD_PYMT_AMT",
        "BENE_DUAL_PCT",
    ]
    for year in range(2019, 2024):
        rows = [
            ["A", "NY", "PROVIDER", str(1000 + year), "60"],
            ["B", "CA", "PROVIDER", str(2000 + year), "*"],
            ["NY", "NY", "STATE", str(3000 + year), ""],
        ]
        if year == 2023:
            rows.append(["C", "TX", "PROVIDER", "5000", "25%"])
        with (data_dir / f"mcpac-snf_{year}.csv").open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(fields)
            writer.writerows(rows)
    return data_dir
