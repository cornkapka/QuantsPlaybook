# Tushare 接口探测报告

- 生成时间：2026-12-02 15:51:44
- 解释器：`D:\anaconda\envs\ldw\python.exe`
- tushare：1.4.24

## 接口探测

| 接口 | 状态 | 行数 | 起 | 止 | 备注 |
|---|---|---:|---|---|---|
| trade_cal | FAIL | 0 |  |  | Exception: 抱歉，您访问接口(trade_cal)频率超限(5次/天)，具体频次详情：https://tushare.pro/document/1?doc_id=108。 |
| stock_basic_L | OK | 5581 |  |  |  |
| stock_basic_D | FAIL | 0 |  |  | Exception: 抱歉，您访问接口(stock_basic)频率超限(1次/分钟)，具体频次详情：https://tushare.pro/document/1?doc_id=108。 |
| daily | OK | 22 | 20240102 | 20240131 |  |
| adj_factor | OK | 22 | 20240102 | 20240131 |  |
| namechange | FAIL | 0 |  |  | Exception: 抱歉，您访问接口(namechange)频率超限(5次/天)，具体频次详情：https://tushare.pro/document/1?doc_id=108。 |
| suspend_d | FAIL | 0 |  |  | Exception: 抱歉，您没有接口(suspend_d)访问权限，权限的具体详情访问：https://tushare.pro/document/1?doc_id=108。 |
| stk_limit | FAIL | 0 |  |  | Exception: 抱歉，您没有接口(stk_limit)访问权限，权限的具体详情访问：https://tushare.pro/document/1?doc_id=108。 |
| index_basic_SSE | OK | 208 |  |  |  |
| index_basic_CSI | FAIL | 0 |  |  | Exception: 抱歉，您访问接口(index_basic)频率超限(1次/分钟)，具体频次详情：https://tushare.pro/document/1?doc_id=108。 |
| index_daily_000300 | FAIL | 0 |  |  | Exception: 抱歉，您访问接口(index_daily)频率超限(5次/天)，具体频次详情：https://tushare.pro/document/1?doc_id=108。 |
| index_daily_H00300.CSI | FAIL | 0 |  |  | Exception: 抱歉，您访问接口(index_daily)频率超限(1次/分钟)，具体频次详情：https://tushare.pro/document/1?doc_id=108。 |
| index_daily_000300.SH | FAIL | 0 |  |  | Exception: 抱歉，您访问接口(index_daily)频率超限(1次/分钟)，具体频次详情：https://tushare.pro/document/1?doc_id=108。 |
| index_weight_000300 | FAIL | 0 |  |  | Exception: 抱歉，您没有接口(index_weight)访问权限，权限的具体详情访问：https://tushare.pro/document/1?doc_id=108。 |
| fund_basic_E | FAIL | 0 |  |  | Exception: 抱歉，您没有接口(fund_basic)访问权限，权限的具体详情访问：https://tushare.pro/document/1?doc_id=108。 |
| fund_share_510300 | FAIL | 0 |  |  | Exception: 抱歉，您没有接口(fund_share)访问权限，权限的具体详情访问：https://tushare.pro/document/1?doc_id=108。 |
| fund_daily_510300 | FAIL | 0 |  |  | Exception: 抱歉，您没有接口(fund_daily)访问权限，权限的具体详情访问：https://tushare.pro/document/1?doc_id=108。 |
| weight_000300.SH | FAIL | 0 |  |  | Exception: 抱歉，您没有接口(index_weight)访问权限，权限的具体详情访问：https://tushare.pro/document/1?doc_id=108。 |
| weight_000905.SH | FAIL | 0 |  |  | Exception: 抱歉，您没有接口(index_weight)访问权限，权限的具体详情访问：https://tushare.pro/document/1?doc_id=108。 |
| weight_000852.SH | FAIL | 0 |  |  | Exception: 抱歉，您没有接口(index_weight)访问权限，权限的具体详情访问：https://tushare.pro/document/1?doc_id=108。 |
| weight_000985.CSI | FAIL | 0 |  |  | Exception: 抱歉，您没有接口(index_weight)访问权限，权限的具体详情访问：https://tushare.pro/document/1?doc_id=108。 |
| weight_000016.SH | FAIL | 0 |  |  | Exception: 抱歉，您没有接口(index_weight)访问权限，权限的具体详情访问：https://tushare.pro/document/1?doc_id=108。 |
| weight_399006.SZ | FAIL | 0 |  |  | Exception: 抱歉，您没有接口(index_weight)访问权限，权限的具体详情访问：https://tushare.pro/document/1?doc_id=108。 |
| weight_000688.SH | FAIL | 0 |  |  | Exception: 抱歉，您没有接口(index_weight)访问权限，权限的具体详情访问：https://tushare.pro/document/1?doc_id=108。 |
| weight_931079.CSI | FAIL | 0 |  |  | Exception: 抱歉，您没有接口(index_weight)访问权限，权限的具体详情访问：https://tushare.pro/document/1?doc_id=108。 |

## 字段明细

- **stock_basic_L**：ts_code, symbol, name, area, industry, list_date, delist_date
- **daily**：ts_code, trade_date, open, high, low, close, pre_close, change, pct_chg, vol, amount
- **adj_factor**：ts_code, trade_date, adj_factor
- **index_basic_SSE**：ts_code, name, market, publisher, category, base_date, base_point, list_date

## 指数权重覆盖抽查（2020 全年）

| 指数 | 行数 | 可用 |
|---|---:|---|
| 000300.SH | 0 | 否 |
| 000905.SH | 0 | 否 |
| 000852.SH | 0 | 否 |
| 000985.CSI | 0 | 否 |
| 000016.SH | 0 | 否 |
| 399006.SZ | 0 | 否 |
| 000688.SH | 0 | 否 |
| 931079.CSI | 0 | 否 |