"""Preprocessing utilities for CPI YoY transformation and FX conversion."""

from __future__ import annotations

import logging
from typing import Dict, Optional, Tuple

import pandas as pd

logger = logging.getLogger(__name__)


def compute_yoy_pct(df_levels: pd.DataFrame, periods: int = 12) -> pd.DataFrame:
    """Compute year-over-year percentage change (in percentage points)."""
    return df_levels.pct_change(periods=periods) * 100.0


def build_master_cpi_yoy(
    df_main_levels: pd.DataFrame,
    df_sub_levels: Optional[pd.DataFrame] = None,
    start: str = "1992-01-01",
    end: str = "2025-08-01",
) -> pd.DataFrame:
    """Transform CPI index levels to YoY inflation rates and slice to sample window."""
    df_main_yoy = compute_yoy_pct(df_main_levels, periods=12)
    if df_sub_levels is not None:
        df_sub_yoy = compute_yoy_pct(df_sub_levels, periods=12)
        master = pd.concat([df_main_yoy, df_sub_yoy], axis=1, join="inner")
    else:
        master = df_main_yoy.copy()

    master = master.loc[start:end]
    logger.info("Built master CPI YoY DataFrame with shape %s", master.shape)
    return master


def combine_daily_panel(
    data_dict: Dict[str, pd.DataFrame],
    start: str = "1991-01-01",
    end: str = "2025-09-01",
) -> pd.DataFrame:
    """Combine individual daily close Series onto a continuous calendar-day index."""
    if not data_dict:
        return pd.DataFrame()
    big_df = pd.concat({name: df["close"] for name, df in data_dict.items()}, axis=1)
    idx = pd.date_range(start=start, end=end, freq="D")
    return big_df.reindex(idx).rename_axis("date")


def convert_usd_to_twd(
    daily_df: pd.DataFrame,
    fx_col: str = "USD_TWD",
) -> Tuple[pd.DataFrame, Optional[pd.DataFrame]]:
    """Separate USD commodity prices and convert to TWD using forward-filled USD/TWD FX.

    Convention: USD_TWD is quoted as TWD per 1 USD, so P_TWD = P_USD * USD_TWD.
    """
    if fx_col not in daily_df.columns:
        logger.warning("FX column '%s' not found; returning USD panel only.", fx_col)
        return daily_df.copy(), None

    fx_rate = daily_df[fx_col].ffill()
    df_usd = daily_df.drop(columns=[fx_col])
    df_twd = df_usd.multiply(fx_rate, axis=0)
    return df_usd, df_twd
