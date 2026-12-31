"""Unit tests for RMSE, MAE, Relative RMSE, and Directional Accuracy."""

import numpy as np

from cpi_nowcasting.evaluation import (
    compute_directional_accuracy,
    compute_mae,
    compute_relative_rmse,
    compute_rmse,
    compute_rmse_improvement,
)


def test_accuracy_metrics() -> None:
    y_true = np.array([2.0, 3.0, 4.0, 5.0])
    y_pred = np.array([2.5, 2.5, 4.5, 4.5])
    assert np.isclose(compute_rmse(y_true, y_pred), 0.5)
    assert np.isclose(compute_mae(y_true, y_pred), 0.5)
    assert np.isclose(compute_relative_rmse(0.3, 0.5), 0.6)
    assert np.isclose(compute_rmse_improvement(0.3, 0.5), 0.4)


def test_directional_accuracy() -> None:
    y_prev = np.array([1.0, 2.0, 3.0, 4.0])
    y_true = np.array([1.5, 1.5, 3.5, 3.5])  # Up, Down, Up, Down
    y_pred = np.array([1.2, 2.5, 3.2, 3.2])  # Up, Up,   Up, Down -> 3/4 correct
    assert np.isclose(compute_directional_accuracy(y_true, y_pred, y_prev), 0.75)
