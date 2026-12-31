"""Econometric time-series models (RW, AR, ARMA, ARMAX) with BIC order selection."""

from __future__ import annotations

import itertools
import logging
import warnings
from typing import List, Optional, Sequence, Tuple

import pandas as pd
from statsmodels.tsa.ar_model import AutoReg, ar_select_order
from statsmodels.tsa.arima.model import ARIMA

logger = logging.getLogger(__name__)


def build_candidate_orders(
    max_lags: int = 6,
    q_range: Sequence[int] = (0, 1),
) -> List[Tuple[int, int, int]]:
    """Generate candidate (p, 0, q) orders for ARMA/ARMAX BIC selection."""
    return list(itertools.product(range(1, max_lags + 1), [0], q_range))


def find_best_order_bic(
    y: pd.Series,
    exog: Optional[pd.DataFrame] = None,
    orders: Optional[Sequence[Tuple[int, int, int]]] = None,
    method: str = "statespace",
) -> Tuple[int, int, int]:
    """Select the (p, 0, q) order minimizing BIC via state-space ARIMA estimation."""
    candidate_orders = list(orders) if orders is not None else build_candidate_orders()
    best_bic = float("inf")
    best_order: Tuple[int, int, int] = (1, 0, 0)

    if exog is not None:
        combined = pd.concat([y, exog], axis=1).dropna()
        y_clean = combined.iloc[:, 0]
        exog_clean: Optional[pd.DataFrame] = combined.iloc[:, 1:]
    else:
        y_clean = y.dropna()
        exog_clean = None

    for order in candidate_orders:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fitted = ARIMA(y_clean, order=order, exog=exog_clean).fit(
                    method=method, low_memory=True
                )
            if fitted.bic < best_bic:
                best_bic = float(fitted.bic)
                best_order = order
        except Exception as exc:
            logger.debug("Order %s failed during BIC search: %s", order, exc)
            continue

    return best_order


def forecast_rw(y_train: pd.Series) -> float:
    """Random Walk (no-change) 1-step-ahead forecast: y_hat_t = y_{t-1}."""
    return float(y_train.iloc[-1])


def forecast_ar(y_train: pd.Series, max_lags: int = 6) -> float:
    """BIC-selected AutoReg (AR) 1-step-ahead forecast."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        selection = ar_select_order(y_train, maxlag=max_lags, ic="bic", glob=True)
        fitted = AutoReg(y_train, lags=selection.ar_lags).fit()
        return float(fitted.forecast(steps=1).iloc[0])


def forecast_arma(
    y_train: pd.Series,
    orders: Optional[Sequence[Tuple[int, int, int]]] = None,
    method: str = "statespace",
) -> Tuple[float, Tuple[int, int, int], bool]:
    """BIC-selected ARMA 1-step-ahead forecast.

    Returns (prediction, selected_order, converged).
    """
    best_order = find_best_order_bic(y_train, exog=None, orders=orders, method=method)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fitted = ARIMA(y_train, order=best_order).fit(method=method)
        converged = bool(getattr(fitted, "mle_retvals", {}).get("converged", True))
        return float(fitted.forecast(steps=1).iloc[0]), best_order, converged
    except Exception as exc:
        logger.warning("ARMA%s failed (%s); falling back to RW.", best_order, exc)
        return float(y_train.iloc[-1]), best_order, False


def forecast_armax(
    y_train: pd.Series,
    x_train: pd.DataFrame,
    x_next: pd.DataFrame,
    fallback_value: float,
    orders: Optional[Sequence[Tuple[int, int, int]]] = None,
    method: str = "statespace",
) -> Tuple[float, Tuple[int, int, int], bool]:
    """BIC-selected ARMAX 1-step-ahead forecast given exogenous regressors."""
    combined = pd.concat([y_train, x_train], axis=1).dropna()
    y_clean = combined.iloc[:, 0]
    x_clean = combined.iloc[:, 1:]

    best_order = find_best_order_bic(y_clean, exog=x_clean, orders=orders, method=method)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fitted = ARIMA(y_clean, order=best_order, exog=x_clean).fit(method=method)
            pred = float(fitted.get_forecast(steps=1, exog=x_next).predicted_mean.iloc[0])
        converged = bool(getattr(fitted, "mle_retvals", {}).get("converged", True))
        return pred, best_order, converged
    except Exception as exc:
        logger.warning("ARMAX%s failed (%s); using fallback.", best_order, exc)
        return float(fallback_value), best_order, False
