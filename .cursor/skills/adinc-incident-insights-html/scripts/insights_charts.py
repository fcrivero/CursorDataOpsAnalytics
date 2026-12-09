"""SVG charts for ADINC Incident Insights HTML (Platform template style)."""
from __future__ import annotations

import html
import math
from calendar import month_abbr, monthrange
from collections import defaultdict
from datetime import date, timedelta
from statistics import mean
from typing import Any

from adinc_report_fleet import fleet_summary_buckets
from change_and_rca import deployments_by_month_for_period
from dbx_incident_metrics import (
    aggregate_speed,
    detect_timing_outliers,
    timing_outlier_issue_keys,
)

PRI_STACK = ("P4", "P3", "P2", "P1")
PRI_CLASS = {"P1": "p1", "P2": "p2", "P3": "p3", "P4": "p4"}
PIE_COLORS = ("#2d6f9e", "#c0432a", "#b57a0b", "#1a8f5e", "#7c5cb0", "#9aa7b2", "#1b6a96", "#a9c4da")
TIMING_COLORS = {"mttd": "#1b6a96", "mttm": "#b57a0b", "mttr": "#1a8f5e"}
HOURS_CAP = 320.0


def _esc(s: Any) -> str:
    return html.escape(str(s))


def parse_resolution_day(issue: dict) -> date | None:
    rd = issue.get("resolutiondate")
    if not rd:
        return None
    try:
        return date.fromisoformat(str(rd)[:10])
    except ValueError:
        return None


def months_in_period(start: date, end_inclusive: date) -> list[tuple[int, int]]:
    y, m = start.year, start.month
    out: list[tuple[int, int]] = []
    while (y, m) <= (end_inclusive.year, end_inclusive.month):
        out.append((y, m))
        if m == 12:
            y, m = y + 1, 1
        else:
            m += 1
    return out


def month_label(y: int, m: int, *, multi_year: bool) -> str:
    if multi_year:
        return f"{month_abbr[m]} '{y % 100:02d}"
    return month_abbr[m]


def month_end_exclusive(y: int, m: int) -> date:
    if m == 12:
        return date(y + 1, 1, 1)
    return date(y, m + 1, 1)


def bucket_by_month(issues: list[dict], start: date, end_inclusive: date) -> dict[tuple[int, int], list[dict]]:
    buckets: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for i in issues:
        d = parse_resolution_day(i)
        if not d or d < start or d > end_inclusive:
            continue
        buckets[(d.year, d.month)].append(i)
    return buckets


def pri_counts_dict(issues: list[dict]) -> dict[str, int]:
    c: dict[str, int] = defaultdict(int)
    for i in issues:
        p = i.get("priority") or ""
        if p in PRI_STACK:
            c[p] += 1
    return c


def week_labels_for_month(y: int, m: int) -> list[str]:
    abbr = month_abbr[m]
    last_day = monthrange(y, m)[1]
    labels: list[str] = []
    start = 1
    while start <= last_day:
        end = min(start + 6, last_day)
        labels.append(f"{abbr} {start}–{end}")
        start = end + 1
    return labels


def week_bucket(d: date, y: int, m: int) -> str | None:
    if d.year != y or d.month != m:
        return None
    abbr = month_abbr[m]
    last_day = monthrange(y, m)[1]
    start = 1
    while start <= last_day:
        end = min(start + 6, last_day)
        if start <= d.day <= end:
            return f"{abbr} {start}–{end}"
        start = end + 1
    return None


def bucket_by_week(issues: list[dict], y: int, m: int) -> dict[str, list[dict]]:
    labels = week_labels_for_month(y, m)
    buckets: dict[str, list[dict]] = {lbl: [] for lbl in labels}
    for i in issues:
        d = parse_resolution_day(i)
        if not d:
            continue
        lbl = week_bucket(d, y, m)
        if lbl:
            buckets[lbl].append(i)
    return buckets


def _nice_ceiling(v: float, step: float) -> float:
    if v <= 0:
        return step
    return math.ceil(v / step) * step


def _x_centers(n: int, x0: float = 64.0, x1: float = 896.0) -> list[float]:
    if n < 1:
        return []
    width = x1 - x0
    step = width / n
    return [x0 + step * (i + 0.5) for i in range(n)]


