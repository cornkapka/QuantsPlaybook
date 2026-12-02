# -*- coding: utf-8 -*-
"""Round-2 AkShare probe: eastmoney channels after proxy disabled."""
import akshare as ak

TESTS = [
    ("stock_zh_a_hist(000001,hfq)", lambda: ak.stock_zh_a_hist(
        symbol="000001", period="daily", start_date="20240102", end_date="20240110", adjust="hfq")),
    ("index_zh_a_hist(000300)", lambda: ak.index_zh_a_hist(
        symbol="000300", period="daily", start_date="20240102", end_date="20240110")),
    ("stock_zh_a_spot_em", lambda: ak.stock_zh_a_spot_em()),
    ("fund_etf_spot_em", lambda: ak.fund_etf_spot_em()),
    ("fund_etf_hist_em(510300)", lambda: ak.fund_etf_hist_em(
        symbol="510300", period="daily", start_date="20240102", end_date="20240110", adjust="hfq")),
    ("stock_info_change_name(000001)", lambda: ak.stock_info_change_name(symbol="000001")),
    ("stock_zh_a_st_em", lambda: ak.stock_zh_a_st_em()),
    ("stock_info_sh_delist", lambda: ak.stock_info_sh_delist()),
    ("stock_info_sz_delist", lambda: ak.stock_info_sz_delist()),
    ("index_stock_cons_csindex(000300)", lambda: ak.index_stock_cons_csindex(symbol="000300")),
    ("fund_etf_category_sina(ETF基金)", lambda: ak.fund_etf_category_sina(symbol="ETF基金")),
]

print("akshare", ak.__version__)
for name, fn in TESTS:
    try:
        df = fn()
        cols = ", ".join(map(str, df.columns))[:140]
        print(f"[OK]   {name:<34} rows={len(df)}")
        print(f"       cols: {cols}")
    except Exception as e:  # noqa: BLE001
        print(f"[FAIL] {name:<34} {type(e).__name__}: {str(e)[:110]}")
