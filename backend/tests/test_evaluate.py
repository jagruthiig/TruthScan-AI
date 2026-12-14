"""Tests for held-out evaluation metric calculations."""

import pytest

from evaluate import calculate_metrics


def test_calculate_metrics_returns_expected_binary_metrics():
    result = calculate_metrics([0, 0, 1, 1], [0.1, 0.7, 0.8, 0.9])
    assert result["samples"] == 4
    assert result["accuracy"] == 0.75
    assert result["precision_real"] == pytest.approx(2 / 3)
    assert result["recall_real"] == 1.0
    assert result["f1_real"] == pytest.approx(0.8)
    assert result["roc_auc"] == 1.0
    assert result["confusion_matrix"] == [[1, 1], [0, 2]]


def test_calculate_metrics_handles_single_class_without_roc_auc():
    result = calculate_metrics([1, 1], [0.9, 0.8])
    assert result["roc_auc"] is None
    assert result["samples"] == 2


def test_calculate_metrics_rejects_empty_or_mismatched_inputs():
    with pytest.raises(ValueError):
        calculate_metrics([], [])
    with pytest.raises(ValueError):
        calculate_metrics([0, 1], [0.9])