def _grid_lines(
    y_bottom: float,
    y_top: float,
    left_max: float,
    right_max: float,
    steps: int = 5,
) -> tuple[str, float]:
    """Return grid SVG fragment and left axis step value."""
    height = y_bottom - y_top
    step = left_max / steps if left_max else 1
    frag = ""
    for i in range(steps + 1):
        y = y_bottom - (height * i / steps)
        lv = step * i
        rv = (right_max / steps * i) if right_max else 0
        frag += f'<line x1="64" y1="{y:.1f}" x2="896" y2="{y:.1f}" class="grid"/>\n'
        frag += f'<text x="56" y="{y + 4:.1f}" class="axl" text-anchor="end">{lv:.0f}</text>\n'
        frag += f'<text x="904" y="{y + 4:.1f}" class="axr" text-anchor="start">{rv:.0f}</text>\n'
    return frag, step


def incidents_deployments_svg(
    cohort: list[dict],
    start: date,
    end_inclusive: date,
    deployments: dict[tuple[int, int], int] | None,
    *,
    period_label: str,
) -> str:
    """Stacked priority bars = all ADINC in JQL (internal + external); deployments line unchanged."""
    months = months_in_period(start, end_inclusive)
    multi_year = len({y for y, _ in months}) > 1
    by_month = bucket_by_month(cohort, start, end_inclusive)

    totals = []
    deploy_vals = []
    for ym in months:
        issues = by_month.get(ym, [])
        totals.append(len(issues))
        deploy_vals.append((deployments or {}).get(ym, 0))

    n = len(months)
    if n == 0:
        return ""

    left_max = _nice_ceiling(max(totals or [0]), 5)
    deploy_max = max((v for v in deploy_vals if v), default=0)
    right_max = _nice_ceiling(deploy_max, 20) if deployments and deploy_max else 0

    y_bottom, y_top = 330.0, 34.0
    bar_h = y_bottom - y_top
    bar_w = min(48.0, (832 / n) * 0.5)
    xs = _x_centers(n)
    grid, _ = _grid_lines(y_bottom, y_top, left_max, right_max)

    body = f"""<svg viewBox="0 0 960 362" role="img" aria-label="ADINC resolved per month (internal and external) with deployments">
{grid}"""
    for i, ym in enumerate(months):
        body += f'<text x="{xs[i]:.1f}" y="348" class="xl" text-anchor="middle">{_esc(month_label(ym[0], ym[1], multi_year=multi_year))}</text>\n'

    now = date.today()
    for i, ym in enumerate(months):
        pri = pri_counts_dict(by_month.get(ym, []))
        issues = by_month.get(ym, [])
        int_n = sum(1 for t in issues if t.get("internal"))
        ext_n = len(issues) - int_n
        total = sum(pri.values())
        x = xs[i] - bar_w / 2
        y_cursor = y_bottom
        pending = ym == (now.year, now.month) and end_inclusive >= now
        pend_cls = " pending" if pending else ""
        for p in PRI_STACK:
            cnt = pri.get(p, 0)
            if not cnt:
                continue
            h = (cnt / left_max) * bar_h if left_max else 0
            y_cursor -= h
            body += (
                f'<rect x="{x:.1f}" y="{y_cursor:.1f}" width="{bar_w:.1f}" height="{h:.1f}" '
                f'class="sb {PRI_CLASS.get(p, "p3")}{pend_cls}">'
                f"<title>{month_label(ym[0], ym[1], multi_year=multi_year)}: {p} {cnt} "
                f"(total {total}: {int_n} internal, {ext_n} external)</title></rect>\n"
            )
        if total:
            body += f'<text x="{xs[i]:.1f}" y="{y_cursor - 5:.1f}" class="blab" text-anchor="middle">{total}</text>\n'

    if deployments and right_max:
        pts = []
        for i, d in enumerate(deploy_vals):
            if d <= 0:
                continue  # omit months without Airtable interim count (e.g. partial month)
            y = y_bottom - (d / right_max) * bar_h
            pts.append(f"{xs[i]:.1f},{y:.1f}")
            body += (
                f'<circle cx="{xs[i]:.1f}" cy="{y:.1f}" r="4.5" class="dot">'
                f"<title>{month_label(months[i][0], months[i][1], multi_year=multi_year)}: {d} completed deployments</title></circle>\n"
            )
            body += f'<text x="{xs[i]:.1f}" y="{y - 8:.1f}" class="llab" text-anchor="middle">{d}</text>\n'
        if len(pts) >= 2:
            body += f'<polyline points="{" ".join(pts)}" class="line"/>\n'

    body += """<text x="20" y="20" class="axt" text-anchor="start">Incidents</text>
<text x="940" y="20" class="axt" text-anchor="end">Deployments</text>
</svg>
<div class="legend">
  <span><i class="sw" style="background:#9b1c1c"></i>P1</span>
  <span><i class="sw" style="background:#c0432a"></i>P2</span>
  <span><i class="sw" style="background:#2d6f9e"></i>P3</span>
  <span><i class="sw" style="background:#a9c4da"></i>P4</span>
  <span><i class="sw" style="background:var(--chg);height:3px;vertical-align:3px"></i>Deployments (right axis) — completed per calendar month</span>
</div>
"""
    if deployments:
        note_p = '  <p class="note">Partial current month bars use dashed fill.</p>\n'
    else:
        note_p = (
            '  <p class="note">Deployments not loaded (--skip-deployments). '
            "Partial current month bars use dashed fill.</p>\n"
        )
    return f"""  <h2>Incidents and deployments</h2>
{body}{note_p}
"""


