"""ADINC lifecycle metrics — Support Bot description timestamps (Nov 2026 standard)."""
from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any
from zoneinfo import ZoneInfo

EASTERN_TZ = ZoneInfo("America/New_York")

START_DATE_PICK = "customfield_10489"
COMPLETION_DATE = "customfield_10566"
END_DATE = "customfield_10453"

DESCRIPTION_TIME_KEYS = (
    "START_TIME",
    "DETECT_TIME",
    "MITIGATED_TIME",
    "RESOLVED_TIME",
)

# Support Bot / ADINC Description: 2026-11-20 09:42 EST (optional :SS)
_EASTERN_TS_RE = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2})[ \t]+"
    r"(?P<hour>\d{1,2}):(?P<minute>\d{2})(?::(?P<second>\d{2}))?[ \t]+"
    r"(?P<tz>EST|EDT)\b",
    re.I,
)

CONFLUENCE_PAGE_RE = re.compile(
    r"pageId=(\d+)|/pages/(\d+)/|/pages/viewpage\.action\?pageId=(\d+)",
    re.I,
)


def parse_jira_date(value: str | None) -> date | None:
    if not value or not str(value).strip():
        return None
    s = str(value).strip()[:10]
    try:
        return date.fromisoformat(s)
    except ValueError:
        return None


def parse_eastern_timestamp(value: str | None) -> datetime | None:
    """Parse ADINC Description timestamp (US Eastern, Support Bot format)."""
    if not value or not str(value).strip():
        return None
    text = re.sub(r"\s+", " ", str(value).strip())
    m = _EASTERN_TS_RE.search(text)
    if not m:
        dm = re.search(r"(\d{4}-\d{2}-\d{2})", text)
        if dm:
            d = parse_jira_date(dm.group(1))
            return (
                datetime(d.year, d.month, d.day, 0, 0, tzinfo=EASTERN_TZ)
                if d
                else None
            )
        return None
    sec = int(m.group("second") or 0)
    try:
        dt = datetime(
            int(m.group("date")[:4]),
            int(m.group("date")[5:7]),
            int(m.group("date")[8:10]),
            int(m.group("hour")),
            int(m.group("minute")),
            sec,
            tzinfo=EASTERN_TZ,
        )
        return dt
    except ValueError:
        return None


def parse_description_timestamps(text: str | None) -> dict[str, datetime | None]:
    """Extract START_TIME, DETECT_TIME, MITIGATED_TIME, RESOLVED_TIME from Description."""
    out: dict[str, datetime | None] = {k: None for k in DESCRIPTION_TIME_KEYS}
    if not text:
        return out
    plain = text.replace("*", "")
    for key in DESCRIPTION_TIME_KEYS:
        m = re.search(rf"\b{key}:[ \t]*(.+)", plain, re.I)
        if m:
            out[key] = parse_eastern_timestamp(m.group(1).strip())
    return out


def minutes_between(start: datetime | None, end: datetime | None) -> int | None:
    if not start or not end:
        return None
    delta_sec = (end - start).total_seconds()
    if delta_sec < 0:
        return None
    return int(round(delta_sec / 60.0))


def minutes_to_display_days(minutes: int | None) -> int | None:
    if minutes is None:
        return None
    if minutes < 1440:
        return 0
    return minutes // 1440


def parse_defect_introduction_from_storage_html(html: str) -> date | None:
    """Legacy Confluence RCA §5 — not used for MTTD after Nov 2026 cutover."""
    if not html:
        return None
    m = re.search(
        r"(?is)Defect introduction time</p></td>\s*<td[^>]*>\s*<p[^>]*>(.*?)</p>",
        html,
    )
    if not m:
        m = re.search(
            r"(?is)Defect introduction time[^<]*</[^>]+>\s*<[^>]+>\s*([^<]+)",
            html,
        )
    if not m:
        m = re.search(
            r"(?is)Defect introduction time\s*</p>\s*</th>\s*<td[^>]*>\s*<p[^>]*>(.*?)</p>",
            html,
        )
    if not m:
        return None
    text = re.sub(r"\s+", " ", m.group(1).strip())
    if not text or re.match(r"(?i)^unknown\b", text):
        return None
    dm = re.search(r"(\d{4}-\d{2}-\d{2})", text)
    if dm:
        return parse_jira_date(dm.group(1))
    dm = re.search(
        r"(\d{4}-\d{2}-\d{2})\s+\d{1,2}:\d{2}\s*(?:AM|PM)?",
        text,
        re.I,
    )
    if dm:
        return parse_jira_date(dm.group(1))
    return None


def page_id_from_url(url: str | None) -> str | None:
    if not url:
        return None
    for m in CONFLUENCE_PAGE_RE.finditer(url):
        for g in m.groups():
            if g:
                return g
    return None


