---
name: adinc-incident-insights-html
description: >-
  Generates the Ads Data / Ads Platform monthly Incident Performance HTML
  (INC_Monthly_Review layout) from live Jira ADINC using DBX START_TIME,
  DETECT_TIME, MITIGATED_TIME, RESOLVED_TIME metrics. Use when asked for Incident
  Insights HTML, monthly incident review deck, ADINC performance report, or Tony
  leadership-first incident format — not the Tailwind Ads Data tab report.
---

# ADINC incident insights HTML

**Authoritative skill** for the Data Ops **Incident Performance** HTML (Platform `INC_Monthly_Review` layout). Sibling: `adinc-incident-html-report` (Tailwind Ads Data tab).

Reference shell CSS: `~/Documents/Incidents/Incident Insights-10-2026.html` (Ads Platform). Default output: `~/Documents/Incidents/Incident Insights-MM-YYYY-DataOps.html`.

Optional `--leadership`: §0 / §0b from `INC_Monthly_Review_Template.md` at top (not in Platform ref HTML).

---

## Cohort and Jira dates

| Rule | Detail |
|------|--------|
| **JQL window** | `project = ADINC AND resolutiondate >= start AND resolutiondate < end+1 day` |
| **Cohort axis** | **`resolutiondate`** = Jira **Done** / resolved transition — **not** End Date (`customfield_10453`), not `created` |
| **Internal** | Description `EXTERNAL` ≠ `Y` |
| **External** | `EXTERNAL: Y` — included in JQL, priority cards, fleet table, timing grid; **external fleet donut** only (paired with internal donut) |
| **Jira date semantics** | See `~/.cursor/skills/adinc-jira-dates.md` |

CLI: `--start` (default `2026-10-01`), `--end` or `--to-date`, `-o`, `--no-charts`, `--skip-deployments` (chart deployment line only), `--leadership`.

**Split chart window:** `--chart-start` + `--chart-to-date` or `--chart-end` loads a **second JQL** for **Incidents and deployments** and **Detection and resolution** only; all other sections use the report `--start`/`--end`. Example: November report with Oct→today trend charts: `--start 2026-11-01 --end 2026-11-30 --chart-start 2026-10-01 --chart-to-date`.

---

## DBX metrics (MTTD / MTTM / MTTR)

