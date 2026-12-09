"""Build Ads Data Incident Performance HTML (INC monthly review layout)."""
from __future__ import annotations

import html
from collections import defaultdict
from pathlib import Path
from datetime import date, datetime, timezone
from dbx_incident_metrics import (
    aggregate_speed,
    detect_timing_outliers,
    enrich_issue,
    fmt_duration_minutes,
    timing_outlier_issue_keys,
)
from adinc_report_fleet import fleet_summary_buckets
from fleet_detail import fleet_data_json, fleet_slug, summarize_rca

JIRA_BROWSE = "https://deept.atlassian.net/browse"

REF_HTML = Path(r"c:\Users\rivef104\Documents\Incidents\Incident Insights-10-2026.html")
if REF_HTML.is_file():
    CSS = REF_HTML.read_text(encoding="utf-8").split("<style>")[1].split("</style>")[0]
else:
    CSS = "body{font-family:system-ui,sans-serif}"

EXTRA_CSS = """
.tbl.incident-grid { overflow-x: auto; -webkit-overflow-scrolling: touch; margin-top: 8px; }
.tbl.incident-grid table { width: 100%; min-width: 980px; table-layout: auto; border-collapse: collapse; font-size: 13px; }
.tbl.incident-grid th { text-align: left; color: var(--label); font-size: 11px; letter-spacing: .06em; text-transform: uppercase;
  border-bottom: 2px solid var(--line); padding: 6px 8px; vertical-align: bottom; }
.tbl.incident-grid td { border-bottom: 1px solid var(--line); padding: 6px 8px; vertical-align: top; }
.tbl.incident-grid tbody tr:nth-child(even) { background: var(--card); }
.tbl.incident-grid tbody tr:hover { background: #e8f0f6; }
.tbl.incident-grid tbody tr.grp td { border-top: 2px solid var(--line); }
.tbl.incident-grid td.fleetcell { background: var(--card); border-right: 1px solid var(--line); white-space: nowrap; }
.tbl.incident-grid td.nowrap { white-space: nowrap; }
.tbl.incident-grid td.num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.tbl.incident-grid th.num { text-align: right; }
.tbl.incident-grid td.internal.no { color: var(--warn); font-weight: 700; }
.tbl.incident-grid td.ci.yes { font-weight: 700; }
.tbl.incident-grid tr.incident-hint { cursor: help; }
a.fleet-link { cursor: pointer; border-bottom: 1px dotted var(--label); }
a.fleet-link:hover, a.fleet-link.active { color: var(--label); border-bottom-style: solid; font-weight: 700; }
.sb.p1 { fill: #9b1c1c; }
#fleet-detail { margin-top: 16px; }
.pie-wrap-duo { display: grid; grid-template-columns: 1fr 1fr; gap: 28px; align-items: start; margin: 8px 0 16px; }
.pie-panel { display: grid; grid-template-columns: min(300px, 100%) 1fr; gap: 14px; align-items: center; }
.pie-panel h3 { grid-column: 1 / -1; margin: 0 0 4px; font-size: 12px; letter-spacing: .06em; text-transform: uppercase; color: var(--label); font-weight: 700; }
.pie-panel .pie { width: 100%; max-width: 300px; height: auto; }
.pie-panel.empty { grid-template-columns: 1fr; color: var(--muted); font-size: 13px; padding: 24px 16px; background: var(--card); border: 1px solid var(--line); }
@media (max-width: 900px) { .pie-wrap-duo { grid-template-columns: 1fr; } .pie-panel { grid-template-columns: 1fr; } }
details.pri-detail { margin: 14px 0; border: 1px solid var(--line); border-radius: 6px; background: var(--card); }
details.pri-detail > summary { cursor: pointer; font-weight: 700; font-size: 13px; letter-spacing: .04em; text-transform: uppercase; color: var(--label); padding: 10px 12px; list-style: none; }
details.pri-detail > summary::-webkit-details-marker { display: none; }
details.pri-detail > summary::before { content: "▸ "; display: inline-block; width: 1em; }
details.pri-detail[open] > summary::before { content: "▾ "; }
details.pri-detail .pri-detail-body { padding: 0 12px 12px; border-top: 1px solid var(--line); }
details.pri-detail .cards.c4 { margin-top: 10px; }
details.pri-detail-master { margin-top: 16px; border: 2px solid var(--line); border-radius: 8px; padding: 0 12px 12px; }
details.pri-detail-master > summary { font-size: 14px; font-weight: 800; padding: 12px 4px; cursor: pointer; }
details.fleet-detail-master { margin-top: 16px; border: 2px solid var(--line); border-radius: 8px; padding: 0 12px 12px; }
details.fleet-detail-master > summary { font-size: 13px; font-weight: 800; letter-spacing: .06em; text-transform: uppercase; color: var(--label); padding: 12px 4px; cursor: pointer; list-style: none; }
details.fleet-detail-master > summary::-webkit-details-marker { display: none; }
details.fleet-detail-master > summary::before { content: "▸ "; display: inline-block; width: 1em; }
details.fleet-detail-master[open] > summary::before { content: "▾ "; }
details.fleet-detail-master .fleet-detail-body { padding-top: 4px; border-top: 1px solid var(--line); }
details.fleet-detail-master:not([open]) .fleet-detail-body { display: none; }
#fleet-detail h3 { margin: 0 0 8px; font-size: 13px; letter-spacing: .06em; text-transform: uppercase; color: var(--label); font-weight: 700; }
#fleet-detail .hint { color: var(--muted); font-size: 12px; margin: 0 0 10px; }
"""


