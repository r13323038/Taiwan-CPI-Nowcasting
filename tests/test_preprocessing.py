"""Unit tests for CPI date parsing, YoY transformation, and FX conversion."""

import numpy as np
import pandas as pd

from cpi_nowcasting.data_loader import parse_roc_month
from cpi_nowcasting.preprocessing import compute_yoy_pct, convert_usd_to_twd


def test_parse_roc_month() -> None:
    assert parse_roc_month("80年1月") == pd.Timestamp("1991-01-01")
    assert parse_roc_month("114年8月") == pd.Timestamp("2025-08-01")
    assert pd.isna(parse_roc_month("114年平均"))


def test_compute_yoy_pct() -> None:
    idx = pd.date_range("2020-01-01", periods=13, freq="MS")
    df = pd.DataFrame({"Overall_CPI": [100.0] * 12 + [102.5]}, index=idx)
    yoy = compute_yoy_pct(df)
    assert pd.isna(yoy.iloc[0, 0])
    assert np.isclose(yoy.iloc[12, 0], 2.5, atol=1e-10)


def test_convert_usd_to_twd_direction() -> None:
    idx = pd.date_range("2024-01-01", periods=3, freq="D")
    daily = pd.DataFrame(
        {
            "USD_TWD": [30.0, np.nan, 31.0],
            "b_oil_1988": [80.0, 80.0, 80.0],
        },
        index=idx,
    )
    df_usd, df_twd = convert_usd_to_twd(daily)
    assert "USD_TWD" not in df_usd.columns
    assert df_twd is not None
    # P_TWD = P_USD * USD_TWD (forward-filled FX on day 2)
    assert np.isclose(df_twd.loc["2024-01-01", "b_oil_1988"], 2400.0)
    assert np.isclose(df_twd.loc["2024-01-02", "b_oil_1988"], 2400.0)
    assert np.isclose(df_twd.loc["2024-01-03", "b_oil_1988"], 2480.0)
