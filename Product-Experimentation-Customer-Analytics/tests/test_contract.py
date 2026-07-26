import pytest

from experiment_analytics.contract import DataContractError, validate_experiment


def test_contract_accepts_valid_randomized_file(experiment_frame) -> None:
    result = validate_experiment(experiment_frame)
    assert result.row_count == 300
    assert result.arm_counts["No E-Mail"] == 100


def test_contract_rejects_missing_column(experiment_frame) -> None:
    with pytest.raises(DataContractError, match="Missing required columns"):
        validate_experiment(experiment_frame.drop(columns="spend"))


def test_contract_rejects_impossible_conversion(experiment_frame) -> None:
    experiment_frame.loc[0, ["visit", "conversion", "spend"]] = [0, 1, 50]
    with pytest.raises(DataContractError, match="without a visit"):
        validate_experiment(experiment_frame)


def test_contract_does_not_delete_matching_profiles(experiment_frame) -> None:
    duplicate = experiment_frame.iloc[[0]]
    combined = experiment_frame._append(duplicate, ignore_index=True)
    result = validate_experiment(combined)
    assert result.exact_duplicate_profiles >= 1
