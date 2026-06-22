---
name: "forex-psx-tracker"
description: Analyzes Forex currency-pair rates and PSX (Pakistan Stock Exchange) equity quotes for daily move, volatility, moving-average trend, and volume-spike signals, and checks them against user-defined alert thresholds for automated monitoring. Use when tracking FX pairs (especially USD/PKR), monitoring PSX-listed stocks, building a watchlist with price/rate alerts, or setting up a scheduled fetch-analyze-alert automation loop. Also applicable when users mention currency rate monitoring, PSX stock alerts, exchange rate tracking, or building a forex/equity watch automation.
---

# Forex/PSX Tracker Skill

## Overview

Deterministic analysis toolkit for Forex rates and PSX (Pakistan Stock
Exchange) equity quotes. This skill does **not** call any market-data API
itself — consistent with this repo's "algorithm over AI, no API calls in
scripts" standard, the tools take a JSON snapshot (fetched by Claude via
`WebFetch`, `curl`, or an MCP server) and run deterministic analysis: daily
move, pip movement, volatility, moving-average trend, volume confirmation,
and threshold-based alerting.

"Integrate and automate forex/PSX with Claude" breaks into three pieces
this skill is built around:
1. **Integrate** — `references/data_source_integration.md` documents
   free-tier/BYOK data sources for FX (Frankfurter, exchangerate.host, Open
   Exchange Rates, SBP) and PSX (the official DPS portal), and the JSON
   contract each script expects.
2. **Analyze** — the three scripts below turn a snapshot into a verdict.
3. **Automate** — `references/automation_patterns.md` documents three ways
   to run the fetch → analyze → alert loop on a schedule (an in-session
   `/loop`, cron + headless Claude Code, or a GitHub Actions workflow).

## Workflow

### Phase 1: Source the data
- Pick a free-tier/BYOK source per `references/data_source_integration.md`.
- Fetch the current snapshot (and history, if trend/volatility analysis is
  wanted) via `WebFetch` or a documented `curl`/API call.
- Shape it into the JSON contract shown in `assets/sample_fx_data.json`
  (FX) or `assets/sample_psx_data.json` (PSX), or `assets/watchlist_template.json`
  (multi-item alerting).

### Phase 2: Analyze
- Run `fx_rate_analyzer.py` for a currency pair, or `psx_quote_analyzer.py`
  for an equity quote.
- Read the trend/volatility/volume verdict; cross-check against
  `references/fx_equity_analysis_canon.md` for what each field means and
  does not mean (these are lagging, descriptive signals — not predictions).

### Phase 3: Alert
- Build (or update) a watchlist per `assets/watchlist_template.json` with
  `above`/`below`/`max_daily_change_pct` thresholds per item.
- Run `threshold_alert_checker.py` to get ALERT/WATCH/OK per item plus a
  summary. Use `--fail-on-alert` so the exit code itself (`2` on any
  ALERT) is automation-friendly.

### Phase 4: Automate
- Pick a pattern from `references/automation_patterns.md` matched to how
  persistent the watch needs to be (in-session loop vs. cron vs. CI).
- Log every fetched snapshot + tool run as the audit trail — never let an
  LLM summary stand in for the underlying data point.

### Phase 5: Review
- Periodically revisit `watch_buffer_pct` and the alert thresholds — PKR
  pairs and PSX small-caps have different typical daily volatility, and a
  buffer tuned for one will be too noisy or too quiet for the other.

## Tools

### 1. FX Rate Analyzer (`scripts/fx_rate_analyzer.py`)

Analyzes a currency-pair snapshot for daily change, pips, volatility
(stdev of returns), and SMA5/SMA20 trend.

```bash
python3 scripts/fx_rate_analyzer.py --sample
python3 scripts/fx_rate_analyzer.py assets/sample_fx_data.json
python3 scripts/fx_rate_analyzer.py assets/sample_fx_data.json --format json
```

### 2. PSX Quote Analyzer (`scripts/psx_quote_analyzer.py`)

Analyzes a PSX equity quote for daily change, volume-spike detection
(vs. 30-day average), SMA5/SMA20 trend, and 52-week range positioning.

```bash
python3 scripts/psx_quote_analyzer.py --sample
python3 scripts/psx_quote_analyzer.py assets/sample_psx_data.json
python3 scripts/psx_quote_analyzer.py assets/sample_psx_data.json --format json
```

### 3. Threshold Alert Checker (`scripts/threshold_alert_checker.py`)

Evaluates a mixed FX/PSX watchlist against per-item thresholds, returning
ALERT/WATCH/OK per item and a summary. The decision step of an automation
loop.

```bash
python3 scripts/threshold_alert_checker.py --sample
python3 scripts/threshold_alert_checker.py assets/watchlist_template.json
python3 scripts/threshold_alert_checker.py assets/watchlist_template.json --fail-on-alert
```

## References

- `references/data_source_integration.md` — free-tier/BYOK FX and PSX data
  sources, and how to shape a fetch into each tool's JSON contract.
- `references/automation_patterns.md` — three scheduling patterns
  (in-session `/loop`, cron + headless Claude Code, GitHub Actions).
- `references/fx_equity_analysis_canon.md` — what each computed field means,
  its limits, and the canon it's drawn from.

## Assets

- `assets/sample_fx_data.json` — example `fx_rate_analyzer.py` input.
- `assets/sample_psx_data.json` — example `psx_quote_analyzer.py` input.
- `assets/watchlist_template.json` — example `threshold_alert_checker.py` input.
- `assets/alert_report_template.md` — fillable report template for a watch run.

## Quality Standards

- Stdlib-only (`json`, `statistics`, `argparse`) — no external dependencies.
- No network calls inside any script — data sourcing is documented as a
  separate, explicit step (see Overview).
- Every tool supports `--sample`, `--format text|json`, and `--help`.
- Degrades gracefully on missing optional fields (`INSUFFICIENT_HISTORY`,
  `UNKNOWN`) rather than guessing.

## Related Skills

- **finance/financial-analyst** — company-level valuation and ratio
  analysis (distinct: that's statement-driven, this is market-quote-driven).
- **finance/saas-metrics-coach** — SaaS unit economics (distinct domain).
- **engineering/loop** (skill) — interval-based prompt runner usable for
  Pattern 1 in `automation_patterns.md`.
