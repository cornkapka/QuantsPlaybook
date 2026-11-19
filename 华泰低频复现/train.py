"""Offline pilot/full trainer for the low-frequency reproduction.

The default command intentionally runs a 100-stock pilot. Increase
``--max-stocks`` after the data contract has been checked.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader, TensorDataset

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from huatai_lowfreq.features import build_samples
from huatai_lowfreq.model import SharedGRUMultiTask, correlation_loss
from huatai_lowfreq.qmt_dat import read_qmt_daily


def stock_paths(qmt_root: Path):
    prefixes = {"SH": ("600", "601", "603", "605", "688"),
                "SZ": ("000", "001", "002", "003", "300")}
    for market, allowed in prefixes.items():
        for p in sorted((qmt_root / market / "86400").glob("*.DAT")):
            if p.stem.startswith(allowed):
                yield market, p


def load_panel(qmt_root: Path, max_stocks: int, stride: int, start: str, end: str):
    frames = []
    for market, path in list(stock_paths(qmt_root))[:max_stocks]:
        try:
            samples = build_samples(read_qmt_daily(path, f"{path.stem}.{market}", adjust="front"), sample_stride=stride, normalize=False)
        except (ValueError, KeyError):
            continue
        dates = pd.to_datetime(samples["date"])
        mask = (dates >= pd.Timestamp(start)) & (dates <= pd.Timestamp(end))
        if mask.any():
            frames.append({k: v[mask] if k != "date" else v[mask] for k, v in samples.items()})
    if not frames:
        raise RuntimeError("no samples; check QMT path and date range")
    out = {k: np.concatenate([x[k] for x in frames]) for k in ("day", "week", "month", "y")}
    out["date"] = np.concatenate([x["date"] for x in frames])
    return out


def cross_sectional_scale(values: np.ndarray, dates: np.ndarray) -> np.ndarray:
    """Scale each sequence position/feature across stocks on the same date."""
    out = values.astype(np.float32, copy=True)
    for date in np.unique(dates):
        idx = dates == date
        mean = np.nanmean(out[idx], axis=0, keepdims=True)
        std = np.nanstd(out[idx], axis=0, keepdims=True)
        out[idx] = (out[idx] - mean) / np.where(std < 1e-8, 1.0, std)
    return out


def rank_ic(pred: np.ndarray, y: np.ndarray) -> float:
    a = pd.DataFrame(pred).rank(axis=1).to_numpy()
    b = pd.DataFrame(y).rank(axis=1).to_numpy()
    return float(np.nanmean([np.corrcoef(a[:, i], b[:, i])[0, 1] for i in range(y.shape[1])]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--qmt-root", default=r"E:\国金QMT交易端模拟\datadir")
    ap.add_argument("--max-stocks", type=int, default=100)
    ap.add_argument("--stride", type=int, default=5)
    ap.add_argument("--start", default="2013-01-01")
    ap.add_argument("--end", default="2023-11-30")
    ap.add_argument("--epochs", type=int, default=100)
    ap.add_argument("--batch-size", type=int, default=5000)
    ap.add_argument("--out", default="artifacts/pilot.pt")
    args = ap.parse_args()
    data = load_panel(Path(args.qmt_root), args.max_stocks, args.stride, args.start, args.end)
    for key in ("day", "week", "month"):
        data[key] = cross_sectional_scale(data[key], data["date"])
    n = len(data["y"]); split = int(n * 0.8)
    train = TensorDataset(*(torch.from_numpy(data[k][:split]) for k in ("day", "week", "month", "y")))
    valid = TensorDataset(*(torch.from_numpy(data[k][split:]) for k in ("day", "week", "month", "y")))
    loader = DataLoader(train, batch_size=args.batch_size, shuffle=True)
    model = SharedGRUMultiTask(); opt = torch.optim.Adam(model.parameters(), lr=0.005)
    best, stale = float("inf"), 0
    for epoch in range(1, args.epochs + 1):
        model.train()
        for day, week, month, y in loader:
            opt.zero_grad(); loss = correlation_loss(model(day, week, month), y)
            loss.backward(); opt.step()
        model.eval()
        with torch.no_grad():
            vd, vw, vm, vy = [x for x in next(iter(DataLoader(valid, batch_size=len(valid))))]
            vp = model(vd, vw, vm)
            val = float(correlation_loss(vp, vy))
        print(f"epoch={epoch:03d} train_n={split} valid_n={n-split} val_loss={val:.6f}")
        if val < best:
            best, stale = val, 0
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            torch.save({"model": model.state_dict(), "args": vars(args), "n": n}, args.out)
        else:
            stale += 1
            if stale >= 10: break
    print(f"saved={args.out} best_val_loss={best:.6f} samples={n}")


if __name__ == "__main__":
    main()

