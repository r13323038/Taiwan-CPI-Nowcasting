# Data Directory & Access Policy

## Redistribution Restrictions

Raw daily international commodity futures prices and USD/TWD exchange rates used in the thesis were obtained via **Bloomberg** (ICE / CME futures and Bank of Taiwan FX quotes). Due to third-party licensing restrictions, **no raw Bloomberg market data is included in this repository**.

## Two Execution Modes

1. **Mode A — Full Research Replication (`--mode replication`)**
   - Researchers with licensed access to Bloomberg (or equivalent commodity futures and FX feeds) and Taiwan DGBAS CPI data can place the raw CSV files under `data/raw/` (gitignored) following the schema in [data_dictionary.md](data_dictionary.md).
2. **Mode B — Public Reproducible Demo (`--mode demo`)**
   - Run `python data/sample/generate_synthetic_data.py` or `python scripts/run_experiment.py --mode demo`.
   - Generates a fixed-seed (`seed=42`) **synthetic** dataset under `data/sample/synthetic_data/` to verify the entire preprocessing, disaggregation, recursive estimation, evaluation, and visualization pipeline without proprietary data.
   - Synthetic outputs are strictly for software verification and do **not** reproduce the empirical thesis results.