def esc(s) -> str:
    return html.escape(str(s) if s is not None else "")


def pri_counts(issues: list[dict]) -> dict[str, int]:
    """Count only explicit P1–P4 (matches timing-by-priority table; no default P3)."""
    c: dict[str, int] = defaultdict(int)
    for i in issues:
        p = i.get("priority") or ""
        if p in ("P1", "P2", "P3", "P4"):
            c[p] += 1
    return c


TIMING_PERIOD_NOTE = (
    "The MTTD/M/R values are inflated by the fact that during the ACP launch, "
    "Ads Data &amp; BI started receiving data on 11/14 and then UAT continued for "
    "several days afterward. There were 8 separate issues found in the following days."
)


def timing_period_note_html(report_start: date | None, report_end: date | None) -> str:
    """November 2026 ACP-launch caveat — only when the report window overlaps that month."""
    if report_start is None or report_end is None:
        return ""
    nov_lo = date(2026, 11, 1)
    nov_hi = date(2026, 11, 30)
    if report_start > nov_hi or report_end < nov_lo:
        return ""
    return (
        f'<p class="note" style="margin:0 0 10px;font-size:12px;line-height:1.45">'
        f"{TIMING_PERIOD_NOTE}</p>\n"
    )


def priority_timing_table_rows(
    cohort: list[dict],
    *,
    timing_outliers: dict[str, set[str]] | None = None,
    exclude_outliers_from_incident_count: bool = False,
) -> str:
    """P1–P4 rows for the timing priority table (mean/median ± optional 2σ exclusion)."""
    outlier_keys = (
        timing_outlier_issue_keys(timing_outliers)
        if timing_outliers
        else set()
    )
    rows = ""
    total_n = 0
    for p in ("P1", "P2", "P3", "P4"):
        subset = [i for i in cohort if (i.get("priority") or "") == p]
        if not subset:
            continue
        complete = [i for i in subset if i["metrics_complete"]]
        sp = aggregate_speed(complete, timing_outliers=timing_outliers)
        if exclude_outliers_from_incident_count and outlier_keys:
            n_inc = sum(1 for i in subset if (i.get("key") or "") not in outlier_keys)
        else:
            n_inc = len(subset)
        total_n += n_inc
        rows += f"""<tr><td><strong>{p}</strong></td>
          <td class="num">{n_inc}</td>
          <td class="num">{esc(fmt_duration_minutes(sp['mean_mttd']))}</td>
          <td class="num">{esc(fmt_duration_minutes(sp['med_mttd']))}</td>
          <td class="num">{esc(fmt_duration_minutes(sp['mean_mttm']))}</td>
          <td class="num">{esc(fmt_duration_minutes(sp['med_mttm']))}</td>
          <td class="num">{esc(fmt_duration_minutes(sp['mean_mttr']))}</td>
          <td class="num">{esc(fmt_duration_minutes(sp['med_mttr']))}</td></tr>\n"""
    complete_all = [i for i in cohort if i["metrics_complete"]]
    if complete_all:
        tot = aggregate_speed(complete_all, timing_outliers=timing_outliers)
        rows += f"""<tr class="tot"><td><strong>Total</strong></td>
          <td class="num">{total_n}</td>
          <td class="num">{esc(fmt_duration_minutes(tot['mean_mttd']))}</td>
          <td class="num">{esc(fmt_duration_minutes(tot['med_mttd']))}</td>
          <td class="num">{esc(fmt_duration_minutes(tot['mean_mttm']))}</td>
          <td class="num">{esc(fmt_duration_minutes(tot['med_mttm']))}</td>
          <td class="num">{esc(fmt_duration_minutes(tot['mean_mttr']))}</td>
          <td class="num">{esc(fmt_duration_minutes(tot['med_mttr']))}</td></tr>\n"""
    return rows


