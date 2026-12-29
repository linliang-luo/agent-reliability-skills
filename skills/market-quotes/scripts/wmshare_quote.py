#!/usr/bin/env python3
"""wmshare (guest/public-pool) quote fallback for quote.py. Venv python only.

Reads a JSON list of Sina-style codes on stdin, writes a JSON list of row
dicts (same shape as quote.py's parsers) on stdout. Each row either carries
"source": "wmshare" or an "error" key. Never raises to the caller: per-symbol
failures come back as error rows.

Coverage (verified 2026-12-10 against the live guest pool):
  CN stocks, HK stocks, US stocks via kline.query_last_live (+ kline.snapshot
  for the name); five CN indices via kline.query_index_last_live with the
  index.* keys below. US/HK indices are NOT covered (no keys exist).
Guest pool notes: shared quota across all anonymous users; the first call in
a cold process can take ~25s, warm calls ~1-9s. US live bars carry no
change/asof, so prev_close/change are derived from percent and the time is
the ET session date.
"""
import json
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from quote import cn_session, hk_session, us_session  # noqa: E402

INDEX_KEYS = {
    "sh000001": ("index.shzs", "上证指数"),
    "sh000300": ("index.hs300", "沪深300"),
    "sz399001": ("index.szcz", "深证成指"),
    "sz399006": ("index.cybz", "创业板指"),
    "sh000688": ("index.star50", "科创50"),
}

_clients = {}


def client(market):
    if market not in _clients:
        import wmshare
        _clients[market] = wmshare.Client.anonymous(market=market, timeout=120, retries=1)
    return _clients[market]


def rnd(x, n=4):
    return None if x is None else round(float(x), n)


def stock_row(code, market, sym, tz, hint):
    cl = client(market)
    bar = cl.call("kline.query_last_live", sym=sym)
    if not isinstance(bar, dict) or bar.get("close") is None:
        return {"symbol": code, "error": "wmshare: empty live bar"}
    close = float(bar["close"])
    pct_frac = bar.get("percent")
    change = bar.get("change")
    if change is not None:
        change = float(change)
        prev = close - change
    elif pct_frac:
        prev = close / (1 + float(pct_frac))
        change = close - prev
    else:
        prev, change = None, None
    name = None
    try:
        snap = cl.call("kline.snapshot", sym=sym)
        if isinstance(snap, dict):
            name = snap.get("name")
    except Exception:
        pass
    asof = bar.get("asof") or bar.get("date") or ""
    return {
        "symbol": code, "market": market.upper(), "name": name or code,
        "price": close,
        "change": rnd(change),
        "pct": rnd(float(pct_frac) * 100, 3) if pct_frac is not None else None,
        "prev_close": rnd(prev),
        "open": bar.get("open"), "high": bar.get("high"), "low": bar.get("low"),
        "volume": bar.get("volume"), "amount": bar.get("amount"),
        "time": asof, "tz": tz, "session_hint": hint,
        "source": "wmshare",
    }


def index_row(code):
    key, name = INDEX_KEYS[code]
    bar = client("cn").call("kline.query_index_last_live", key=key)
    if not isinstance(bar, dict) or bar.get("close") is None:
        return {"symbol": code, "error": "wmshare: empty index bar"}
    close = float(bar["close"])
    change = bar.get("change")
    prev = close - float(change) if change is not None else None
    pct_frac = bar.get("percent")
    return {
        "symbol": code, "market": "CN", "name": name, "price": close,
        "change": rnd(change),
        "pct": rnd(float(pct_frac) * 100, 3) if pct_frac is not None else None,
        "prev_close": rnd(prev),
        "open": bar.get("open"), "high": bar.get("high"), "low": bar.get("low"),
        "volume": bar.get("volume"), "amount": bar.get("amount"),
        "time": bar.get("asof") or bar.get("date") or "", "tz": "Asia/Shanghai",
        "session_hint": cn_session(), "source": "wmshare",
    }


def one(code):
    try:
        if code in INDEX_KEYS:
            return index_row(code)
        if code.startswith("gb_"):
            ticker = code[3:]
            if ticker.startswith("$"):
                return {"symbol": code, "error": "wmshare: US indices not covered"}
            return stock_row(code, "us", ticker.upper(), "America/New_York", us_session())
        if code.startswith("rt_hk"):
            return stock_row(code, "hk", code[5:], "Asia/Hong_Kong", hk_session())
        if len(code) == 8 and code[:2] in ("sh", "sz", "bj") and code[2:].isdigit():
            return stock_row(code, "cn", code[2:], "Asia/Shanghai", cn_session())
        return {"symbol": code, "error": f"wmshare: unsupported code form {code}"}
    except Exception as e:
        return {"symbol": code, "error": f"wmshare failed: {type(e).__name__}: {str(e)[:160]}"}


def main():
    codes = json.load(sys.stdin)
    print(json.dumps([one(c) for c in codes], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
