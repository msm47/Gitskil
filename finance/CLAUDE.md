# Finance Skills - Claude Code Guidance

This guide covers the 4 production-ready finance skills and their Python automation tools.

## Finance Skills Overview

**Available Skills:**
1. **financial-analyst/** - Financial statement analysis, ratio analysis, DCF valuation, budgeting, forecasting (4 Python tools)
2. **saas-metrics-coach/** - SaaS financial health: ARR, MRR, churn, CAC, LTV, NRR, Quick Ratio, 12-month projections (3 Python tools)
3. **business-investment-advisor/** - Investment thesis evaluation, ROI modeling, capital allocation guidance
4. **forex-psx-tracker/** - FX rate and PSX (Pakistan Stock Exchange) equity quote analysis: daily move, pip movement, volatility, SMA trend, volume-spike detection, and threshold-based alerting for scheduled fetch-analyze-alert automation (3 Python tools)

**Total Tools:** 10 Python automation tools, 8 knowledge bases, 10 templates

**Commands:** 3 (`/financial-health`, `/saas-health`, `/forex-psx-check`)

## Python Automation Tools

### 1. Ratio Calculator (`financial-analyst/scripts/ratio_calculator.py`)

**Purpose:** Calculate and interpret financial ratios from statement data

**Features:**
- Profitability ratios (ROE, ROA, Gross/Operating/Net Margin)
- Liquidity ratios (Current, Quick, Cash)
- Leverage ratios (Debt-to-Equity, Interest Coverage, DSCR)
- Efficiency ratios (Asset/Inventory/Receivables Turnover, DSO)
- Valuation ratios (P/E, P/B, P/S, EV/EBITDA, PEG)
- Built-in interpretation and benchmarking

**Usage:**
```bash
python financial-analyst/scripts/ratio_calculator.py financial_data.json
python financial-analyst/scripts/ratio_calculator.py financial_data.json --format json
```

### 2. DCF Valuation (`financial-analyst/scripts/dcf_valuation.py`)

**Purpose:** Discounted Cash Flow enterprise and equity valuation

**Features:**
- Revenue and cash flow projections
- WACC calculation (CAPM-based)
- Terminal value (perpetuity growth and exit multiple methods)
- Enterprise and equity value derivation
- Two-way sensitivity analysis
- No external dependencies (uses math/statistics)

**Usage:**
```bash
python financial-analyst/scripts/dcf_valuation.py valuation_data.json
python financial-analyst/scripts/dcf_valuation.py valuation_data.json --format json
```

### 3. Budget Variance Analyzer (`financial-analyst/scripts/budget_variance_analyzer.py`)

**Purpose:** Analyze actual vs budget vs prior year performance

**Features:**
- Variance calculation (actual vs budget, actual vs prior year)
- Materiality threshold filtering
- Favorable/unfavorable classification
- Department and category breakdown

**Usage:**
```bash
python financial-analyst/scripts/budget_variance_analyzer.py budget_data.json
python financial-analyst/scripts/budget_variance_analyzer.py budget_data.json --format json
```

### 4. Forecast Builder (`financial-analyst/scripts/forecast_builder.py`)

**Purpose:** Driver-based revenue forecasting and cash flow projection

**Features:**
- Driver-based revenue forecast model
- 13-week cash flow projection
- Scenario modeling (base/bull/bear)
- Trend analysis from historical data

**Usage:**
```bash
python financial-analyst/scripts/forecast_builder.py forecast_data.json
python financial-analyst/scripts/forecast_builder.py forecast_data.json --format json
```

### 5. FX Rate Analyzer (`forex-psx-tracker/scripts/fx_rate_analyzer.py`)

**Purpose:** Analyze a currency-pair snapshot for daily move, pips, volatility, and trend

**Features:**
- Daily change and pip movement (explicit `pip_size`, not inferred)
- Historical volatility (stdev of daily % returns)
- SMA5/SMA20 trend read (UPTREND/DOWNTREND/RANGE)
- Graceful degradation when history is short (`INSUFFICIENT_HISTORY`)

**Usage:**
```bash
python forex-psx-tracker/scripts/fx_rate_analyzer.py assets/sample_fx_data.json
python forex-psx-tracker/scripts/fx_rate_analyzer.py assets/sample_fx_data.json --format json
```

### 6. PSX Quote Analyzer (`forex-psx-tracker/scripts/psx_quote_analyzer.py`)

**Purpose:** Analyze a PSX equity quote for daily move, volume confirmation, and trend

**Features:**
- Daily change vs. previous close
- Volume-spike detection vs. 30-day average (1.5x threshold)
- SMA5/SMA20 trend + 52-week range positioning
- Momentum-confirmed-by-volume vs. unconfirmed verdicts

**Usage:**
```bash
python forex-psx-tracker/scripts/psx_quote_analyzer.py assets/sample_psx_data.json
python forex-psx-tracker/scripts/psx_quote_analyzer.py assets/sample_psx_data.json --format json
```

### 7. Threshold Alert Checker (`forex-psx-tracker/scripts/threshold_alert_checker.py`)

**Purpose:** Evaluate a mixed FX/PSX watchlist against per-item alert thresholds

**Features:**
- ALERT/WATCH/OK verdict per item (above/below/max-daily-change thresholds)
- `--fail-on-alert` exit code 2, for cron/CI automation
- Designed as the decision step of a scheduled fetch-analyze-alert loop (see `forex-psx-tracker/references/automation_patterns.md`)

**Usage:**
```bash
python forex-psx-tracker/scripts/threshold_alert_checker.py assets/watchlist_template.json
python forex-psx-tracker/scripts/threshold_alert_checker.py assets/watchlist_template.json --fail-on-alert
```

## Quality Standards

**All finance Python tools must:**
- Use standard library only (math, statistics, json, argparse)
- Support both JSON and human-readable output via `--format` flag
- Provide clear error messages for invalid input
- Return appropriate exit codes
- Process files locally (no API calls) — for forex-psx-tracker, live data is fetched by Claude *before* the script runs (see `forex-psx-tracker/references/data_source_integration.md`); the script itself never makes a network call
- Include argparse CLI with `--help` support

## Related Skills

- **C-Level:** Strategic financial decision-making -> `../c-level-advisor/`
- **Business & Growth:** Revenue operations, sales metrics -> `../business-growth/`
- **Product Team:** Budget allocation, RICE scoring -> `../product-team/`

---

**Last Updated:** May 10, 2026
**Skills Deployed:** 3/3 finance skills production-ready
**Total Tools:** 7 Python automation tools
**Commands:** /financial-health, /saas-health
