# Forex/PSX Watch Report — {{date}}

## Summary

- Items watched: {{total}}
- ALERT: {{alert_count}}
- WATCH: {{watch_count}}
- OK: {{ok_count}}

## Alerts

{{#each alerts}}
### {{id}} ({{type}})
- Current: {{current}} ({{pct_change}}%)
- Reason(s): {{reasons}}
{{/each}}

## Watchlist (full)

| ID | Type | Current | % Change | Verdict |
|----|------|---------|----------|---------|
{{#each items}}| {{id}} | {{type}} | {{current}} | {{pct_change}}% | {{verdict}} |
{{/each}}

## Data provenance

- FX source: {{fx_source}}
- PSX source: {{psx_source}}
- Fetched at: {{fetched_at}}

## Next check

- Scheduled: {{next_check}}
- Automation pattern in use: {{automation_pattern}}
