"""Run Taiwan CPI Nowcasting experiment (Public Demo or Full Replication)."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import pandas as pd

from cpi_nowcasting.config import load_yaml_config
from cpi_nowcasting.data_loader import (
    MAIN_CPI_COL_MAP,
    SUB_CPI_COL_MAP,
    load_cpi_csv,
    load_daily_futures_folder,
)
from cpi_nowcasting.features import apply_distributed_lags, calculate_yoy_scenarios
from cpi_nowcasting.nowcasting import run_expanding_window_experiment
from cpi_nowcasting.preprocessing import (
    build_master_cpi_yoy,
    combine_daily_panel,
    convert_usd_to_twd,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Taiwan CPI Nowcasting experiment.")
    parser.add_argument("--mode", choices=["demo", "replication"], default="demo")
    parser.add_argument("--config", type=Path, default=Path("configs/baseline.yaml"))
    parser.add_argument("--scenarios-config", type=Path, default=Path("configs/scenarios.yaml"))
    parser.add_argument(
        "--spec",
        choices=["without_housing", "with_housing"],
        default="without_housing",
        help="Commodity-CPI pairing specification.",
    )
    parser.add_argument(
        "--cutoff-mode",
        choices=["working", "calendar"],
        default=None,
        help="Intra-month cutoff convention.",
    )
    parser.add_argument("--data-dir", type=Path, default=None, help="Override input data directory.")
    parser.add_argument("--output-dir", type=Path, default=None, help="Override output directory.")
    parser.add_argument("--eval-months", type=int, default=None, help="Override P (evaluation months).")
    parser.add_argument("--n-jobs", type=int, default=1, help="Number of parallel workers.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    base_cfg = load_yaml_config(args.config)
    sc_cfg = load_yaml_config(args.scenarios_config)

    if args.mode == "demo":
        data_dir = args.data_dir or Path("data/sample/synthetic_data")
        if not (data_dir / "synthetic_cpi_levels.csv").exists():
            from cpi_nowcasting.synthetic import generate_synthetic_dataset

            generate_synthetic_dataset(data_dir)
        out_dir = args.output_dir or Path("results/demo")
        out_dir.mkdir(parents=True, exist_ok=True)

        df_cpi_levels = pd.read_csv(data_dir / "synthetic_cpi_levels.csv", index_col="date", parse_dates=True)
        master_df = build_master_cpi_yoy(df_cpi_levels, start="2011-01-01", end="2024-12-01")
        raw_futures = load_daily_futures_folder(data_dir / "goods", start="2010-01-01", end="2024-12-31")
        daily_panel = combine_daily_panel(raw_futures, start="2010-01-01", end="2024-12-31")
        eval_months = args.eval_months or 12
        nc_scenarios = ["TWD_first_5", "TWD_full_month"]
        fc_scenarios = ["TWD_full_month"]
    else:
        data_dir = args.data_dir or Path("data/raw")
        out_dir = args.output_dir or Path("results/tables")
        out_dir.mkdir(parents=True, exist_ok=True)

        df_main = load_cpi_csv(data_dir / "cpi_from1985.csv", MAIN_CPI_COL_MAP, header=2, encoding="utf-8")
        sub_path = data_dir / "cpi_subset.csv"
        df_sub = (
            load_cpi_csv(sub_path, SUB_CPI_COL_MAP, header=2, encoding="cp950")
            if sub_path.exists()
            else None
        )
        master_df = build_master_cpi_yoy(
            df_main,
            df_sub,
            start=base_cfg["sample"]["cpi_start"],
            end=base_cfg["sample"]["cpi_end"],
        )
        raw_futures = load_daily_futures_folder(
            data_dir / "goods",
            start=base_cfg["sample"]["futures_start"],
            end=base_cfg["sample"]["futures_end"],
        )
        daily_panel = combine_daily_panel(
            raw_futures,
            start=base_cfg["sample"]["futures_start"],
            end=base_cfg["sample"]["futures_end"],
        )
        eval_months = args.eval_months or int(base_cfg["sample"]["evaluation_months"])
        nc_scenarios = list(sc_cfg["nowcast_scenarios"])
        fc_scenarios = list(sc_cfg["forecast_scenarios"])

    df_usd, df_twd = convert_usd_to_twd(daily_panel)
    cutoff_mode = args.cutoff_mode or sc_cfg["information_cutoffs"]["default_mode"]
    cutoffs = sc_cfg["information_cutoffs"]["days"]
    usd_yoy = apply_distributed_lags(calculate_yoy_scenarios(df_usd, cutoffs, mode=cutoff_mode))
    twd_yoy = apply_distributed_lags(calculate_yoy_scenarios(df_twd, cutoffs, mode=cutoff_mode))

    spec_cfg = base_cfg["pairings"][args.spec]
    fc_df, nc_df = run_expanding_window_experiment(
        master_df=master_df,
        cpi_weights=base_cfg["cpi_weights"],
        usd_scenarios=usd_yoy,
        twd_scenarios=twd_yoy,
        evaluation_months=eval_months,
        fc_scenarios=fc_scenarios,
        nc_scenarios=nc_scenarios,
        fc_exog_agg=spec_cfg["forecast_exog_agg"],
        fc_pairings=spec_cfg["forecast_pairings"],
        nc_exog_agg=spec_cfg["nowcast_exog_agg"],
        nc_pairings=spec_cfg["nowcast_pairings"],
        max_lags=int(base_cfg["models"]["max_lags"]),
        q_range=tuple(base_cfg["models"]["q_range"]),
        method=str(base_cfg["models"]["method"]),
        n_jobs=args.n_jobs,
    )

    fc_df.to_csv(out_dir / f"forecast_{args.mode}_{args.spec}_{eval_months}m.csv")
    nc_df.to_csv(out_dir / f"nowcast_{args.mode}_{args.spec}_{eval_months}m.csv")
    master_df[["Overall_CPI"]].to_csv(out_dir / f"actual_cpi_{args.mode}.csv")
    logger.info("Saved experiment outputs to %s", out_dir)


if __name__ == "__main__":
    main()
