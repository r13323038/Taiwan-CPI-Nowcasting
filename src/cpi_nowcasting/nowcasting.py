"""Expanding-window recursive forecasting (h=1) and nowcasting (h=0) engine."""

from __future__ import annotations

import logging
from typing import Dict, List, Mapping, Sequence, Tuple

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from .disaggregation import aggregate_component_forecasts, validate_cpi_weights
from .models import (
    build_candidate_orders,
    forecast_ar,
    forecast_arma,
    forecast_armax,
    forecast_rw,
)

logger = logging.getLogger(__name__)

MODELS_ORDER: List[str] = [
    "RW",
    "AR",
    "ARMA",
    "ARMAX",
    "Disaggregated-ARMA",
    "Disaggregated-ARMAX",
]


def _run_single_month(
    step_idx: int,
    initial_window: int,
    master_df: pd.DataFrame,
    cpi_weights: Mapping[str, float],
    usd_scenarios: Mapping[str, pd.DataFrame],
    twd_scenarios: Mapping[str, pd.DataFrame],
    fc_scenarios: Sequence[str],
    nc_scenarios: Sequence[str],
    fc_exog_agg: Sequence[str],
    fc_pairings: Mapping[str, Sequence[str]],
    nc_exog_agg: Sequence[str],
    nc_pairings: Mapping[str, Sequence[str]],
    max_lags: int = 6,
    q_range: Sequence[int] = (0, 1),
    method: str = "statespace",
) -> Tuple[pd.Timestamp, Dict[Tuple[str, str], float], Dict[Tuple[str, str], float]]:
    """Run all 6 models for a single expanding-window evaluation month."""
    current_idx = initial_window + step_idx
    target_date = master_df.index[current_idx]
    sub_items = list(cpi_weights.keys())
    orders = build_candidate_orders(max_lags=max_lags, q_range=q_range)

    # Strict expanding-window information set: CPI up to t-1
    y_train_overall = master_df["Overall_CPI"].iloc[:current_idx]
    rw_val = forecast_rw(y_train_overall)
    ar_val = forecast_ar(y_train_overall, max_lags=max_lags)
    arma_val, _, _ = forecast_arma(y_train_overall, orders=orders, method=method)

    # Disaggregated-ARMA (Model 5)
    sub_preds_arma: Dict[str, float] = {}
    for item in sub_items:
        y_sub_train = master_df[item].iloc[:current_idx]
        pred_sub, _, _ = forecast_arma(y_sub_train, orders=orders, method=method)
        sub_preds_arma[item] = pred_sub
    d_arma_val = aggregate_component_forecasts(sub_preds_arma, cpi_weights)

    def _eval_exog_track(
        scenarios: Sequence[str],
        exog_agg_cols: Sequence[str],
        pairings: Mapping[str, Sequence[str]],
    ) -> Dict[Tuple[str, str], float]:
        track_res: Dict[Tuple[str, str], float] = {}
        for scenario in scenarios:
            curr, tp = scenario.split("_", 1)
            x_source = usd_scenarios[tp] if curr == "USD" else twd_scenarios[tp]

            x_train_agg = x_source[list(exog_agg_cols)].loc[y_train_overall.index]
            x_next_agg = x_source[list(exog_agg_cols)].loc[[target_date]]
            armax_val, _, _ = forecast_armax(
                y_train_overall,
                x_train_agg,
                x_next_agg,
                fallback_value=arma_val,
                orders=orders,
                method=method,
            )

            sub_preds_armax: Dict[str, float] = {}
            for item in sub_items:
                if item in pairings:
                    y_sub_train = master_df[item].iloc[:current_idx]
                    cols = list(pairings[item])
                    x_train_sub = x_source[cols].loc[y_sub_train.index]
                    x_next_sub = x_source[cols].loc[[target_date]]
                    pred_sub, _, _ = forecast_armax(
                        y_sub_train,
                        x_train_sub,
                        x_next_sub,
                        fallback_value=sub_preds_arma[item],
                        orders=orders,
                        method=method,
                    )
                    sub_preds_armax[item] = pred_sub
                else:
                    sub_preds_armax[item] = sub_preds_arma[item]
            d_armax_val = aggregate_component_forecasts(sub_preds_armax, cpi_weights)

            track_res[(scenario, "RW")] = rw_val
            track_res[(scenario, "AR")] = ar_val
            track_res[(scenario, "ARMA")] = arma_val
            track_res[(scenario, "ARMAX")] = armax_val
            track_res[(scenario, "Disaggregated-ARMA")] = d_arma_val
            track_res[(scenario, "Disaggregated-ARMAX")] = d_armax_val
        return track_res

    res_fc = _eval_exog_track(fc_scenarios, fc_exog_agg, fc_pairings)
    res_nc = _eval_exog_track(nc_scenarios, nc_exog_agg, nc_pairings)
    return target_date, res_fc, res_nc


def run_expanding_window_experiment(
    master_df: pd.DataFrame,
    cpi_weights: Mapping[str, float],
    usd_scenarios: Mapping[str, pd.DataFrame],
    twd_scenarios: Mapping[str, pd.DataFrame],
    evaluation_months: int,
    fc_scenarios: Sequence[str],
    nc_scenarios: Sequence[str],
    fc_exog_agg: Sequence[str],
    fc_pairings: Mapping[str, Sequence[str]],
    nc_exog_agg: Sequence[str],
    nc_pairings: Mapping[str, Sequence[str]],
    max_lags: int = 6,
    q_range: Sequence[int] = (0, 1),
    method: str = "statespace",
    n_jobs: int = 1,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Run expanding-window recursive forecasting (h=1) and nowcasting (h=0)."""
    validate_cpi_weights(cpi_weights)
    total_obs = len(master_df)
    initial_window = total_obs - evaluation_months
    if initial_window <= max_lags + 12:
        raise ValueError(
            f"Initial window R={initial_window} is too small for max_lags={max_lags}."
        )

    forecast_index = master_df.index[-evaluation_months:]
    fc_storage = pd.DataFrame(
        np.nan,
        index=forecast_index,
        columns=pd.MultiIndex.from_product([fc_scenarios, MODELS_ORDER]),
    )
    nc_storage = pd.DataFrame(
        np.nan,
        index=forecast_index,
        columns=pd.MultiIndex.from_product([nc_scenarios, MODELS_ORDER]),
    )

    logger.info(
        "Running expanding-window evaluation: T=%d, R=%d, P=%d, n_jobs=%d",
        total_obs,
        initial_window,
        evaluation_months,
        n_jobs,
    )

    outputs = Parallel(n_jobs=n_jobs)(
        delayed(_run_single_month)(
            step_idx=i,
            initial_window=initial_window,
            master_df=master_df,
            cpi_weights=cpi_weights,
            usd_scenarios=usd_scenarios,
            twd_scenarios=twd_scenarios,
            fc_scenarios=fc_scenarios,
            nc_scenarios=nc_scenarios,
            fc_exog_agg=fc_exog_agg,
            fc_pairings=fc_pairings,
            nc_exog_agg=nc_exog_agg,
            nc_pairings=nc_pairings,
            max_lags=max_lags,
            q_range=q_range,
            method=method,
        )
        for i in range(evaluation_months)
    )

    for target_date, res_fc, res_nc in outputs:
        for col_tuple, val in res_fc.items():
            fc_storage.loc[target_date, col_tuple] = val
        for col_tuple, val in res_nc.items():
            nc_storage.loc[target_date, col_tuple] = val

    return fc_storage, nc_storage
