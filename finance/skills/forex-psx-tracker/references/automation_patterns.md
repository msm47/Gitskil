# Automation Patterns — Scheduled Forex/PSX Monitoring

The full automation loop is: **fetch → shape → analyze → alert**, run on a
schedule. Below are three ways to schedule it, in increasing order of setup
effort and decreasing order of how often most users will need them.

## Pattern 1: the repo's own `loop` skill (lowest effort)

If you're driving this from an interactive Claude Code session, the
`loop` skill (`/loop <interval> <prompt-or-command>`) runs a prompt on a
recurring interval inside that session. Example:

```
/loop 15m Fetch the latest USD/PKR rate and OGDC quote, write them to
watchlist.json in the contract this skill expects, then run
finance/skills/forex-psx-tracker/scripts/threshold_alert_checker.py
watchlist.json --fail-on-alert and tell me if anything ALERTed.
```

This is the right choice for "watch this while I'm working" sessions. It
stops when the session ends — it is not a background daemon.

## Pattern 2: cron + headless Claude Code (persistent, single machine)

For a watch that should survive session restarts, drive Claude Code
headlessly (`claude -p "<prompt>"`) from cron, then let the prompt itself
call the scripts:

```cron
*/30 9-15 * * 1-5 /usr/local/bin/claude -p "Fetch current USD/PKR and PSX OGDC quotes, write them into ~/forex-psx/watchlist.json in the forex-psx-tracker contract, run threshold_alert_checker.py --fail-on-alert against it, and if it exits 2 send me a summary of which item(s) ALERTed and why." >> ~/forex-psx/automation.log 2>&1
```

Notes:
- `9-15 * * 1-5` approximates PSX trading hours/days in PKT — adjust for
  your timezone and the exchange's actual published trading calendar
  (PSX publishes holiday/session-time notices; do not hardcode hours
  indefinitely).
- `--fail-on-alert` makes the checker's own exit code (`2` on any ALERT,
  `0` otherwise) usable as the cron-level signal, independent of whether
  the LLM call itself "noticed" the alert in its text output.
- Treat the log file as the audit trail: every automated decision should
  be traceable back to a fetched snapshot + a tool run, not just an LLM
  summary.

## Pattern 3: GitHub Actions scheduled workflow (no always-on machine)

```yaml
name: forex-psx-watch
on:
  schedule:
    - cron: "*/30 4-10 * * 1-5"  # UTC; aligns to PKT market hours
  workflow_dispatch: {}
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Fetch + shape snapshot
        run: python3 .github/scripts/fetch_forex_psx_snapshot.py > watchlist.json
      - name: Run threshold check
        run: |
          python3 finance/skills/forex-psx-tracker/scripts/threshold_alert_checker.py \
            watchlist.json --format json --fail-on-alert > result.json || echo "ALERT_FIRED=1" >> "$GITHUB_ENV"
      - name: Notify on alert
        if: env.ALERT_FIRED == '1'
        run: cat result.json   # wire to Slack/email/issue-creation step as needed
```

`fetch_forex_psx_snapshot.py` is a small script you write per source
(see `data_source_integration.md`) — it is intentionally outside this
skill's `scripts/` folder because it depends on which free-tier API and
PSX endpoint you choose, and on credentials that must live in repo/CI
secrets, never committed.

## Choosing between thresholds and watch-buffers

`threshold_alert_checker.py` distinguishes ALERT (threshold breached) from
WATCH (within `watch_buffer_pct` of a threshold). Set `watch_buffer_pct`
high enough that WATCH gives you advance notice, but low enough that it
doesn't fire on every routine fluctuation — for PKR pairs with daily moves
often under 1%, a 0.5-1.0% buffer is a reasonable starting point; for PSX
small-caps with higher volatility, widen it.

## Sources

1. Claude Code headless mode (`claude -p`) — https://code.claude.com/docs/en/cli-reference
2. GitHub Actions `schedule` event — https://docs.github.com/actions/using-workflows/events-that-trigger-workflows#schedule
3. cron(5) — https://man7.org/linux/man-pages/man5/crontab.5.html
4. PSX trading hours / holiday notices — https://www.psx.com.pk/
5. This repo's `loop` skill — see Skill tool listing under "loop"