def incidents_weekly_svg(cohort: list[dict], y: int, m: int, *, month_label_text: str) -> str:
    labels = week_labels_for_month(y, m)
    by_week = bucket_by_week(cohort, y, m)
    totals = [len(by_week.get(lbl, [])) for lbl in labels]
    n = len(labels)
    if not any(totals):
        return ""

    left_max = _nice_ceiling(max(totals), 2)
    y_bottom, y_top = 330.0, 34.0
    bar_h = y_bottom - y_top
    bar_w = min(48.0, (832 / n) * 0.45)
    xs = _x_centers(n)
    grid, _ = _grid_lines(y_bottom, y_top, left_max, 0, steps=4)

    body = f"""<svg viewBox="0 0 960 362" role="img" aria-label="Internal ADINC resolved by week">
{grid}"""
    for i, lbl in enumerate(labels):
        body += f'<text x="{xs[i]:.1f}" y="348" class="xl" text-anchor="middle">{_esc(lbl)}</text>\n'
    for i, lbl in enumerate(labels):
        pri = pri_counts_dict(by_week.get(lbl, []))
        total = sum(pri.values())
        x = xs[i] - bar_w / 2
        y_cursor = y_bottom
        for p in PRI_STACK:
            cnt = pri.get(p, 0)
            if not cnt:
                continue
            h = (cnt / left_max) * bar_h if left_max else 0
            y_cursor -= h
            body += (
                f'<rect x="{x:.1f}" y="{y_cursor:.1f}" width="{bar_w:.1f}" height="{h:.1f}" '
                f'class="sb {PRI_CLASS.get(p, "p3")}">'
                f"<title>{lbl}: {p} {cnt}</title></rect>\n"
            )
        if total:
            body += f'<text x="{xs[i]:.1f}" y="{y_cursor - 5:.1f}" class="blab" text-anchor="middle">{total}</text>\n'

    body += """</svg>
<div class="legend">
  <span><i class="sw" style="background:#9b1c1c"></i>P1</span>
  <span><i class="sw" style="background:#c0432a"></i>P2</span>
  <span><i class="sw" style="background:#2d6f9e"></i>P3</span>
  <span><i class="sw" style="background:#a9c4da"></i>P4</span>
</div>
"""
    return f"""  <h2>Incidents by week</h2>
  <p class="sec-sub">{_esc(month_label_text)} · internal + external · week buckets by Jira resolutiondate</p>
{body}  <p class="note">Last week may be partial when the report end date falls mid-week.</p>
"""


def _timing_hours_cap(series: dict[str, list[float | None]]) -> float:
    mx = 0.0
    for vals in series.values():
        for v in vals:
            if v is not None:
                mx = max(mx, v / 60.0)
    if mx <= 0:
        return HOURS_CAP
    step = 20.0
    cap = math.ceil(mx * 1.12 / step) * step
    return min(HOURS_CAP, max(step * 2, cap))


