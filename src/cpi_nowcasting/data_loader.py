"""Data loading utilities for Taiwan CPI and daily commodity futures."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Dict, Mapping, Optional

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

MAIN_CPI_COL_MAP: Dict[str, str] = {
    "總指數": "Overall_CPI",
    "一.食物類": "Food",
    "二.衣著類": "Clothing",
    "三.居住類": "Housing",
    "四.交通及通訊類": "Transportation_Communication",
    "五.醫藥保健類": "Health",
    "六.教養娛樂類": "Education_Entertainment",
    "七.雜項類": "Miscellaneous",
}

SUB_CPI_COL_MAP: Dict[str, str] = {
    "1.穀類及其製品": "Grain",
    "2.肉類": "Meat",
    "5.水電燃氣": "Gas",
    "2.油料費": "Fuel",
    "13.調味品": "Condiment",
}


def parse_roc_month(value: object) -> pd.Timestamp | pd.NaT:
    """Convert ROC year-month string (e.g., '80年1月') to a month-start Timestamp."""
    text = str(value).strip()
    match = re.match(r"^(\d{2,3})年(?:\s*(\d{1,2})月)?", text)
    if match and match.group(2):
        return pd.Timestamp(year=int(match.group(1)) + 1911, month=int(match.group(2)), day=1)
    return pd.NaT


def load_cpi_csv(
    file_path: Path | str,
    col_mapping: Mapping[str, str],
    header: int = 2,
    encoding: str = "utf-8",
) -> pd.DataFrame:
    """Load a Taiwan DGBAS CPI CSV file into a clean monthly index-level DataFrame."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"CPI file not found: {path}")

    df_raw = pd.read_csv(path, header=header, encoding=encoding)
    df = df_raw.copy()
    df.columns = df.columns.str.strip()

    if "統計期" in df.columns:
        df["date"] = df["統計期"].apply(parse_roc_month)
    elif "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    else:
        raise ValueError(f"Expected '統計期' or 'date' column in {path}")

    df = df.dropna(subset=["date"]).set_index("date")
    df = df.rename(columns=dict(col_mapping))

    selected_cols = [c for c in col_mapping.values() if c in df.columns]
    if not selected_cols:
        raise ValueError(f"None of the mapped columns were found in {path}")
    df = df[selected_cols]

    df = df.replace(
        {r"[,\uFF0C\s]": "", "—": np.nan, "-": np.nan, "…": np.nan, "NA": np.nan},
        regex=True,
    )
    df = df.apply(pd.to_numeric, errors="coerce")
    df = df[~df.index.duplicated(keep="last")].sort_index().asfreq("MS")
    return df


def _standardize_futures_columns(cols: pd.Index) -> Dict[str, Optional[str]]:
    """Map raw daily market CSV column names to standardized 'date' and 'close'."""
    cleaned = [str(c).replace("\ufeff", "").strip().replace("\u3000", "") for c in cols]
    mapping: Dict[str, Optional[str]] = {}
    for c in cleaned:
        if any(k in c for k in ("日期", "Date", "date", "交易日期", "時間")):
            mapping[c] = "date"
        elif any(k in c for k in ("收市", "收盤", "Close", "close")):
            mapping[c] = "close"
        else:
            mapping[c] = None
    return mapping


def _to_numeric_close(series: pd.Series) -> pd.Series:
    """Clean string-formatted numeric close prices into float Series."""
    return pd.to_numeric(
        series.astype(str)
        .str.replace(r"[,\uFF0C\s]", "", regex=True)
        .str.replace(r"[^\d\.-]", "", regex=True),
        errors="coerce",
    )


def load_daily_futures_folder(
    folder_path: Path | str,
    start: str = "1991-01-01",
    end: str = "2025-09-01",
) -> Dict[str, pd.DataFrame]:
    """Load all daily commodity futures and FX CSV files from a directory."""
    folder = Path(folder_path)
    if not folder.is_dir():
        raise NotADirectoryError(f"Futures folder not found: {folder}")

    out: Dict[str, pd.DataFrame] = {}
    for csv_path in sorted(folder.glob("*.csv")):
        df_raw = pd.read_csv(csv_path, encoding="utf-8-sig")
        col_map = _standardize_futures_columns(df_raw.columns)
        std_to_orig = {v: k for k, v in col_map.items() if v}

        if "date" not in std_to_orig or "close" not in std_to_orig:
            logger.warning("Skipping %s: missing date/close columns", csv_path.name)
            continue

        df = df_raw[[std_to_orig["date"], std_to_orig["close"]]].copy()
        df.columns = ["date", "close"]
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df["close"] = _to_numeric_close(df["close"])
        df = (
            df[(df["date"] >= start) & (df["date"] <= end)]
            .dropna()
            .sort_values("date")
            .drop_duplicates(subset=["date"], keep="last")
            .set_index("date")
        )
        out[csv_path.stem] = df
    logger.info("Loaded %d daily series from %s", len(out), folder)
    return out
