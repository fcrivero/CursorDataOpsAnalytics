"""CHANGE deployment count and ADINC RCA-in-Notes stats for incident insights."""
from __future__ import annotations

import calendar
import sys
from datetime import date
from pathlib import Path
from typing import Any

from jira_count import jira_count

# Future: completed deployments from Airtable
# https://airtable.com/app1r2PiVrbzPuWYk/pagWcdQNPXtEBrKcI
AIRTABLE_COMPLETED_DEPLOYMENTS_URL = (
    "https://airtable.com/app1r2PiVrbzPuWYk/pagWcdQNPXtEBrKcI"
)

# Interim fixed "Completed deployments" (Christopher Shields) until Airtable API is wired.
FIXED_COMPLETED_DEPLOYMENTS: dict[tuple[int, int], int] = {
    (2026, 10): 136,
    (2026, 11): 149,
}

_AUDIT_SCRIPTS = Path.home() / ".cursor/skills/jira-adinc-audit/scripts"
if _AUDIT_SCRIPTS.is_dir():
    sys.path.insert(0, str(_AUDIT_SCRIPTS))

CHANGE_JQL_TEMPLATE = (
    'project = CHANGE AND statusCategory = Done AND resolved >= "{start}" AND resolved < "{end}"'
)


def count_change_deployments(start: str, end_exclusive: str) -> int:
    jql = CHANGE_JQL_TEMPLATE.format(start=start, end=end_exclusive)
    return jira_count(jql)


def change_failure_rate(change_induced: int, deployments: int) -> float | None:
    if not deployments:
        return None
    return 100.0 * change_induced / deployments


def _months_overlapping_period(start: date, end_inclusive: date) -> list[tuple[int, int]]:
    months: list[tuple[int, int]] = []
    y, m = start.year, start.month
    while (y, m) < (end_inclusive.year, end_inclusive.month) or (
        y == end_inclusive.year and m == end_inclusive.month
    ):
        months.append((y, m))
        if m == 12:
            y, m = y + 1, 1
        else:
            m += 1
    return months


def deployments_by_month_for_period(
    start: date,
    end_inclusive: date,
) -> dict[tuple[int, int], int]:
    """Per-calendar-month completed deployments (interim Airtable fixed counts)."""
    out: dict[tuple[int, int], int] = {}
    for y, m in _months_overlapping_period(start, end_inclusive):
        n = FIXED_COMPLETED_DEPLOYMENTS.get((y, m))
        if n is not None:
            out[(y, m)] = n
    return out


def report_completed_deployments(
    start: date,
    end_inclusive: date,
) -> tuple[int | None, str]:
    """
    Sum fixed per-month completed deployment counts for each calendar month in the report window.
    Returns (total, subtitle for headline card).
    """
    parts: list[str] = []
    total = 0
    for y, m in _months_overlapping_period(start, end_inclusive):
        n = FIXED_COMPLETED_DEPLOYMENTS.get((y, m))
        if n is None:
            continue
        total += n
        parts.append(f"{calendar.month_abbr[m]} {n}")
    if not total:
        return None, "Completed deployments not loaded"
    sub = " ÷ ".join(parts) if len(parts) == 1 else " + ".join(parts) + f" = {total} deploys"
    return total, sub


def fmt_pct(rate: float | None) -> str:
    if rate is None:
        return "—"
    return f"{rate:.1f}%"


def rca_notes_closure_rate(issues: list[dict]) -> dict[str, Any]:
    """
    RCA actions closed = resolved tickets with RCA in Notes ÷ all tickets in report JQL.
    Same Notes rule as jira-adinc-audit Check 4 (Confluence link or substantive text).
    """
    from adinc_notes import is_rca_missing

    total = len(issues)
    with_rca = sum(1 for i in issues if not is_rca_missing(i.get("notes"))[0])
    missing = total - with_rca
    pct = int(round(100 * with_rca / total)) if total else 0
    return {
        "total": total,
        "with_rca": with_rca,
        "missing": missing,
        "pct": pct,
    }