def _outlier_flags(key: str, outliers: dict[str, set[str]]) -> list[str]:
    flags = []
    if key in (outliers.get("mttd") or set()):
        flags.append("MTTD")
    if key in (outliers.get("mttm") or set()):
        flags.append("MTTM")
    if key in (outliers.get("mttr") or set()):
        flags.append("MTTR")
    return flags


def _outlier_ticket_rows(metric_issues: list[dict], outliers: dict[str, set[str]]) -> str:
    keys = timing_outlier_issue_keys(outliers)
    if not keys:
        return ""
    by_key = {i["key"]: i for i in metric_issues if i.get("key") in keys}
    rows = ""
    for key in sorted(keys):
        i = by_key.get(key)
        if not i:
            continue
        flags = _outlier_flags(key, outliers)
        rows += f"""<tr>
          <td class="nowrap"><a class="inc" href="{JIRA_BROWSE}/{esc(key)}" target="_blank" rel="noopener">{esc(key)}</a></td>
          <td>{esc((i.get('summary') or '')[:72])}</td>
          <td>{esc(i.get('priority', ''))}</td>
          <td>{esc(i.get('fleet', ''))}</td>
          <td class="num">{esc(fmt_duration_minutes(i.get('mttd_min')))}</td>
          <td class="num">{esc(fmt_duration_minutes(i.get('mttm_min')))}</td>
          <td class="num">{esc(fmt_duration_minutes(i.get('mttr_min')))}</td>
          <td class="nowrap">{esc(", ".join(flags))}</td>
        </tr>\n"""
    return rows


def outliers_collapsible_section(
    cohort: list[dict],
    metric_issues: list[dict],
    timing_outliers: dict[str, set[str]],
    *,
    rca_display: str,
) -> str:
    """Collapsible: headline timing layout with all tickets (incl. outliers), then flagged list."""
    keys = timing_outlier_issue_keys(timing_outliers)
    if not keys:
        return ""
    sp_all = aggregate_speed(metric_issues, timing_outliers=None)
    pri_rows = priority_timing_table_rows(
        cohort, timing_outliers=None, exclude_outliers_from_incident_count=False
    )
    ticket_rows = _outlier_ticket_rows(metric_issues, timing_outliers)
    n_out = len(keys)
    return f"""<details class="pri-detail-master">
    <summary>Timing outliers — excluded from headline means (mean ± 2σ) · {n_out} ticket{'s' if n_out != 1 else ''}</summary>
    <div class="pri-detail-body">
      <p class="note" style="margin:8px 0 10px;font-size:12px">Unadjusted view below (all incidents, no ±2σ exclusion).</p>
      <div class="cards c4">
        <div class="card"><div class="k">Mean time to detect</div><div class="n">{esc(fmt_duration_minutes(sp_all['mean_mttd']))}</div></div>
        <div class="card"><div class="k">Mean time to mitigate</div><div class="n">{esc(fmt_duration_minutes(sp_all['mean_mttm']))}</div></div>
        <div class="card"><div class="k">Mean time to resolve</div><div class="n">{esc(fmt_duration_minutes(sp_all['mean_mttr']))}</div></div>
        <div class="card"><div class="k">RCA actions closed</div><div class="n">{esc(rca_display)}</div></div>
      </div>
      <div class="tbl" style="margin-top:12px"><table style="max-width:760px">
        <thead><tr><th>Priority</th><th class="num">Incidents</th><th class="num">MTTD mean</th><th class="num">median</th><th class="num">MTTM mean</th><th class="num">median</th><th class="num">MTTR mean</th><th class="num">median</th></tr></thead>
        <tbody>{pri_rows}</tbody>
      </table></div>
      <div class="tbl" style="margin-top:16px"><table style="max-width:960px">
        <thead><tr><th>ADINC</th><th>Title</th><th>Pri</th><th>Fleet</th><th class="num">MTTD</th><th class="num">MTTM</th><th class="num">MTTR</th><th>Flagged</th></tr></thead>
        <tbody>{ticket_rows}</tbody>
      </table></div>
    </div>
  </details>"""


