# Data Source Integration — Forex & PSX

This skill's Python tools are deterministic analyzers — they never call an
external API themselves (consistent with this repo's "algorithm over AI,
no API calls in scripts" standard). Getting live data into the tools is a
two-step job split between Claude and the script:

1. **Claude fetches** the snapshot (via the `WebFetch` tool, a documented
   `curl` command, or an MCP server) from a free-tier or BYOK source.
2. **Claude shapes** the response into the JSON contract the script expects
   (see `assets/sample_fx_data.json`, `assets/sample_psx_data.json`,
   `assets/watchlist_template.json`) and writes it to a file.
3. **The script analyzes** that file locally — no network access, no API
   key handling inside the tool, fully portable.

This keeps the skill's scripts free of credentials, rate-limit logic, and
network failure handling — all of that lives in the fetch step, which is
explicit and inspectable in the conversation or automation log.

## Forex data sources (free tier / no paid key required)

| Source | What it gives you | Notes | Confidence |
|---|---|---|---|
| [Frankfurter API](https://www.frankfurter.app/) | Daily ECB reference rates, no key required | Good for majors; ECB-sourced, daily (not intraday) | High |
| [exchangerate.host](https://exchangerate.host/) | Latest + historical + timeseries, free tier | Free tier has request limits; check current terms before automating | Moderate |
| [Open Exchange Rates](https://openexchangerates.org/) free plan | 1,000 req/month free, hourly updates | Requires a free API key (BYOK pattern) | Moderate |
| State Bank of Pakistan (SBP) interbank rates | Official PKR reference rates | Published as daily bulletins/PDF on sbp.org.pk; best for PKR-pair "official rate" cross-checks, not real-time | Moderate |

For `USD/PKR` specifically: cross-check a free global FX source against the
SBP daily rate sheet — PKR is thinly traded and quoted rates can diverge
from the interbank reference, especially around State Bank interventions.

## PSX data sources (free tier / no paid key required)

| Source | What it gives you | Notes | Confidence |
|---|---|---|---|
| [PSX Data Portal Services (DPS)](https://dps.psx.com.pk/) | Official live/EOD quotes, indices, announcements | The exchange's own public data portal; terms of use govern automated polling — read them before scheduling frequent requests | High |
| [PSX official site](https://www.psx.com.pk/) market summary pages | Daily market summary, sector indices | HTML pages, not a stable JSON API — treat as a fallback, not a primary automation source | Moderate |
| Community Python wrappers (e.g. PSX data libraries on PyPI/GitHub) | Convenience wrappers around DPS endpoints | Third-party, unofficial — vet the source code before depending on it for anything automated; pin a version | Low-Moderate |

PSX trading hours and holiday calendar matter for automation: scheduling a
fetch outside market hours will return a stale "last close" snapshot, not
a live quote — the tools here don't know the difference, so the schedule
(see `references/automation_patterns.md`) must account for it.

## Shaping the fetch into the tool contract

Minimal `fx_rate_analyzer.py` input:
```json
{
  "pair": "USD/PKR",
  "pip_size": 0.01,
  "current_rate": 281.50,
  "previous_close": 279.80,
  "history": [{"date": "2026-06-19", "rate": 279.80}]
}
```

Minimal `psx_quote_analyzer.py` input:
```json
{
  "symbol": "OGDC",
  "current_price": 102.35,
  "previous_close": 100.10,
  "volume": 1850000,
  "avg_volume_30d": 900000
}
```

`history` and the 52-week / volume fields are optional — the tools degrade
gracefully (report `INSUFFICIENT_HISTORY` / `UNKNOWN` rather than guessing)
when they're missing.

## Sources

1. Frankfurter API documentation — https://www.frankfurter.app/docs/
2. exchangerate.host documentation — https://exchangerate.host/documentation
3. Open Exchange Rates free plan terms — https://openexchangerates.org/plans
4. State Bank of Pakistan, Exchange Rates — https://www.sbp.org.pk/ecodata/rates/
5. PSX Data Portal Services — https://dps.psx.com.pk/
6. Pakistan Stock Exchange, official site — https://www.psx.com.pk/
