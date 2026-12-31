"""Unit tests for Pesaran-Timmermann, Diebold-Mariano, and Clark-West tests."""

import numpy as np

from cpi_nowcasting.statistical_tests import (
    clark_west_hac,
    diebold_mariano_hac,
    directional_dm_hac,
    pesaran_timmermann_test,
)


def test_pt_test_perfect_directional_forecast() -> None:
    y_prev = np.zeros(60)
    y_true = np.array([1.0, -1.0] * 30)
    y_pred = np.array([0.8, -0.8] * 30)
    da, stat, pval = pesaran_timmermann_test(y_true, y_pred, y_prev, alternative="two-sided")
    assert np.isclose(da, 1.0)
    assert stat > 5.0
    assert pval < 1e-6


def test_pt_test_degenerate_constant_prediction() -> None:
    y_prev = np.zeros(40)
    y_true = np.array([1.0, -1.0] * 20)
    y_pred = np.ones(40)  # Always predicts Up -> p_x = 1 -> zero variance
    da, stat, pval = pesaran_timmermann_test(y_true, y_pred, y_prev)
    assert np.isclose(da, 0.5)
    assert stat == 0.0
    assert pval == 1.0


def test_dm_and_cw_hac_tests() -> None:
    rng = np.random.default_rng(123)
    y_true = rng.normal(2.0, 1.0, size=60)
    pred_bad = y_true + rng.normal(0.0, 0.8, size=60)
    pred_good = y_true + rng.normal(0.0, 0.2, size=60)

    dm_stat, dm_p = diebold_mariano_hac(y_true, pred_bad, pred_good)
    assert dm_stat > 2.0
    assert dm_p < 0.05

    cw_stat, cw_p = clark_west_hac(y_true, pred_bad, pred_good)
    assert cw_stat > 2.0
    assert cw_p < 0.05

    y_prev = np.zeros(60)
    _, ddm_p = directional_dm_hac(y_true, pred_bad, pred_good, y_prev)
    assert 0.0 <= ddm_p <= 1.0