def leadership_rows(
    cohort: list[dict],
    incomplete_times: int,
    timing_outliers: dict[str, set[str]] | None = None,
) -> str:
    p1 = sum(1 for i in cohort if i.get("priority") == "P1")
    spd = aggregate_speed(
        [i for i in cohort if i["metrics_complete"]],
        timing_outliers=timing_outliers,
    )
    chg = sum(1 for i in cohort if i.get("change_induced"))
    rows = [
        (
            "Volume and severity",
            f"{len(cohort)} ADINC resolved in period; P1={p1}.",
            "Compare to prior month when multi-month JQL is enabled.",
        ),
        (
            "Primary causes",
            f"{chg} change-induced (ISSUE_CATEGORY Code-*); "
            f"remainder upstream, vendor, infra, or DQ.",
            "Confirm change-induced flags in section 9 during review.",
        ),
        (
            "Speed (DBX timestamps)",
            f"Mean MTTR {fmt_duration_minutes(spd['mean_mttr'])} "
            f"(n={spd['n_mttr']} with full START/DETECT/MITIGATED/RESOLVED in Description).",
            "See Confluence DBX Dashboard metric definitions; do not use Jira Done date for MTTR.",
        ),
        (
            "Timestamp backfill",
            f"{incomplete_times} of {len(cohort)} tickets missing one or more "
            "*_TIME lines in Description — excluded from DBX means until backfilled.",
            "Squad leads own Support Bot / Description backfill per ADSO standard.",
        ),
        (
            "Carry-forward risk",
            "Open ADINC outside Done and overdue RCA actions require separate Jira filter 138075 pull.",
            "Add leadership asks in section 0b after review.",
        ),
    ]
    body = ""
    for insight, evidence, so_what in rows:
        body += f"""<tr><td><strong>{esc(insight)}</strong></td><td>{esc(evidence)}</td><td>{esc(so_what)}</td></tr>\n"""
    return body


def _fleet_pri_count_cells(pc: dict[str, int]) -> str:
    return "".join(f'<td class="num">{pc.get(p, 0)}</td>' for p in ("P1", "P2", "P3", "P4"))


def fleet_table(cohort: list[dict]) -> tuple[str, str]:
    """One row per report fleet label (all JQL). Returns (table body, footnote HTML always empty)."""
    buckets = fleet_summary_buckets(cohort, internal_only=False)
    rows = ""
    for fleet, items in buckets:
        pc = pri_counts(items)
        chg_y = sum(1 for x in items if x.get("change_induced"))
        chg_n = len(items) - chg_y
        spd = aggregate_speed([x for x in items if x["metrics_complete"]])
        med_d = spd["med_mttd"]
        med_m = spd["med_mttm"]
        med_r = spd["med_mttr"]
        slug = fleet_slug(fleet)
        rows += (
            f'<tr data-fleet-row="{esc(slug)}"><td>'
            f'<a href="#fleet-detail" class="inc fleet-link" data-fleet="{esc(slug)}">'
            f"<strong>{esc(fleet)}</strong></a></td>"
            f'<td class="num">{len(items)}</td>'
            f"{_fleet_pri_count_cells(pc)}"
            f'<td class="num">{chg_y} / {chg_n}</td>'
            f'<td class="num">{fmt_duration_minutes(med_d) if med_d is not None else "—"}</td>'
            f'<td class="num">{fmt_duration_minutes(med_m) if med_m is not None else "—"}</td>'
            f'<td class="num">{fmt_duration_minutes(med_r) if med_r is not None else "—"}</td></tr>\n'
        )
    other_html = ""
    tot = aggregate_speed([i for i in cohort if i["metrics_complete"]])
    rows += (
        f'<tr class="tot"><td><strong>All</strong></td>'
        f'<td class="num">{len(cohort)}</td>'
        f"{_fleet_pri_count_cells(pri_counts(cohort))}"
        f'<td class="num">{sum(1 for i in cohort if i.get("change_induced"))} / '
        f'{sum(1 for i in cohort if not i.get("change_induced"))}</td>'
        f'<td class="num">{fmt_duration_minutes(tot["med_mttd"]) if tot["med_mttd"] is not None else "—"}</td>'
        f'<td class="num">{fmt_duration_minutes(tot["med_mttm"]) if tot["med_mttm"] is not None else "—"}</td>'
        f'<td class="num">{fmt_duration_minutes(tot["med_mttr"]) if tot["med_mttr"] is not None else "—"}</td></tr>\n'
    )
    return rows, other_html


