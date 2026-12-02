# -*- coding: utf-8 -*-
"""Probe DataBull REST endpoints needed by the AGRU ETF-rotation reproduction."""
import os
import json

import requests

KEY = os.environ.get("DATABULL_API_KEY", "").strip()
if not KEY:
    raise SystemExit("DATABULL_API_KEY missing")

BASE = "https://api.databull.cn"
H = {"Authorization": f"Bearer {KEY}"}

CASES = [
    ("stock_history", "/cn/stock/history",
     {"symbol": "600519", "start_date": "20240102", "end_date": "20240110", "adj": "back"}),
    ("stock_history_none", "/cn/stock/history",
     {"symbol": "600519", "start_date": "20240102", "end_date": "20240110", "adj": "none"}),
    ("index_history", "/cn/index/history",
     {"symbol": "000300", "start_date": "20240102", "end_date": "20240110"}),
    ("index_list", "/cn/index/list", {"page": 1, "page_size": 5}),
    ("index_constituents", "/cn/index/constituents", {"symbol": "000300", "page": 1, "page_size": 5}),
    ("stocks", "/cn/stocks", {"page": 1, "page_size": 5}),
    ("etf_list", "/cn/etfs/", {"page": 1, "page_size": 5}),
    ("etf_info", "/cn/etfs/info", {"symbol": "510300"}),
    ("etf_history", "/cn/etf/history",
     {"symbol": "510300", "start_date": "20240102", "end_date": "20240110", "adj": "back"}),
    ("etf_composition", "/cn/etfs/etf_composition", {"symbol": "510300"}),
    ("trading_calendar", "/cn/tick/trading_calendar", {"start_date": "20240102", "end_date": "20240110"}),
]

for name, path, params in CASES:
    try:
        r = requests.get(BASE + path, params=params, headers=H, timeout=25)
        body = r.text[:260].replace("\n", " ")
        print(f"[{r.status_code}] {name:<20} {path}")
        print(f"        {body}")
    except Exception as e:  # noqa: BLE001
        print(f"[ERR] {name:<20} {type(e).__name__}: {str(e)[:120]}")
    print("-" * 90)
