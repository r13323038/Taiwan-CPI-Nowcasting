"""Publication-quality visualization utilities for Taiwan CPI Nowcasting."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

NAVY = "#1B365D"
TEAL = "#2E7D7B"
SLATE = "#5C6F84"
LIGHT_GRAY = "#CBD5E1"
ACCENT = "#B45309"


def apply_academic_style() -> None:
    """Apply clean academic/central-bank chart styling."""
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": "#334155",
            "axes.linewidth": 0.9,
            "axes.grid": True,
            "grid.color": "#E2E8F0",
            "grid.linestyle": "-",
            "grid.linewidth": 0.6,
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
            "axes.labelsize": 11,
            "axes.titlesize": 13,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "legend.fontsize": 9.5,
            "figure.dpi": 150,
            "savefig.dpi": 300,
        }
    )


def _save_fig(fig: plt.Figure, out_stem: Path) -> None:
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_stem.with_suffix(".png"), bbox_inches="tight", dpi=300)
    fig.savefig(out_stem.with_suffix(".svg"), bbox_inches="tight")
    plt.close(fig)


def plot_model_comparison(
    summary_df: pd.DataFrame,
    out_stem: Path,
    title: str = "Nowcasting Performance Comparison (TWD, J = 5, h = 0)",
    subtitle: Optional[str] = None,
) -> None:
    """Plot horizontal bar chart of RMSE and Relative RMSE (vs ARMA) across models."""
    apply_academic_style()
    order = ["RW", "AR", "ARMA", "ARMAX", "Disaggregated-ARMA", "Disaggregated-ARMAX"]
    df = summary_df.reindex([m for m in order if m in summary_df.index])

    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    colors = [
        LIGHT_GRAY if m in ("RW", "AR") else SLATE if m == "ARMA" else TEAL if m in ("ARMAX", "Disaggregated-ARMA") else NAVY
        for m in df.index
    ]
    bars = ax.barh(df.index, df["RMSE"], color=colors, height=0.58, edgecolor="none")
    ax.invert_yaxis()
    ax.set_xlabel("Root Mean Squared Error (Percentage Points)")
    ax.set_xlim(0, df["RMSE"].max() * 1.24)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", visible=False)

    arma_rmse = float(df.loc["ARMA", "RMSE"]) if "ARMA" in df.index else float(df["RMSE"].iloc[0])
    for bar, (model, row) in zip(bars, df.iterrows()):
        val = float(row["RMSE"])
        rel = val / arma_rmse
        ax.text(
            val + df["RMSE"].max() * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.3f}  (Rel. ARMA: {rel:.3f})",
            va="center",
            fontsize=9.5,
            color="#0F172A",
            fontweight="bold" if model == "Disaggregated-ARMAX" else "normal",
        )

    ax.set_title(title, fontweight="bold", loc="left", pad=16)
    if subtitle:
        ax.text(0.0, 1.02, subtitle, transform=ax.transAxes, fontsize=9.5, color="#475569")

    _save_fig(fig, out_stem)


def plot_information_availability(
    rmse_by_scenario: pd.DataFrame,
    out_stem: Path,
    currency: str = "TWD",
    title: str = "RMSE Across Intra-Month Information Cutoffs (h = 0)",
) -> None:
    """Plot RMSE trajectory across J = 5, 10, 15, 20, 25, Full Month."""
    apply_academic_style()
    cutoffs = [
        (5, f"{currency}_first_5", "5"),
        (10, f"{currency}_first_10", "10"),
        (15, f"{currency}_first_15", "15"),
        (20, f"{currency}_first_20", "20"),
        (25, f"{currency}_first_25", "25"),
        (30, f"{currency}_full_month", "Full"),
    ]
    x_vals = [c[0] for c in cutoffs]
    x_labels = [c[2] for c in cutoffs]
    cols = [c[1] for c in cutoffs]

    styles: Dict[str, Dict[str, object]] = {
        "RW": {"color": "#94A3B8", "ls": "--", "marker": "x", "lw": 1.6},
        "ARMA": {"color": SLATE, "ls": "-.", "marker": "^", "lw": 1.8},
        "ARMAX": {"color": TEAL, "ls": "--", "marker": "s", "lw": 1.9},
        "Disaggregated-ARMA": {"color": "#64748B", "ls": "-", "marker": "v", "lw": 2.0},
        "Disaggregated-ARMAX": {"color": NAVY, "ls": "-", "marker": "D", "lw": 2.5},
    }

    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    for model, st in styles.items():
        if model not in rmse_by_scenario.index:
            continue
        y_vals = [rmse_by_scenario.loc[model, c] if c in rmse_by_scenario.columns else np.nan for c in cols]
        ax.plot(
            x_vals,
            y_vals,
            label=model,
            color=st["color"],
            linestyle=st["ls"],
            marker=st["marker"],
            linewidth=st["lw"],
            markersize=6.5,
            markerfacecolor="white",
        )

    ax.set_xticks(x_vals)
    ax.set_xticklabels(x_labels)
    ax.set_xlabel("Intra-Month Information Cutoff (J)")
    ax.set_ylabel("RMSE (Percentage Points)")
    ax.set_title(title, fontweight="bold", loc="left", pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="white", edgecolor="#E2E8F0", loc="center right")

    _save_fig(fig, out_stem)


def plot_directional_accuracy(
    da_df: pd.DataFrame,
    out_stem: Path,
    title: str = "Directional Accuracy and Pesaran-Timmermann Test (TWD, J = 5, h = 0)",
) -> None:
    """Plot directional accuracy (%) with PT test p-value annotations."""
    apply_academic_style()
    order = ["RW", "AR", "ARMA", "ARMAX", "Disaggregated-ARMA", "Disaggregated-ARMAX"]
    df = da_df.reindex([m for m in order if m in da_df.index])

    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    colors = [
        LIGHT_GRAY if m in ("RW", "AR") else SLATE if m == "ARMA" else TEAL if m in ("ARMAX", "Disaggregated-ARMA") else NAVY
        for m in df.index
    ]
    vals = df["Directional_Accuracy"] * 100.0
    bars = ax.bar(df.index, vals, color=colors, width=0.56)
    ax.axhline(50.0, color="#64748B", linestyle="--", linewidth=1.0, label="50% Reference")
    ax.set_ylim(0, 88)
    ax.set_ylabel("Directional Accuracy (%)")
    ax.set_title(title, fontweight="bold", loc="left", pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", visible=False)
    plt.setp(ax.get_xticklabels(), rotation=18, ha="right")

    for bar, (model, row) in zip(bars, df.iterrows()):
        da_pct = float(row["Directional_Accuracy"]) * 100.0
        pval = float(row["PT_p_value"])
        sig = "***" if pval < 0.01 else "**" if pval < 0.05 else "*" if pval < 0.10 else ""
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            da_pct + 1.8,
            f"{da_pct:.1f}%{sig}\n(p={pval:.3f})",
            ha="center",
            va="bottom",
            fontsize=8.5,
            color="#0F172A",
            fontweight="bold" if model == "Disaggregated-ARMAX" else "normal",
        )

    ax.legend(frameon=False, loc="upper left")
    _save_fig(fig, out_stem)


def plot_actual_vs_nowcast(
    dates: pd.DatetimeIndex,
    actual: np.ndarray,
    pred_arma: np.ndarray,
    pred_darmax: np.ndarray,
    out_stem: Path,
    title: str = "Actual vs. Nowcasted Taiwan CPI YoY Inflation (2020-09 to 2025-08)",
) -> None:
    """Plot realized CPI YoY inflation against ARMA and Disaggregated-ARMAX nowcasts."""
    apply_academic_style()
    fig, ax = plt.subplots(figsize=(9.5, 4.5))
    ax.plot(dates, actual, label="Actual CPI YoY", color="#0F172A", linewidth=2.0)
    ax.plot(dates, pred_arma, label="ARMA Benchmark", color="#94A3B8", linestyle="--", linewidth=1.5)
    ax.plot(dates, pred_darmax, label="Disaggregated-ARMAX (TWD, J=5)", color=NAVY, linewidth=1.9)

    ax.set_ylabel("YoY Inflation (%)")
    ax.set_title(title, fontweight="bold", loc="left", pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="white", edgecolor="#E2E8F0", loc="upper right")

    _save_fig(fig, out_stem)