def what_to_know_html(
    cohort: list[dict],
    enriched: list[dict],
    period_label: str,
    rca: dict,
    incomplete: int,
    incomplete_list: str,
) -> str:
    p1 = sum(1 for i in cohort if (i.get("priority") or "") == "P1")
    p2 = sum(1 for i in cohort if (i.get("priority") or "") == "P2")
    by_fleet: dict[str, int] = defaultdict(int)
    for i in cohort:
        by_fleet[i.get("fleet") or "Unspecified"] += 1
    top_fleet = max(by_fleet.items(), key=lambda x: x[1])[0] if by_fleet else "—"
    top_n = by_fleet.get(top_fleet, 0)
    ext_n = sum(1 for i in cohort if not i.get("internal"))
    int_n = sum(1 for i in cohort if i.get("internal"))
    rca_line = (
        f"{rca.get('with_rca', 0)} of {rca.get('total', 0)} in cohort have RCA in Notes "
        f"({rca.get('pct', 0)}%)."
    )
    rows = [
        (
            "Volume and severity",
            f"{len(cohort)} resolved ({period_label}); "
            f"{int_n} internal, {ext_n} external; P1={p1}, P2={p2}.",
        ),
        ("RCA in Notes", rca_line),
        (
            "DBX timestamp backfill",
            f"{incomplete} in cohort missing complete *_TIME: {incomplete_list}.",
        ),
        (
            "Fleet concentration",
            f"Largest fleet: {top_fleet} ({top_n} incidents).",
        ),
        (
            "Cohort basis",
            "Report JQL uses resolutiondate in period, not created date "
            "(tickets opened earlier but resolved in-window are included).",
        ),
    ]
    body = ""
    for point, evidence in rows:
        body += f"<tr><td><strong>{esc(point)}</strong></td><td>{esc(evidence)}</td></tr>\n"
    return f"""  <h2>What to know</h2>
  <p class="sec-sub">Auto-drafted from live Jira — edit before circulation (Platform report layout)</p>
  <div class="tbl"><table>
    <thead><tr><th style="width:30%">Point</th><th>Evidence</th></tr></thead>
    <tbody>
{body}    </tbody>
  </table></div>
"""


def deep_dives_html(cohort: list[dict], *, n: int = 4) -> str:
    ranked = sorted(
        [i for i in cohort if i.get("mttr_min") is not None],
        key=lambda x: x.get("mttr_min") or 0,
        reverse=True,
    )
    picks = ranked[:n] if ranked else cohort[:n]
    body = ""
    for i in picks:
        rca = summarize_rca(i.get("notes"))
        status = f"Resolved in period · RCA: {rca['text'][:160]}"
        if len(rca["text"]) > 160:
            status += "…"
        next_step = "Populate next step (owner, ticket, date) before executive readout."
        body += f"""<tr>
          <td class="nowrap"><a class="inc" href="{JIRA_BROWSE}/{esc(i['key'])}" target="_blank" rel="noopener">{esc(i['key'])}</a></td>
          <td>{esc((i.get('summary') or '')[:96])}</td>
          <td>{esc(i.get('fleet', ''))}</td>
          <td>{esc(status)}</td>
          <td>{esc(next_step)}</td></tr>\n"""
    if not body:
        body = '<tr><td colspan="5" class="note">No incidents in cohort.</td></tr>'
    return f"""  <h2>Deep dives</h2>
  <p class="sec-sub">Draft picks: longest MTTR in cohort — replace with review narrative</p>
  <div class="tbl"><table>
    <thead><tr><th>Incident</th><th>Title</th><th>Fleet</th><th>Status</th><th>Next step</th></tr></thead>
    <tbody>
{body}    </tbody>
  </table></div>
"""


