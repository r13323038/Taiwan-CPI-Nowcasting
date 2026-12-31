"""Disaggregated CPI weighting and aggregation utilities."""

from __future__ import annotations

from typing import Mapping

import numpy as np


def validate_cpi_weights(weights: Mapping[str, float], tol: float = 1e-4) -> None:
    """Validate that CPI component weights are non-negative and sum to 1."""
    if not weights:
        raise ValueError("CPI weights dictionary cannot be empty.")
    values = np.array(list(weights.values()), dtype=float)
    if np.any(values < 0):
        raise ValueError("CPI weights must be non-negative.")
    total = float(np.sum(values))
    if not np.isclose(total, 1.0, atol=tol):
        raise ValueError(f"CPI weights must sum to 1.0 (got {total:.6f}).")


def aggregate_component_forecasts(
    component_preds: Mapping[str, float],
    weights: Mapping[str, float],
) -> float:
    """Compute weighted linear combination of component-level CPI YoY forecasts.

    Formula:
        pi_hat_t = sum_{k=1}^{K} w_k * pi_hat_{k,t}
    """
    validate_cpi_weights(weights)
    missing = [k for k in weights if k not in component_preds]
    if missing:
        raise KeyError(f"Missing component forecasts for: {missing}")
    return float(sum(component_preds[k] * weights[k] for k in weights))
