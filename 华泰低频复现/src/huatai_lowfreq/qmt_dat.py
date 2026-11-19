"""Reader for the QMT 86400 DAT files observed in the local installation.

The parser is deliberately strict about the currently observed layout and
keeps a structural validator so a future QMT update fails loudly.
"""

from __future__ import annotations

from pathlib import Path
import struct
from typing import Iterable

import numpy as np
import pandas as pd


HEADER = b"\xfe\xff\xff\xff\xff\xff\xff\x7f"
HEADER_SIZE = 8
SLOT_SIZE = 64
RECORD_SIZE = 32
PRICE_SCALE = 1000.0
_RECORD = struct.Struct("<6i2i")


def scan_qmt_file(path: str | Path) -> dict:
    """Return structural and date-range metadata without building a frame."""
    path = Path(path)
    raw = path.read_bytes()
    if len(raw) < HEADER_SIZE or raw[:HEADER_SIZE] != HEADER:
        raise ValueError(f"unexpected QMT header: {path}")
    if (len(raw) - HEADER_SIZE) % SLOT_SIZE:
        raise ValueError(f"file size is not 64-byte-slot aligned: {path}")
    n = (len(raw) - HEADER_SIZE) // SLOT_SIZE
    first = struct.unpack_from("<I", raw, HEADER_SIZE)[0]
    last = struct.unpack_from("<I", raw, HEADER_SIZE + (n - 1) * SLOT_SIZE)[0]
    return {"path": str(path), "bytes": len(raw), "records": n,
            "first_timestamp": first, "last_timestamp": last,
            "header_ok": True, "slot_size": SLOT_SIZE}


def adjustment_factors(close: pd.Series, prev_close_adj: pd.Series) -> pd.Series:
    """Return the cumulative back-adjustment factor described in the notes."""
    ratio = pd.Series(1.0, index=close.index, dtype=float)
    ratio.iloc[1:] = prev_close_adj.iloc[1:].to_numpy() / close.iloc[:-1].to_numpy()
    valid = np.isfinite(ratio) & (ratio > 0.15) & (ratio <= 6.0)
    ratio.loc[~valid] = 1.0
    ratio.iloc[0] = 1.0
    return (1.0 / ratio).cumprod()


def apply_adjustment(frame: pd.DataFrame, method: str = "front") -> pd.DataFrame:
    """Add front/back-adjusted OHLC columns while preserving raw columns."""
    out = frame.copy()
    cum = adjustment_factors(out["close_raw"], out["prev_close_adj"])
    if method == "back":
        factor = cum
    elif method == "front":
        factor = cum / cum.iloc[-1]
    elif method in ("none", None):
        factor = pd.Series(1.0, index=out.index)
    else:
        raise ValueError("method must be one of: none, front, back")
    for col in ("open", "high", "low", "close"):
        out[col] = out[f"{col}_raw"] * factor
    out["adjust_factor"] = factor
    return out


def read_qmt_daily(path: str | Path, code: str | None = None,
                   adjust: str | None = None) -> pd.DataFrame:
    """Read one QMT 86400 file into normalized daily OHLCVW columns.

    The first 32 bytes of each 64-byte slot are the observed market record;
    the remaining 32 bytes are auxiliary QMT storage and are intentionally
    ignored.
    """
    path = Path(path)
    meta = scan_qmt_file(path)
    raw = path.read_bytes()
    rows = []
    for i in range(meta["records"]):
        offset = HEADER_SIZE + i * SLOT_SIZE
        date_s, op, hi, lo, cl, reserved, vol, reserved2 = _RECORD.unpack_from(raw, offset)
        # QMT stores the exchange-local midnight as an epoch integer.  Decode
        # in Asia/Shanghai before dropping the timezone; interpreting it as
        # UTC would shift every date to the previous/next calendar day.
        qmt_date = (pd.to_datetime(date_s, unit="s", utc=True)
                    .tz_convert("Asia/Shanghai").normalize().tz_localize(None))
        prev_adj = struct.unpack_from("<i", raw, offset + 52)[0]
        rows.append((qmt_date, op / PRICE_SCALE, hi / PRICE_SCALE, lo / PRICE_SCALE,
                     cl / PRICE_SCALE, float(vol), prev_adj / PRICE_SCALE))
    frame = pd.DataFrame(rows, columns=["date", "open_raw", "high_raw", "low_raw",
                                        "close_raw", "volume", "prev_close_adj"])
    frame["code"] = code or path.stem
    frame = frame[["code", "date", "open_raw", "high_raw", "low_raw", "close_raw",
                   "volume", "prev_close_adj"]]
    frame = frame.drop_duplicates("date").sort_values("date").reset_index(drop=True)
    bad = (frame["close_raw"] <= 0) | (frame["high_raw"] < frame["low_raw"])
    if bad.any():
        raise ValueError(f"invalid OHLC rows in {path}: {int(bad.sum())}")
    if adjust is not None:
        frame = apply_adjustment(frame, adjust)
    else:
        for col in ("open", "high", "low", "close"):
            frame[col] = frame[f"{col}_raw"]
    return frame


def iter_qmt_daily(directory: str | Path, codes: Iterable[str] | None = None):
    """Yield normalized frames from a SH or SZ 86400 directory."""
    directory = Path(directory)
    wanted = set(codes) if codes is not None else None
    for path in sorted(directory.glob("*.DAT")):
        code = path.stem
        if wanted is not None and code not in wanted:
            continue
        yield read_qmt_daily(path, code=code)

