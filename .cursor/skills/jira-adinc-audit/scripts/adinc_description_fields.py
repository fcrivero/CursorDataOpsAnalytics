"""ADINC description field lists and structure rules (Nov 2026 DBX metrics cutover).

Support Bot writes timestamps first on **new** creates; audits parse `KEY: value` lines
**anywhere** in the Description (manual DEV backfill often appends at the bottom).
"""

from __future__ import annotations

# [DBX Dashboard — Incident Metrics](https://disney-enterprise.atlassian.net/wiki/spaces/ADSO/pages/3214953957)
INCIDENT_METRICS_CUTOFF_DATE = "2026-11-20"

METRIC_TIME_FIELDS = (
    "START_TIME",
    "DETECT_TIME",
    "MITIGATED_TIME",
    "RESOLVED_TIME",
)

TRACKING_FIELDS = (
    "INC_NUMBER",
    "TEAM",
    "PIPELINE",
    "DAG",
    "TASK",
    "SOURCE_SYSTEM",
    "ISSUE_CATEGORY",
    "EXTERNAL",
    "MISSED_SLA",
    "PD_ID",
)

# Optional on older tickets; still allowed in Description when present
OPTIONAL_DESCRIPTION_FIELDS = frozenset({"PRIOR_ADINC"})

STRUCTURE_REQUIRED_FIELDS = METRIC_TIME_FIELDS + TRACKING_FIELDS
STRUCTURE_REQUIRED_SET = frozenset(STRUCTURE_REQUIRED_FIELDS)

ALLOWED_DESCRIPTION_KEYS = STRUCTURE_REQUIRED_SET | OPTIONAL_DESCRIPTION_FIELDS

# Weekly audit (no PRIOR_ADINC in required list unless added later)
REQUIRED = list(STRUCTURE_REQUIRED_FIELDS)
REQUIRED_SET = STRUCTURE_REQUIRED_SET

NA_ALLOWED_FIELDS = {
    "INC_NUMBER",
    "DAG",
    "TASK",
    "PD_ID",
    "PIPELINE",
    "SOURCE_SYSTEM",
    "EXTERNAL",
    "MISSED_SLA",
}


def metrics_cutover_applies(created: str | None) -> bool:
    if not created:
        return True
    return str(created).strip()[:10] >= INCIDENT_METRICS_CUTOFF_DATE


def structure_required_fields(
    created: str | None,
    found: dict[str, str] | None = None,
) -> tuple[str, ...]:
    """Check 1 / invalid-value: all fourteen Description keys required on every ADINC ticket."""
    return STRUCTURE_REQUIRED_FIELDS