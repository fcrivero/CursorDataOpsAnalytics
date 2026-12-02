"""Fleet drill-down payload and RCA one-line summary for Incident Insights HTML."""
from __future__ import annotations

import json
import re

JIRA_BROWSE = "https://deept.atlassian.net/browse"
_URL_RE = re.compile(r"https?://[^\s\]|]+", re.I)


def fleet_slug(name: str) -> str:
    return "f-" + re.sub(r"[^a-zA-Z0-9]+", "-", (name or "Unspecified")).strip("-").lower()


def summarize_rca(notes: str | None) -> dict[str, str]:
    """Short RCA line: text summary plus optional link href for the UI."""
    if not notes or not str(notes).strip():
        return {"text": "No RCA in Notes.", "link": "", "hover": "No RCA in Notes."}
    s = str(notes).strip()
    url_m = _URL_RE.search(s)
    link = url_m.group(0) if url_m else ""
    body = re.sub(r"^RCA\s*:\s*", "", s, flags=re.IGNORECASE).strip()
    body = re.sub(r"\[[^\]]+\|[^\]]+\|smart-link\]", "Confluence RCA", body, flags=re.I)
    body = _URL_RE.sub("", body)
    body = re.sub(r"\s+", " ", body).strip()
    if link and len(body) < 20:
        text = "RCA documented in Confluence."
    elif body:
        text = body[:240] + ("…" if len(body) > 240 else "")
    elif link:
        text = "RCA documented in Confluence."
    else:
        text = "RCA present in Notes."
    hover = body if body else text
    if link:
        hover = f"{hover} ({link})"
    if len(hover) > 500:
        hover = hover[:497] + "…"
    return {"text": text, "link": link, "hover": hover}


def ticket_row(i: dict) -> dict:
    from dbx_incident_metrics import fmt_duration_minutes

    sd = i.get("stamp_display") or {}
    rca = summarize_rca(i.get("notes"))
    times_line = (
        f"START {sd.get('START_TIME') or '—'} · DETECT {sd.get('DETECT_TIME') or '—'} · "
        f"MITIGATED {sd.get('MITIGATED_TIME') or '—'} · RESOLVED {sd.get('RESOLVED_TIME') or '—'}"
    )
    row_hover = f"DBX times — {times_line}\n\nRCA — {rca['hover']}"
    return {
        "key": i["key"],
        "url": f"{JIRA_BROWSE}/{i['key']}",
        "title": i.get("summary") or "",
        "priority": i.get("priority") or "",
        "internal": bool(i.get("internal")),
        "changeInduced": bool(i.get("change_induced")),
        "metricsComplete": bool(i.get("metrics_complete")),
        "mttd": fmt_duration_minutes(i.get("mttd_min")),
        "mttm": fmt_duration_minutes(i.get("mttm_min")),
        "mttr": fmt_duration_minutes(i.get("mttr_min")),
        "rowHover": row_hover,
    }


def build_fleet_payload(issues: list[dict], *, internal_only: bool = True) -> tuple[dict[str, list[dict]], dict[str, str]]:
    """Map fleet slug → tickets; slug → display name (pie-chart buckets: top 6 + Other)."""
    from adinc_report_fleet import fleet_summary_buckets

    buckets = fleet_summary_buckets(issues, internal_only=internal_only)
    by_fleet: dict[str, list[dict]] = {}
    names: dict[str, str] = {}
    for label, items in buckets:
        slug = fleet_slug(label)
        names[slug] = label
        by_fleet[slug] = [ticket_row(i) for i in items]
        by_fleet[slug].sort(key=lambda r: r["key"])
    return by_fleet, names


def fleet_data_json(issues: list[dict], *, internal_only: bool = True) -> str:
    tickets, names = build_fleet_payload(issues, internal_only=internal_only)
    return json.dumps({"names": names, "tickets": tickets}, ensure_ascii=False)