def _timing_trend_chart_block(
    cohort: list[dict],
    start: date,
    end_inclusive: date,
    *,
    timing_outliers: dict[str, set[str]] | None,
    sparse_min_n: int | None = None,
    scale_to_plotted: bool = False,
) -> str:
    """SVG + legend + monthly table (no section heading)."""
    months = months_in_period(start, end_inclusive)
    multi_year = len({y for y, _ in months}) > 1
    by_month = bucket_by_month(cohort, start, end_inclusive)

    series: dict[str, list[float | None]] = {"mttd": [], "mttm": [], "mttr": []}
    table_rows = ""
    last_vals: dict[str, float | None] = {}
    last_plotted_idx: dict[str, int] = {}

    for ym in months:
        items = [i for i in by_month.get(ym, []) if i.get("metrics_complete")]
        spd = aggregate_speed(items, timing_outliers=timing_outliers)
        sparse = sparse_min_n is not None and len(items) < sparse_min_n
        lbl = month_label(ym[0], ym[1], multi_year=multi_year)
        idx = len(series["mttd"])
        for key, field in (("mttd", "mean_mttd"), ("mttm", "mean_mttm"), ("mttr", "mean_mttr")):
            val = None if sparse else spd.get(field)
            series[key].append(val)
            if val is not None:
                last_vals[key] = val
                last_plotted_idx[key] = idx
        h_mttd = "—" if spd["mean_mttd"] is None or sparse else f"{spd['mean_mttd'] / 60:.1f}"
        h_mttm = "—" if spd["mean_mttm"] is None or sparse else f"{spd['mean_mttm'] / 60:.1f}"
        h_mttr = "—" if spd["mean_mttr"] is None or sparse else f"{spd['mean_mttr'] / 60:.1f}"
        table_rows += (
            f"<tr><td>{_esc(lbl)}</td>"
            f'<td class="num">{h_mttd}</td><td class="num">{h_mttm}</td><td class="num">{h_mttr}</td>'
            f'<td class="num">{len(items)}</td></tr>\n'
        )

    n = len(months)
    if n < 1:
        return ""

    hours_cap = _timing_hours_cap(series) if scale_to_plotted else HOURS_CAP
    y_bottom, y_top = 290.0, 30.0
    plot_h = y_bottom - y_top
    xs = _x_centers(n, x0=64.0, x1=920.0)

    grid = ""
    for i in range(5):
        y = y_bottom - plot_h * i / 4
        h = hours_cap * i / 4
        grid += f'<line x1="64" y1="{y:.1f}" x2="920" y2="{y:.1f}" class="grid"/>'
        grid += f'<text x="56" y="{y + 4:.1f}" class="axl" text-anchor="end">{h:.0f}h</text>\n'

    body = f"""<svg viewBox="0 0 960 330" role="img" aria-label="Mean MTTD MTTM MTTR by month in hours">
{grid}"""
    for i, ym in enumerate(months):
        body += f'<text x="{xs[i]:.1f}" y="308" class="xl" text-anchor="middle">{_esc(month_label(ym[0], ym[1], multi_year=multi_year))}</text>\n'

    for metric, stroke in TIMING_COLORS.items():
        vals = series[metric]
        pts = []
        for i, v in enumerate(vals):
            if v is None:
                continue
            hours = min(v / 60.0, hours_cap)
            y = y_bottom - (hours / hours_cap) * plot_h
            dash_last = last_plotted_idx.get(metric, -1) == i and n > 1
            pts.append((xs[i], y, hours, dash_last))
        if len(pts) >= 2:
            body += (
                f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in pts)}" '
                f'fill="none" stroke="{stroke}" stroke-width="2.5"/>\n'
            )
        for x, y, hours, is_last in pts:
            dash = ' stroke-dasharray="3 2"' if is_last else ""
            body += (
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#fff" stroke="{stroke}" stroke-width="2.5"{dash}>'
                f"<title>{metric.upper()} {hours:.1f}h</title></circle>\n"
            )

    last_lbl = "last plotted" if (sparse_min_n or scale_to_plotted) else "last month"
    legend = ""
    for metric, stroke in TIMING_COLORS.items():
        v = last_vals.get(metric)
        lab = f"Mean {metric.upper()}"
        if v is not None:
            lab += f" — {last_lbl} {v / 60:.1f}h"
        legend += f'<span><i class="sw" style="background:{stroke};height:3px;vertical-align:3px"></i>{_esc(lab)}</span>\n'

    cap_note = (
        f"Y-axis scaled to plotted months (max {hours_cap:.0f}h). "
        if scale_to_plotted and hours_cap < HOURS_CAP
        else f"Values above {HOURS_CAP:.0f}h are capped on the chart. "
    )
    sparse_note = (
        f"Months with n&lt;{sparse_min_n} omitted from trend lines and table means. "
        if sparse_min_n
        else ""
    )
    body += f"""</svg>
<div class="legend">
{legend}</div>
  <div class="tbl" style="margin-top:12px"><table style="max-width:520px">
    <thead><tr><th>Month</th><th class="num">MTTD h</th><th class="num">MTTM h</th><th class="num">MTTR h</th><th class="num">n</th></tr></thead>
    <tbody>
{table_rows}    </tbody>
  </table></div>
  <p class="note">{sparse_note}Months with no complete <code>*_TIME</code> backfill show gaps. {cap_note}</p>
"""
    return body