def extract_confluence_page_id(notes: str | None) -> str | None:
    if not notes:
        return None
    return page_id_from_url(notes) or _first_page_id_in_text(notes)


def _first_page_id_in_text(text: str) -> str | None:
    for m in CONFLUENCE_PAGE_RE.finditer(text):
        for g in m.groups():
            if g:
                return g
    return None


def extract_confluence_page_id_from_adf(node: Any) -> str | None:
    """Resolve Confluence page id from Jira Notes ADF (inlineCard, blockCard, links)."""
    if node is None:
        return None
    if isinstance(node, list):
        for child in node:
            found = extract_confluence_page_id_from_adf(child)
            if found:
                return found
        return None
    if isinstance(node, str):
        return _first_page_id_in_text(node)
    if not isinstance(node, dict):
        return None

    attrs = node.get("attrs") or {}
    for key in ("url", "href"):
        found = page_id_from_url(str(attrs.get(key) or ""))
        if found:
            return found

    kind = node.get("type")
    if kind == "text":
        for mark in node.get("marks") or []:
            if mark.get("type") == "link":
                found = page_id_from_url((mark.get("attrs") or {}).get("href", ""))
                if found:
                    return found

    if kind in ("inlineCard", "blockCard", "embedCard"):
        for key in ("url", "href"):
            found = page_id_from_url(str(attrs.get(key) or ""))
            if found:
                return found

    return extract_confluence_page_id_from_adf(node.get("content"))


def resolve_confluence_page_id(notes_raw: Any, notes_text: str | None = None) -> str | None:
    if isinstance(notes_raw, dict):
        found = extract_confluence_page_id_from_adf(notes_raw)
        if found:
            return found
    if notes_text:
        found = extract_confluence_page_id(notes_text)
        if found:
            return found
    if isinstance(notes_raw, str):
        return extract_confluence_page_id(notes_raw)
    return None


def days_between(start: date | None, end: date | None) -> int | None:
    if not start or not end:
        return None
    delta = (end - start).days
    return delta if delta >= 0 else None


def _compute_from_description(description: str) -> dict[str, Any]:
    """DBX / Ads Data standard — all metrics anchor START_TIME (Incident Start)."""
    ts = parse_description_timestamps(description)
    start = ts["START_TIME"]
    if not start:
        return {"metrics_source": "description_missing_start"}

    mttd = minutes_between(start, ts["DETECT_TIME"])
    mttm = minutes_between(start, ts["MITIGATED_TIME"])
    mttr = minutes_between(start, ts["RESOLVED_TIME"])

    return {
        "metrics_source": "description",
        "start_time": start.isoformat(),
        "detect_time": ts["DETECT_TIME"].isoformat() if ts["DETECT_TIME"] else None,
        "mitigated_time": ts["MITIGATED_TIME"].isoformat() if ts["MITIGATED_TIME"] else None,
        "resolved_time": ts["RESOLVED_TIME"].isoformat() if ts["RESOLVED_TIME"] else None,
        "mttd_minutes": mttd,
        "mttm_minutes": mttm,
        "mttr_minutes": mttr,
        "mttd_days": minutes_to_display_days(mttd),
        "mttm_days": minutes_to_display_days(mttm),
        "mttr_days": minutes_to_display_days(mttr),
    }


def _compute_legacy_jira_fields(issue: dict[str, Any]) -> dict[str, Any]:
    """Pre–Nov 2026 backfill only — Jira Dates tab (date-only)."""
    start = parse_jira_date(issue.get("start_date_pick"))
    completion = parse_jira_date(issue.get("completion_date"))
    end = parse_jira_date(issue.get("end_date"))
    defect = parse_jira_date(issue.get("defect_introduction_date"))

    mttr = days_between(start, end)
    mttm = days_between(start, completion)
    mttd = days_between(defect, start) if defect and start else None

    def days_to_minutes(d: int | None) -> int | None:
        return (d * 1440) if d is not None else None

    return {
        "metrics_source": "legacy_jira_fields",
        "mttd_days": mttd,
        "mttm_days": mttm,
        "mttr_days": mttr,
        "mttd_minutes": days_to_minutes(mttd),
        "mttm_minutes": days_to_minutes(mttm),
        "mttr_minutes": days_to_minutes(mttr),
    }


def compute_metrics(issue: dict[str, Any]) -> dict[str, Any]:
    """Return metric fields to merge onto an issue dict."""
    description = issue.get("description") or ""
    from_desc = _compute_from_description(description)
    if from_desc.get("metrics_source") == "description":
        return from_desc
    return _compute_legacy_jira_fields(issue)


def metrics_from_jira_fields(fields: dict[str, Any]) -> dict[str, str | None]:
    return {
        "start_date_pick": fields.get(START_DATE_PICK),
        "completion_date": fields.get(COMPLETION_DATE),
        "end_date": fields.get(END_DATE),
    }