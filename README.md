# Nowcasting Taiwan's Inflation Using International Commodity Futures

**A Disaggregated Econometric Approach to Inflation Nowcasting**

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

The baseline uses available quotes in the first five calendar days. The archived market panel ends on August 1, 2025, so every August cutoff includes only that day. The exercise assumes prior-month CPI is available without checking individual release dates. PT tests directional independence within a model. It does not test the hit-rate difference between models. For the constant no-change RW prediction, 1.000 is a zero-variance placeholder.

*Notes*:
- **Total RMSE reduction**: Disaggregated-ARMAX reduces RMSE by **26.8%** relative to ARMA (`0.336` vs. `0.459` percentage points).
- **Source of improvement**: Category disaggregation alone (Disaggregated-ARMA vs. ARMA) accounts for a **22.8%** RMSE reduction; adding commodity futures signals on top of the disaggregated structure (Disaggregated-ARMAX vs. Disaggregated-ARMA) provides an additional **5.1%** RMSE reduction (Clark–West HAC $p = 0.013$).
- **Directional predictability**: The Pesaran–Timmermann (1992) test evaluates the null hypothesis that predicted and realized inflation directions are independent ($H_0$: independence). Disaggregated-ARMAX achieves 71.7% directional accuracy ($p = 0.001$).
- **Scope**: Results are based on pseudo-real-time recursive evaluation using final revised CPI series and fixed 2021 weights (see [Limitations](#8-limitations)).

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

### Model Performance Comparison (TWD, $J = 5$, $h = 0$)
![Model Comparison](results/figures/fig1_model_comparison.png)

### Information Availability Across Intra-Month Cutoffs
![Information Availability](results/figures/fig3_information_availability.png)

### Directional Accuracy & Pesaran–Timmermann Test
![Directional Accuracy](results/figures/fig2_directional_accuracy.png)

### Actual vs. Nowcasted Headline CPI YoY Inflation (2020-09 to 2025-08)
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
│   └── figures/             # Publication-ready PNG & SVG figures
├── scripts/                 # CLI entry points (run, evaluate, plot)
├── src/cpi_nowcasting/      # Modular Python package
└── tests/                   # Unit & synthetic end-to-end tests
```

---

## 8. Limitations

- **Pseudo-Real-Time Design**: Uses final revised DGBAS CPI series and fixed 2021 expenditure weights rather than historical real-time data vintages.
- **Release Calendar Alignment**: At $J = 5$, the prior month's official CPI ($\pi_{t-1}$) may still be within days of release depending on the monthly publication schedule.
- **Reduced-Form Interpretation**: Empirical improvements reflect predictive information content rather than causal pass-through elasticities; domestic institutional features (such as Taiwan's weekly fuel price stabilization mechanism) are discussed as institutional context rather than causally identified.
- **Equal-Weighted Aggregation**: Daily prices within the first $J$ calendar days are equal-weighted for interpretability; MIDAS weighting is not empirically compared in this study.

---

## 9. References

- Clark, T. E., & West, K. D. (2007). Approximately normal tests for equal predictive accuracy in nested models. *Journal of Econometrics*, 138(1), 291–311.
- Diebold, F. X., & Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business & Economic Statistics*, 13(3), 253–263.
- Pesaran, M. H., & Timmermann, A. (1992). A simple nonparametric test of predictive performance. *Journal of Business & Economic Statistics*, 10(4), 461–465.

---

## 10. Author

**Yushun Lin**  
Graduate Student in Economics  
Economics master's student  
GitHub: [https://github.com/r13323038](https://github.com/r13323038)