def incident_timing_rows(issues: list[dict]) -> str:
    by_fleet: dict[str, list[dict]] = defaultdict(list)
    for i in issues:
        by_fleet[i["fleet"]].append(i)
    rows = ""
    for fleet in sorted(by_fleet.keys()):
        items = sorted(by_fleet[fleet], key=lambda x: x["key"])
        for idx, i in enumerate(items):
            grp = ' class="grp"' if idx == 0 else ""
            fleet_cell = f'<td class="fleetcell"><strong>{esc(fleet)}</strong></td>'
            ext_cls = "" if i["internal"] else " no"
            flag = "*" if not i["metrics_complete"] else ""
            sd = i.get("stamp_display") or {}
            times_line = (
                f"START {sd.get('START_TIME') or '—'} · DETECT {sd.get('DETECT_TIME') or '—'} · "
                f"MITIGATED {sd.get('MITIGATED_TIME') or '—'} · RESOLVED {sd.get('RESOLVED_TIME') or '—'}"
            )
            rca_h = summarize_rca(i.get("notes"))["hover"]
            hover = esc(f"DBX times — {times_line}\n\nRCA — {rca_h}")
            rows += f"""<tr{grp} class="incident-hint" title="{hover}">
              {fleet_cell}
              <td class="nowrap"><a class="inc" href="{JIRA_BROWSE}/{esc(i['key'])}" target="_blank" rel="noopener">{esc(i['key'])}{flag}</a></td>
              <td>{esc(i.get('summary', '')[:80])}</td>
              <td>{esc(i.get('priority', ''))}</td>
              <td class="internal{ext_cls}">{"Yes" if i["internal"] else "No"}</td>
              <td class="num">{esc(fmt_duration_minutes(i.get('mttd_min')))}</td>
              <td class="num">{esc(fmt_duration_minutes(i.get('mttm_min')))}</td>
              <td class="num">{esc(fmt_duration_minutes(i.get('mttr_min')))}</td>
            </tr>\n"""
    return rows


def leadership_block(
    cohort: list[dict],
    incomplete: int,
    timing_outliers: dict[str, set[str]] | None = None,
) -> str:
    """§0 / §0b from INC_Monthly_Review_Template — not in the Ads Platform reference HTML."""
    return f"""
  <h2>What leadership needs to know</h2>
  <p class="sec-sub">Review first — auto-drafted from live Jira; edit before executive circulation</p>
  <div class="tbl"><table>
    <thead><tr><th>Insight</th><th>Evidence</th><th>So what</th></tr></thead>
    <tbody>
      {leadership_rows(cohort, incomplete, timing_outliers)}
    </tbody>
  </table></div>

  <h2>Asks for leadership</h2>
  <div class="tbl"><table>
    <thead><tr><th>Ask</th><th>Who can decide</th><th>Impact if not done</th><th>By when</th><th>Status</th></tr></thead>
    <tbody>
      <tr><td colspan="5" class="note">Populate after review — template row: timestamp backfill for {incomplete} ADINC tickets missing <code>*_TIME</code> keys.</td></tr>
    </tbody>
  </table></div>
"""