def timing_trend_svg(cohort: list[dict], start: date, end_inclusive: date, *, period_label: str) -> str:
    metric_issues = [i for i in cohort if i.get("metrics_complete")]
    cohort_outliers = detect_timing_outliers(metric_issues) if len(metric_issues) >= 2 else None
    outlier_keys = timing_outlier_issue_keys(cohort_outliers or {})

    main = _timing_trend_chart_block(
        cohort,
        start,
        end_inclusive,
        timing_outliers=cohort_outliers,
        sparse_min_n=2,
        scale_to_plotted=True,
    )
    if not main:
        return ""

    adjusted_sub = (
        f"{_esc(period_label)} · mean hours (DBX Description timestamps) · "
        "±2σ cohort outliers excluded from means · n per month in table"
    )
    parts = [
        f"""  <h2>Detection and resolution</h2>
  <p class="sec-sub">{adjusted_sub}</p>
{main}"""
    ]

    if outlier_keys:
        unadj = _timing_trend_chart_block(
            cohort,
            start,
            end_inclusive,
            timing_outliers=None,
            scale_to_plotted=False,
        )
        n_out = len(outlier_keys)
        parts.append(
            f"""<details class="pri-detail-master">
    <summary>Detection and resolution — unadjusted includes outliers · {n_out} ticket{'s' if n_out != 1 else ''} outside mean ± 2σ</summary>
    <div class="pri-detail-body">
      <p class="note" style="margin:8px 0 10px;font-size:12px">Same monthly trend without ±2σ exclusion (matches raw per-month means).</p>
      {unadj}
    </div>
  </details>"""
        )

    return "\n".join(parts) + "\n"


def _donut_paths(slices: list[tuple[float, str, str]]) -> str:
    """slices: (fraction 0-1, color, title)."""
    cx, cy, r_outer, r_inner = 170.0, 170.0, 150.0, 78.0
    total = sum(f for f, _, _ in slices)
    if total <= 0:
        return ""
    start = -math.pi / 2
    frag = ""
    for frac, color, title in slices:
        if frac <= 0:
            continue
        angle = frac * 2 * math.pi
        end = start + angle
        x1o, y1o = cx + r_outer * math.cos(start), cy + r_outer * math.sin(start)
        x2o, y2o = cx + r_outer * math.cos(end), cy + r_outer * math.sin(end)
        x1i, y1i = cx + r_inner * math.cos(end), cy + r_inner * math.sin(end)
        x2i, y2i = cx + r_inner * math.cos(start), cy + r_inner * math.sin(start)
        large = 1 if angle > math.pi else 0
        if frac >= 0.9999:
            d = (
                f"M{cx - r_outer:.1f},{cy:.1f} a{r_outer},{r_outer} 0 1 0 {2 * r_outer:.1f},0 "
                f"a{r_outer},{r_outer} 0 1 0 {-2 * r_outer:.1f},0 Z "
                f"M{cx - r_inner:.1f},{cy:.1f} a{r_inner},{r_inner} 0 1 1 {2 * r_inner:.1f},0 "
                f"a{r_inner},{r_inner} 0 1 1 {-2 * r_inner:.1f},0 Z"
            )
        else:
            d = (
                f"M{x1o:.1f},{y1o:.1f} A{r_outer},{r_outer} 0 {large} 1 {x2o:.1f},{y2o:.1f} "
                f"L{x1i:.1f},{y1i:.1f} A{r_inner},{r_inner} 0 {large} 0 {x2i:.1f},{y2i:.1f} Z"
            )
        frag += f'<path d="{d}" fill="{color}" stroke="#fff" stroke-width="2"><title>{_esc(title)}</title></path>\n'
        mid = start + angle / 2
        lx = cx + (r_outer * 0.72) * math.cos(mid)
        ly = cy + (r_outer * 0.72) * math.sin(mid)
        cnt = title.split(":")[-1].strip().split()[0] if ":" in title else ""
        if frac >= 0.08 and cnt.isdigit():
            frag += f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" class="pl">{cnt}</text>\n'
        start = end
    return frag


