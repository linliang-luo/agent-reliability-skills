---
name: market-quotes
description: "Get realtime quotes and daily K-line history for A-shares, US stocks and indices (Nasdaq-100, S&P 500, Dow) and Hong Kong stocks from Sina Finance and AKShare, when the user asks about 行情, 股价, 指数, 涨跌 or price history."
---

# Stock and Index Quotes (A-share, US, HK)

## When to use

- Use when the user asks for a stock, ETF or index price, 行情, 涨跌, 收盘价, K线 or price history for A-shares, US markets (Nasdaq-100, S&P 500, Dow, Nasdaq Composite, US stocks) or Hong Kong.

- Never place trades or orders. This skill only reads public quotes.

## Get a realtime quote

- Run `python3 skills/market-quotes/scripts/quote.py <symbols...>` for a readable line per symbol, or add `--json` for structured output. Primary source is Sina Finance (hq.sinajs.cn); symbols Sina cannot serve automatically fall back to Tencent, then to the wmshare guest pool (see the data-sources note below). `quote.py` itself is Python stdlib only.

- Pass symbols in any of these forms. A-shares as `600519`, `sh600519` or `000001.SZ`. A indices with prefix, such as `sh000001` or `sz399001`, or the aliases 上证指数, 深证成指, 创业板指, 沪深300, 科创50. US as `AAPL`, `QQQ`, `SPY` or the aliases `NDX`/纳指100, `SPX`/标普500, `IXIC`/纳指, `DJI`/道指. HK as `00700`, `0700.HK` or the aliases `HSI`/恒生指数, `HSTECH`/恒生科技.

- Pass a Chinese or English company name (茅台, 英伟达, 腾讯控股) and the script resolves it through Sina suggest, taking the first match. Check the resolved code in the output, because a name can match an ETF or a different company.

- Note that a bare 6-digit number is treated as a stock, so `000001` means 平安银行 (sz000001), not 上证指数. Use `sh000001` or 上证指数 for the index.

- Read the `time` field, the `tz` field and the `session_hint` (trading, lunch break, closed, pre-market, after-hours). US quotes show Beijing time plus the exchange time in ET. The US session hint ignores US holidays.

- Data sources, wired as an automatic fallback chain in `quote.py` (per symbol: a symbol Sina cannot serve falls through to the next tier; every JSON row's `source` field names the source that actually served it):
  1. Sina `hq.sinajs.cn` — primary, realtime.
  2. Tencent `qt.gtimg.cn` — wired with a 5s timeout and strict row validation (field count, positive numeric price, non-empty name; any doubt discards the row), so it auto-skips while unreachable. The host is still unreachable from this VM (retested 2026-12-10 with correct params and headers via curl HTTPS/HTTP and urllib — all timed out, same as two earlier failures), so in practice this tier currently always skips and its parser could not be verified end-to-end from here. Tencent's alternate host `web.ifzq.gtimg.cn` IS reachable, but only its K-line and CN intraday-minute endpoints work; it has no realtime quote endpoint.
  3. wmshare 4.29.0 guest pool — integrated 2026-12-10 after the user explicitly approved running the package (it had been flagged by an execution-risk check). Runs via `scripts/wmshare_quote.py` under the skill `.venv` as a subprocess, so `quote.py` itself stays stdlib-only. Verified live 2026-12-10: CN/HK/US stocks (intraday `kline.query_last_live`) and five CN indices （上证/沪深300/深成指/创业板指/科创50 via `index.*` keys) return values identical to Sina's for the same symbols. NOT covered: US and HK indices (no index keys exist in wmshare), CN indices beyond the five, and name-based lookups. US live bars carry no change/asof, so prev_close/change are derived from percent and `time` is the ET session date. The guest pool is a shared anonymous quota: a cold first call can take ~25s (warm ~1-9s), calls occasionally time out at the default 30s (the helper uses timeout=120, retries=1), and heavy use may hit shared-pool limits — it is a fallback, not a primary.

## Get precomputed indicators (wmshare)

- Run `python3 skills/market-quotes/scripts/indicators.py <symbol> [--codes ROE_TTM,GM,PE_TTM,PB_TTM,PS_TTM,TR_TTM] [--freq annual|quarter] [--periods N] [--json]` for server-side precomputed indicators from the wmshare guest pool (user-approved package; see the data-sources note).
- Snapshot layer (CN/HK/US stocks): latest close and %, MA20/60/120 with MA60 trend flag, 5/10/20/90-day change, 1-year ROI, 5-day volume ratio, total/float market value, ST/suspension flags. The snapshot's `kline_date` is the last completed session in the store — it is a daily precompute, not a tick feed; use `quote.py` for the live level.
- Fundamentals layer (CN A-shares only, via `metric.history`): multi-period series for the requested metric codes — ratios like ROE_TTM and GM are decimals, PE_TTM/PB_TTM/PS_TTM are multiples, TR_TTM is revenue in yuan. Defaults are the six codes above over the last 5 annual periods; all six verified against 茅台 on 2026-12-10 (2025: ROE 32.5%, GM 91.2%, PE 20.9).
- Expect guest-pool latency (cold ~25s) and shared-quota failures; a failed fundamentals layer prints an error line but still returns the snapshot layer.

## Get history and fundamentals

- Run `python3 skills/market-quotes/scripts/history.py <symbol> [days] [--qfq] [--csv <path>]` for daily K-lines. It covers A-shares (`600519`), A indices (`sh000001`), US indices (`NDX`, `SPX`, `DJI`, `IXIC`), US stocks (`AAPL`) and HK stocks (`00700`).

- Use the venv's AKShare (1.20.73) directly for anything else, preferring the `*_sina` functions. Verified working here are `stock_zh_a_hist_sina`, `index_zh_daily_sina`, `index_us_daily_sina`, `stock_us_hist_sina`, `stock_hk_hist_sina`, `stock_financial_abstract` (A-share financial summary by report period).

- Avoid Eastmoney `*_em` functions such as `stock_zh_a_spot_em`. Their push2 servers rate-limited this VM on the first call. If one returns a rate-limit error, stop calling Eastmoney for that task.

- Expect many older AKShare names to raise an AttributeError that names the replacement function. Use the name it gives, and check its arguments with `inspect.signature`.

- Run `scripts/akshare_selftest.py` with the venv python to recheck which functions work after an AKShare upgrade.

- Note that the US daily history ends at the last completed session. Use `quote.py` for today's intraday level.

## Present the result

- Always state the data timestamp and its timezone, and say that intraday numbers keep moving when the market is open.

- Give price, change, percent change and previous close. Add open, high and low when useful.

- Cross-check with `browser_search` using the `finance` vertical when the number matters for a decision, the script errors, or the result looks off. Sina's US prev_close matched Reuters closes when this skill was built.

- Add a short "not investment advice" line only when the user is asking whether to buy or sell.

## Known gaps

- Tencent qt.gtimg.cn is unreachable from this VM (timeouts on every transport tried, most recently 2026-12-10). It is wired as tier 2 with a 5s timeout and strict validation, so it auto-skips; do not treat a `source: "tencent"` row as expected from this VM, and re-verify the parser end-to-end if the host ever becomes reachable. See the data-sources note above.

- wmshare fallback coverage stops at CN/HK/US stocks plus five CN indices; US/HK indices and other CN indices still depend on Sina alone. The wmshare guest pool is shared and can be slow or rate-limited, so a fallback quote can take ~15-30s end to end (5s Tencent skip + guest-pool calls).

- The `hk00700` code is a delayed feed. The script uses `rt_hk00700` instead.