def build_html(
    *,
    title: str,
    subtitle: str,
    period_label: str,
    jql: str,
    issues: list[dict],
    fetched_at: str,
    include_leadership: bool = False,
    change_deployments: int | None = None,
    change_failure_pct: str = "—",
    change_failure_sub: str = "",
    rca: dict | None = None,
    charts_html: str = "",
    report_start: date | None = None,
    report_end_inclusive: date | None = None,
) -> str:
    enriched = [enrich_issue(i) for i in issues]
    cohort = enriched
    internal = [i for i in enriched if i["internal"]]
    external = [i for i in enriched if not i["internal"]]
    incomplete = sum(1 for i in cohort if not i["metrics_complete"])

    pc = pri_counts(cohort)
    total = len(cohort)
    pri_cards = ""
    for p in ("P1", "P2", "P3", "P4"):
        n = pc.get(p, 0)
        pct = int(round(100 * n / total)) if total else 0
        pri_cards += f'<div class="card"><div class="k">{p}</div><div class="row"><span class="n">{n}</span><span class="p">{pct}%</span></div></div>\n'

    chg_n = sum(1 for i in cohort if i.get("change_induced"))
    metric_issues = [i for i in cohort if i["metrics_complete"]]
    timing_outliers = detect_timing_outliers(metric_issues)
    spd_all = aggregate_speed(metric_issues, timing_outliers=timing_outliers)

    pri_table = priority_timing_table_rows(
        cohort,
        timing_outliers=timing_outliers,
        exclude_outliers_from_incident_count=True,
    )

    incomplete_list = ", ".join(i["key"] for i in cohort if not i["metrics_complete"]) or "none"
    ext_list = ", ".join(i["key"] for i in external) or "none"
    lead_html = (
        leadership_block(cohort, incomplete, timing_outliers) if include_leadership else ""
    )
    what_to_know = what_to_know_html(
        cohort, enriched, period_label, rca or {}, incomplete, incomplete_list
    )
    deep_dives = deep_dives_html(cohort)

    if change_failure_pct != "—" and change_deployments:
        cfr_sub = esc(change_failure_sub or f"{chg_n} ÷ {change_deployments} deploys")
        cfr_card = (
            f'<div class="card"><div class="k">Change failure rate</div>'
            f'<div class="n">{esc(change_failure_pct)}</div>'
            f'<div class="s">{cfr_sub}</div></div>'
        )
    else:
        cfr_card = (
            '<div class="card"><div class="k">Change failure rate</div>'
            '<div class="n">—</div>'
            '<div class="s">Completed deployments (Airtable)</div></div>'
        )
    change_card = (
        f'<div class="card"><div class="k">Change-induced</div><div class="n">{chg_n}</div>'
        f'<div class="s">ISSUE_CATEGORY Code-*</div></div>'
    )

    rca = rca or {}
    rca_total = int(rca.get("total") or 0)
    if rca_total:
        with_rca = int(rca.get("with_rca") or 0)
        rca_n = f"{rca.get('pct', 0)}%"
        missing = int(rca.get("missing") or 0)
        rca_sub = f"{with_rca} of {rca_total} received RCA · {missing} missing"
    else:
        rca_n = "—"
        rca_sub = "No tickets in cohort."

    outliers_html = outliers_collapsible_section(
        cohort, metric_issues, timing_outliers, rca_display=rca_n
    )
    fleet_rows_html, fleet_other_note = fleet_table(cohort)
    fleet_json = fleet_data_json(enriched, internal_only=False).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<style>
{CSS}
{EXTRA_CSS}
</style>
</head>
<body>
<div class="wrap">

  <div class="top"><span>Disney Advertising · Ads Data Operations</span><span>Confidential — Internal Use Only</span></div>
  <h1>Ads Data Incident Performance</h1>
  <p class="sub">{esc(subtitle)}</p>
  <hr>
{lead_html}
  <h2>Incidents by priority — {total} incidents</h2>
  <div class="cards c4">
    {pri_cards}
  </div>

  <h2>{esc(period_label)} — headline</h2>
  <div class="cards c3">
    <div class="card"><div class="k">Total incidents</div><div class="n">{total}</div></div>
    {change_card}
    {cfr_card}
  </div>

  <h2>Timing — mean, {esc(period_label)}</h2>
  {timing_period_note_html(report_start, report_end_inclusive)}
  <div class="cards c4">
    <div class="card"><div class="k">Mean time to detect</div><div class="n">{esc(fmt_duration_minutes(spd_all['mean_mttd']))}</div></div>
    <div class="card"><div class="k">Mean time to mitigate</div><div class="n">{esc(fmt_duration_minutes(spd_all['mean_mttm']))}</div></div>
    <div class="card"><div class="k">Mean time to resolve</div><div class="n">{esc(fmt_duration_minutes(spd_all['mean_mttr']))}</div></div>
    <div class="card"><div class="k">RCA actions closed</div><div class="n">{esc(rca_n)}</div></div>
  </div>
  <div class="tbl" style="margin-top:12px"><table style="max-width:760px">
    <thead><tr><th>Priority</th><th class="num">Incidents</th><th class="num">MTTD mean</th><th class="num">median</th><th class="num">MTTM mean</th><th class="num">median</th><th class="num">MTTR mean</th><th class="num">median</th></tr></thead>
    <tbody>{pri_table}</tbody>
  </table></div>
{outliers_html}
  <h2>By fleet / pipeline</h2>
  <p class="sec-sub">All resolved ADINC in JQL · click a fleet to expand ticket detail (internal and external)</p>
  <div class="tbl"><table id="fleet-summary-table">
    <thead><tr><th>Fleet</th><th class="num">Incidents</th><th class="num">P1</th><th class="num">P2</th><th class="num">P3</th><th class="num">P4</th><th class="num">Change-induced<br>yes / no</th><th class="num">Median<br>detect</th><th class="num">Median<br>mitigate</th><th class="num">Median<br>resolve</th></tr></thead>
    <tbody>{fleet_rows_html}</tbody>
  </table></div>
{fleet_other_note}
  <details id="fleet-detail" class="fleet-detail-master incident-grid" aria-live="polite">
    <summary id="fleet-detail-summary">Fleet detail — select a fleet above</summary>
    <div class="fleet-detail-body tbl incident-grid banded">
    <table id="fleet-detail-table">
      <thead><tr>
        <th>ADINC</th><th>Title</th><th>Pri</th><th>Internal</th>
        <th class="num">MTTD</th><th class="num">MTTM</th><th class="num">MTTR</th>
      </tr></thead>
      <tbody id="fleet-detail-body"></tbody>
    </table>
    </div>
  </details>

