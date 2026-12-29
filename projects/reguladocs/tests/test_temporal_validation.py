import pytest

from projects.reguladocs.app.temporal_validation import (
    cusum_change_diagnostic,
    degradation_monitor,
    interval_calibration,
    walk_forward_splits,
)


def test_expanding_walk_forward_has_chronological_non_overlapping_folds():
    result = walk_forward_splits(
        20, initial_train_size=8, test_size=3, step_size=3, gap=1
    )
    first = result["folds"][0]
    assert first == {
        "fold": 1,
        "train_start": 0,
        "train_end": 8,
        "test_start": 9,
        "test_end": 12,
        "train_count": 8,
        "test_count": 3,
    }
    for previous, current in zip(result["folds"], result["folds"][1:]):
        assert previous["test_end"] <= current["test_start"]
        assert current["train_end"] <= current["test_start"]


def test_sliding_walk_forward_keeps_fixed_training_window():
    result = walk_forward_splits(
        24, initial_train_size=8, test_size=4, step_size=4, expanding=False
    )
    assert all(fold["train_count"] == 8 for fold in result["folds"])
    assert result["method"] == "sliding_window"


def test_walk_forward_rejects_impossible_or_invalid_splits():
    with pytest.raises(ValueError, match="insufficient"):
        walk_forward_splits(10, initial_train_size=8, test_size=3)
    with pytest.raises(ValueError, match="no complete"):
        walk_forward_splits(10, initial_train_size=6, test_size=2, step_size=10)


def test_cusum_flags_a_clear_mean_shift_and_handles_constant_series():
    result = cusum_change_diagnostic([0, 0, 0, 0, 5, 5, 5, 5], threshold=0.5)
    assert result["signal"] is True
    assert result["candidate_change_index"] is not None
    constant = cusum_change_diagnostic([2, 2, 2, 2])
    assert constant["signal"] is False
    assert constant["candidate_change_index"] is None


def test_degradation_monitor_respects_metric_direction():
    lower_is_better = degradation_monitor(
        [1, 1.1, 0.9, 1.0], [2, 2.1, 1.9, 2.0], direction="lower"
    )
    higher_is_better = degradation_monitor(
        [0.9, 1.0, 1.1, 1.0], [0.5, 0.4, 0.6, 0.5], direction="higher"
    )
    assert lower_is_better["alert"] is True
    assert higher_is_better["alert"] is True


def test_interval_calibration_reports_coverage_width_and_score():
    result = interval_calibration(
        [1, 2, 3, 4], [0, 1, 2, 3], [2, 3, 4, 5],
        nominal_coverage=0.75,
    )
    assert result["empirical_coverage"] == 1.0
    assert result["mean_interval_width"] == 2.0
    assert result["mean_winkler_score"] == 2.0


def test_interval_calibration_rejects_invalid_bounds_and_lengths():
    with pytest.raises(ValueError, match="equal lengths"):
        interval_calibration([1, 2], [0], [2, 3])
    with pytest.raises(ValueError, match="lower bound"):
        interval_calibration([1, 2], [2, 0], [1, 3])
