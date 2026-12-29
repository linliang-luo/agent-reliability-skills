#!/usr/bin/env python3
"""Realtime quotes, primary source Sina Finance (hq.sinajs.cn). Stdlib only.

Fallback chain for symbols Sina cannot serve: Tencent qt.gtimg.cn (tier 2,
5s timeout, auto-skipped while unreachable from this VM) then wmshare guest
pool (tier 3, via scripts/wmshare_quote.py under the skill .venv). Every
JSON row names its actual source in the "source" field.

Usage:
  quote.py 600519 sh000001 NDX SPX AAPL 00700 HSI      # readable table
  quote.py --json NDX 标普500                          # JSON
Symbol forms:
  A-share/index: 600519, sh600519, sz000001, 000001.SZ, aliases 上证指数/SHCOMP, 深证成指, 创业板指, 沪深300
  US: AAPL, gb_aapl, aliases NDX/纳指100, SPX/标普500, IXIC/纳指, DJI/道指, QQQ, SPY
  HK: 00700, hk00700, 0700.HK, aliases HSI/恒生指数, HSTECH/恒生科技
"""
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

ALIASES = {
    "NDX": "gb_$ndx", "NASDAQ100": "gb_$ndx", "纳指100": "gb_$ndx", "纳斯达克100": "gb_$ndx",
    "SPX": "gb_$inx", "SP500": "gb_$inx", "INX": "gb_$inx", "标普500": "gb_$inx", "标普": "gb_$inx",
    "IXIC": "gb_ixic", "NASDAQ": "gb_ixic", "纳指": "gb_ixic", "纳斯达克": "gb_ixic",
    "DJI": "gb_$dji", "DOW": "gb_$dji", "道指": "gb_$dji", "道琼斯": "gb_$dji",
    "上证指数": "sh000001", "上证": "sh000001", "SHCOMP": "sh000001",
    "深证成指": "sz399001", "深成指": "sz399001",
    "创业板指": "sz399006", "创业板": "sz399006",
    "沪深300": "sh000300", "HS300": "sh000300", "科创50": "sh000688",
    "HSI": "rt_hkHSI", "恒生指数": "rt_hkHSI", "恒指": "rt_hkHSI",
    "HSTECH": "rt_hkHSTECH", "恒生科技": "rt_hkHSTECH",
}

CST = timezone(timedelta(hours=8))


