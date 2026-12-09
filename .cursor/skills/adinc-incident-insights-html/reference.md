# Reference — template ↔ ADINC ↔ DBX

## Confluence

- [DBX Dashboard — Incident Metrics (MTTD, MTTM, MTTR)](https://disney-enterprise.atlassian.net/wiki/spaces/ADSO/pages/3214953957/DBX+Dashboard+Incident+Metrics+MTTD+MTTM+MTTR)

## Template sections → HTML

| INC_Monthly_Review_Template | insights HTML section |
|----------------------------|------------------------|
| §0 Leadership | What leadership needs to know — **template only** (`--leadership`; not in Ads Platform ref HTML) |
| §0b Asks | Asks for leadership — **template only** (`--leadership`) |
| §1 Priority | Incidents by priority |
| §2 Headline | Headline cards |
| §3 Speed | Timing — mean + priority table |
| §4 By fleet | By fleet / pipeline — `adinc_report_fleet.py` (pinned BI Linear/BI Addressable; DRR/Linear title rule even when PIPELINE set) |
| §4b Charts | v2 SVGs — dual fleet donuts (internal left, external right); Airtable interim deployments on multi-month chart |
| §6 Timing grid | ADINC incident timing |
| §9 Reconciliation | Reconciliation and data notes |

## ADINC description keys

```
START_TIME: 2026-11-20 09:00 EST
DETECT_TIME: 2026-11-20 09:15 EST
MITIGATED_TIME: 2026-11-20 09:45 EST
RESOLVED_TIME: 2026-11-20 11:30 EST
```

Fleet proxy: `PIPELINE:` then `SOURCE_SYSTEM:`.

Change-induced: resolved ADINC in period with `ISSUE_CATEGORY` in Code - Deployment, Code - Invalid Identifier, Code - Schedule, Code - Syntax.

Cohort JQL: `resolutiondate` (Jira Done), not End Date.

Interim deployments: `change_and_rca.FIXED_COMPLETED_DEPLOYMENTS` → charts + CFR denominator.

Timing: ±2σ outlier exclusion on full cohort (internal + external) complete `*_TIME` for headline means; collapsible unadjusted view.