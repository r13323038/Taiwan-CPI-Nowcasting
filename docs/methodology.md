# Methodology

## 1. Target Variable and Frequency Alignment

Let $P_t$ denote Taiwan's headline CPI index in month $t$ and $P_{k,t}$ denote the index for major category $k \in \{1, \dots, 7\}$. The target variable is the year-over-year (YoY) inflation rate in percentage points:

$$\pi_t = \left(\frac{P_t}{P_{t-12}} - 1\right) \times 100, \qquad \pi_{k,t} = \left(\frac{P_{k,t}}{P_{k,t-12}} - 1\right) \times 100.$$

To incorporate high-frequency international commodity futures into a monthly econometric framework without relying on full-month hindsight, daily prices $P_{j,d}$ are converted into TWD ($P^{\text{TWD}}_{j,d} = P^{\text{USD}}_{j,d} \times \text{USD\_TWD}_d$) and aggregated over the available dates $S_{j,t}^{(J)}$ in the selected window of month $t$:

$$\bar{P}_{j,t}^{(J)} = \frac{1}{|S_{j,t}^{(J)}|} \sum_{d\in S_{j,t}^{(J)}} P^{\text{TWD}}_{j,t,d}, \qquad x_{j,t}^{(J)} = \left(\frac{\bar{P}_{j,t}^{(J)}}{\bar{P}_{j,t-12}^{(J)}} - 1\right) \times 100.$$

Two cutoff conventions are supported in code:
- `working`: first $J$ non-missing trading-day observations in month $t$.
- `calendar` (default): first $J$ calendar days in month $t$ (mean over available trading days within days $1 \dots J$).

If no quotes are available, the code uses the previous month’s last price, then forward-fills any remaining gaps. The archived daily panel spans January 2, 1991 through August 1, 2025. The first and last months are partial.

## 2. Econometric Models

Six models are evaluated recursively using an expanding estimation window:

1. **Random Walk (RW)**: $\hat{\pi}_t = \pi_{t-1}$.
2. **AR($p$)**: BIC selection over subsets of lags 1 through 6, including the intercept-only specification.
3. **ARMA($p, q$)**: State-space ARMA with $p \in \{1, \dots, 6\}, q \in \{0, 1\}$ selected by BIC.
4. **ARMAX($p, q$)**: Aggregate ARMA augmented with contemporaneous ($h=0$) or 1-month lagged ($h=1$) commodity futures YoY changes $X_t^{(J)}$.
5. **Disaggregated-ARMA**: Separate BIC-selected ARMA($p_k, q_k$) models estimated for each of the 7 CPI categories, linearly aggregated using fixed 2021 expenditure weights $w_k$:
   $$\hat{\pi}_t^{\text{Dis-ARMA}} = \sum_{k=1}^{7} w_k \hat{\pi}_{k,t}^{\text{ARMA}}.$$
6. **Disaggregated-ARMAX**: Category-specific ARMAX models for commodity-exposed categories (Food $\leftarrow$ Wheat; Transportation & Communication $\leftarrow$ Brent Oil; plus Housing $\leftarrow$ Natural Gas in the `with_housing` robustness specification) and ARMA for the remaining categories, aggregated via fixed 2021 weights:
   $$\hat{\pi}_t^{\text{Dis-ARMAX}} = \sum_{k=1}^{7} w_k \hat{\pi}_{k,t}.$$

## 3. Evaluation Metrics and Statistical Tests

- **RMSE & Relative RMSE**:
  $$\text{RMSE} = \sqrt{\frac{1}{P} \sum_{t=R+1}^{T} (\pi_t - \hat{\pi}_t)^2}, \qquad \text{RRMSE} = \frac{\text{RMSE}(\text{Model})}{\text{RMSE}(\text{Benchmark})}.$$
- **Directional Accuracy (DA)**: Relative to the previous month's realized inflation rate $\pi_{t-1}$,
  $$D_t = \mathbb{I}(\pi_t > \pi_{t-1}), \qquad \hat{D}_t = \mathbb{I}(\hat{\pi}_t > \pi_{t-1}), \qquad \text{DA} = \frac{1}{P} \sum_{t=R+1}^{T} \mathbb{I}(\hat{D}_t = D_t).$$
- **Pesaran–Timmermann (1992) Test**: Nonparametric test of the null hypothesis $H_0$ that $\hat{D}_t$ and $D_t$ are independently distributed (no directional predictability).
- **Clark–West (2007) & Diebold–Mariano (1995) HAC Tests**: MSPE-adjusted one-sided CW test for nested model pairs (e.g., ARMA vs. ARMAX; Disaggregated-ARMA vs. Disaggregated-ARMAX) and HAC-adjusted DM test for non-nested comparisons.
