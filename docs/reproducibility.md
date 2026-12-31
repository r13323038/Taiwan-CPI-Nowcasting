# Reproducibility Guide

This repository separates **Public Software Verification (Mode B)** from **Full Empirical Replication (Mode A)** to respect Bloomberg data licensing restrictions.

## Mode B — Public Reproducible Demo (No Licensed Data Required)

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```
2. Run the end-to-end synthetic demonstration:
   ```bash
   python scripts/run_experiment.py --mode demo --eval-months 12
   ```
3. Evaluate demo outputs:
   ```bash
   python scripts/evaluate_models.py \
     --pred-csv results/demo/nowcast_demo_without_housing_12m.csv \
     --actual-csv results/demo/actual_cpi_demo.csv \
     --scenario TWD_first_5
   ```
4. Run unit and end-to-end tests:
   ```bash
   pytest -v
   ```

## Mode A — Full Research Replication (Licensed Data Required)

1. Obtain monthly Taiwan CPI series from DGBAS (`cpi_from1985.csv`, `cpi_subset.csv`) and daily commodity futures + USD/TWD FX from Bloomberg (`data/raw/goods/*.csv`), following [data/data_dictionary.md](../data/data_dictionary.md).
2. Run the 60-month expanding-window baseline (`without_housing`) and robustness (`with_housing`) experiments:
   ```bash
   python scripts/run_experiment.py --mode replication --spec without_housing --cutoff-mode calendar --n-jobs -2
   python scripts/run_experiment.py --mode replication --spec with_housing --cutoff-mode calendar --n-jobs -2
   ```
3. Evaluate and regenerate figures:
   ```bash
   python scripts/evaluate_models.py \
     --pred-csv results/tables/nowcast_replication_without_housing_60m.csv \
     --actual-csv results/tables/actual_cpi_replication.csv \
     --scenario TWD_first_5 \
     --output-csv results/tables/summary_TWD_first_5_without_housing_60m.csv

   python scripts/generate_figures.py \
     --pred-csv results/tables/nowcast_replication_without_housing_60m.csv \
     --actual-csv results/tables/actual_cpi_replication.csv \
     --figures-dir results/figures \
     --scenario TWD_first_5
   ```

## Validation scope

The published tables were checked against the archived 60 monthly predictions for both housing specifications. This check recomputes metrics from stored predictions. It does not refit 60 months of models.

A separate refit covered June through August 2025 for `without_housing`, `TWD_first_5`. The maximum absolute difference from the archived predictions was below 1e-9 percentage points for five models, including Disaggregated-ARMAX. Aggregate ARMAX differed by up to 0.000042 percentage points. The source of this residual difference is unresolved.

The reference market panel runs from January 2, 1991 through August 1, 2025. In August 2025 even the full-month label covers only August 1. For a sensitivity check, extend the panel through August 31 with the corresponding licensed observations and save to a separate output directory. Switching to `working` also changes the information set.
