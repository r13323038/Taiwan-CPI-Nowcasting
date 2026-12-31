"""Evaluate forecast/nowcast CSV outputs and compute statistical tests."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from cpi_nowcasting.evaluation import summarize_scenario_metrics
from cpi_nowcasting.nowcasting import MODELS_ORDER
from cpi_nowcasting.statistical_tests import clark_west_hac, pesaran_timmermann_test


def evaluate_predictions(
    pred_csv: Path,
    actual_csv: Path,
    scenario: str = "TWD_first_5",
    output_csv: Path | None = None,
) -> pd.DataFrame:
    """Compute RMSE, MAE, RRMSE, Directional Accuracy, PT Test, and CW Test."""
    pred_df = pd.read_csv(pred_csv, header=[0, 1], index_col=0)
    pred_df.index = pd.to_datetime(pred_df.index)

    actual_df = pd.read_csv(actual_csv, index_col=0)
    actual_df.index = pd.to_datetime(actual_df.index)
    actual_series = actual_df["Overall_CPI"]

    summary = summarize_scenario_metrics(
        pred_df, actual_series, scenario=scenario, models=MODELS_ORDER, benchmark="ARMA"
    )

    common_idx = pred_df.index.intersection(actual_series.index)
    y_true = actual_series.loc[common_idx].values
    y_prev = actual_series.shift(1).loc[common_idx].values
    y_arma = pred_df.loc[common_idx, (scenario, "ARMA")].values
    y_darma = pred_df.loc[common_idx, (scenario, "Disaggregated-ARMA")].values

    pt_stats, pt_pvals, cw_pvals = [], [], []
    for mod in summary.index:
        y_pred = pred_df.loc[common_idx, (scenario, mod)].values
        _, pt_s, pt_p = pesaran_timmermann_test(y_true, y_pred, y_prev, alternative="two-sided")
        pt_stats.append(pt_s)
        pt_pvals.append(pt_p)

        if mod == "ARMAX":
            _, cw_p = clark_west_hac(y_true, y_arma, y_pred)
        elif mod == "Disaggregated-ARMAX":
            _, cw_p = clark_west_hac(y_true, y_darma, y_pred)
        else:
            cw_p = float("nan")
        cw_pvals.append(cw_p)

    summary["PT_Statistic"] = pt_stats
    summary["PT_p_value"] = pt_pvals
    summary["CW_p_value_vs_nested"] = cw_pvals

    if output_csv is not None:
        output_csv.parent.mkdir(parents=True, exist_ok=True)
        summary.to_csv(output_csv)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate nowcasting predictions.")
    parser.add_argument("--pred-csv", type=Path, required=True)
    parser.add_argument("--actual-csv", type=Path, required=True)
    parser.add_argument("--scenario", type=str, default="TWD_first_5")
    parser.add_argument("--output-csv", type=Path, default=None)
    args = parser.parse_args()

    summary = evaluate_predictions(args.pred_csv, args.actual_csv, args.scenario, args.output_csv)
    print(summary.to_string(float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
