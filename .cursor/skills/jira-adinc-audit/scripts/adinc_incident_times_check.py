"""ADINC Check 9 — Date/Time Verification (MTTD / MTTM / MTTR description timestamps)."""

from __future__ import annotations

import re
from datetime import datetime
from zoneinfo import ZoneInfo

from adinc_chronology_exceptions import (
    RULE_DETECT_BEFORE_START,
    RULE_MITIGATED_BEFORE_DETECT,
    RULE_MITIGATED_BEFORE_START,
    RULE_RESOLVED_BEFORE_MITIGATED,
    RULE_RESOLVED_BEFORE_START,
    chronology_waived,
)
from adinc_description_fields import (
    INCIDENT_METRICS_CUTOFF_DATE,
    METRIC_TIME_FIELDS,
    metrics_cutover_applies,
)

EASTERN_TZ = ZoneInfo("America/New_York")

# Ads Data audit: US Eastern suffix must be EST or ET (EDT/UTC/PT fail).
_EASTERN_SUFFIX = r"(?:EST|ET)\b"
_EASTERN_SUFFIX_RE = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2})[ \t]+"
    r"(?P<hour>\d{1,2}):(?P<minute>\d{2})(?::(?P<second>\d{2}))?[ \t]+"
    + _EASTERN_SUFFIX,
    re.I,
)

_EASTERN_ANY_RE = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2})[ \t]+"
    r"(?P<hour>\d{1,2}):(?P<minute>\d{2})(?::(?P<second>\d{2}))?[ \t]+"
    r"(?P<tz>EST|ET|EDT)\b",
    re.I,
)

_DISALLOWED_TZ_RE = re.compile(r"\b(UTC|PT|PST|PDT|GMT)\b", re.I)
_ISO_T_RE = re.compile(r"\d{4}-\d{2}-\d{2}T\d", re.I)
_EDT_RE = re.compile(r"\bEDT\b", re.I)


def parse_eastern_timestamp_est(value: str | None) -> datetime | None:
    if not value or not str(value).strip():
        return None
    text = re.sub(r"\s+", " ", str(value).strip())
    m = _EASTERN_SUFFIX_RE.search(text)
    if not m:
        return None
    try:
        return datetime(
            int(m.group("date")[:4]),
            int(m.group("date")[5:7]),
            int(m.group("date")[8:10]),
            int(m.group("hour")),
            int(m.group("minute")),
            int(m.group("second") or 0),
            tzinfo=EASTERN_TZ,
        )
    except ValueError:
        return None


def validates_datetime_verification_shape(value: str) -> tuple[bool, str]:
    """DBX §5.1–5.3 shape with **EST** or **ET** suffix (US Eastern label)."""
    text = str(value).strip()
    if not text:
        return False, "blank"
    if _ISO_T_RE.search(text):
        return False, "use YYYY-MM-DD HH:MM EST or ET (not ISO T...)"
    if _DISALLOWED_TZ_RE.search(text):
        return False, "must use EST or ET (not UTC/PT/PST)"
    if _EDT_RE.search(text):
        return False, "timezone must be EST or ET (got EDT; EDT is not accepted)"
    normalized = re.sub(r"\s+", " ", text)
    if not _EASTERN_SUFFIX_RE.search(normalized):
        if _EASTERN_ANY_RE.search(normalized):
            return False, "timezone must be EST or ET"
        return False, "expected YYYY-MM-DD HH:MM EST or ET (optional :SS)"
    return True, ""


def verification_applies(created: str | None, found: dict[str, str]) -> bool:
    """Date/Time Verification applies to every ADINC ticket (four timestamps mandatory)."""
    return True


