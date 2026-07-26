"""Executable contract for the Hillstrom email experiment file."""

from __future__ import annotations

from dataclasses import dataclass, asdict

import pandas as pd

from experiment_analytics.config import ALL_ARMS


REQUIRED_COLUMNS = {
    "recency",
    "history_segment",
    "history",
    "mens",
    "womens",
    "zip_code",
    "newbie",
    "channel",
    "segment",
    "visit",
    "conversion",
    "spend",
}
BINARY_COLUMNS = ("mens", "womens", "newbie", "visit", "conversion")


class DataContractError(ValueError):
    """Raised when the source cannot support the planned analysis."""


@dataclass(frozen=True)
class DataQualitySummary:
    row_count: int
    column_count: int
    missing_cells: int
    exact_duplicate_profiles: int
    arm_counts: dict[str, int]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def validate_experiment(frame: pd.DataFrame) -> DataQualitySummary:
    """Validate types, domains, logical relationships, and treatment arms."""
    missing_columns = sorted(REQUIRED_COLUMNS - set(frame.columns))
    if missing_columns:
        raise DataContractError(f"Missing required columns: {', '.join(missing_columns)}")
    if frame.empty:
        raise DataContractError("The experiment file has no rows")

    missing_cells = int(frame[list(REQUIRED_COLUMNS)].isna().sum().sum())
    if missing_cells:
        raise DataContractError(f"Required fields contain {missing_cells} missing values")

    for column in BINARY_COLUMNS:
        invalid = ~frame[column].isin([0, 1])
        if invalid.any():
            raise DataContractError(f"{column} contains values outside 0 and 1")

    if not frame["recency"].between(1, 12).all():
        raise DataContractError("recency must be between 1 and 12 months")
    if (frame["history"] < 0).any() or (frame["spend"] < 0).any():
        raise DataContractError("history and spend must be nonnegative")
    if ((frame["conversion"] == 1) & (frame["visit"] == 0)).any():
        raise DataContractError("A conversion cannot occur without a visit")
    if (frame["conversion"].eq(frame["spend"].gt(0).astype(int)) == 0).any():
        raise DataContractError("conversion must agree with whether spend is positive")

    observed_arms = set(frame["segment"].unique())
    if observed_arms != set(ALL_ARMS):
        raise DataContractError(
            f"Expected arms {sorted(ALL_ARMS)}, observed {sorted(observed_arms)}"
        )

    return DataQualitySummary(
        row_count=len(frame),
        column_count=len(frame.columns),
        missing_cells=missing_cells,
        exact_duplicate_profiles=int(frame.duplicated().sum()),
        arm_counts={arm: int((frame["segment"] == arm).sum()) for arm in ALL_ARMS},
    )
