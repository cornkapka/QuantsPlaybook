"""Feature construction for the daily/weekly/monthly low-frequency tasks."""

from __future__ import annotations

import numpy as np
import pandas as pd


FEATURES = ["open", "high", "low", "close", "vwap", "volume"]


def add_vwap_proxy(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["vwap"] = (out["open"] + out["high"] + out["low"] + out["close"]) / 4.0
    return out


def resample_ohlcv(df: pd.DataFrame, rule: str) -> pd.DataFrame:
    """Aggregate one stock's daily frame to completed week/month bars."""
    x = add_vwap_proxy(df).set_index("date").sort_index()
    grouped = x.resample(rule, label="right", closed="right")
    out = grouped.agg({"open": "first", "high": "max", "low": "min",
                       "close": "last", "volume": "sum"}).dropna()
    amount = (x["vwap"] * x["volume"]).resample(rule, label="right", closed="right").sum()
    volume = x["volume"].resample(rule, label="right", closed="right").sum()
    out["vwap"] = amount.div(volume.replace(0, np.nan)).fillna(out["close"])
    out["date"] = out.index
    return out.reset_index(drop=True)[["date", *FEATURES]]


def _robust_zscore(values: np.ndarray) -> np.ndarray:
    med = np.nanmedian(values, axis=0)
    mad = np.nanmedian(np.abs(values - med), axis=0)
    lo, hi = med - 5.0 * 1.4826 * mad, med + 5.0 * 1.4826 * mad
    clipped = np.clip(values, lo, hi)
    mean = np.nanmean(clipped, axis=0)
    std = np.nanstd(clipped, axis=0)
    return (clipped - mean) / np.where(std < 1e-12, 1.0, std)


def build_samples(daily: pd.DataFrame, sample_stride: int = 5,
                  day_window: int = 40, week_window: int = 20,
                  month_window: int = 12, label_horizon: int = 10,
                  normalize: bool = True) -> dict[str, np.ndarray]:
    """Build leak-free samples for one stock.

    Weekly/monthly bars ending on the sample date's current period are not
    visible until that period has completed, so only bars strictly before the
    current week/month are used.
    """
    daily = add_vwap_proxy(daily).sort_values("date").reset_index(drop=True)
    weekly = resample_ohlcv(daily, "W-FRI")
    monthly = resample_ohlcv(daily, "ME")
    d = daily.set_index("date")
    w = weekly.set_index("date")
    m = monthly.set_index("date")
    dates = daily["date"].iloc[::sample_stride].tolist()
    Xd, Xw, Xm, Y, kept = [], [], [], [], []
    for date in dates:
        if date not in d.index:
            continue
        day_pos = d.index.get_loc(date)
        if day_pos + label_horizon >= len(d):
            continue
        # Explicitly use completed higher-frequency bars only.
        w_hist = w.loc[w.index < date]
        m_hist = m.loc[m.index < date]
        if len(w_hist) < week_window or len(m_hist) < month_window or day_pos + 1 < day_window:
            continue
        xd = d.iloc[day_pos - day_window + 1: day_pos + 1][FEATURES].to_numpy(float)
        xw = w_hist.iloc[-week_window:][FEATURES].to_numpy(float)
        xm = m_hist.iloc[-month_window:][FEATURES].to_numpy(float)
        y = np.array([d.iloc[day_pos + label_horizon]["close"] /
                      d.iloc[day_pos]["close"] - 1.0], dtype=float)
        if normalize:
            xd, xw, xm = _robust_zscore(xd), _robust_zscore(xw), _robust_zscore(xm)
        Xd.append(xd); Xw.append(xw); Xm.append(xm); Y.append(y); kept.append(date)
    return {"day": np.asarray(Xd, dtype=np.float32),
            "week": np.asarray(Xw, dtype=np.float32),
            "month": np.asarray(Xm, dtype=np.float32),
            "y": np.asarray(Y, dtype=np.float32),
            "date": np.asarray(kept, dtype="datetime64[ns]")}

