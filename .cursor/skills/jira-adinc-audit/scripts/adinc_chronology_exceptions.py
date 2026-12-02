"""One-off Check 9 chronology waivers — historical tickets with documented Ops-approved rationale.

Do not add entries without a Teams/Jira trail. Waivers apply only to clock-order rules listed
per key; format/timezone checks still run.
"""

from __future__ import annotations

# Rule ids used by adinc_incident_times_check.py
RULE_DETECT_BEFORE_START = "detect_before_start"
RULE_MITIGATED_BEFORE_START = "mitigated_before_start"
RULE_RESOLVED_BEFORE_START = "resolved_before_start"
RULE_MITIGATED_BEFORE_DETECT = "mitigated_before_detect"
RULE_RESOLVED_BEFORE_MITIGATED = "resolved_before_mitigated"

CHRONOLOGY_EXCEPTIONS: dict[str, dict] = {
    "ADINC-926": {
        "waive": frozenset({RULE_MITIGATED_BEFORE_DETECT}),
        "reason": (
            "Job auto-healed before Measurement reported; mitigate predates formal detect "
            "(no Ops SLA/alert on ODS internal table at incident time)."
        ),
        "approved_by": "Jiang, Max",
        "approved_at": "2026-11-25",
        "teams_ref": (
            "https://teams.microsoft.com/l/message/19:d8264169c3d34e6182652bda83c14e57"
            "@thread.tacv2/1795634057812"
        ),
    },
}


def chronology_waived(issue_key: str | None, rule_id: str) -> bool:
    if not issue_key:
        return False
    entry = CHRONOLOGY_EXCEPTIONS.get(issue_key.strip().upper())
    if not entry:
        return False
    return rule_id in entry.get("waive", frozenset())


def chronology_waiver_note(issue_key: str | None) -> str:
    entry = CHRONOLOGY_EXCEPTIONS.get((issue_key or "").strip().upper()) if issue_key else None
    if not entry:
        return ""
    return str(entry.get("reason", ""))