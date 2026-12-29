"""AKShare smoke test for market_quotes skill (Sina-backed functions, AKShare 1.20.73).
Run: python3 <this file> [filter]
Avoids Eastmoney (*_em) push2 endpoints, which rate-limit this VM's IP."""
import sys
import warnings
warnings.filterwarnings("ignore")
import akshare as ak

tests = {
    "A-share daily K: stock_zh_a_hist_sina('sh600519', qfq)": lambda: ak.stock_zh_a_hist_sina(symbol="sh600519", period="daily", start_date="20261120", end_date="20261203", adjust="qfq"),
    "A index daily: index_zh_daily_sina('sh000001')": lambda: ak.index_zh_daily_sina(symbol="sh000001"),
    "US index daily: index_us_daily_sina('.NDX')": lambda: ak.index_us_daily_sina(symbol=".NDX"),
    "US index daily: index_us_daily_sina('.INX')": lambda: ak.index_us_daily_sina(symbol=".INX"),
    "US stock daily: stock_us_hist_sina('AAPL')": lambda: ak.stock_us_hist_sina(symbol="AAPL"),
    "HK stock daily: stock_hk_hist_sina('00700')": lambda: ak.stock_hk_hist_sina(symbol="00700"),
    "Financial abstract: stock_financial_abstract('600519')": lambda: ak.stock_financial_abstract(symbol="600519"),
}
only = sys.argv[1:]
for name, fn in tests.items():
    if only and not any(o in name for o in only):
        continue
    try:
        df = fn()
        print(f"OK   {name}: {len(df)} rows; cols={list(df.columns)[:9]}")
        print(df.tail(2).to_string()[:500])
    except Exception as e:
        print(f"FAIL {name}: {type(e).__name__}: {str(e)[:200]}")
    sys.stdout.flush()
