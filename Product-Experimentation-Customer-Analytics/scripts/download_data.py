"""Download the public Hillstrom CSV and place it in the expected local path."""

from __future__ import annotations

import shutil
from pathlib import Path

import kagglehub

from experiment_analytics.config import KAGGLE_HANDLE


def main() -> None:
    dataset_dir = Path(kagglehub.dataset_download(KAGGLE_HANDLE))
    candidates = list(dataset_dir.glob("*.csv"))
    if len(candidates) != 1:
        raise RuntimeError(f"Expected one CSV, found {len(candidates)}")
    destination = Path("data/raw/hillstrom.csv")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(candidates[0], destination)
    print(f"Copied {candidates[0].name} to {destination}")


if __name__ == "__main__":
    main()
