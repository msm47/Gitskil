#!/usr/bin/env python3
"""
PSX Quote Analyzer - stdlib-only.

Analyzes a Pakistan Stock Exchange (PSX) equity quote snapshot (+ optional
history) for daily move, volume-spike detection, moving averages, and
52-week range positioning. Does NOT fetch quotes itself — feed it JSON
pulled by Claude (WebFetch) or any free PSX data source. See
references/data_source_integration.md for source options.

Usage:
    python3 psx_quote_analyzer.py --sample
    python3 psx_quote_analyzer.py quote_data.json
    python3 psx_quote_analyzer.py quote_data.json --format json
"""

import argparse
import json
import statistics
import sys

SAMPLE = {
    "symbol": "OGDC",
    "current_price": 102.35,
    "previous_close": 100.10,
    "volume": 1850000,
    "avg_volume_30d": 900000,
    "year_high": 115.0,
    "year_low": 78.0,
    "history": [
        {"date": "2026-06-15", "close": 98.50},
        {"date": "2026-06-16", "close": 99.10},
        {"date": "2026-06-17", "close": 99.80},
        {"date": "2026-06-18", "close": 100.05},
        {"date": "2026-06-19", "close": 100.10},
    ],
}

VOLUME_SPIKE_RATIO = 1.5
SHARP_MOVE_PCT = 3.0


def analyze(data: dict) -> dict:
    symbol = data.get("symbol", "UNKNOWN")
    current = float(data["current_price"])
    previous = float(data.get("previous_close", current))
    volume = data.get("volume")
    avg_volume = data.get("avg_volume_30d")
    year_high = data.get("year_high")
    year_low = data.get("year_low")
    history = data.get("history", [])

    change = current - previous
    change_pct = (change / previous * 100) if previous else 0.0

    closes = [float(h["close"]) for h in history if "close" in h] + [current]
    sma5 = round(statistics.fmean(closes[-5:]), 4) if len(closes) >= 5 else None
    sma20 = round(statistics.fmean(closes[-20:]), 4) if len(closes) >= 20 else None

    volume_ratio = None
    volume_flag = "UNKNOWN"
    if volume is not None and avg_volume:
        volume_ratio = round(volume / avg_volume, 2)
        volume_flag = "HIGH_VOLUME" if volume_ratio >= VOLUME_SPIKE_RATIO else "NORMAL_VOLUME"

    dist_from_high_pct = None
    dist_from_low_pct = None
    if year_high:
        dist_from_high_pct = round((current - float(year_high)) / float(year_high) * 100, 2)
    if year_low:
        dist_from_low_pct = round((current - float(year_low)) / float(year_low) * 100, 2)

    if sma5 is not None and sma20 is not None:
        trend = "UPTREND" if sma5 > sma20 else "DOWNTREND" if sma5 < sma20 else "RANGE"
    else:
        trend = "INSUFFICIENT_HISTORY"

    move_flag = "SHARP_MOVE" if abs(change_pct) >= SHARP_MOVE_PCT else "NORMAL"

    if move_flag == "SHARP_MOVE" and volume_flag == "HIGH_VOLUME":
        verdict = "MOMENTUM_CONFIRMED_BY_VOLUME"
    elif move_flag == "SHARP_MOVE":
        verdict = "MOVE_UNCONFIRMED_BY_VOLUME"
    elif volume_flag == "HIGH_VOLUME":
        verdict = "VOLUME_SPIKE_NO_PRICE_MOVE"
    else:
        verdict = "QUIET"

    return {
        "symbol": symbol,
        "current_price": current,
        "previous_close": previous,
        "change": round(change, 4),
        "change_pct": round(change_pct, 4),
        "volume": volume,
        "avg_volume_30d": avg_volume,
        "volume_ratio": volume_ratio,
        "volume_flag": volume_flag,
        "sma5": sma5,
        "sma20": sma20,
        "trend": trend,
        "dist_from_52w_high_pct": dist_from_high_pct,
        "dist_from_52w_low_pct": dist_from_low_pct,
        "move_flag": move_flag,
        "verdict": verdict,
    }


def format_report(r: dict) -> str:
    lines = []
    lines.append("=" * 60)
    lines.append(f"PSX QUOTE ANALYSIS — {r['symbol']}")
    lines.append("=" * 60)
    lines.append(f"Price: {r['current_price']}   Previous close: {r['previous_close']}")
    lines.append(f"Change: {r['change']:+} ({r['change_pct']:+.2f}%)  |  Move: {r['move_flag']}")
    if r["volume_ratio"] is not None:
        lines.append(f"Volume: {r['volume']:,} ({r['volume_ratio']}x 30d avg)  |  {r['volume_flag']}")
    lines.append(f"SMA5: {r['sma5']}   SMA20: {r['sma20']}   Trend: {r['trend']}")
    if r["dist_from_52w_high_pct"] is not None:
        lines.append(
            f"52w range: {r['dist_from_52w_high_pct']:+.2f}% from high, "
            f"{r['dist_from_52w_low_pct']:+.2f}% from low"
        )
    lines.append(f"Verdict: {r['verdict']}")
    lines.append("=" * 60)
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze a PSX equity quote snapshot + history")
    parser.add_argument("input", nargs="?", help="Path to quote JSON file")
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
        print(f"Error: invalid quote data — {e}", file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(format_report(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
