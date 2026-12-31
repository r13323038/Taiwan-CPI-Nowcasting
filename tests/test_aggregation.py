"""Unit tests for disaggregated CPI weighting and linear aggregation."""

import numpy as np

from cpi_nowcasting.disaggregation import aggregate_component_forecasts, validate_cpi_weights


def test_aggregate_component_forecasts() -> None:
    weights = {"Food": 0.3, "Housing": 0.5, "Other": 0.2}
    preds = {"Food": 4.0, "Housing": 2.0, "Other": 1.0}
    expected = 0.3 * 4.0 + 0.5 * 2.0 + 0.2 * 1.0
    assert np.isclose(aggregate_component_forecasts(preds, weights), expected)


def test_validate_cpi_weights_rejects_bad_sum() -> None:
    try:
        validate_cpi_weights({"Food": 0.5, "Housing": 0.4})
        assert False, "Expected ValueError for weights not summing to 1.0"
    except ValueError as exc:
        assert "sum to 1.0" in str(exc)


def test_validate_cpi_weights_rejects_negative() -> None:
    try:
        validate_cpi_weights({"Food": 1.2, "Housing": -0.2})
        assert False, "Expected ValueError for negative weights"
    except ValueError as exc:
        assert "non-negative" in str(exc)