def suggest(name):
    """Resolve a Chinese/English company name via Sina suggest. Returns a code or None."""
    import urllib.parse
    url = ("https://suggest3.sinajs.cn/suggest/type=11,12,31,41&key="
           + urllib.parse.quote(name))
    req = urllib.request.Request(url, headers={"Referer": "https://finance.sina.com.cn",
                                               "User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            text = r.read().decode("gbk", errors="replace")
    except Exception:
        return None
    m = re.search(r'"(.*)"', text)
    if not m or not m.group(1):
        return None
    first = m.group(1).split(";")[0].split(",")
    if len(first) < 4:
        return None
    typ, code = first[1], first[3]
    if typ in ("11", "12"):
        return code  # sh600519 / sz...
    if typ == "41":
        return "gb_" + code.lower()
    if typ == "31":
        return "rt_hk" + code
    return None


def normalize(sym):
    s = sym.strip()
    if s in ALIASES:
        return ALIASES[s]
    if s.upper() in ALIASES:
        return ALIASES[s.upper()]
    if re.search(r"[^\x00-\x7f]", s):
        return suggest(s) or ("?" + s)
    low = s.lower()
    if re.fullmatch(r"(sh|sz|bj)\d{6}", low) or low.startswith("gb_"):
        return low
    if low.startswith("rt_hk"):
        return "rt_hk" + s[5:]
    if re.fullmatch(r"hk\d{1,5}", low):
        return "rt_hk" + low[2:].zfill(5)
    m = re.fullmatch(r"(\d{6})\.(sh|ss|sz|bj)", low)
    if m:
        ex = {"ss": "sh"}.get(m.group(2), m.group(2))
        return ex + m.group(1)
    m = re.fullmatch(r"(\d{1,5})\.hk", low)
    if m:
        return "rt_hk" + m.group(1).zfill(5)
    if re.fullmatch(r"\d{6}", s):
        if s[0] in "569" or s.startswith(("688", "900")):
            return "sh" + s
        if s[0] in "48":
            return "bj" + s
        return "sz" + s
    if re.fullmatch(r"\d{4,5}", s):
        return "rt_hk" + s.zfill(5)
    if re.fullmatch(r"[A-Za-z][A-Za-z.\-]{0,9}", s):
        return "gb_" + low.replace(".", "")
    return low


def fetch(codes):
    url = "https://hq.sinajs.cn/list=" + ",".join(codes)
    req = urllib.request.Request(url, headers={
        "Referer": "https://finance.sina.com.cn",
        "User-Agent": "Mozilla/5.0",
    })
    with urllib.request.urlopen(req, timeout=15) as r:
        text = r.read().decode("gbk", errors="replace")
    out = {}
    for m in re.finditer(r'var hq_str_(\S+?)="(.*?)";', text, re.S):
        out[m.group(1)] = m.group(2)
    return out


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def pct(price, prev):
    if price is None or not prev:
        return None
    return round((price - prev) / prev * 100, 3)


def parse_cn(code, p):
    price, prev = f(p[3]), f(p[2])
    if price == 0 and prev:  # suspended or pre-open
        price = None
    chg = round(price - prev, 4) if price is not None and prev else None
    return {
        "symbol": code, "market": "CN", "name": p[0], "price": price,
        "change": chg, "pct": pct(price, prev), "prev_close": prev,
        "open": f(p[1]), "high": f(p[4]), "low": f(p[5]),
        "volume": f(p[8]), "amount": f(p[9]),
        "time": f"{p[30]} {p[31]}", "tz": "Asia/Shanghai",
        "session_hint": cn_session(),
    }


def parse_us(code, p):
    price, prev = f(p[1]), f(p[26]) if len(p) > 26 else None
    return {
        "symbol": code, "market": "US", "name": p[0], "price": price,
        "change": f(p[4]), "pct": f(p[2]), "prev_close": prev,
        "open": f(p[5]), "high": f(p[6]), "low": f(p[7]),
        "high_52w": f(p[8]), "low_52w": f(p[9]), "volume": f(p[10]),
        "time": p[3], "tz": "Asia/Shanghai",
        "exchange_time": p[25] if len(p) > 25 else None,
        "session_hint": us_session(),
    }


def parse_hk(code, p):
    price, prev = f(p[6]), f(p[3])
    return {
        "symbol": code, "market": "HK", "name": p[1], "price": price,
        "change": f(p[7]), "pct": f(p[8]), "prev_close": prev,
        "open": f(p[2]), "high": f(p[4]), "low": f(p[5]),
        "high_52w": f(p[15]), "low_52w": f(p[16]),
        "volume": f(p[12]), "amount": f(p[11]),
        "time": f"{p[17].replace('/', '-')} {p[18]}", "tz": "Asia/Hong_Kong",
        "session_hint": hk_session(),
    }


def cn_session(now=None):
    n = now or datetime.now(CST)
    if n.weekday() >= 5:
        return "closed (weekend)"
    t = n.hour * 60 + n.minute
    if 9 * 60 + 15 <= t < 9 * 60 + 30:
        return "pre-open auction"
    if 9 * 60 + 30 <= t < 11 * 60 + 30 or 13 * 60 <= t < 15 * 60:
        return "trading"
    if 11 * 60 + 30 <= t < 13 * 60:
        return "lunch break"
    return "closed"


def hk_session(now=None):
    n = now or datetime.now(CST)
    if n.weekday() >= 5:
        return "closed (weekend)"
    t = n.hour * 60 + n.minute
    if 9 * 60 + 30 <= t < 12 * 60 or 13 * 60 <= t < 16 * 60:
        return "trading"
    if 12 * 60 <= t < 13 * 60:
        return "lunch break"
    return "closed"


def us_session(now=None):
    # Approximate US Eastern via DST rule (2nd Sun Mar to 1st Sun Nov). Holidays not handled.
    u = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    y = u.year
    def nth_sunday(month, n):
        d = datetime(y, month, 1, tzinfo=timezone.utc)
        d += timedelta(days=(6 - d.weekday()) % 7)
        return d + timedelta(weeks=n - 1)
    dst = nth_sunday(3, 2) + timedelta(hours=7) <= u < nth_sunday(11, 1) + timedelta(hours=6)
    et = u + timedelta(hours=-4 if dst else -5)
    if et.weekday() >= 5:
        return "closed (weekend, ET)"
    t = et.hour * 60 + et.minute
    if 4 * 60 <= t < 9 * 60 + 30:
        return "pre-market"
    if 9 * 60 + 30 <= t < 16 * 60:
        return "trading (regular session)"
    if 16 * 60 <= t < 20 * 60:
        return "after-hours"
    return "closed"


# ---------- tier 2: Tencent qt.gtimg.cn (auto-skipped while unreachable) ----------
# Field layout is Tencent's long-stable one; every parsed row is strictly
# validated (field count, numeric positive price, non-empty name) and any
# doubt discards the row, so a format surprise can never emit wrong numbers.
_TC_US_INDEX = {"$ndx": "usNDX", "$inx": "usINX", "ixic": "usIXIC", "$dji": "usDJI"}


def tencent_code(code):
    if code.startswith("gb_"):
        t = code[3:]
        return _TC_US_INDEX.get(t, "us" + t.upper())
    if code.startswith("rt_hk"):
        return "hk" + code[5:]
    return code


def _tc_time(raw, market):
    raw = (raw or "").strip()
    if market == "CN" and re.fullmatch(r"\d{14}", raw):
        return f"{raw[:4]}-{raw[4:6]}-{raw[6:8]} {raw[8:10]}:{raw[10:12]}:{raw[12:14]}"
    return raw.replace("/", "-")


def _tc_row(code, p, market):
    if len(p) < 35:
        return None
    price, prev = f(p[3]), f(p[4])
    name = p[1].strip()
    if not price or price <= 0 or not prev or not name:
        return None
    vol = f(p[6])
    row = {
        "symbol": code, "market": market, "name": name, "price": price,
        "change": f(p[31]), "pct": f(p[32]), "prev_close": prev,
        "open": f(p[5]), "high": f(p[33]), "low": f(p[34]),
        "volume": vol * 100 if (market == "CN" and vol is not None) else vol,
        "time": _tc_time(p[30], market),
        "tz": {"CN": "Asia/Shanghai", "HK": "Asia/Hong_Kong", "US": "America/New_York"}[market],
        "session_hint": {"CN": cn_session, "HK": hk_session, "US": us_session}[market](),
        "source": "tencent",
    }
    if market == "CN":
        amt = f(p[37]) if len(p) > 37 else None
        row["amount"] = amt * 10000 if amt is not None else None
    return row


def fetch_tencent(codes):
    """Batch-fetch via Tencent. Returns {sina_code: row}; {} on any failure."""
    if not codes:
        return {}
    tcodes = {c: tencent_code(c) for c in codes}
    url = "https://qt.gtimg.cn/q=" + ",".join(tcodes.values())
    req = urllib.request.Request(url, headers={
        "Referer": "https://gu.qq.com", "User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            text = r.read().decode("gbk", errors="replace")
    except Exception:
        return {}
    by_tc = {}
    for m in re.finditer(r'v_(\S+?)="(.*?)";', text, re.S):
        by_tc[m.group(1)] = m.group(2)
    out = {}
    for c in codes:
        body = by_tc.get(tcodes[c], "")
        if not body:
            continue
        market = "US" if c.startswith("gb_") else "HK" if c.startswith("rt_hk") else "CN"
        row = _tc_row(c, body.split("~"), market)
        if row:
            out[c] = row
    return out


# ---------- tier 3: wmshare guest pool (subprocess under the skill .venv) ----------
_HERE = os.path.dirname(os.path.abspath(__file__))
_VENV_PY = os.path.join(_HERE, "..", ".venv", "bin", "python")
_WMSHARE_HELPER = os.path.join(_HERE, "wmshare_quote.py")


def fetch_wmshare(codes):
    """Returns {code: row}; rows may carry "error". {} if the helper itself fails."""
    if not codes or not os.path.exists(_VENV_PY):
        return {}
    try:
        p = subprocess.run([_VENV_PY, _WMSHARE_HELPER], input=json.dumps(codes),
                           capture_output=True, text=True, timeout=300)
        rows = json.loads(p.stdout)
    except Exception:
        return {}
    return {r["symbol"]: r for r in rows if isinstance(r, dict) and "symbol" in r}


def quote(symbols):
    codes = [normalize(s) for s in symbols]
    bad = [c for c in codes if c.startswith("?")]
    good = [c for c in codes if not c.startswith("?")]
    fetch_err = None
    try:
        raw = fetch(good) if good else {}
    except Exception as e:  # network or HTTP failure: fall through to fallbacks
        raw, fetch_err = {}, e
    res = [None] * len(symbols)
    pending = []  # (res_index, input, code, sina_error)
    for i, (s, c) in enumerate(zip(symbols, codes)):
        if c in bad:
            res[i] = {"symbol": c, "input": s, "error": "name not found via Sina suggest"}
            continue
        body = raw.get(c, "")
        if not body:
            why = f"fetch failed: {fetch_err}" if fetch_err else "no data (unknown symbol or source empty)"
            pending.append((i, s, c, why))
            continue
        p = body.split(",")
        try:
            if c.startswith("gb_"):
                r = parse_us(c, p)
            elif c.startswith(("rt_hk", "hk")):
                r = parse_hk(c, p)
            else:
                r = parse_cn(c, p)
        except (IndexError, ValueError) as e:
            pending.append((i, s, c, f"parse failed: {e}"))
            continue
        r["source"] = "sina"
        r["input"] = s
        res[i] = r
    if pending:
        pcodes = [c for _, _, c, _ in pending]
        tmap = fetch_tencent(pcodes)
        wmap = fetch_wmshare([c for c in pcodes if c not in tmap])
        for i, s, c, why in pending:
            row = tmap.get(c) or wmap.get(c)
            if row and "error" not in row:
                row["input"] = s
                res[i] = row
            else:
                extra = f"; wmshare: {row['error']}" if row and "error" in row else ""
                res[i] = {"symbol": c, "input": s,
                          "error": f"{why}; tencent+wmshare fallback also failed{extra}"}
    return res


def fmt(v, nd=2):
    return "-" if v is None else f"{v:,.{nd}f}"


def table(rows):
    lines = []
    for r in rows:
        if "error" in r:
            lines.append(f"{r['input']} ({r['symbol']}): ERROR {r['error']}")
            continue
        sign = "+" if (r.get("change") or 0) > 0 else ""
        lines.append(
            f"{r['name']} [{r['symbol']}] {fmt(r['price'])}  {sign}{fmt(r['change'])} ({sign}{fmt(r['pct'])}%)"
            f" | prev {fmt(r['prev_close'])} open {fmt(r['open'])} high {fmt(r['high'])} low {fmt(r['low'])}"
            f" | {r['time']} {r['tz']}"
            + (f" / {r['exchange_time']}" if r.get("exchange_time") else "")
            + f" | {r['session_hint']}"
        )
    return "\n".join(lines)


def main(argv):
    as_json = "--json" in argv
    syms = [a for a in argv if a != "--json"]
    if not syms:
        print(__doc__)
        return 2
    rows = quote(syms)
    print(json.dumps(rows, ensure_ascii=False, indent=2) if as_json else table(rows))
    return 1 if all("error" in r for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