{charts_html}
  <h2>Incidents by fleet — timing</h2>
  <p class="sec-sub">All tickets in scope ({len(enriched)}); * = incomplete DBX timestamps. Hover a row for DBX times and RCA.</p>
  <div class="tbl incident-grid banded"><table>
    <thead><tr><th>Fleet</th><th>ADINC</th><th>Title</th><th>Pri</th><th>Internal</th><th class="num">MTTD</th><th class="num">MTTM</th><th class="num">MTTR</th></tr></thead>
    <tbody>
      {incident_timing_rows(enriched)}
    </tbody>
  </table></div>

{what_to_know}
{deep_dives}

  <h2>Reconciliation and data notes</h2>
  <div class="box">
    <strong>Metrics:</strong> Parsed from Description <code>START_TIME</code>, <code>DETECT_TIME</code>, <code>MITIGATED_TIME</code>, <code>RESOLVED_TIME</code> per
    <a href="https://disney-enterprise.atlassian.net/wiki/spaces/ADSO/pages/3214953957/DBX+Dashboard+Incident+Metrics+MTTD+MTTM+MTTR">DBX Dashboard — Incident Metrics</a>.
    Do not use legacy Jira Start DatePick / End Date for headline MTTR after cutover.
    <br><strong>Backfill gap:</strong> {esc(incomplete_list)}.
    <br><strong>External:</strong> {esc(ext_list)}.
    <br><strong>Fetched:</strong> {esc(fetched_at)}.
    <br><strong>Charts:</strong> v2 SVGs (incidents/deployments or weekly, DBX timing trend, fleet donut) when generated with charts enabled.
    <br><strong>Change-induced:</strong> deferred until definition agreed; removed from timing grids (fleet summary column remains for review).
  </div>

  <div class="foot"><span>Disney Advertising — Confidential</span><span>Generated {esc(fetched_at[:10])}</span></div>
</div>
<script type="application/json" id="fleet-data">{fleet_json}</script>
<script>
(function () {{
  var raw = document.getElementById('fleet-data');
  if (!raw) return;
  var data = JSON.parse(raw.textContent);
  var names = data.names || {{}};
  var tickets = data.tickets || {{}};
  var panel = document.getElementById('fleet-detail');
  var summaryEl = document.getElementById('fleet-detail-summary');
  var body = document.getElementById('fleet-detail-body');
  var activeSlug = null;

  function esc(s) {{
    return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }}

  function showFleet(slug) {{
    var rows = tickets[slug];
    if (!rows || !rows.length) return;
    if (activeSlug === slug && panel.open) {{
      panel.open = false;
      activeSlug = null;
      document.querySelectorAll('a.fleet-link').forEach(function (a) {{ a.classList.remove('active'); }});
      summaryEl.textContent = 'Fleet detail — select a fleet above';
      body.innerHTML = '';
      return;
    }}
    activeSlug = slug;
    document.querySelectorAll('a.fleet-link').forEach(function (a) {{
      a.classList.toggle('active', a.getAttribute('data-fleet') === slug);
    }});
    var label = (names[slug] || slug).toUpperCase();
    summaryEl.textContent = label + ' — ' + rows.length + ' incident' + (rows.length > 1 ? 's' : '');
    panel.open = true;
    body.innerHTML = rows.map(function (r, idx) {{
      var flag = r.metricsComplete === false ? '*' : '';
      var ticket = '<a class="inc" href="' + esc(r.url) + '" target="_blank" rel="noopener">' + esc(r.key) + flag + '</a>';
      var title = '<a class="inc" href="' + esc(r.url) + '" target="_blank" rel="noopener">' + esc(r.title) + '</a>';
      var intCls = r.internal ? '' : ' no';
      var grp = idx === 0 ? ' grp' : '';
      var hover = esc(r.rowHover || '');
      return '<tr class="incident-hint' + grp + '" title="' + hover + '">' +
        '<td class="nowrap">' + ticket + '</td><td>' + title + '</td><td>' + esc(r.priority) +
        '</td><td class="internal' + intCls + '">' + (r.internal ? 'Yes' : 'No') + '</td>' +
        '<td class="num">' + esc(r.mttd) + '</td><td class="num">' + esc(r.mttm) + '</td><td class="num">' + esc(r.mttr) +
        '</td></tr>';
    }}).join('');
    document.getElementById('fleet-detail').scrollIntoView({{ behavior: 'smooth', block: 'nearest' }});
  }}

  document.querySelectorAll('a.fleet-link').forEach(function (a) {{
    a.addEventListener('click', function (e) {{
      e.preventDefault();
      showFleet(a.getAttribute('data-fleet'));
    }});
  }});
}})();
</script>
</body>
</html>"""