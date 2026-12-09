"""Fetch SKRULL epic progress for DataOps leads weekly message."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# Reuse Jira auth + search from jira-skrull-audit
_AUDIT_SCRIPTS = Path(__file__).resolve().parents[2] / "jira-skrull-audit" / "scripts"
sys.path.insert(0, str(_AUDIT_SCRIPTS))

from skrull_fetch_checks import (  # noqa: E402
    load_jira_credentials,
    jira_search_jql,
)

BROWSE = "https://deept.atlassian.net/browse"
DONE_STATUSES = frozenset({"Done", "Closed", "Resolved", "Cancelled"})
CHILD_FIELDS = "summary,status,issuetype"
SUPPORT_RE = re.compile(r"support", re.IGNORECASE)

LEADS: list[tuple[str, frozenset[str]]] = [
    ("Praveen Alur", frozenset({"Praveen Alur"})),
    ("Deepthi Konda", frozenset({"Deepthi Konda Konda", "Deepthi Konda"})),
    ("Pawan Bhagwan", frozenset({"Pawan Bhagwan", "Pawan"})),
    ("Praveen Sadineni", frozenset({"Praveen Sadineni"})),
    ("Fernando Rivero", frozenset({"Fernando Rivero"})),
]


def assignee_display(raw: dict) -> str | None:
    f = raw.get("fields") or {}
    a = f.get("assignee")
    if not a:
        return None
    return a.get("displayName")


def normalize_epic(raw: dict) -> dict:
    f = raw.get("fields") or {}
    return {
        "key": raw["key"],
        "summary": f.get("summary") or "",
        "status": (f.get("status") or {}).get("name"),
        "assignee": assignee_display(raw),
    }


def is_support_title(summary: str) -> bool:
    return bool(SUPPORT_RE.search(summary or ""))


def child_jql(epic_key: str) -> str:
    return (
        f'project = SKRULL AND issuetype in (Story, Task) '
        f'AND ("Epic Link" = {epic_key} OR parent = {epic_key})'
    )


def epic_progress(epic_key: str) -> tuple[int, int, int]:
    raw = jira_search_jql(child_jql(epic_key), CHILD_FIELDS, 100)
    total = len(raw)
    done = 0
    for issue in raw:
        status = ((issue.get("fields") or {}).get("status") or {}).get("name")
        if status in DONE_STATUSES:
            done += 1
    open_count = total - done
    return done, open_count, total


def match_lead(assignee: str | None) -> str | None:
    if not assignee:
        return None
    for lead_label, names in LEADS:
        if assignee in names:
            return lead_label
    return None


def pct(done: int, total: int) -> int | None:
    if total == 0:
        return None
    return round(100 * done / total)


def build_report() -> dict:
    load_jira_credentials()
    epic_jql = (
        "project = SKRULL AND issuetype = Epic "
        "AND status not in (Done, Closed, Resolved, Cancelled) "
        "AND assignee in (\"Praveen Alur\", \"Deepthi Konda Konda\", "
        "\"Pawan Bhagwan\", \"Praveen Sadineni\", \"Fernando Rivero\") "
        "ORDER BY assignee ASC"
    )
    raw_epics = jira_search_jql(epic_jql, "summary,status,assignee,versions", 100)
    epics = [normalize_epic(r) for r in raw_epics]

    by_lead: dict[str, list] = {label: [] for label, _ in LEADS}
    excluded_support = []

    for epic in epics:
        if is_support_title(epic["summary"]):
            lead = match_lead(epic["assignee"])
            if lead:
                excluded_support.append({**epic, "lead": lead})
            continue
        lead = match_lead(epic["assignee"])
        if not lead:
            continue
        done, open_c, total = epic_progress(epic["key"])
        by_lead[lead].append(
            {
                **epic,
                "children_done": done,
                "children_open": open_c,
                "children_total": total,
                "progress_pct": pct(done, total),
            }
        )

    rollup: dict[str, dict] = {}
    for lead, rows in by_lead.items():
        t_done = sum(r["children_done"] for r in rows)
        t_total = sum(r["children_total"] for r in rows)
        rollup[lead] = {
            "epic_count": len(rows),
            "children_done": t_done,
            "children_open": t_total - t_done,
            "children_total": t_total,
            "weighted_progress_pct": pct(t_done, t_total),
        }

    return {
        "leads": by_lead,
        "rollup": rollup,
        "excluded_support_count": len(excluded_support),
        "excluded_support_epics": excluded_support,
        "generated_from_jql": epic_jql,
    }


def main() -> None:
    report = build_report()
    out_path = Path(__file__).resolve().parent.parent / "reports"
    out_path.mkdir(parents=True, exist_ok=True)
    dest = out_path / "epic_progress.json"
    dest.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()