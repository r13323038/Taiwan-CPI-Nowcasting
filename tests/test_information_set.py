"""Unit tests for intra-month information cutoffs and no-lookahead guarantees."""

import numpy as np
import pandas as pd

from cpi_nowcasting.features import calculate_yoy_scenarios


def test_no_lookahead_in_first_j_cutoff() -> None:
    """Altering prices after day J in month t must NOT affect the first_J YoY feature."""
    dates = pd.date_range("2023-01-01", "2024-03-31", freq="D")
    base_prices = pd.Series(100.0, index=dates, name="b_oil_1988").to_frame()

    perturbed = base_prices.copy()
    # Perturb prices on day 20+ of 2024-03 (well after first 5 calendar/working days)
    perturbed.loc["2024-03-20":"2024-03-31", "b_oil_1988"] = 999.0

    for mode in ("working", "calendar"):
        res_base = calculate_yoy_scenarios(base_prices, [5, None], mode=mode)
        res_pert = calculate_yoy_scenarios(perturbed, [5, None], mode=mode)
        assert np.isclose(
            res_base["first_5"].loc["2024-03-01", "b_oil_1988"],
            res_pert["first_5"].loc["2024-03-01", "b_oil_1988"],
            atol=1e-12,
        )
        # Full month MUST change when day 20+ is perturbed
        assert not np.isclose(
            res_base["full_month"].loc["2024-03-01", "b_oil_1988"],
            res_pert["full_month"].loc["2024-03-01", "b_oil_1988"],
        )


def test_working_vs_calendar_mode_difference() -> None:
    """Working mode skips NaNs to collect J observations; calendar slices first J calendar days."""
    dates = pd.date_range("2023-01-01", "2024-02-28", freq="D")
    df = pd.DataFrame({"wheat": 100.0}, index=dates)
    # Introduce NaN on days 1-2 of Feb 2024 and spike on day 6
    df.loc["2024-02-01":"2024-02-02", "wheat"] = np.nan
    df.loc["2024-02-06", "wheat"] = 200.0

    cal = calculate_yoy_scenarios(df, [5], mode="calendar")["first_5"]
    wrk = calculate_yoy_scenarios(df, [5], mode="working")["first_5"]

    # Calendar first 5 days (Feb 1-5) only sees 100.0 -> 0% YoY
    assert np.isclose(cal.loc["2024-02-01", "wheat"], 0.0, atol=1e-10)
    # Working first 5 valid obs (Feb 3-7) includes Feb 6 (200.0) -> mean=120 -> +20% YoY
    assert np.isclose(wrk.loc["2024-02-01", "wheat"], 20.0, atol=1e-10)


def test_reference_panel_uses_calendar_days_and_partial_final_month() -> None:
    from pathlib import Path

    from cpi_nowcasting.config import load_yaml_config

    configs = Path(__file__).resolve().parents[1] / "configs"
    sample = load_yaml_config(configs / "baseline.yaml")["sample"]
    cutoffs = load_yaml_config(configs / "scenarios.yaml")["information_cutoffs"]
    assert cutoffs["default_mode"] == "calendar"
    assert sample["futures_start"] == "1991-01-02"
    assert sample["futures_end"] == "2025-08-01"
    idx = pd.date_range("2024-08-01", sample["futures_end"], freq="D")
    panel = pd.DataFrame({"wheat": 100.0}, index=idx)
    panel.iloc[-1, 0] = 110.0
    signals = calculate_yoy_scenarios(panel, [5, None])
    for values in signals.values():
        assert np.isclose(values.loc["2025-08-01", "wheat"], 10.0)