def check_datetime_verification(
    found: dict[str, str],
    created: str | None,
    issue_key: str | None = None,
) -> tuple[bool, str]:
    """
    Date/Time Verification (Check 9):
      (a) All four keys present in Description — **line order does not matter** (backfill
          may place START_TIME…RESOLVED_TIME anywhere; Support Bot order is for new creates only).
      (b) Format per DBX Dashboard standard (exact field names + datetime shape)
      (c) Timezone suffix **EST** or **ET** on every value (US Eastern)
      (d) **Clock order** of the four instants must make sense when parsed (DETECT on/after
          START, MITIGATED on/after DETECT, etc.). Equal timestamps are allowed (common on
          bot create). This is **not** Description field order — only the datetime values.
    """
    findings: list[str] = []
    parsed: dict[str, datetime | None] = {}

    for key in METRIC_TIME_FIELDS:
        raw = found.get(key)
        if raw is None or not str(raw).strip():
            findings.append(f"{key}=Missing (field absent)")
            continue
        ok, reason = validates_datetime_verification_shape(raw)
        if not ok:
            findings.append(f'{key}=Invalid ("{raw.strip()[:60]}"; {reason})')
            continue
        parsed[key] = parse_eastern_timestamp_est(raw)

    start = parsed.get("START_TIME")
    detect = parsed.get("DETECT_TIME")
    mitigated = parsed.get("MITIGATED_TIME")
    resolved = parsed.get("RESOLVED_TIME")

    if start and detect and detect < start and not chronology_waived(issue_key, RULE_DETECT_BEFORE_START):
        findings.append(
            "Chronology: DETECT_TIME value is before START_TIME (field line order is ignored)"
        )
    if start and mitigated and mitigated < start and not chronology_waived(
        issue_key, RULE_MITIGATED_BEFORE_START
    ):
        findings.append(
            "Chronology: MITIGATED_TIME value is before START_TIME (field line order is ignored)"
        )
    if start and resolved and resolved < start and not chronology_waived(
        issue_key, RULE_RESOLVED_BEFORE_START
    ):
        findings.append(
            "Chronology: RESOLVED_TIME value is before START_TIME (field line order is ignored)"
        )
    if (
        detect
        and mitigated
        and mitigated < detect
        and not chronology_waived(issue_key, RULE_MITIGATED_BEFORE_DETECT)
    ):
        findings.append(
            "Chronology: MITIGATED_TIME value is before DETECT_TIME — detection must be on or before mitigate"
        )
    if mitigated and resolved and resolved < mitigated and not chronology_waived(
        issue_key, RULE_RESOLVED_BEFORE_MITIGATED
    ):
        findings.append(
            "Chronology: RESOLVED_TIME value is before MITIGATED_TIME (equal times are OK)"
        )

    if not findings:
        return False, "Date/Time Verification compliant"
    return True, "; ".join(findings)


# Backward-compatible aliases
check_incident_times = check_datetime_verification


def explain_datetime_verification_failure(comments: str) -> str:
    """Plain English for Check 9 — Date/Time Verification."""
    replacements = {
        "Missing (field absent)": "required timestamp missing from Description",
        "timezone must be EST or ET": "suffix must be EST or ET (e.g. 2026-11-20 09:42 EST)",
        "got EDT": "use EST or ET suffix per Date/Time Verification (not EDT)",
        "Invalid (": "timestamp format does not match DBX standard",
        "Chronology: DETECT_TIME": "DETECT_TIME clock value must be on or after START_TIME",
        "Chronology: MITIGATED_TIME value is before START_TIME": "MITIGATED_TIME on/after impact start",
        "Chronology: MITIGATED_TIME value is before DETECT_TIME": "MITIGATED_TIME on/after DETECT_TIME (values, not field order)",
        "Chronology: RESOLVED_TIME value is before START_TIME": "RESOLVED_TIME on/after START_TIME",
        "Chronology: RESOLVED_TIME value is before MITIGATED_TIME": "RESOLVED_TIME on/after MITIGATED_TIME (equal OK)",
    }
    for needle, plain in replacements.items():
        if needle in comments:
            return plain + (" — " + comments if len(comments) < 220 else "")
    return comments


explain_incident_times_failure = explain_datetime_verification_failure