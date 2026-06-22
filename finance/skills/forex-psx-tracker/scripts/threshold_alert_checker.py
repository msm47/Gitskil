#!/usr/bin/env python3
"""
Threshold Alert Checker - stdlib-only.

Evaluates a watchlist of FX pairs and/or PSX symbols against user-defined
thresholds (above/below/max_daily_change_pct) and verdicts each item as
ALERT / WATCH / OK. Designed to be the decision step of a scheduled
fetch -> analyze -> alert automation loop (see
references/automation_patterns.md).

Usage:
    python3 threshold_alert_checker.py --sample
    python3 threshold_alert_checker.py watchlist.json
    python3 threshold_alert_checker.py watchlist.json --format json
    python3 threshold_alert_checker.py watchlist.json --fail-on-alert
"""

import argparse
import json
import sys

SAMPLE = {
    "items": [
        {
            "id": "USD/PKR",
            "type": "fx",
            "current": 281.50,
            "previous_close": 279.80,
            "thresholds": {"above": 285.0, "below": 278.0, "max_daily_change_pct": 1.5},
            "watch_buffer_pct": 1.0,
        },
        {
            "id": "OGDC",
            "type": "psx",
            "current": 102.35,
            "previous_close": 100.10,
            "thresholds": {"above": 110.0, "below": 95.0, "max_daily_change_pct": 5.0},
            "watch_buffer_pct": 1.0,
        },
    ]
}


def evaluate_item(item: dict) -> dict:
    item_id = item.get("id", "UNKNOWN")
    item_type = item.get("type", "unknown")
    current = float(item["current"])
    previous = item.get("previous_close")
    thresholds = item.get("thresholds", {})
    watch_buffer_pct = float(item.get("watch_buffer_pct", 1.0))

    above = thresholds.get("above")
    below = thresholds.get("below")
    max_daily_change_pct = thresholds.get("max_daily_change_pct")

    pct_change = None
    if previous:
        pct_change = (current - float(previous)) / float(previous) * 100

    reasons = []
    verdict = "OK"

    if above is not None:
        above = float(above)
        if current >= above:
            verdict = "ALERT"
            reasons.append(f"current {current} >= above-threshold {above}")
        elif current >= above * (1 - watch_buffer_pct / 100):
            verdict = "WATCH" if verdict == "OK" else verdict
            reasons.append(f"within {watch_buffer_pct}% of above-threshold {above}")

    if below is not None:
        below = float(below)
        if current <= below:
            verdict = "ALERT"
            reasons.append(f"current {current} <= below-threshold {below}")
        elif current <= below * (1 + watch_buffer_pct / 100):
            verdict = "WATCH" if verdict == "OK" else verdict
            reasons.append(f"within {watch_buffer_pct}% of below-threshold {below}")

    if max_daily_change_pct is not None and pct_change is not None:
        if abs(pct_change) >= float(max_daily_change_pct):
            verdict = "ALERT"
            reasons.append(
                f"|{round(pct_change, 2)}%| daily change >= max {max_daily_change_pct}%"
            )

    return {
        "id": item_id,
        "type": item_type,
        "current": current,
        "pct_change": round(pct_change, 4) if pct_change is not None else None,
        "verdict": verdict,
        "reasons": reasons,
    }


def evaluate(data: dict) -> dict:
    items = [evaluate_item(item) for item in data.get("items", [])]
    summary = {
        "total": len(items),
        "alert": sum(1 for i in items if i["verdict"] == "ALERT"),
        "watch": sum(1 for i in items if i["verdict"] == "WATCH"),
        "ok": sum(1 for i in items if i["verdict"] == "OK"),
    }
    return {"items": items, "summary": summary}


def format_report(result: dict) -> str:
    lines = []
    lines.append("=" * 60)
    lines.append("THRESHOLD ALERT CHECK")
    lines.append("=" * 60)
    for item in result["items"]:
        marker = {"ALERT": "[ALERT]", "WATCH": "[WATCH]", "OK": "[OK]"}[item["verdict"]]
        pct = f" ({item['pct_change']:+.2f}%)" if item["pct_change"] is not None else ""
        lines.append(f"{marker} {item['id']} ({item['type']}): {item['current']}{pct}")
        for reason in item["reasons"]:
            lines.append(f"    - {reason}")
    s = result["summary"]
    lines.append("-" * 60)
    lines.append(f"Total: {s['total']}  |  Alert: {s['alert']}  |  Watch: {s['watch']}  |  OK: {s['ok']}")
    lines.append("=" * 60)
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check a watchlist against alert thresholds")
    parser.add_argument("input", nargs="?", help="Path to watchlist JSON file")
    parser.add_argument("--sample", action="store_true", help="Print sample input and exit")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument(
        "--fail-on-alert",
        action="store_true",
        help="Exit with code 2 if any item verdicts ALERT (for cron/CI automation)",
    )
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
        result = evaluate(data)
    except (KeyError, ValueError, TypeError) as e:
        print(f"Error: invalid watchlist data — {e}", file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(format_report(result))

    if args.fail_on_alert and result["summary"]["alert"] > 0:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
