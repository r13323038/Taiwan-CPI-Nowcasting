# Nowcasting Taiwan's Inflation Using International Commodity Futures

**A Disaggregated Econometric Approach to Inflation Nowcasting**

[![CI](https://github.com/r13323038/Taiwan-CPI-Nowcasting/actions/workflows/ci.yml/badge.svg)](https://github.com/r13323038/Taiwan-CPI-Nowcasting/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.9%20%7C%203.11-blue)
[![Code license: MIT](https://img.shields.io/badge/Code-MIT-green)](LICENSE)

[繁體中文版 README](README.zh-TW.md) | [Methodology](docs/methodology.md) | [Research Summary](docs/research_summary.md) | [Data Dictionary](data/data_dictionary.md)

---

## 1. Overview

Official Consumer Price Index (CPI) statistics in Taiwan are released with a publication lag after the end of each reference month. In contrast, international commodity futures (such as Brent crude oil and wheat) and foreign exchange rates trade daily, reflecting global cost pressures well before official inflation figures are published.

This repository provides a structured, reproducible econometric implementation of my master's thesis research on nowcasting Taiwan's headline CPI year-over-year (YoY) inflation rate ($h = 0$). The framework combines two elements:

1. **High-frequency partial-month aggregation**: Daily USD-denominated commodity futures are converted into New Taiwan Dollars (TWD) and equal-weighted over the first $J$ calendar days of month $t$ to construct partial-month YoY signals without full-month hindsight.
2. **Category-level disaggregation**: Instead of forecasting headline CPI solely in aggregate, the 7 major Taiwan CPI categories are modeled separately—pairing commodity-sensitive categories with their relevant futures series—and aggregated using fixed 2021-base expenditure weights.

---

## 2. Key Findings

Under the baseline nowcasting specification (**TWD-denominated**, $J = 5$, $h = 0$, expanding-window recursive evaluation over **60 months** from **2020-09 to 2025-08**, initial window $R = 344$ months):

| Model | Disaggregation | Commodity Futures | RMSE (pp) | Relative RMSE (vs. ARMA) | Relative RMSE (vs. RW) | Directional Accuracy | PT Test $p$-value |
|---|:-:|:-:|---:|---:|---:|---:|---:|
| Random Walk (RW) | No | No | 0.487 | 1.063 | 1.000 | 48.3% | 1.000 |
| AR | No | No | 0.482 | 1.051 | 0.989 | 56.7% | 0.179 |
| ARMA | No | No | 0.459 | 1.000 | 0.941 | 53.3% | 0.485 |
| ARMAX | No | Yes | 0.404 | 0.882 | 0.830 | 66.7% | 0.008 |
| Disaggregated-ARMA | Yes | No | 0.354 | 0.772 | 0.726 | 66.7% | 0.009 |
| **Disaggregated-ARMAX** | **Yes** | **Yes** | **0.336** | **0.732** | **0.689** | **71.7%** | **0.001** |

### RMSE reductions by benchmark

| Model | Benchmark | RMSE reduction |
|---|---|---:|
| Disaggregated-ARMA | ARMA | 22.8% |
| Disaggregated-ARMAX | Disaggregated-ARMA | 5.1% |
| Disaggregated-ARMAX | ARMA | 26.8% |

Each percentage uses the benchmark in its row as the denominator. Within the disaggregated models, adding futures prices reduced RMSE from 0.354 to 0.336 percentage points (one-sided Clark–West test with HAC standard errors, $p = 0.013$). [Full results](results/tables/summary_TWD_first_5_without_housing_60m.csv)

Directional accuracy measures whether the model correctly predicts if inflation rose from the previous month. Disaggregated-ARMAX was correct in 43 of 60 months. The Pesaran–Timmermann test ($p = 0.001$) assesses independence between predicted and observed directions within a model. It does not test differences in accuracy between models. The RW forecast always predicts no change, so 1.000 is a placeholder for zero variance.

The market data end on August 1, 2025. Every cutoff for that final month includes only one day. The evaluation uses revised CPI data and assumes prior-month CPI was available without checking individual release dates. See [Limitations](#8-limitations).

---

## 3. Research Framework

```mermaid
flowchart TD
    A["Daily International Commodity Futures (USD) & USD/TWD FX"] --> B["Currency Conversion (TWD) & Intra-Month Cutoff (J = 5, 10, 15, 20, 25, Full)"]
    B --> C["Partial-Month Equal-Weighted Average & YoY Transformation"]
    C --> D["Component-Level Econometric Models (7 Taiwan CPI Categories)"]
    D --> E["Linear Aggregation via 2021-Base CPI Expenditure Weights"]
    E --> F["Headline Taiwan CPI YoY Nowcast (h = 0)"]
    F --> G["Expanding-Window Evaluation: RMSE, RRMSE, DA, PT / CW / DM-HAC Tests"]
```

---

## 4. Visual Results

### Figure 1: Model Performance Comparison (TWD, $J = 5$, $h = 0$)
![Model Comparison](results/figures/fig1_model_comparison.png)

### Figure 2: Directional Accuracy & Pesaran–Timmermann Test
![Directional Accuracy](results/figures/fig2_directional_accuracy.png)

### Figure 3: Information Availability Across Intra-Month Cutoffs
![Information Availability](results/figures/fig3_information_availability.png)

### Figure 4: Actual vs. Nowcasted Headline CPI YoY Inflation (2020-09 to 2025-08)
![Actual vs Nowcast](results/figures/fig4_actual_vs_nowcast.png)

---

## 5. Methodology Summary

Full mathematical details are provided in [docs/methodology.md](docs/methodology.md).

- **Target Variable**: Headline Taiwan CPI YoY inflation $\pi_t = (P_t / P_{t-12} - 1) \times 100$ (1992-01 to 2025-08, $T = 404$).
- **Order Selection**: State-space ARMA/ARMAX with $p \in \{1, \dots, 6\}$ and $q \in \{0, 1\}$ selected recursively at each origin via BIC.
- **Disaggregated Pairing (Baseline `without_housing`)**:
  - `Food` $\leftarrow$ Wheat futures (`wheat_1990`)
  - `Transportation_Communication` $\leftarrow$ Brent crude oil futures (`b_oil_1988`)
  - Remaining 5 categories (`Clothing`, `Housing`, `Health`, `Education_Entertainment`, `Miscellaneous`) $\leftarrow$ univariate ARMA.
  - A robustness specification (`with_housing`) additionally pairs `Housing` with Natural Gas futures (`gas_1990`), yielding nearly identical baseline accuracy (Disaggregated-ARMAX RMSE = `0.335`, DA = `71.7%`).
- **Weighted Aggregation**: $\hat{\pi}_t = \sum_{k=1}^{7} w_k \hat{\pi}_{k,t}$, where $\sum_k w_k = 1$.

---

## 6. Quick Start & Reproducibility

Due to **Bloomberg licensing restrictions**, raw daily futures and FX CSV files are **not** distributed in this repository. Two execution modes are provided:

### Environment Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

### Mode B — Public Reproducible Demo (Synthetic Data)

Runs the complete pipeline (data generation, currency conversion, partial-month YoY features, recursive estimation, evaluation) on fixed-seed synthetic data:

```bash
python scripts/run_experiment.py --mode demo --eval-months 12
python scripts/evaluate_models.py \
  --pred-csv results/demo/nowcast_demo_without_housing_12m.csv \
  --actual-csv results/demo/actual_cpi_demo.csv \
  --scenario TWD_first_5
```

> Synthetic demo outputs are strictly for software verification and do **not** reproduce the empirical thesis results.

### Mode A — Full Research Replication (Requires Licensed Data)

Place your licensed raw data under `data/raw/` following [data/data_dictionary.md](data/data_dictionary.md), then run:

```bash
python scripts/run_experiment.py --mode replication --spec without_housing --cutoff-mode calendar --n-jobs -2
```

### Run Automated Tests

```bash
pytest -v
```

---

## 7. Repository Structure

```text
Taiwan-CPI-Nowcasting/
├── configs/                 # YAML configs for baseline specs & scenarios
├── data/
│   ├── data_dictionary.md   # Variable definitions, units, and access policy
│   └── sample/              # Fixed-seed synthetic data generator for public demo
├── docs/
│   ├── methodology.md       # Econometric specifications & test formulas
│   ├── reproducibility.md   # Replication vs. public demo guide
│   └── research_summary.md  # Concise 1-2 page research overview
├── results/
│   ├── tables/              # Verified aggregate evaluation tables (no raw data)
│   └── figures/             # PNG and SVG figures
├── scripts/                 # CLI entry points (run, evaluate, plot)
├── src/cpi_nowcasting/      # Modular Python package
└── tests/                   # Unit & synthetic end-to-end tests
```

---

## 8. Limitations

- **Pseudo-Real-Time Design**: Uses final revised DGBAS CPI series and fixed 2021 expenditure weights rather than historical real-time data vintages.
- **Release Calendar Alignment**: At $J = 5$, the prior month's official CPI ($\pi_{t-1}$) may not yet have been published.
- **Reduced-Form Interpretation**: The comparisons measure predictive performance. They do not identify the causal effect of commodity prices on inflation.
- **Equal-Weighted Aggregation**: Daily prices within the first $J$ calendar days are equal-weighted for interpretability; MIDAS weighting is not empirically compared in this study.

---

## 9. References

- Clark, T. E., & West, K. D. (2007). Approximately normal tests for equal predictive accuracy in nested models. *Journal of Econometrics*, 138(1), 291–311.
- Diebold, F. X., & Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business & Economic Statistics*, 13(3), 253–263.
- Pesaran, M. H., & Timmermann, A. (1992). A simple nonparametric test of predictive performance. *Journal of Business & Economic Statistics*, 10(4), 461–465.

---

## 10. Author and license

**Yu-Shun (Ethan) Lin** · [GitHub](https://github.com/r13323038) · [LinkedIn](https://www.linkedin.com/in/r13323038/)

The [MIT License](LICENSE) covers the original source code. It excludes the thesis, research reports and third-party data. Raw Bloomberg data are not distributed here.