Authority: [DBX Dashboard — Incident Metrics](https://disney-enterprise.atlassian.net/wiki/spaces/ADSO/pages/3214953957)

| Metric | Formula |
|--------|---------|
| MTTD | `DETECT_TIME − START_TIME` |
| MTTM | `MITIGATED_TIME − START_TIME` |
| MTTR | `RESOLVED_TIME − START_TIME` |

Parse `START_TIME`, `DETECT_TIME`, `MITIGATED_TIME`, `RESOLVED_TIME` from **Description** (`YYYY-MM-DD HH:MM EST` / `ET`). **Do not** use Jira Done, End Date, or Start DatePick for headline MTT*.

**Report scope:** **Full JQL cohort** (internal + external) for priority, headline, timing, fleet table, drill-down, charts (except fleet donuts), deep dives, timing grid. **Internal** column / **Internal** donut | **External** donut are the only splits.

**Timing outliers (±2σ):** On **cohort** tickets with complete `*_TIME`. Exclude outside **mean ± 2σ** from headline means/medians and priority table **Incidents** column (per row when enabled).

**Timing headline cards:** **MTTD**, **MTTM**, and **MTTR** each show one **cohort mean** (all priorities present in JQL, tickets with complete `*_TIME`, ±2σ exclusion) — **not** per-priority splits on the cards. Per-priority detail is in the table below.

**Priority timing table:** One row per **P1–P4** with incidents &gt; 0, then a **Total** row (means/medians match the three timing cards when outlier exclusion is on).

**Collapsible “Timing outliers”:** Unadjusted KPIs + full priority table (incl. Total) + flagged ADINC list.

---

## Headline cards

| Card | Rule |
|------|------|
| **Total incidents** | Full JQL count |
| **Change-induced** | Full cohort; `ISSUE_CATEGORY` ∈ Code - Deployment, Code - Invalid Identifier, Code - Schedule, Code - Syntax |
| **Change failure rate** | `100 × change_induced ÷ completed_deployments` for window |
| **Completed deployments** | Sum of **per-calendar-month** counts in `change_and_rca.FIXED_COMPLETED_DEPLOYMENTS` (interim; future: [Airtable](https://airtable.com/app1r2PiVrbzPuWYk/pagWcdQNPXtEBrKcI)). Example: Oct 2026 **136**, Nov **149**. |
| **RCA actions closed** | % of **all JQL cohort** (internal + external) with RCA in Notes (jira-adinc-audit Check 4 rule) |

---

## Report fleet (`adinc_report_fleet.py`)

Authority: [Data Pipelines](https://disney-enterprise.atlassian.net/wiki/spaces/ADSO/pages/192841195)

| Source | → Report fleet |
|--------|----------------|
| Goldmine / Ralph / `D+ - International - Ralph` / etc. | **BI Addressable** |
| `Disney O&O - DRR`, `Linear - *`, `Linear BI`, `BI DRR` | **BI Linear** |
| **Title / summary / DAG** (even when `PIPELINE` is set) | **BI Linear** if `[AP][BI][DRR*]`, `[AP][BI][DRR-DHXP]`, `[AP][BI][Linear]`, or hints: `drr`, `dhxp`, `unified_cpm_linear`, `datg_digital`, … |
| `Waiting for RCA` / empty / `NA` | Title brackets + heuristics, else label |

**Fleet table / donuts / drill-down:** **One row (or slice) per report fleet label** from `resolve_report_fleet` — e.g. `ODS - Data Core`, `ODS - Metric`, `ADM - Targeting`, **BI Linear**, **BI Addressable**. **Do not** merge named Data Pipelines fleets into a synthetic **Other** bucket (removed top‑6 rollup). Fleet table includes **P1–P4** count columns per fleet plus **All** totals row.

**Drill-down JSON** (`fleet_detail.py`): **all JQL** tickets per fleet bucket under **By fleet / pipeline** (includes external).

---

## v2 charts (`insights_charts.py`)

Inserted after fleet drill-down, before **Incidents by fleet — timing**. All chart metrics use **full JQL** except fleet donuts.

| Chart | When |
|-------|------|
| **Incidents and deployments** | Multi-month bars (full cohort) + deployments; **no subtitle** under title. May use **`--chart-start`** window while report is a single month. |
| **Incidents by week** | Single month, full cohort (omitted when chart window is split/wider) |
| **Detection and resolution** | **Main:** monthly means with **cohort-wide** ±2σ exclusion; **n&lt;2** months omitted from lines/table means; Y-axis scaled to plotted months. **Collapsible:** raw monthly means (incl. partial months); fixed 320h cap. Uses chart cohort when `--chart-start` set. |
| **Incidents by fleet** | **Only segregated view:** internal donut (left) · external donut (right); **report** cohort only |

**Deployments on chart:** Same `FIXED_COMPLETED_DEPLOYMENTS` / `deployments_by_month_for_period()` as headline CFR — **not** Jira CHANGE JQL. Months without a fixed count get no deployment dot. `--skip-deployments` omits the deployment series only.

---

## Report section order

1. Priority cards (full cohort)  
2. Headline (total, change-induced, CFR)  
3. Timing — mean + priority table + outlier collapsible  
4. By fleet / pipeline + drill-down  
5. v2 charts  
6. Incidents by fleet — timing (all JQL)  
7. What to know, Deep dives  
8. Reconciliation  

---

## Run

```powershell
cd $env:USERPROFILE\.cursor\skills\adinc-incident-insights-html\scripts
python generate_adinc_insights_html.py --start 2026-10-01 --to-date `
  -o "$env:USERPROFILE\Documents\Incidents\Incident Insights-10-2026-DataOps.html"
```

Credentials: `adinc-incident-html-report` → `load_jira_env` / `ADINC_JIRA_ENV`.

**MCP fallback:** `user-jira-server` `jira_search_issues` with `description`, `priority`, `summary`, `resolutiondate`, `notes`; then `insights_html_build.build_html`.

---

## Files

| File | Role |
|------|------|
| `scripts/generate_adinc_insights_html.py` | CLI |
| `scripts/dbx_incident_metrics.py` | `*_TIME`, ±2σ, `aggregate_speed` |
| `scripts/adinc_report_fleet.py` | Fleet buckets, pinned fleets, DRR→BI Linear |
| `scripts/change_and_rca.py` | Airtable interim deployments, RCA %, CFR |
| `scripts/insights_charts.py` | SVG charts, dual fleet donuts |
| `scripts/insights_html_build.py` | HTML assembly |
| `scripts/fleet_detail.py` | Fleet drill-down JSON |
| `reference.md` | Template ↔ section map |

---

## Open / later

- Dynamic Airtable API for deployments (replace `FIXED_COMPLETED_DEPLOYMENTS`)  
- Platform-style RCA **action-item** filter pie (Jira 138075)  
- Optional: change-induced definition alignment with leadership