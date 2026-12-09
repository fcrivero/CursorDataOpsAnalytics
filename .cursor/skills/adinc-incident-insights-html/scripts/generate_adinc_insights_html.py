#!/usr/bin/env python3
"""Generate Ads Data Incident Performance HTML from live ADINC (DBX timestamps)."""
from __future__ import annotations

import argparse
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(Path.home() / ".cursor" / "skills" / "adinc-incident-html-report" / "scripts"))

from adinc_credentials import jira_auth_header, load_jira_env
from adinc_fetch import jira_search
from dbx_incident_metrics import enrich_issue
from change_and_rca import (
    change_failure_rate,
    fmt_pct,
    rca_notes_closure_rate,
    report_completed_deployments,
)
from insights_charts import build_charts_html
from insights_html_build import build_html


def fy_quarter_label(d: date) -> str:
    """Disney FY: Oct–Sep; Q1 = Oct–Dec."""
    fy = d.year + 1 if d.month >= 10 else d.year
    if d.month >= 10:
        q = 1
    elif d.month <= 3:
        q = 2
    elif d.month <= 6:
        q = 3
    else:
        q = 4
    return f"FY{fy % 100} Q{q}"


def default_subtitle(start: date, end_inclusive: date, cohort_n: int) -> tuple[str, str]:
    """Match Ads Platform reference line: Team · period · N incidents (internal + external)."""
    if start.month == end_inclusive.month and start.year == end_inclusive.year:
        period = start.strftime("%B %Y")
        period_label = period
        subtitle = f"Ads Data · {period} ({fy_quarter_label(start)}) · {cohort_n} incidents"
    else:
        period_label = f"{start.isoformat()} – {end_inclusive.isoformat()}"
        subtitle = f"Ads Data · {period_label} · {cohort_n} incidents"
    return subtitle, period_label


def parse_day(s: str) -> date:
    return date.fromisoformat(s)


def last_day_of_month(d: date) -> date:
    if d.month == 12:
        return date(d.year, 12, 31)
    return date(d.year, d.month + 1, 1) - timedelta(days=1)


def default_output_for_month(d: date) -> Path:
    return Path(r"c:\Users\rivef104\Documents\Incidents") / f"Incident Insights-{d.month:02d}-{d.year}-DataOps.html"


def main() -> int:
    parser = argparse.ArgumentParser(description="ADINC Incident Insights HTML (monthly review format).")
    parser.add_argument("--start", default="2026-10-01", help="Period start (resolution date)")
    parser.add_argument(
        "--end",
        default=None,
        help="Period end inclusive (resolution date); default = last day of --start month (use with --to-date for Oct 1 → today)",
    )
    parser.add_argument(
        "--to-date",
        action="store_true",
        help="Through today (overrides default month-end for --end)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output path; default Incident Insights-MM-YYYY.html under ~/Documents/Incidents",
    )
    parser.add_argument(
        "--leadership",
        action="store_true",
        help="Include §0/§0b from INC_Monthly_Review_Template (not in Ads Platform reference HTML)",
    )
    parser.add_argument(
        "--no-charts",
        action="store_true",
        help="Omit v2 SVG chart sections",
    )
    parser.add_argument(
        "--skip-deployments",
        action="store_true",
        help="Omit completed-deployment series on charts (incidents only); headline CFR still uses Airtable interim totals when available",
    )
    parser.add_argument(
        "--chart-start",
        default=None,
        help="Wider window start for Incidents/deployments + Detection/resolution charts only",
    )
    parser.add_argument(
        "--chart-end",
        default=None,
        help="Chart window end inclusive (with --chart-start); default last day of chart-start month",
    )
    parser.add_argument(
        "--chart-to-date",
        action="store_true",
        help="Chart window through today (with --chart-start)",
    )
    args = parser.parse_args()

    start = parse_day(args.start)
    if args.to_date:
        end_inclusive = date.today()
    elif args.end:
        end_inclusive = parse_day(args.end)
    else:
        end_inclusive = last_day_of_month(start)
    end_exclusive = end_inclusive + timedelta(days=1)
    out_path = args.output or default_output_for_month(start)

    chart_start: date | None = None
    chart_end: date | None = None
    chart_jql: str | None = None
    if args.chart_start:
        chart_start = parse_day(args.chart_start)
        if args.chart_to_date:
            chart_end = date.today()
        elif args.chart_end:
            chart_end = parse_day(args.chart_end)
        else:
            chart_end = last_day_of_month(chart_start)
        chart_excl = chart_end + timedelta(days=1)
        chart_jql = (
            f'project = ADINC AND resolutiondate >= "{chart_start.isoformat()}" '
            f'AND resolutiondate < "{chart_excl.isoformat()}" ORDER BY resolutiondate DESC'
        )

    jql = (
        f'project = ADINC AND resolutiondate >= "{start.isoformat()}" '
        f'AND resolutiondate < "{end_exclusive.isoformat()}" ORDER BY resolutiondate DESC'
    )

    load_jira_env()
    _ = jira_auth_header()
    print(f"Fetching report cohort: {jql}", flush=True)
    issues = jira_search(jql)
    enriched = [enrich_issue(i) for i in issues]
    internal_n = sum(1 for i in enriched if i["internal"])
    print(
        f"  {len(issues)} resolved in JQL · {internal_n} internal · {len(issues) - internal_n} external",
        flush=True,
    )
    subtitle, period_label = default_subtitle(start, end_inclusive, len(enriched))

    fetched = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    title = f"Incident Insights — {period_label}"

    rca_stats = rca_notes_closure_rate(enriched)
    chg_n = sum(1 for i in enriched if i.get("change_induced"))
    dep_total, dep_sub = report_completed_deployments(start, end_inclusive)
    cfr_pct = fmt_pct(change_failure_rate(chg_n, dep_total)) if dep_total else "—"

    chart_enriched = None
    chart_period_label = ""
    if chart_jql and chart_jql != jql:
        print(f"Fetching chart cohort: {chart_jql}", flush=True)
        chart_issues = jira_search(chart_jql)
        chart_enriched = [enrich_issue(i) for i in chart_issues]
        _, chart_period_label = default_subtitle(chart_start, chart_end, len(chart_enriched))
        print(
            f"  Chart cohort: {len(chart_issues)} resolved · report {len(enriched)}",
            flush=True,
        )

    charts_html = ""
    if not args.no_charts:
        trend_kw: dict = {}
        if chart_enriched is not None and chart_start is not None and chart_end is not None:
            trend_kw = {
                "trend_cohort": chart_enriched,
                "trend_start": chart_start,
                "trend_end_inclusive": chart_end,
                "trend_period_label": chart_period_label,
            }
        charts_html = build_charts_html(
            enriched,
            [i for i in enriched if i["internal"]],
            [i for i in enriched if not i["internal"]],
            start,
            end_inclusive,
            period_label,
            include_deployments=not args.skip_deployments,
            **trend_kw,
        )
        if charts_html:
            print("  Charts: v2 SVG sections built", flush=True)

    html_out = build_html(
        title=title,
        subtitle=subtitle,
        period_label=period_label,
        jql=jql,
        issues=issues,
        fetched_at=fetched,
        include_leadership=args.leadership,
        change_deployments=dep_total,
        change_failure_pct=cfr_pct,
        change_failure_sub=dep_sub,
        rca=rca_stats,
        charts_html=charts_html,
        report_start=start,
        report_end_inclusive=end_inclusive,
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_out, encoding="utf-8")
    print(f"Wrote {out_path} ({len(html_out)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())