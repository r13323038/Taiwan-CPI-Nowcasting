# 以國際商品期貨價格即時預測臺灣通貨膨脹率

Disaggregated Econometric Models for Inflation Nowcasting

[![CI](https://github.com/r13323038/Taiwan-CPI-Nowcasting/actions/workflows/ci.yml/badge.svg)](https://github.com/r13323038/Taiwan-CPI-Nowcasting/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.9%20%7C%203.11-blue)
[![Code license: MIT](https://img.shields.io/badge/Code-MIT-green)](LICENSE)

[English README](README.md) | [研究方法](docs/methodology.md) | [英文研究摘要](docs/research_summary.md) | [資料字典](data/data_dictionary.md)

---

## 1. 研究簡介

主計總處在每月結束後才公布當月消費者物價指數（CPI）。本研究探討能否利用月初已取得的期貨價格與匯率，提前估計臺灣當月的 CPI 年增率（Nowcasting，$h = 0$）。

本專案提供碩士論文的研究程式，主要分為兩個步驟。

1. **整理月初行情。** 將美元計價的期貨價格換算為新臺幣，計算每月前 $J$ 個日曆日內可取得報價的算術平均數，再與去年同期的平均價格比較，求出年增率。
2. **分別預測七大類 CPI。** 食物類模型納入小麥期貨，交通及通訊類模型納入布蘭特原油期貨。其餘五類僅使用各自的歷史資料。最後依 2021 年固定消費權重加總各類預測值。

---

## 2. 主要實證結果

基準設定使用新臺幣計價的期貨價格，採每月前五個日曆日內的可用報價（$J = 5$）。最初以 344 個月的資料估計模型，其後每月增加一期資料並重新估計（expanding-window evaluation）。評估期間為 2020 年 9 月至 2025 年 8 月，共 60 個月。

| 模型 | 類別分解 | 商品期貨訊號 | RMSE (百分點) | 相對 RMSE (vs. ARMA) | 相對 RMSE (vs. RW) | 方向準確率 (DA) | PT 檢定 $p$ 值 |
|---|:-:|:-:|---:|---:|---:|---:|---:|
| Random Walk (RW) | 否 | 否 | 0.487 | 1.063 | 1.000 | 48.3% | 1.000 |
| AR | 否 | 否 | 0.482 | 1.051 | 0.989 | 56.7% | 0.179 |
| ARMA | 否 | 否 | 0.459 | 1.000 | 0.941 | 53.3% | 0.485 |
| ARMAX | 否 | 是 | 0.404 | 0.882 | 0.830 | 66.7% | 0.008 |
| Disaggregated-ARMA | 是 | 否 | 0.354 | 0.772 | 0.726 | 66.7% | 0.009 |
| **Disaggregated-ARMAX** | **是** | **是** | **0.336** | **0.732** | **0.689** | **71.7%** | **0.001** |

### 不同模型的預測表現

| 比較模型 | 基準模型 | RMSE 降幅 |
|---|---|---:|
| Disaggregated-ARMA | ARMA | 22.8% |
| Disaggregated-ARMAX | Disaggregated-ARMA | 5.1% |
| Disaggregated-ARMAX | ARMA | 26.8% |

各列以該列基準模型的 RMSE 為分母。分別預測七大類 CPI 後，再加入期貨價格，RMSE 從 0.354 降至 0.336 個百分點（Clark–West 單尾檢定，HAC 標準誤，$p = 0.013$）。[完整結果](results/tables/summary_TWD_first_5_without_housing_60m.csv)

方向準確率衡量模型能否判斷當月通膨率是否高於上月。Disaggregated-ARMAX 在 60 個月中判對 43 次。Pesaran–Timmermann 檢定（$p = 0.001$）檢驗預測方向與實際方向是否獨立，不能用來判斷兩個模型的命中率差異是否顯著。RW 固定預測不變，表中的 1.000 是零變異時的程式預設值。

市場資料截至 2025 年 8 月 1 日，因此最後一個月的各種設定都只涵蓋當月第一天。本研究使用修訂後的 CPI，並假設預測時已知上月 CPI，未逐月核對發布日。詳見[研究限制](#8-研究限制)。

---

## 3. 研究架構

```mermaid
flowchart TD
    A["每日國際商品期貨價格（USD）與 USD/TWD 匯率"] --> B["換算新臺幣與設定月內資料截止日（J = 5, 10, 15, 20, 25, Full）"]
    B --> C["計算截至指定日期的平均價格與年增率轉換"]
    C --> D["分項計量模型（臺灣 CPI 7 大類別）"]
    D --> E["以 2021 基期消費權重線性加總"]
    E --> F["整體臺灣 CPI 年增率即時預測（h = 0）"]
    F --> G["逐月增加估計樣本：RMSE、RRMSE、DA、PT / CW / DM-HAC 檢定"]
```

---

## 4. 視覺化結果

### 圖 1：模型表現比較（TWD，$J = 5$，$h = 0$）
![模型表現比較](results/figures/fig1_model_comparison.png)

### 圖 2：方向準確率與 Pesaran–Timmermann 檢定
![方向準確率](results/figures/fig2_directional_accuracy.png)

### 圖 3：不同資料截止日（$J$）下的預測表現
![資訊增量](results/figures/fig3_information_availability.png)

### 圖 4：實際值與即時預測之整體 CPI 年增率走勢（2020-09 至 2025-08）
![實際值與即時預測](results/figures/fig4_actual_vs_nowcast.png)

---

## 5. 方法摘要

模型設定與評估方法請見 [docs/methodology.md](docs/methodology.md)。

- **目標變數**：臺灣整體 CPI 年增率 $\pi_t = (P_t / P_{t-12} - 1) \times 100$（1992-01 至 2025-08，$T = 404$）。
- **階數選取**：狀態空間 ARMA/ARMAX，於每個預測起點以 BIC 遞迴選取 $p \in \{1, \dots, 6\}$、$q \in \{0, 1\}$。
- **類別配對（基準設定 `without_housing`）**：
  - `食物類（Food）` $\leftarrow$ 小麥期貨（`wheat_1990`）
  - `交通及通訊類（Transportation_Communication）` $\leftarrow$ 布蘭特原油期貨（`b_oil_1988`）
  - 其餘 5 大類（衣著、居住、醫藥保健、教養娛樂、雜項）$\leftarrow$ 單變量 ARMA。
  - 穩健性檢驗（`with_housing`）另將居住類與天然氣期貨（`gas_1990`）配對，結果與基準幾乎一致（Disaggregated-ARMAX RMSE = `0.335`，DA = `71.7%`）。
- **權重加總**：$\hat{\pi}_t = \sum_{k=1}^{7} w_k \hat{\pi}_{k,t}$，其中 $\sum_k w_k = 1$。

---

## 6. 快速開始與可重現性

因原始日頻期貨與匯率資料取自 **Bloomberg**，受第三方授權限制，**本公開專案不包含任何原始 Bloomberg 市場資料**。專案提供兩種執行模式：

### 環境建置

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

### Mode B — 公開可重現示範（合成資料）

使用固定種子合成資料執行完整管線（資料生成、匯率換算、月初平均價格年增率、遞迴估計與評估）：

```bash
python scripts/run_experiment.py --mode demo --eval-months 12
python scripts/evaluate_models.py \
  --pred-csv results/demo/nowcast_demo_without_housing_12m.csv \
  --actual-csv results/demo/actual_cpi_demo.csv \
  --scenario TWD_first_5
```

> 合成資料示範僅用於驗證程式碼與流程，**不會**重現碩士論文之實證數字。

### Mode A — 完整實證重現（需合法授權資料）

具備合法 Bloomberg 與主計總處資料權限之研究者，可依 [data/data_dictionary.md](data/data_dictionary.md) 將原始資料放於 `data/raw/` 後執行：

```bash
python scripts/run_experiment.py --mode replication --spec without_housing --cutoff-mode calendar --n-jobs -2
```

### 執行自動化測試

```bash
pytest -v
```

---

## 7. 專案結構

```text
Taiwan-CPI-Nowcasting/
├── configs/                 # 基準設定與情境之 YAML 設定檔
├── data/
│   ├── data_dictionary.md   # 變數定義、單位與資料存取規範
│   └── sample/              # 公開示範用固定種子合成資料產生器
├── docs/
│   ├── methodology.md       # 計量模型規格與檢定公式
│   ├── reproducibility.md   # 實證重現與合成示範說明
│   └── research_summary.md  # 精簡研究摘要
├── results/
│   ├── tables/              # 已驗證之彙總評估表（不含原始資料）
│   └── figures/             # PNG 與 SVG 視覺化圖表
├── scripts/                 # CLI 執行腳本（run、evaluate、plot）
├── src/cpi_nowcasting/      # 模組化 Python 套件
└── tests/                   # 單元測試與端到端合成資料測試
```

---

## 8. 研究限制

- **準即時（Pseudo-Real-Time）設計**：使用主計總處修訂後的 CPI 與固定的 2021 年消費權重，未還原各期實際可取得的資料版本（real-time vintages）。
- **發布日對齊**：在 $J = 5$ 時，前月官方 CPI（$\pi_{t-1}$）依各月公告時程可能尚未正式發布。
- **縮減式（Reduced-Form）詮釋**：模型比較衡量期貨價格的預測價值，無法據此推估商品價格對通膨的因果效果。
- **等權聚合**：當月前 $J$ 日之日頻價格採等權平均以利詮釋，本研究未實證比較 MIDAS 加權方式。

---

## 9. 參考文獻

- Clark, T. E., & West, K. D. (2007). Approximately normal tests for equal predictive accuracy in nested models. *Journal of Econometrics*, 138(1), 291–311.
- Diebold, F. X., & Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business & Economic Statistics*, 13(3), 253–263.
- Pesaran, M. H., & Timmermann, A. (1992). A simple nonparametric test of predictive performance. *Journal of Business & Economic Statistics*, 10(4), 461–465.

---

## 10. 作者與授權

**林于順（Yu-Shun Lin）** · [GitHub](https://github.com/r13323038) · [LinkedIn](https://www.linkedin.com/in/r13323038/)

本專案的原創程式碼採用 [MIT 授權](LICENSE)。授權範圍不含論文、研究報告及第三方資料。原始 Bloomberg 資料未隨專案提供。
