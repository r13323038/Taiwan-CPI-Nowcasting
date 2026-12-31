# Data Dictionary

## 1. Monthly Consumer Price Index (Taiwan DGBAS)

- **Source**: Directorate-General of Budget, Accounting and Statistics (DGBAS), Executive Yuan, Taiwan.
- **Frequency**: Monthly (`MS`, month-start aligned).
- **Raw Sample**: 1991-01 to 2025-08.
- **Effective YoY Sample**: 1992-01 to 2025-08 ($T = 404$ months).
- **Transformation**: Year-over-Year (YoY) percentage change: $\pi_{k,t} = \left(\frac{P_{k,t}}{P_{k,t-12}} - 1\right) \times 100$.
- **Weights**: Fixed 2021-base CPI expenditure weights across 7 major categories (sum = 1.00000).

| Variable Name | DGBAS Category (ZH) | 2021 Weight | Role in Baseline (`without_housing`) |
|---|---|---:|---|
| `Overall_CPI` | 總指數 | 1.00000 | Target variable (headline CPI YoY) |
| `Food` | 一.食物類 | 0.26753 | Disaggregated ARMAX (paired with `wheat_1990`) |
| `Clothing` | 二.衣著類 | 0.05525 | Disaggregated ARMA |
| `Housing` | 三.居住類 | 0.22771 | Disaggregated ARMA (paired with `gas_1990` in `with_housing` robustness) |
| `Transportation_Communication` | 四.交通及通訊類 | 0.14471 | Disaggregated ARMAX (paired with `b_oil_1988`) |
| `Health` | 五.醫藥保健類 | 0.04737 | Disaggregated ARMA |
| `Education_Entertainment` | 六.教養娛樂類 | 0.13246 | Disaggregated ARMA |
| `Miscellaneous` | 七.雜項類 | 0.12497 | Disaggregated ARMA |

## 2. Daily International Commodity Futures & FX (Bloomberg — Restricted)

- **Source**: Bloomberg Terminal (ICE / CME continuous front-month futures; Bank of Taiwan USD/TWD spot rate).
- **Frequency**: Daily trading-day close prices, reindexed to calendar days (`D`).
- **Currency Convention**: `USD_TWD` is quoted as TWD per 1 USD. Local-currency commodity prices are computed as $P^{\text{TWD}}_{j,d} = P^{\text{USD}}_{j,d} \times \text{USD\_TWD}_d$ with forward-filled FX on non-matching holidays.
- **Partial-Month Aggregation**: For intra-month cutoff $J \in \{5, 10, 15, 20, 25, \text{Full}\}$, the partial-month equal-weighted average $\bar{P}_{j,t}^{(J)}$ is compared against the same window in month $t-12$:
  $$x_{j,t}^{(J)} = \left(\frac{\bar{P}_{j,t}^{(J)}}{\bar{P}_{j,t-12}^{(J)}} - 1\right) \times 100.$$

| File (`data/raw/goods/`) | Commodity / Series | Original Currency | Used in Baseline |
|---|---|---|---|
| `USD_TWD.csv` | USD/TWD Exchange Rate | TWD per USD | Yes (FX conversion) |
| `wheat_1990.csv` | Wheat Futures | USD | Yes (`Food`, `Overall_CPI`) |
| `b_oil_1988.csv` | Brent Crude Oil Futures | USD | Yes (`Transportation_Communication`, `Overall_CPI`) |
| `gas_1990.csv` | Natural Gas Futures | USD | Robustness (`with_housing` only) |
| `corn_1985.csv`, `soybean_1990.csv`, `steak_1985.csv`, `sugar_1985.csv` | Other Agricultural Futures | USD | Exploratory block-exogeneity F-tests only |
