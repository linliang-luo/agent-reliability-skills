#!/usr/bin/env python3
"""Precomputed indicators from wmshare (guest/public-pool). Venv python only.

Usage:
  indicators.py 600519                       # snapshot indicators + fundamentals
  indicators.py 00700                        # HK: snapshot indicators only
  indicators.py AAPL --json                  # US: snapshot indicators only
  indicators.py 600519 --codes ROE_TTM,GM,PE_TTM --freq quarter --periods 8

Two layers, both from wmshare's server-side precomputed store:
  1. kline.snapshot — latest derived indicators for CN/HK/US stocks:
     close, percent, MA20/60/120, 5/10/20/90-day change, 1y ROI, volume
     ratio, market value. Percent-like fields are decimal fractions in the
     raw payload and are shown here as %.
  2. metric.history — multi-period fundamentals (CN A-shares only):
     ROE_TTM, gross margin, PE_TTM etc. by annual or quarterly axis.
Guest pool: shared anonymous quota, cold first call can take ~25s.
"""
import argparse
import json
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from quote import normalize  # noqa: E402
from wmshare_quote import INDEX_KEYS, client  # noqa: E402

DEFAULT_CODES = ["ROE_TTM", "GM", "PE_TTM", "PB_TTM", "PS_TTM", "TR_TTM"]


def resolve(sym):
    """Return (market, wmshare_symbol, sina_code) or raise ValueError."""
    code = normalize(sym)
    if code in INDEX_KEYS:
        raise ValueError("indices have no indicator set; use quote.py for index levels")
    if code.startswith("gb_"):
        t = code[3:]
        if t.startswith("$"):
            raise ValueError("indices have no indicator set; use quote.py for index levels")
        return "us", t.upper(), code
    if code.startswith("rt_hk"):
        return "hk", code[5:], code
    if len(code) == 8 and code[:2] in ("sh", "sz", "bj") and code[2:].isdigit():
        return "cn", code[2:], code
    raise ValueError(f"cannot resolve symbol: {sym}")


def pct_disp(x):
    return None if x is None else round(float(x) * 100, 2)


def snapshot_block(market, sym):
    snap = client(market).call("kline.snapshot", sym=sym)
    if not isinstance(snap, dict) or snap.get("close") is None:
        raise RuntimeError("wmshare: empty snapshot")
    return {
        "symbol": snap.get("symbol") or sym, "name": snap.get("name"),
        "industry": snap.get("industry"), "kline_date": snap.get("kline_date"),
        "close": snap.get("close"), "pct": pct_disp(snap.get("percent")),
        "ma20": snap.get("ma20"), "ma60": snap.get("ma60"), "ma120": snap.get("ma120"),
        "ma60_up": snap.get("ma60_up"),
        "chg_5d_pct": pct_disp(snap.get("chg_5d")), "chg_10d_pct": pct_disp(snap.get("chg_10d")),
        "chg_20d_pct": pct_disp(snap.get("chg_20d")), "chg_90d_pct": pct_disp(snap.get("chg_90d")),
        "roi_1y_pct": pct_disp(snap.get("roi_1y")),
        "vol_ratio_5": snap.get("vol_ratio_5"),
        "volume": snap.get("volume"), "amount": snap.get("amount"),
        "mv": snap.get("mv"), "mv_free": snap.get("mv_free"),
        "is_st": snap.get("is_st"), "is_suspend": snap.get("is_suspend"),
        "source": "wmshare",
    }


def fundamentals_block(sym, codes, freq, periods):
    rows = client("cn").call("metric.history", sym=sym, codes=codes, freq=freq, periods=periods)
    return rows if isinstance(rows, list) else []


def fmt(v, nd=2):
    return "-" if v is None else f"{v:,.{nd}f}"


def spct(v):
    return "-" if v is None else f"{v:+.2f}%"


def table(snap, fund):
    lines = [
        f"{snap['name']} [{snap['symbol']}] indicators (wmshare precomputed, kline_date {snap['kline_date']})",
        f"close {fmt(snap['close'])} ({spct(snap['pct'])})",
        f"MA20 {fmt(snap['ma20'])} | MA60 {fmt(snap['ma60'])} | MA120 {fmt(snap['ma120'])} | MA60 trend {'up' if snap['ma60_up'] else 'down/flat'}",
        f"chg 5d {spct(snap['chg_5d_pct'])} | 10d {spct(snap['chg_10d_pct'])} | 20d {spct(snap['chg_20d_pct'])} | 90d {spct(snap['chg_90d_pct'])} | 1y ROI {spct(snap['roi_1y_pct'])}",
        f"vol_ratio_5 {fmt(snap['vol_ratio_5'])} | mv {fmt(snap['mv'], 0)} | mv_free {fmt(snap['mv_free'], 0)}",
    ]
    if fund:
        codes = list(fund[-1]["values"].keys())
        lines.append("fundamentals (metric.history):")
        lines.append("period      " + "  ".join(f"{c.replace('$', ''):>10}" for c in codes))
        for row in fund:
            vals = row["values"]
            lines.append(f"{row['period']:<12}" + "  ".join(
                f"{vals.get(c):>10.3f}" if isinstance(vals.get(c), (int, float)) else f"{'-':>10}" for c in codes))
        lines.append("note: ratios (ROE/GM) are decimals, PE/PB/PS are multiples, TR is revenue in yuan.")
    return "\n".join(lines)


def main(argv):
    ap = argparse.ArgumentParser(description="wmshare precomputed indicators")
    ap.add_argument("symbol")
    ap.add_argument("--codes", default=",".join(DEFAULT_CODES))
    ap.add_argument("--freq", default="annual", choices=["annual", "quarter"])
    ap.add_argument("--periods", type=int, default=5)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        market, sym, code = resolve(a.symbol)
    except ValueError as e:
        print(f"ERROR {e}")
        return 2
    try:
        snap = snapshot_block(market, sym)
    except Exception as e:
        print(f"ERROR wmshare snapshot failed: {type(e).__name__}: {str(e)[:200]}")
        return 1
    fund, fund_err = [], None
    if market == "cn":
        try:
            fund = fundamentals_block(sym, [c.strip() for c in a.codes.split(",") if c.strip()],
                                      a.freq, a.periods)
        except Exception as e:
            fund_err = f"{type(e).__name__}: {str(e)[:160]}"
    if a.json:
        out = {"input": a.symbol, "symbol": code, "market": market.upper(),
               "snapshot": snap, "fundamentals": fund}
        if fund_err:
            out["fundamentals_error"] = fund_err
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(table(snap, fund))
        if fund_err:
            print(f"fundamentals unavailable: {fund_err}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
