"""Statistical tests for forecast accuracy and directional predictability."""

from __future__ import annotations

from typing import Optional, Tuple

import numpy as np
import statsmodels.api as sm
from scipy import stats


def pesaran_timmermann_test(
    actual: np.ndarray,
    forecast: np.ndarray,
    actual_prev: np.ndarray,
    alternative: str = "two-sided",
    include_finite_sample_term: bool = False,
) -> Tuple[float, float, float]:
    """Pesaran and Timmermann (1992) nonparametric test of directional predictability.

    Tests the null hypothesis H0 that predicted direction D_hat_t = I(y_hat_t > y_{t-1})
    and realized direction D_t = I(y_t > y_{t-1}) are independently distributed.

    Parameters
    ----------
    actual:
        Realized values y_t.
    forecast:
        Predicted values y_hat_t.
    actual_prev:
        Previous-period realized values y_{t-1} used as the directional reference.
    alternative:
        ``"two-sided"`` (matches thesis reference notebook) or ``"greater"`` (one-sided).
    include_finite_sample_term:
        If True, includes the O(n^-2) term 4*p_y*p_x*(1-p_y)*(1-p_x)/n^2 in var(P*).
        Default False reproduces the reference notebook implementation.

    Returns
    -------
    tuple[float, float, float]
        (directional_accuracy, pt_statistic, p_value)
    """
    a = np.asarray(actual, dtype=float)
    f = np.asarray(forecast, dtype=float)
    prev = np.asarray(actual_prev, dtype=float)

    y = (a > prev).astype(float)
    x = (f > prev).astype(float)
    n = len(y)
    if n == 0:
        raise ValueError("Input arrays must be non-empty.")

    p_hat = float(np.mean(x == y))
    p_y = float(np.mean(y))
    p_x = float(np.mean(x))

    p_star = p_y * p_x + (1.0 - p_y) * (1.0 - p_x)
    var_p_hat = (p_star * (1.0 - p_star)) / n
    var_p_star = (
        ((2.0 * p_x - 1.0) ** 2) * p_y * (1.0 - p_y) / n
        + ((2.0 * p_y - 1.0) ** 2) * p_x * (1.0 - p_x) / n
    )
    if include_finite_sample_term:
        var_p_star += 4.0 * p_y * p_x * (1.0 - p_y) * (1.0 - p_x) / (n**2)

    var_diff = var_p_hat - var_p_star
    if var_diff <= 0.0 or np.isnan(var_diff):
        return p_hat, 0.0, 1.0

    pt_stat = float((p_hat - p_star) / np.sqrt(var_diff))
    if alternative == "two-sided":
        p_val = float(2.0 * (1.0 - stats.norm.cdf(abs(pt_stat))))
    elif alternative == "greater":
        p_val = float(1.0 - stats.norm.cdf(pt_stat))
    else:
        raise ValueError("alternative must be 'two-sided' or 'greater'")

    return p_hat, pt_stat, p_val


def diebold_mariano_hac(
    actual: np.ndarray,
    pred1: np.ndarray,
    pred2: np.ndarray,
    power: int = 2,
    maxlags: Optional[int] = None,
) -> Tuple[float, float]:
    """Diebold-Mariano (1995) test with Newey-West HAC variance for non-nested models."""
    a = np.asarray(actual, dtype=float)
    p1 = np.asarray(pred1, dtype=float)
    p2 = np.asarray(pred2, dtype=float)

    d = np.abs(a - p1) ** power - np.abs(a - p2) ** power
    if np.allclose(d, 0.0):
        return 0.0, 1.0

    lags = int(np.floor(4 * (len(d) / 100.0) ** (2.0 / 9.0))) if maxlags is None else maxlags
    res = sm.OLS(d, np.ones(len(d))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(res.tvalues[0]), float(res.pvalues[0])


def clark_west_hac(
    actual: np.ndarray,
    pred_base: np.ndarray,
    pred_large: np.ndarray,
    maxlags: Optional[int] = None,
) -> Tuple[float, float]:
    """Clark-West (2007) one-sided MSPE-adjusted test with HAC variance for nested models."""
    a = np.asarray(actual, dtype=float)
    pb = np.asarray(pred_base, dtype=float)
    pl = np.asarray(pred_large, dtype=float)

    e1 = a - pb
    e2 = a - pl
    adj = (pb - pl) ** 2
    f_series = e1**2 - (e2**2 - adj)

    if np.allclose(f_series, 0.0):
        return 0.0, 1.0

    lags = (
        int(np.floor(4 * (len(f_series) / 100.0) ** (2.0 / 9.0)))
        if maxlags is None
        else maxlags
    )
    res = sm.OLS(f_series, np.ones(len(f_series))).fit(
        cov_type="HAC", cov_kwds={"maxlags": lags}
    )
    cw_stat = float(res.tvalues[0])
    p_val = float(1.0 - stats.norm.cdf(cw_stat))
    return cw_stat, p_val


def directional_dm_hac(
    actual: np.ndarray,
    pred_bench: np.ndarray,
    pred_target: np.ndarray,
    actual_prev: np.ndarray,
    maxlags: Optional[int] = None,
) -> Tuple[float, float]:
    """HAC-adjusted Diebold-Mariano test comparing directional hit rates of two models."""
    a = np.asarray(actual, dtype=float)
    pb = np.asarray(pred_bench, dtype=float)
    pt = np.asarray(pred_target, dtype=float)
    prev = np.asarray(actual_prev, dtype=float)

    y = (a > prev).astype(float)
    hit_bench = ((pb > prev).astype(float) == y).astype(float)
    hit_target = ((pt > prev).astype(float) == y).astype(float)
    d = hit_target - hit_bench

    if np.allclose(d, 0.0):
        return 0.0, 1.0

    lags = int(np.floor(4 * (len(d) / 100.0) ** (2.0 / 9.0))) if maxlags is None else maxlags
    res = sm.OLS(d, np.ones(len(d))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(res.tvalues[0]), float(res.pvalues[0])
