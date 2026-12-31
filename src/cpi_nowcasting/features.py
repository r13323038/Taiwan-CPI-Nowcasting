"""High-frequency feature construction and information-cutoff aggregation."""

from __future__ import annotations

import logging
from typing import Dict, Iterable, List, Optional

import pandas as pd

logger = logging.getLogger(__name__)


def calculate_yoy_scenarios(
    daily_df: pd.DataFrame,
    n_days_list: Iterable[Optional[int]],
    mode: str = "calendar",
) -> Dict[str, pd.DataFrame]:
    """Aggregate daily prices into partial-month averages and compute YoY changes.

    Parameters
    ----------
    daily_df:
        Daily price panel indexed by DatetimeIndex.
    n_days_list:
        List of cutoff horizons J (e.g., [5, 10, 15, 20, 25, None]).
        ``None`` denotes the full-month average.
    mode:
        - ``"working"``: first J non-missing trading-day observations in month t.
        - ``"calendar"``: first J calendar days in month t (skipping NaN in mean).

    Returns
    -------
    dict[str, pd.DataFrame]
        Mapping from scenario label (e.g., 'first_5', 'full_month') to monthly YoY DataFrames.
    """
    if mode not in ("working", "calendar"):
        raise ValueError("mode must be 'working' or 'calendar'")

    results: Dict[str, pd.DataFrame] = {}
    last_price_prev_month = daily_df.resample("MS").last().shift(1)

    for n in n_days_list:
        label = "full_month" if n is None else f"first_{n}"

        def _agg(group: pd.DataFrame, cutoff: Optional[int] = n) -> pd.Series:
            if cutoff is None:
                return group.mean()
            if mode == "calendar":
                return group.iloc[:cutoff].mean()
            return group.apply(lambda col: col.dropna().iloc[:cutoff].mean())

        monthly_avg = daily_df.resample("MS").apply(_agg)
        if monthly_avg.isna().any().any():
            logger.debug("Scenario '%s' (%s) had missing cells; applying LOCF.", label, mode)
        monthly_avg = monthly_avg.fillna(last_price_prev_month).ffill()
        results[label] = (monthly_avg.pct_change(12) * 100.0).dropna(how="all")

    return results


def apply_distributed_lags(
    scenario_dict: Dict[str, pd.DataFrame],
    columns: Optional[List[str]] = None,
    max_lag: int = 3,
) -> Dict[str, pd.DataFrame]:
    """Add monthly distributed lags (lag 1 .. max_lag) to each scenario DataFrame."""
    processed: Dict[str, pd.DataFrame] = {}
    for key, df in scenario_dict.items():
        df_lagged = df.copy()
        target_cols = columns if columns is not None else list(df_lagged.columns)
        for col in target_cols:
            if col in df_lagged.columns:
                for lag in range(1, max_lag + 1):
                    df_lagged[f"{col}_lag{lag}"] = df_lagged[col].shift(lag)
        processed[key] = df_lagged
    return processed
