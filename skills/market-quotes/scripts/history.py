#!/usr/bin/env python3
"""Daily K-line history via AKShare (Sina-backed functions only).
Run with the skill venv:
  python3 history.py <symbol> [days=20] [--qfq] [--csv path]
Symbols: sh600519 / 600519 (A-share), sh000001 / sz399001 (A index, prefix required),
         NDX / SPX / DJI / IXIC (US index), AAPL (US stock), 00700 / hk00700 (HK stock).
"""
import re
import sys
import warnings
from datetime import date, timedelta
warnings.filterwarnings("ignore")
import akshare as ak

US_INDEX = {"NDX": ".NDX", "纳指100": ".NDX", "SPX": ".INX", "INX": ".INX", "标普500": ".INX",
            "DJI": ".DJI", "道指": ".DJI", "IXIC": ".IXIC", "纳指": ".IXIC"}
A_INDEX_PREFIX = ("sh000", "sz399", "sh880")


def load(sym, adjust):
    s = sym.strip()
    if s.upper() in US_INDEX or s in US_INDEX:
        return ak.index_us_daily_sina(symbol=US_INDEX.get(s.upper(), US_INDEX.get(s)))
    low = s.lower()
    if re.fullmatch(r"(hk)?\d{4,5}", low):
        return ak.stock_hk_hist_sina(symbol=low.replace("hk", "").zfill(5), adjust=adjust)
    if re.fullmatch(r"\d{6}", low):
        low = ("sh" if low[0] in "569" else "bj" if low[0] in "48" else "sz") + low
    if re.fullmatch(r"(sh|sz|bj)\d{6}", low):
        if low.startswith(A_INDEX_PREFIX):
            return ak.index_zh_daily_sina(symbol=low)
        start = (date.today() - timedelta(days=4000)).strftime("%Y%m%d")
        return ak.stock_zh_a_hist_sina(symbol=low, period="daily", start_date=start,
                                       end_date=date.today().strftime("%Y%m%d"), adjust=adjust)
    if re.fullmatch(r"[A-Za-z.\-]{1,10}", s):
        return ak.stock_us_hist_sina(symbol=s.upper(), adjust=adjust)
    raise SystemExit(f"unrecognized symbol: {sym}")


def main(a):
    if not a:
        print(__doc__)
        return 2
    sym = a[0]
    days = int(a[1]) if len(a) > 1 and a[1].isdigit() else 20
    adjust = "qfq" if "--qfq" in a else ""
    df = load(sym, adjust).tail(days)
    if "--csv" in a:
        path = a[a.index("--csv") + 1]
        df.to_csv(path, index=False)
        print(f"wrote {len(df)} rows to {path}")
    print(df.to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
