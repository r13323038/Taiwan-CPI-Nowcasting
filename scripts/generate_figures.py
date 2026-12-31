"""Generate publication-quality figures from evaluated nowcasting results."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Render files without a GUI.
import pandas as pd

from cpi_nowcasting.evaluation import compute_rmse
from cpi_nowcasting.nowcasting import MODELS_ORDER
from cpi_nowcasting.visualization import (
    plot_actual_vs_nowcast,
    plot_directional_accuracy,
    plot_information_availability,
    plot_model_comparison,
)
if __package__:
    from .evaluate_models import evaluate_predictions
else:
    from evaluate_models import evaluate_predictions


def generate_all_figures(
    pred_csv: Path,
    actual_csv: Path,
    figures_dir: Path,
    scenario: str = "TWD_first_5",
    label_prefix: str = "",
) -> None:
    """Generate core figures (model comparison, cutoff trajectory, DA, actual vs nowcast)."""
    summary = evaluate_predictions(pred_csv, actual_csv, scenario=scenario)
    pred_df = pd.read_csv(pred_csv, header=[0, 1], index_col=0)
    pred_df.index = pd.to_datetime(pred_df.index)
    actual_df = pd.read_csv(actual_csv, index_col=0)
    actual_df.index = pd.to_datetime(actual_df.index)
    actual_series = actual_df["Overall_CPI"]

    prefix = f"{label_prefix}_" if label_prefix else ""
    plot_model_comparison(
        summary,
        figures_dir / f"{prefix}fig1_model_comparison",
        title=f"Nowcasting Performance Comparison ({scenario.replace('_', ' ')}, h = 0)",
        subtitle="60-month recursive evaluation (2020-09 to 2025-08)" if not label_prefix else "Synthetic demonstration output",
    )

    plot_directional_accuracy(
        summary,
        figures_dir / f"{prefix}fig2_directional_accuracy",
        title=f"Directional Accuracy & PT Test ({scenario.replace('_', ' ')}, h = 0)",
    )

    common_idx = pred_df.index.intersection(actual_series.index)
    y_true = actual_series.loc[common_idx].values

    # Build RMSE matrix across available scenarios
    scenarios = list(pred_df.columns.levels[0])
    rmse_mat = pd.DataFrame(index=MODELS_ORDER, columns=scenarios, dtype=float)
    for sc in scenarios:
        for mod in MODELS_ORDER:
            if (sc, mod) in pred_df.columns:
                rmse_mat.loc[mod, sc] = compute_rmse(y_true, pred_df.loc[common_idx, (sc, mod)].values)

    if len(scenarios) >= 3:
        plot_information_availability(
            rmse_mat,
            figures_dir / f"{prefix}fig3_information_availability",
            currency="TWD",
        )

    plot_actual_vs_nowcast(
        dates=common_idx,
        actual=y_true,
        pred_arma=pred_df.loc[common_idx, (scenario, "ARMA")].values,
        pred_darmax=pred_df.loc[common_idx, (scenario, "Disaggregated-ARMAX")].values,
        out_stem=figures_dir / f"{prefix}fig4_actual_vs_nowcast",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate research figures.")
    parser.add_argument("--pred-csv", type=Path, required=True)
    parser.add_argument("--actual-csv", type=Path, required=True)
    parser.add_argument("--figures-dir", type=Path, default=Path("results/figures"))
    parser.add_argument("--scenario", type=str, default="TWD_first_5")
    parser.add_argument("--label-prefix", type=str, default="")
    args = parser.parse_args()

    generate_all_figures(
        args.pred_csv,
        args.actual_csv,
        args.figures_dir,
        scenario=args.scenario,
        label_prefix=args.label_prefix,
    )


if __name__ == "__main__":
    main()
