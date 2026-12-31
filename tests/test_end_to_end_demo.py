"""End-to-end smoke test using strictly synthetic demo data."""

from pathlib import Path

import pandas as pd

from cpi_nowcasting.config import load_yaml_config
from cpi_nowcasting.data_loader import load_daily_futures_folder
from cpi_nowcasting.evaluation import summarize_scenario_metrics
from cpi_nowcasting.features import apply_distributed_lags, calculate_yoy_scenarios
from cpi_nowcasting.nowcasting import MODELS_ORDER, run_expanding_window_experiment
from cpi_nowcasting.preprocessing import (
    build_master_cpi_yoy,
    combine_daily_panel,
    convert_usd_to_twd,
)
from data.sample.generate_synthetic_data import generate_synthetic_dataset


def test_end_to_end_synthetic_demo(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[1]
    cfg = load_yaml_config(repo_root / "configs/baseline.yaml")

    syn_dir = generate_synthetic_dataset(tmp_path / "syn", seed=42, start_year=2016, end_year=2022)
    df_cpi = pd.read_csv(syn_dir / "synthetic_cpi_levels.csv", index_col="date", parse_dates=True)
    master_df = build_master_cpi_yoy(df_cpi, start="2017-01-01", end="2022-12-01")

    raw_fut = load_daily_futures_folder(syn_dir / "goods", start="2016-01-01", end="2022-12-31")
    daily = combine_daily_panel(raw_fut, start="2016-01-01", end="2022-12-31")
    df_usd, df_twd = convert_usd_to_twd(daily)

    usd_yoy = apply_distributed_lags(calculate_yoy_scenarios(df_usd, [5, None], mode="working"))
    twd_yoy = apply_distributed_lags(calculate_yoy_scenarios(df_twd, [5, None], mode="working"))

    spec = cfg["pairings"]["without_housing"]
    fc_df, nc_df = run_expanding_window_experiment(
        master_df=master_df,
        cpi_weights=cfg["cpi_weights"],
        usd_scenarios=usd_yoy,
        twd_scenarios=twd_yoy,
        evaluation_months=4,
        fc_scenarios=["TWD_full_month"],
        nc_scenarios=["TWD_first_5"],
        fc_exog_agg=spec["forecast_exog_agg"],
        fc_pairings=spec["forecast_pairings"],
        nc_exog_agg=spec["nowcast_exog_agg"],
        nc_pairings=spec["nowcast_pairings"],
        max_lags=2,
        q_range=(0, 1),
        method="statespace",
        n_jobs=1,
    )

    assert fc_df.shape == (4, 6)
    assert nc_df.shape == (4, 6)
    assert not nc_df.isna().any().any()

    summary = summarize_scenario_metrics(
        nc_df, master_df["Overall_CPI"], scenario="TWD_first_5", models=MODELS_ORDER
    )
    assert list(summary.index) == MODELS_ORDER
    assert (summary["RMSE"] >= 0).all()
