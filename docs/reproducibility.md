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
   python scripts/run_experiment.py --mode replication --spec without_housing --cutoff-mode working --n-jobs -2
   python scripts/run_experiment.py --mode replication --spec with_housing --cutoff-mode working --n-jobs -2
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
