"""Forecast accuracy and directional evaluation metrics."""

from __future__ import annotations

from typing import Dict, Iterable

import numpy as np
import pandas as pd


def compute_rmse(actual: np.ndarray | pd.Series, predicted: np.ndarray | pd.Series) -> float:
    """Compute Root Mean Squared Error (RMSE) in percentage points."""
    a = np.asarray(actual, dtype=float)
    p = np.asarray(predicted, dtype=float)
    return float(np.sqrt(np.mean((a - p) ** 2)))


def compute_mae(actual: np.ndarray | pd.Series, predicted: np.ndarray | pd.Series) -> float:
    """Compute Mean Absolute Error (MAE) in percentage points."""
    a = np.asarray(actual, dtype=float)
    p = np.asarray(predicted, dtype=float)
    return float(np.mean(np.abs(a - p)))


def compute_relative_rmse(rmse_model: float, rmse_benchmark: float) -> float:
    """Compute Relative RMSE = RMSE(Model) / RMSE(Benchmark)."""
    if rmse_benchmark <= 0:
        raise ValueError("Benchmark RMSE must be strictly positive.")
    return float(rmse_model / rmse_benchmark)


def compute_rmse_improvement(rmse_model: float, rmse_benchmark: float) -> float:
    """Compute proportional RMSE reduction: 1 - RMSE(Model) / RMSE(Benchmark)."""
    return float(1.0 - compute_relative_rmse(rmse_model, rmse_benchmark))


def compute_directional_accuracy(
    actual: np.ndarray | pd.Series,
    predicted: np.ndarray | pd.Series,
    actual_prev: np.ndarray | pd.Series,
) -> float:
    """Compute directional hit rate relative to previous month's realized value.

    Actual direction:    D_t     = I(y_t     > y_{t-1})
    Predicted direction: D_hat_t = I(y_hat_t > y_{t-1})
    """
    a = np.asarray(actual, dtype=float)
    p = np.asarray(predicted, dtype=float)
    prev = np.asarray(actual_prev, dtype=float)
    actual_dir = (a > prev).astype(int)
    pred_dir = (p > prev).astype(int)
    return float(np.mean(actual_dir == pred_dir))


def summarize_scenario_metrics(
    storage_df: pd.DataFrame,
    actual_series: pd.Series,
    scenario: str,
    models: Iterable[str],
    benchmark: str = "ARMA",
) -> pd.DataFrame:
    """Build a summary table of RMSE, MAE, Relative RMSE, and DA for one scenario."""
    common_idx = storage_df.index.intersection(actual_series.index)
    y_true = actual_series.loc[common_idx].values
    y_prev = actual_series.shift(1).loc[common_idx].values

    rmse_rw = compute_rmse(y_true, storage_df.loc[common_idx, (scenario, "RW")].values)
    rmse_bench = compute_rmse(y_true, storage_df.loc[common_idx, (scenario, benchmark)].values)

    rows: list[Dict[str, object]] = []
    for mod in models:
        y_pred = storage_df.loc[common_idx, (scenario, mod)].values
        rmse = compute_rmse(y_true, y_pred)
        mae = compute_mae(y_true, y_pred)
        da = compute_directional_accuracy(y_true, y_pred, y_prev)
        rows.append(
            {
                "Model": mod,
                "RMSE": rmse,
                "MAE": mae,
                "RRMSE_vs_RW": compute_relative_rmse(rmse, rmse_rw),
                f"RRMSE_vs_{benchmark}": compute_relative_rmse(rmse, rmse_bench),
                f"Improvement_vs_{benchmark}": compute_rmse_improvement(rmse, rmse_bench),
                "Directional_Accuracy": da,
            }
        )
    return pd.DataFrame(rows).set_index("Model")
