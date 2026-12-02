"""Check 7 — Jira Priority (reporting helpers only; no automated P1 enforcement).

Squad assigns P1–P5 per ADINC Incident Priority Framework. Audit does **not** flag
Jira Priority for MISSED_SLA=Y, real INC_NUMBER, or any other description trigger.
"""

from __future__ import annotations

NA_INC_VALUES = {"NA", "N/A", "N.A.", "NONE", "N/A."}
REQUIRED_PRIORITY = "P1"
# SNOW → Jira ADINC migration; INC_NUMBER→P1 applies only to tickets created after this date.
# Uses Jira `created` (import/native cohort), NOT Start DatePick — see adinc-jira-dates.md for open dates.
INC_P1_RULE_CUTOFF_DATE = "2026-05-30"


def is_real_inc_number(value: str | None) -> bool:
    if value is None or not str(value).strip():
        return False
    return str(value).strip().upper() not in NA_INC_VALUES


def is_missed_sla_y(found: dict[str, str]) -> bool:
    return (found.get("MISSED_SLA") or "").strip().upper() == "Y"


def normalize_jira_priority(priority: str | None) -> str:
    if priority is None:
        return ""
    if isinstance(priority, dict):
        return str(priority.get("name") or "").strip()
    return str(priority).strip()


def normalize_created_date(created: str | None) -> str:
    """Return YYYY-MM-DD from Jira created timestamp."""
    if not created:
        return ""
    return str(created).strip()[:10]


def inc_number_triggers_p1(created: str | None) -> bool:
    """
    Real INC_NUMBER requires P1 only for ADINC-native tickets created after the
    SNOW migration cutoff (strictly after 2026-05-30).
    """
    created_date = normalize_created_date(created)
    if not created_date:
        return False
    return created_date > INC_P1_RULE_CUTOFF_DATE


def requires_p1(found: dict[str, str], created: str | None = None) -> tuple[bool, list[str]]:
    """Deprecated gate — always off (Nov 2026: no P1 enforcement in audit)."""
    _ = found, created
    return False, []


def check_jira_priority(
    found: dict[str, str],
    priority: str | None,
    created: str | None = None,
) -> tuple[bool, str]:
    """Never flags. Priority is squad-owned; see Priority Framework."""
    _ = found, priority, created
    return False, "Jira Priority not audited (squad assigns P1–P5)"


def explain_priority_failure(comments: str) -> str:
    if comments.startswith("Jira Priority must be P1"):
        return comments.replace("Jira Priority must be P1", "This ticket must be Jira Priority P1")
    return comments


def format_inc_for_output(inc_number: str | None, created: str | None = None) -> str:
    """Table cell: INC_NUMBER for display (no implied P1)."""
    _ = created
    inc = (inc_number or "").strip()
    if not inc:
        return "—"
    if is_real_inc_number(inc):
        return inc
    return inc


def format_sla_missed_for_output(missed_sla: str | None) -> str:
    """Table cell: Y or N from description MISSED_SLA."""
    v = (missed_sla or "").strip().upper()
    if v in ("Y", "N"):
        return v
    return v if v else "—"
