# Research Summary

**Title**: Nowcasting Taiwan's Inflation Using International Commodity Futures: A Disaggregated Econometric Approach  
**Author**: Yushun Lin · Economics master's student

## Motivation & Research Question

Official Consumer Price Index (CPI) releases in Taiwan are published with a lag after the end of the reference month. International commodity futures (energy and agricultural contracts) trade daily and reflect global cost shocks well before official inflation figures arrive. This study examines whether combining **high-frequency commodity futures** with a **disaggregated CPI modeling architecture** improves nowcasting ($h=0$) of Taiwan's headline CPI year-over-year (YoY) inflation rate.

## Data & Empirical Design

- **Sample**: Monthly Taiwan CPI (DGBAS, 1991-01 to 2025-08; YoY sample 1992-01 to 2025-08, $T = 404$ months) and daily international commodity futures plus USD/TWD exchange rates (Bloomberg).
- **Recursive Evaluation**: Expanding-window estimation starting with $R = 344$ months (1992-01 to 2020-08) and evaluating over the final $P = 60$ months (2020-09 to 2025-08).
- **Information Cutoffs**: Daily futures prices are converted to TWD and equal-weighted over the first $J \in \{5, 10, 15, 20, 25, \text{Full}\}$ days of month $t$ to form partial-month YoY signals.

## Key Empirical Findings (Baseline: TWD, $J=5$, $h=0$, $P=60$)

| Model | RMSE (pp) | Relative RMSE (vs. ARMA) | Relative RMSE (vs. RW) | Directional Accuracy | PT Test $p$-value |
|---|---:|---:|---:|---:|---:|
| RW | 0.487 | 1.063 | 1.000 | 48.3% | 1.000 |
| AR | 0.482 | 1.051 | 0.989 | 56.7% | 0.179 |
| ARMA | 0.459 | 1.000 | 0.941 | 53.3% | 0.485 |
| ARMAX | 0.404 | 0.882 | 0.830 | 66.7% | 0.008 |
| Disaggregated-ARMA | 0.354 | 0.772 | 0.726 | 66.7% | 0.009 |
| **Disaggregated-ARMAX** | **0.336** | **0.732** | **0.689** | **71.7%** | **0.001** |

The baseline uses available quotes in the first five calendar days. The archived market panel ends on August 1, 2025, so every August cutoff includes only that day. The exercise assumes prior-month CPI is available without checking individual release dates. PT tests directional independence within a model. It does not test the hit-rate difference between models. For the constant no-change RW prediction, 1.000 is a zero-variance placeholder.

- **Total Gain**: Disaggregated-ARMAX reduces RMSE by **26.8%** relative to standard ARMA (0.336 vs. 0.459 percentage points).
- **Decomposition of Gains**: Category disaggregation alone (Disaggregated-ARMA vs. ARMA) accounts for a **22.8%** RMSE reduction; adding commodity futures signals on top of the disaggregated structure (Disaggregated-ARMAX vs. Disaggregated-ARMA) yields an additional **5.1%** RMSE reduction (Clark–West HAC $p = 0.013$).
- **Directional Predictability**: Directional accuracy rises from 53.3% (ARMA) to 71.7% (Disaggregated-ARMAX), strongly rejecting the Pesaran–Timmermann independence null ($p = 0.001$).

## Limitations

1. **Pseudo-Real-Time Evaluation**: Uses final revised CPI series and fixed 2021-base weights rather than historical real-time vintages.
2. **Release Timing**: At $J=5$, the previous month's CPI ($\pi_{t-1}$) may still be within days of official release depending on the calendar; full real-time operationalization requires aligning exact DGBAS release timestamps.
3. **Reduced-Form Forecasting**: Predictive gains reflect statistical information content rather than causal pass-through elasticities.
