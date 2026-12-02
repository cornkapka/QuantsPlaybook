# -*- coding: utf-8 -*-
"""Quick AkShare capability probe for the AGRU ETF-rotation reproduction."""
import traceback

import akshare as ak

TESTS = [
    ("stock_zh_a_hist(hfq)", lambda: ak.stock_zh_a_hist(
        symbol="000001", period="daily", start_date="20240102", end_date="20240110", adjust="hfq")),
    ("index_zh_a_hist(000300)", lambda: ak.index_zh_a_hist(
        symbol="000300", period="daily", start_date="20240102", end_date="20240110")),
    ("index_stock_cons_weight_csindex(000300)", lambda: ak.index_stock_cons_weight_csindex(symbol="000300")),
    ("index_stock_cons_weight_csindex(000905)", lambda: ak.index_stock_cons_weight_csindex(symbol="000905")),
    ("fund_etf_spot_em", lambda: ak.fund_etf_spot_em()),
    ("fund_etf_hist_em(510300,hfq)", lambda: ak.fund_etf_hist_em(
        symbol="510300", period="daily", start_date="20240102", end_date="20240110", adjust="hfq")),
    ("stock_info_a_code_name", lambda: ak.stock_info_a_code_name()),
]

print("akshare", ak.__version__)
for name, fn in TESTS:
    try:
        df = fn()
        cols = ", ".join(map(str, df.columns))[:160]
        print(f"[OK]   {name:<42} rows={len(df)}")
        print(f"       cols: {cols}")
        if len(df):
            print(f"       head: {df.head(1).to_dict('records')[0]}"[:300])
    except Exception as e:  # noqa: BLE001
        print(f"[FAIL] {name:<42} {type(e).__name__}: {str(e)[:120]}")
    print("-" * 80)
