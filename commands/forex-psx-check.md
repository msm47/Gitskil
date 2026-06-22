---
name: forex-psx-check
description: Analyze FX rate / PSX equity quote snapshots and check a watchlist against alert thresholds. Usage: /forex-psx-check <fx|psx|watchlist> <data.json>
---

# /forex-psx-check

Analyze a Forex pair or PSX equity quote snapshot, or run a watchlist
through threshold-based alert checking. Data must already be fetched into
the JSON contract these tools expect — see `forex-psx-tracker/references/data_source_integration.md`
for free-tier/BYOK source options and the shaping step.

## Usage

```
/forex-psx-check fx <rate_data.json> [--format json|text]
/forex-psx-check psx <quote_data.json> [--format json|text]
/forex-psx-check watchlist <watchlist.json> [--format json|text] [--fail-on-alert]
```

## Examples

```
/forex-psx-check fx usd_pkr_snapshot.json
/forex-psx-check psx ogdc_quote.json --format json
/forex-psx-check watchlist my_watchlist.json --fail-on-alert
```

## Scripts
- `finance/skills/forex-psx-tracker/scripts/fx_rate_analyzer.py` — Daily move, pips, volatility, SMA trend for an FX pair
- `finance/skills/forex-psx-tracker/scripts/psx_quote_analyzer.py` — Daily move, volume-spike detection, SMA trend, 52-week range for a PSX equity
- `finance/skills/forex-psx-tracker/scripts/threshold_alert_checker.py` — ALERT/WATCH/OK verdicts for a mixed FX/PSX watchlist

## Skill Reference
→ `finance/skills/forex-psx-tracker/SKILL.md`

## Related Commands
- `/financial-health` — Company-level ratio/DCF/budget/forecast analysis
- `/saas-health` — SaaS-specific metrics
