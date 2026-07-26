from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest


def make_experiment(rows_per_arm: int = 100) -> pd.DataFrame:
    records = []
    arms = ["No E-Mail", "Mens E-Mail", "Womens E-Mail"]
    for arm_index, arm in enumerate(arms):
        for index in range(rows_per_arm):
            converted = int(index < 4 + arm_index * 2)
            records.append(
                {
                    "recency": (index % 12) + 1,
                    "history_segment": "2) $100 - $200",
                    "history": 100.0 + index,
                    "mens": int(index % 3 != 0),
                    "womens": int(index % 3 != 1),
                    "zip_code": ["Urban", "Surburban", "Rural"][index % 3],
                    "newbie": index % 2,
                    "channel": ["Web", "Phone", "Multichannel"][index % 3],
                    "segment": arm,
                    "visit": int(index < 15 + arm_index * 5),
                    "conversion": converted,
                    "spend": float(converted * (50 + index)),
                }
            )
    return pd.DataFrame(records)


@pytest.fixture
def experiment_frame() -> pd.DataFrame:
    return make_experiment()


@pytest.fixture
def experiment_csv(tmp_path: Path, experiment_frame: pd.DataFrame) -> Path:
    path = tmp_path / "hillstrom.csv"
    experiment_frame.to_csv(path, index=False)
    return path
