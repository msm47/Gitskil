#!/usr/bin/env python3
"""
FX Rate Analyzer - stdlib-only.

Analyzes a currency pair snapshot (+ optional history) for daily move, pip
movement, volatility, and a moving-average trend read. Does NOT fetch rates
itself — feed it JSON pulled by Claude (WebFetch) or any free-tier FX API.
See references/data_source_integration.md for source options.

Usage:
    python3 fx_rate_analyzer.py --sample
    python3 fx_rate_analyzer.py rate_data.json
    python3 fx_rate_analyzer.py rate_data.json --format json
"""

import argparse
import json
import statistics
import sys

SAMPLE = {
    "pair": "USD/PKR",
    "pip_size": 0.01,
    "current_rate": 281.50,
    "previous_close": 279.80,
    "history": [
        {"date": "2026-06-15", "rate": 278.40},
        {"date": "2026-06-16", "rate": 278.65},
        {"date": "2026-06-17", "rate": 279.10},
        {"date": "2026-06-18", "rate": 279.55},
        {"date": "2026-06-19", "rate": 279.80},
    ],
}


def analyze(data: dict) -> dict:
    pair = data.get("pair", "UNKNOWN")
    pip_size = float(data.get("pip_size", 0.0001))
    current = float(data["current_rate"])
    previous = float(data.get("previous_close", current))
    history = data.get("history", [])

    change = current - previous
    change_pct = (change / previous * 100) if previous else 0.0
    pips = change / pip_size if pip_size else 0.0

    closes = [float(h["rate"]) for h in history if "rate" in h] + [current]
    returns = []
    for i in range(1, len(closes)):
        if closes[i - 1]:
            returns.append((closes[i] - closes[i - 1]) / closes[i - 1] * 100)

    volatility_pct = round(statistics.pstdev(returns), 4) if len(returns) >= 2 else None
    sma5 = round(statistics.fmean(closes[-5:]), 5) if len(closes) >= 5 else None
    sma20 = round(statistics.fmean(closes[-20:]), 5) if len(closes) >= 20 else None

    if sma5 is not None and sma20 is not None:
        trend = "UPTREND" if sma5 > sma20 else "DOWNTREND" if sma5 < sma20 else "RANGE"
    else:
        trend = "INSUFFICIENT_HISTORY"

    move_flag = "SHARP_MOVE" if abs(change_pct) >= 1.0 else "NORMAL"

    return {
        "pair": pair,
        "current_rate": current,
        "previous_close": previous,
        "change": round(change, 5),
        "change_pct": round(change_pct, 4),
        "pips": round(pips, 1),
        "volatility_pct_stdev": volatility_pct,
        "sma5": sma5,
        "sma20": sma20,
        "trend": trend,
        "move_flag": move_flag,
    }


def format_report(r: dict) -> str:
    lines = []
    lines.append("=" * 60)
    lines.append(f"FX RATE ANALYSIS — {r['pair']}")
    lines.append("=" * 60)
    lines.append(f"Current: {r['current_rate']}   Previous close: {r['previous_close']}")
    lines.append(f"Change: {r['change']:+} ({r['change_pct']:+.2f}%)  |  Pips: {r['pips']:+.1f}")
    lines.append(f"Move: {r['move_flag']}")
    if r["volatility_pct_stdev"] is not None:
        lines.append(f"Volatility (stdev of daily % returns): {r['volatility_pct_stdev']}%")
    lines.append(
        f"SMA5: {r['sma5']}   SMA20: {r['sma20']}   Trend: {r['trend']}"
    )
    lines.append("=" * 60)
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze an FX rate snapshot + history")
    parser.add_argument("input", nargs="?", help="Path to rate JSON file")
    parser.add_argument("--sample", action="store_true", help="Print sample input and exit")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args()

    if args.sample:
        print(json.dumps(SAMPLE, indent=2))
        return 0

    if not args.input:
        parser.error("input file required unless --sample is given")

    try:
        with open(args.input) as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"Error reading {args.input}: {e}", file=sys.stderr)
        return 1

    try:
        result = analyze(data)
    except (KeyError, ValueError, TypeError) as e:
        print(f"Error: invalid rate data — {e}", file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(format_report(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