def _fleet_donut_panel(
    issues: list[dict],
    *,
    internal_only: bool,
    panel_title: str,
    aria_label: str,
    center_word: str,
) -> str:
    """One donut + legend (same buckets as fleet table: pinned + top N + Other)."""
    if not issues:
        return f"""<div class="pie-panel empty">
      <h3>{_esc(panel_title)}</h3>
      <p>No {_esc(center_word)} incidents in this cohort.</p>
    </div>"""

    buckets = fleet_summary_buckets(issues, internal_only=internal_only)
    display: list[tuple[str, int]] = [(name, len(items)) for name, items in buckets]
    total = sum(c for _, c in display)
    if total == 0:
        return f"""<div class="pie-panel empty">
      <h3>{_esc(panel_title)}</h3>
      <p>No {_esc(center_word)} incidents in this cohort.</p>
    </div>"""

    slices = []
    legend = ""
    for idx, (name, cnt) in enumerate(display):
        color = PIE_COLORS[idx % len(PIE_COLORS)]
        slices.append((cnt / total, color, f"{name}: {cnt}"))
        legend += (
            f'<div class="li"><i class="sw" style="background:{color}"></i>'
            f"<span>{_esc(name)}</span><span class=\"lc\">{cnt}</span></div>\n"
        )

    paths = _donut_paths(slices)
    center = f"""<text x="170" y="164" text-anchor="middle" class="pc">{total}</text>
<text x="170" y="184" text-anchor="middle" class="ps">{_esc(center_word)}</text>
<text x="170" y="200" text-anchor="middle" class="ps">incidents</text>"""

    return f"""<div class="pie-panel">
    <h3>{_esc(panel_title)}</h3>
    <svg viewBox="0 0 340 340" class="pie" role="img" aria-label="{_esc(aria_label)}">
{paths}{center}
    </svg>
    <div class="pie-legend one">
{legend}    </div>
  </div>"""


def fleet_volume_pie_svg(internal: list[dict], external: list[dict]) -> str:
    if not internal and not external:
        return ""

    left = _fleet_donut_panel(
        internal,
        internal_only=True,
        panel_title="Internal",
        aria_label="Internal ADINC by report fleet",
        center_word="internal",
    )
    right = _fleet_donut_panel(
        external,
        internal_only=False,
        panel_title="External",
        aria_label="External ADINC by report fleet",
        center_word="external",
    )

    return f"""  <h2>Incidents by fleet</h2>
  <p class="sec-sub">Resolved in period · one slice per report fleet (same labels as By fleet / pipeline table)</p>
  <div class="pie-wrap-duo">
{left}
{right}
  </div>
"""


def build_charts_html(
    cohort: list[dict],
    internal: list[dict],
    external: list[dict],
    start: date,
    end_inclusive: date,
    period_label: str,
    *,
    include_deployments: bool = True,
    trend_cohort: list[dict] | None = None,
    trend_start: date | None = None,
    trend_end_inclusive: date | None = None,
    trend_period_label: str | None = None,
) -> str:
    """Report cohort drives fleet donuts; trend window drives incidents/deployments + timing."""
    t_cohort = trend_cohort if trend_cohort is not None else cohort
    t_start = trend_start if trend_start is not None else start
    t_end = trend_end_inclusive if trend_end_inclusive is not None else end_inclusive
    t_label = trend_period_label or period_label
    split_trend = (
        trend_cohort is not None
        or trend_start is not None
        or trend_end_inclusive is not None
    )

    months_trend = months_in_period(t_start, t_end)
    deployments: dict[tuple[int, int], int] | None = None
    if include_deployments:
        deployments = deployments_by_month_for_period(t_start, t_end)

    parts: list[str] = []
    use_weekly = len(months_trend) == 1 and not split_trend
    if use_weekly:
        y, m = months_trend[0]
        wk = incidents_weekly_svg(t_cohort, y, m, month_label_text=t_label)
        if wk:
            parts.append(wk)
        if deployments is not None:
            dep_single = list(deployments.values())
            if dep_single:
                parts.append(
                    f'  <p class="note">Completed deployments ({month_label(y, m, multi_year=False)}): '
                    f"<strong>{dep_single[0]}</strong>.</p>\n"
                )
    else:
        inc = incidents_deployments_svg(
            t_cohort, t_start, t_end, deployments, period_label=t_label
        )
        if inc:
            parts.append(inc)

    timing = timing_trend_svg(t_cohort, t_start, t_end, period_label=t_label)
    if timing:
        parts.append(timing)

    pie = fleet_volume_pie_svg(internal, external)
    if pie:
        parts.append(pie)

    if not parts:
        return ""
    return "\n".join(parts) + "\n"