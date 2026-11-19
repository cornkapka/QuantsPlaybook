"""Small offline smoke test for the QMT -> feature -> model path."""

from pathlib import Path
import sys

import torch

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from huatai_lowfreq.features import build_samples
from huatai_lowfreq.model import SharedGRUMultiTask, correlation_loss
from huatai_lowfreq.qmt_dat import read_qmt_daily, scan_qmt_file


def main() -> None:
    qmt = Path(r"E:\国金QMT交易端模拟\datadir\SZ\86400\000001.DAT")
    print("scan:", scan_qmt_file(qmt))
    daily = read_qmt_daily(qmt, "000001.SZ", adjust="front")
    samples = build_samples(daily, sample_stride=20)
    print("samples:", {k: v.shape for k, v in samples.items()})
    model = SharedGRUMultiTask()
    batch = {k: torch.from_numpy(samples[k][:8]) for k in ("day", "week", "month", "y")}
    pred = model(batch["day"], batch["week"], batch["month"])
    loss = correlation_loss(pred, batch["y"])
    print("prediction:", tuple(pred.shape), "loss:", float(loss.detach()))


if __name__ == "__main__":
    main()

