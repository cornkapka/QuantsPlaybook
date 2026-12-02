# -*- coding: utf-8 -*-
"""Probe Tushare Pro interfaces needed by the AGRU ETF-rotation reproduction.

Usage (PowerShell):
    $env:TUSHARE_TOKEN = "your_token"
    D:\\anaconda\\envs\\ldw\\python.exe scripts\\probe_tushare.py

Writes docs/tushare_probe.md with one row per interface: status, fields, sample,
row count and date coverage.  Never prints or stores the token itself.
"""
from __future__ import annotations

import os
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "tushare_probe.md"

TOKEN = os.environ.get("TUSHARE_TOKEN", "").strip()
TOKEN_FILE = ROOT / ".tushare_token"
if not TOKEN and TOKEN_FILE.exists():
    TOKEN = TOKEN_FILE.read_text(encoding="utf-8").strip()
if not TOKEN:
    print("ERROR: TUSHARE_TOKEN is empty. Either set the environment variable:")
    print('  $env:TUSHARE_TOKEN = "your_token"')
    print(f'or write the token (one line) into: {TOKEN_FILE}')
    sys.exit(2)

try:
    import tushare as ts
except ImportError:
    print("ERROR: tushare not installed in this interpreter:", sys.executable)
    sys.exit(2)

ts.set_token(TOKEN)
pro = ts.pro_api()
# 降低限频风险
ts.pro_api(TOKEN)

SLEEP = 1.2
rows: list[dict] = []


def probe(name: str, fn, **kwargs) -> pd.DataFrame | None:
    """Call one interface, record status, sleep to respect rate limits."""
    started = datetime.now().strftime("%H:%M:%S")
    try:
        df = fn(**kwargs)
        if df is None:
            df = pd.DataFrame()
        rec = {
            "interface": name,
            "status": "OK" if len(df) else "EMPTY",
            "rows": len(df),
            "fields": ", ".join(map(str, df.columns)) if len(df) else "",
            "sample_start": "",
            "sample_end": "",
            "note": "",
            "time": started,
        }
        date_col = next((c for c in ("trade_date", "ann_date", "end_date") if c in df.columns), None)
        if date_col and len(df):
            ds = sorted(str(x) for x in df[date_col].dropna().unique())
            rec["sample_start"], rec["sample_end"] = ds[0], ds[-1]
        rows.append(rec)
        print(f"[OK]   {name:<16} rows={len(df)}")
        time.sleep(SLEEP)
        return df
    except Exception as exc:  # noqa: BLE001
        msg = f"{type(exc).__name__}: {exc}"
        rows.append({
            "interface": name, "status": "FAIL", "rows": 0, "fields": "",
            "sample_start": "", "sample_end": "", "note": msg[:220], "time": started,
        })
        print(f"[FAIL] {name:<16} {msg[:160]}")
        time.sleep(SLEEP)
        return None


def main() -> None:
    print("interpreter:", sys.executable)
    print("tushare    :", ts.__version__)

    # 1. 基础连通性
    probe("trade_cal", pro.trade_cal, exchange="SSE",
          start_date="20250101", end_date="20250131")

    # 2. 股票清单（含退市）
    basic_l = probe("stock_basic_L", pro.stock_basic,
                    exchange="", list_status="L",
                    fields="ts_code,symbol,name,area,industry,list_date,delist_date")
    basic_d = probe("stock_basic_D", pro.stock_basic,
                    exchange="", list_status="D",
                    fields="ts_code,symbol,name,list_date,delist_date")
    if basic_l is not None:
        print(f"       上市 {len(basic_l)} 只；退市 {0 if basic_d is None else len(basic_d)} 只")

    # 3. 个股日线 / 复权因子
    probe("daily", pro.daily, ts_code="000001.SZ",
          start_date="20240102", end_date="20240131")
    probe("adj_factor", pro.adj_factor, ts_code="000001.SZ",
          start_date="20240102", end_date="20240131")

    # 4. ST 与停牌
    probe("namechange", pro.namechange, ts_code="000001.SZ")
    probe("suspend_d", pro.suspend_d, suspend_type="S",
          start_date="20240102", end_date="20240131")

    # 5. 涨跌停价（是否在权限内）
    probe("stk_limit", pro.stk_limit, ts_code="000001.SZ",
          start_date="20240102", end_date="20240131")

    # 6. 指数基础信息
    idx_sse = probe("index_basic_SSE", pro.index_basic, market="SSE")
    probe("index_basic_CSI", pro.index_basic, market="CSI")
    if idx_sse is not None and len(idx_sse):
        print(f"       SSE 指数 {len(idx_sse)} 只")

    # 7. 指数行情与全收益基准
    probe("index_daily_000300", pro.index_daily, ts_code="000300.SH",
          start_date="20240102", end_date="20240131")
    for code in ("H00300.CSI", "000300.SH"):
        probe(f"index_daily_{code}", pro.index_daily, ts_code=code,
              start_date="20240102", end_date="20240131")

    # 8. 指数成分权重（关键）
    probe("index_weight_000300", pro.index_weight, index_code="000300.SH",
          start_date="20240101", end_date="20240131")

    # 9. ETF 清单 / 规模 / 行情
    etf = probe("fund_basic_E", pro.fund_basic, market="E")
    if etf is not None and len(etf):
        print(f"       场内基金 {len(etf)} 只")
    probe("fund_share_510300", pro.fund_share, ts_code="510300.SH",
          start_date="20240101", end_date="20240131")
    probe("fund_daily_510300", pro.fund_daily, ts_code="510300.SH",
          start_date="20240102", end_date="20240131")

    # 10. 覆盖度抽查：常见指数在 2020 年是否有权重
    sample_indices = [
        "000300.SH", "000905.SH", "000852.SH", "000985.CSI",
        "000016.SH", "399006.SZ", "000688.SH", "931079.CSI",
    ]
    cover = []
    for code in sample_indices:
        df = probe(f"weight_{code}", pro.index_weight, index_code=code,
                   start_date="20200101", end_date="20201231")
        cover.append({"index": code, "rows": 0 if df is None else len(df)})

    # 写报告
    OUT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Tushare 接口探测报告",
        "",
        f"- 生成时间：{datetime.now():%Y-%m-%d %H:%M:%S}",
        f"- 解释器：`{sys.executable}`",
        f"- tushare：{ts.__version__}",
        "",
        "## 接口探测",
        "",
        "| 接口 | 状态 | 行数 | 起 | 止 | 备注 |",
        "|---|---|---:|---|---|---|",
    ]
    for r in rows:
        note = r["note"].replace("|", "/")
        lines.append(
            f"| {r['interface']} | {r['status']} | {r['rows']} | "
            f"{r['sample_start']} | {r['sample_end']} | {note} |"
        )
    lines += ["", "## 字段明细", ""]
    for r in rows:
        if r["fields"]:
            lines.append(f"- **{r['interface']}**：{r['fields']}")

    lines += ["", "## 指数权重覆盖抽查（2020 全年）", "",
              "| 指数 | 行数 | 可用 |", "|---|---:|---|"]
    for c in cover:
        lines.append(f"| {c['index']} | {c['rows']} | {'是' if c['rows'] else '否'} |")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\nWROTE:", OUT)

    ok = sum(1 for r in rows if r["status"] == "OK")
    print(f"接口可用 {ok}/{len(rows)}")


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        sys.exit(1)
