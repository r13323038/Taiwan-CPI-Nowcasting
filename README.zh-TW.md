# 利用國際商品期貨進行臺灣通膨即時預測

**基於分解式計量經濟架構之臺灣 CPI 即時預測研究**

[English README](README.md) | [研究方法](docs/methodology.md) | [英文研究摘要](docs/research_summary.md) | [資料字典](data/data_dictionary.md)

---

## 1. 研究簡介

臺灣官方消費者物價指數（CPI）存在發布落差，而國際商品期貨（如布蘭特原油、小麥）與美元兌新臺幣匯率則每日交易，能提前反映全球原物料成本變動。

本專案為碩士論文研究之公開程式碼與可重現架構，探討如何結合兩項設計改善臺灣整體 CPI 年增率的當月即時預測（Nowcasting，$h = 0$）：

1. **高頻部分月資訊聚合**：將每日美元計價之國際商品期貨換算為新臺幣，並取當月前 $J$ 個日曆日內可用報價之等權平均與去年同期相同視窗比較年增率，避免使用當月尚未發生的未來資訊。
2. **CPI 類別分解建模**：將整體 CPI 拆分為臺灣主計總處之 7 大基本消費類別，將對商品價格敏感的類別與對應期貨連結（其餘類別保留自身時間序列動態），最後再以固定 2021 基期權重加總為整體 CPI 即時預測。

---

## 2. 主要實證結果

在基準設定下（**新臺幣計價**、$J = 5$、$h = 0$、**60 個月**遞迴擴大視窗評估，期間 **2020-09 至 2025-08**，初始估計視窗 $R = 344$ 個月）：

| 模型 | 類別分解 | 商品期貨訊號 | RMSE (百分點) | 相對 RMSE (vs. ARMA) | 相對 RMSE (vs. RW) | 方向準確率 (DA) | PT 檢定 $p$ 值 |
|---|:-:|:-:|---:|---:|---:|---:|---:|
| Random Walk (RW) | 否 | 否 | 0.487 | 1.063 | 1.000 | 48.3% | 1.000 |
| AR | 否 | 否 | 0.482 | 1.051 | 0.989 | 56.7% | 0.179 |
| ARMA | 否 | 否 | 0.459 | 1.000 | 0.941 | 53.3% | 0.485 |
| ARMAX | 否 | 是 | 0.404 | 0.882 | 0.830 | 66.7% | 0.008 |
| Disaggregated-ARMA | 是 | 否 | 0.354 | 0.772 | 0.726 | 66.7% | 0.009 |
| **Disaggregated-ARMAX** | **是** | **是** | **0.336** | **0.732** | **0.689** | **71.7%** | **0.001** |

基準採每月前五個日曆日內的可用報價。原始市場資料面板止於 2025 年 8 月 1 日，因此最後一個月所有視窗都只涵蓋當月第一天。評估假設上月 CPI 已公布，未逐月核對發布日。PT 檢定衡量方向是否獨立，無法判斷兩模型的命中率差異是否顯著。隨機漫步固定預測不變，表中的 1.000 是零變異時的程式回傳值。

*說明*：
- **整體改善幅度**：Disaggregated-ARMAX 相較標準 ARMA 之 RMSE 降低 **26.8%**（`0.336` vs. `0.459` 個百分點）。
- **改善來源拆解**：僅進行類別分解（Disaggregated-ARMA 相較 ARMA）即可降低 **22.8%** RMSE；在分解架構上進一步納入商品期貨訊號（Disaggregated-ARMAX 相較 Disaggregated-ARMA）可再額外降低 **5.1%** RMSE（Clark–West HAC 檢定 $p = 0.013$）。
- **方向預測表現**：Pesaran–Timmermann (1992) 檢定之虛無假設為「預測方向與實際方向相互獨立」。Disaggregated-ARMAX 方向準確率達 71.7%（$p = 0.001$）。
- **研究邊界**：本實證採用最終修訂 CPI 與固定 2021 基期權重進行準即時（pseudo-real-time）回溯評估，詳見研究限制。

---

## 3. 快速開始與可重現性

因原始日頻期貨與匯率資料取自 **Bloomberg**，受第三方授權限制，**本公開專案不包含任何原始 Bloomberg 市場資料**。專案提供兩種執行模式：

```bash
# 建立環境並安裝套件
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .

# Mode B：使用固定種子合成資料執行公開示範（驗證完整流程，非重現論文實證數字）
python scripts/run_experiment.py --mode demo --eval-months 12
python scripts/evaluate_models.py \
  --pred-csv results/demo/nowcast_demo_without_housing_12m.csv \
  --actual-csv results/demo/actual_cpi_demo.csv \
  --scenario TWD_first_5

# 執行自動化單元測試與端到端測試
pytest -v
```

具備合法 Bloomberg 與主計總處資料權限之研究者，可依 [data/data_dictionary.md](data/data_dictionary.md) 放置資料於 `data/raw/` 後執行 `--mode replication`。

---

## 4. 作者

**Yushun Lin（林于順）**  
經濟學碩士生  
GitHub：[https://github.com/r13323038](https://github.com/r13323038)
