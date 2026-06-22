# FX & Equity Analysis Canon

The deterministic logic in this skill's scripts draws on standard market
analysis conventions, kept intentionally simple (no proprietary indicators,
no curve-fitted thresholds) so the math is auditable.

## Pips

A pip is the smallest standardized price move for a quoted FX pair.
- Pairs quoted to 4 decimal places (most majors, e.g. EUR/USD): 1 pip = 0.0001
- Pairs quoted to 2 decimal places (JPY crosses, and PKR-style quotes like
  USD/PKR): 1 pip = 0.01

`fx_rate_analyzer.py` takes `pip_size` explicitly rather than inferring it
from the pair name — guessing from a currency code is fragile (broker
quote conventions vary), and an explicit field is one line of JSON.

## Daily % change and "sharp move" framing

`change_pct = (current - previous_close) / previous_close * 100`. This is
the standard definition used across financial data providers (e.g.
Bloomberg, Yahoo Finance "change %" fields). The `SHARP_MOVE` flag in both
analyzers is a configurable-in-code heuristic, not a market-standard
threshold — 1% for FX and 3% for PSX equities reflect typical daily
volatility bands for major-pair FX vs. small/mid-cap PSX names
respectively. Treat the constants (`SHARP_MOVE_PCT` in
`psx_quote_analyzer.py`, the `1.0` literal in `fx_rate_analyzer.py`) as
tunable, not authoritative.

## Volatility (standard deviation of returns)

`fx_rate_analyzer.py` reports the population standard deviation
(`statistics.pstdev`) of period-over-period percentage returns — the
textbook historical volatility measure used in risk and options pricing
literature (Hull). It is NOT annualized; multiply by `sqrt(252)` for daily
data (or `sqrt(12)` for monthly) to compare against annualized volatility
figures quoted elsewhere.

## Simple moving averages and trend

SMA5/SMA20 crossover (5-period vs. 20-period simple moving average) is one
of the oldest and most widely taught trend-following signals in technical
analysis (Murphy, *Technical Analysis of the Financial Markets*). It is a
lagging indicator — by construction it confirms a trend already underway
rather than predicting one. The tools report `INSUFFICIENT_HISTORY` rather
than a forced verdict when fewer than 5/20 data points are available,
deliberately avoiding a false signal from a short window.

## Volume confirmation

`psx_quote_analyzer.py`'s `volume_ratio` (current volume / 30-day average
volume) and the `MOMENTUM_CONFIRMED_BY_VOLUME` vs.
`MOVE_UNCONFIRMED_BY_VOLUME` distinction follows standard technical-analysis
practice: a price move on volume well above average is read as more likely
to persist than the same move on thin volume (Murphy; Edwards & Magee,
*Technical Analysis of Stock Trends*). The 1.5x threshold is a commonly
cited starting point for "above-average" volume, not a universal constant.

## 52-week range positioning

`dist_from_52w_high_pct` / `dist_from_52w_low_pct` are simple percentage
distances from the trailing 52-week high/low — a standard field on most
equity quote pages, used here as a quick "where in its own range is this
trading" check rather than a signal on its own.

## What this skill deliberately does not do

No RSI, MACD, Bollinger Bands, or other oscillators are implemented. Adding
them would multiply the parameter-tuning surface (lookback periods,
overbought/oversold thresholds) well past what a deterministic, stdlib-only
tool can responsibly hardcode as "the" right setting — that judgment call
belongs to the user/analyst, not the script.

## Sources

1. Hull, J. *Options, Futures, and Other Derivatives* — historical volatility definition.
2. Murphy, J. *Technical Analysis of the Financial Markets* — moving averages, volume confirmation.
3. Edwards, R. & Magee, J. *Technical Analysis of Stock Trends* — volume/price move confirmation.
4. Investopedia, "What Is a Pip in Forex Trading?" — https://www.investopedia.com/terms/p/pip.asp
5. Investopedia, "52-Week High/Low" — https://www.investopedia.com/terms/1/52weekhighlow.asp
6. CFA Institute, Quantitative Methods curriculum — standard deviation of returns as a risk measure.
