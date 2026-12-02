"""DBX / ADSO incident metrics from ADINC Description *\_TIME keys (Confluence §4)."""
from __future__ import annotations

import re
from datetime import datetime
from statistics import mean as stat_mean, median, stdev
from typing import Any

TIMING_FIELDS = {
    "mttd": "mttd_min",
    "mttm": "mttm_min",
    "mttr": "mttr_min",
}

TIME_KEYS = ("START_TIME", "DETECT_TIME", "MITIGATED_TIME", "RESOLVED_TIME")

CHANGE_INDUCED_CATEGORIES = frozenset(
    {
        "Code - Deployment",
        "Code - Invalid Identifier",
        "Code - Schedule",
        "Code - Syntax",
    }
)

from adinc_report_fleet import resolve_report_fleet

DT_LINE = re.compile(
    r"(?im)^(START_TIME|DETECT_TIME|MITIGATED_TIME|RESOLVED_TIME)\s*:\s*(.+)$"
)

DT_VALUE = re.compile(
    r"^(\d{4}-\d{2}-\d{2})\s+(\d{1,2}):(\d{2})(?::(\d{2}))?(?:\s+(EST|ET|UTC|EDT))?",
    re.I,
)


def parse_desc_fields(desc: str) -> dict[str, str]:
    out: dict[str, str] = {}
    if not desc:
        return out
    text = desc.replace("*", "")
    for key in (
        "TEAM",
        "PIPELINE",
        "SOURCE_SYSTEM",
        "ISSUE_CATEGORY",
        "EXTERNAL",
        "MISSED_SLA",
        "PD_ID",
        "INC_NUMBER",
    ):
        m = re.search(rf"(?im)^{key}\s*:\s*(.+)$", text)
        if m:
            out[key] = m.group(1).strip()
    return out


def parse_time_display(description: str) -> dict[str, str]:
    """Raw Description time strings for display (EST/ET as filed)."""
    out: dict[str, str] = {}
    if not description:
        return out
    for m in DT_LINE.finditer(description):
        out[m.group(1).upper()] = m.group(2).strip()
    return out


def parse_time_stamps(description: str) -> dict[str, datetime | None]:
    stamps: dict[str, datetime | None] = {k: None for k in TIME_KEYS}
    if not description:
        return stamps
    for m in DT_LINE.finditer(description):
        key = m.group(1).upper()
        val = m.group(2).strip()
        dm = DT_VALUE.match(val)
        if not dm:
            continue
        y, mo, d = int(dm.group(1)[:4]), int(dm.group(1)[5:7]), int(dm.group(1)[8:10])
        h, mi = int(dm.group(2)), int(dm.group(3))
        sec = int(dm.group(4) or 0)
        stamps[key] = datetime(y, mo, d, h, mi, sec)
    return stamps


def minutes_between(start: datetime | None, end: datetime | None) -> float | None:
    if not start or not end:
        return None
    delta = (end - start).total_seconds() / 60.0
    return delta if delta >= 0 else None


def compute_dbx_metrics(stamps: dict[str, datetime | None]) -> dict[str, float | None]:
    start = stamps.get("START_TIME")
    return {
        "mttd_min": minutes_between(start, stamps.get("DETECT_TIME")),
        "mttm_min": minutes_between(start, stamps.get("MITIGATED_TIME")),
        "mttr_min": minutes_between(start, stamps.get("RESOLVED_TIME")),
    }


def fmt_duration_minutes(mins: float | None) -> str:
    if mins is None:
        return "—"
    if mins < 1:
        return "<1m"
    total_m = int(round(mins))
    days, rem_m = divmod(total_m, 24 * 60)
    hours, rem_m = divmod(rem_m, 60)
    if days:
        return f"{days}d {hours}h"
    if hours:
        return f"{hours}h {rem_m}m"
    return f"{rem_m}m"


def enrich_issue(issue: dict[str, Any]) -> dict[str, Any]:
    out = dict(issue)
    desc = issue.get("description") or ""
    out["meta"] = parse_desc_fields(desc)
    stamps = parse_time_stamps(desc)
    out["stamp_display"] = parse_time_display(desc)
    out["stamps"] = {k: (v.isoformat(sep=" ") if v else None) for k, v in stamps.items()}
    out["metrics_complete"] = all(stamps.get(k) for k in TIME_KEYS)
    out.update(compute_dbx_metrics(stamps))
    dag_m = re.search(r"(?im)^DAG\s*:\s*(.+)$", desc.replace("*", ""))
    dag = dag_m.group(1).strip() if dag_m else None
    fleet, fleet_raw = resolve_report_fleet(
        pipeline=out["meta"].get("PIPELINE") or "",
        source_system=out["meta"].get("SOURCE_SYSTEM") or "",
        summary=issue.get("summary") or "",
        dag=dag,
    )
    out["fleet_raw"] = fleet_raw
    out["fleet"] = fleet
    cat = (out["meta"].get("ISSUE_CATEGORY") or "").strip()
    out["change_induced"] = cat in CHANGE_INDUCED_CATEGORIES
    ext = (out["meta"].get("EXTERNAL") or "N").upper() == "Y"
    out["internal"] = not ext
    return out


def detect_timing_outliers(
    issues: list[dict],
    *,
    sigma: float = 2.0,
) -> dict[str, set[str]]:
    """
  Flag ADINC keys whose MTTD, MTTM, or MTTR (minutes) fall outside mean ± sigma·stdev
  on the provided issue list (typically internal + complete *_TIME).
    """
    out: dict[str, set[str]] = {m: set() for m in TIMING_FIELDS}
    for metric, field in TIMING_FIELDS.items():
        pairs = [(i, i[field]) for i in issues if i.get(field) is not None]
        if len(pairs) < 2:
            continue
        values = [v for _, v in pairs]
        mu = stat_mean(values)
        sd = stdev(values)
        if sd <= 0:
            continue
        for issue, v in pairs:
            if abs(v - mu) > sigma * sd:
                out[metric].add(issue.get("key") or "")
    out = {k: {x for x in v if x} for k, v in out.items()}
    return out


def timing_outlier_issue_keys(outliers: dict[str, set[str]]) -> set[str]:
    return set().union(*(outliers.get(m) or set() for m in TIMING_FIELDS))


def aggregate_speed(
    issues: list[dict],
    priority: str | None = None,
    *,
    timing_outliers: dict[str, set[str]] | None = None,
) -> dict[str, Any]:
    subset = issues
    if priority:
        subset = [i for i in issues if (i.get("priority") or "").upper() == priority.upper()]

    skip = timing_outliers or {}

    def vals(metric: str, field: str) -> list[float]:
        excluded = skip.get(metric) or set()
        return [
            i[field]
            for i in subset
            if i.get(field) is not None and (i.get("key") or "") not in excluded
        ]

    def mean(vals_list: list[float]) -> float | None:
        return sum(vals_list) / len(vals_list) if vals_list else None

    mttd = vals("mttd", "mttd_min")
    mttm = vals("mttm", "mttm_min")
    mttr = vals("mttr", "mttr_min")
    return {
        "n": len(subset),
        "n_mttd": len(mttd),
        "n_mttm": len(mttm),
        "n_mttr": len(mttr),
        "mean_mttd": mean(mttd),
        "mean_mttm": mean(mttm),
        "mean_mttr": mean(mttr),
        "med_mttd": median(mttd) if mttd else None,
        "med_mttm": median(mttm) if mttm else None,
        "med_mttr": median(mttr) if mttr else None,
    }