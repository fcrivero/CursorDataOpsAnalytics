"""ADINC RCA chase helpers — Teams thread → Jira Notes → draft message.

RCA rule for this workflow is stricter than jira-adinc-audit: URL-only Notes do NOT qualify.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# Reuse fleet heuristics from incident insights when available.
_SKILL_ROOT = Path(__file__).resolve().parents[2]
_FLEET_SCRIPT = (
    _SKILL_ROOT / "adinc-incident-insights-html" / "scripts" / "adinc_report_fleet.py"
)
if _FLEET_SCRIPT.is_file():
    sys.path.insert(0, str(_FLEET_SCRIPT.parent))
    from adinc_report_fleet import resolve_report_fleet  # type: ignore
else:

    def resolve_report_fleet(*, pipeline: str, source_system: str, summary: str, dag: str | None = None):
        return "Unspecified", pipeline or "NA"


_URL_RE = re.compile(r"https?://[^\s\]|]+", re.IGNORECASE)
_SMART_LINK_RE = re.compile(r"\[[^\]]+\|[^\]]+\|smart-link\]", re.IGNORECASE)
_ADINC_KEY_RE = re.compile(r"\bADINC-\d+\b", re.IGNORECASE)
_TITLE_BRACKETS = re.compile(r"^\[AP\]\[([^\]]+)\]", re.IGNORECASE)

INCIDENT_HISTORY_URL = (
    "https://disney-enterprise.atlassian.net/wiki/spaces/ADSO/pages/"
    "192843672/Incident+History"
)

DEV_TEAM_LEADS: dict[str, list[str]] = {
    "ODS": ["Neal.Zhang@disney.com"],
    "ADM": ["Pratik.Prajapati@disney.com"],
    "BI Addressable": ["ARIF.N.SHARAFAT@disney.com"],
    "BI Linear": ["Sharad.Shrivastav@disney.com", "Shamit.Jain@disney.com"],
    "Unidentified": ["fernando.c.rivero@disney.com"],
}

# When Confluence has RCA but Jira General → Notes does not — DataOps sync audience.
DATAOPS_JIRA_NOTES_SYNC: list[tuple[str, str]] = [
    ("Amrita TE", "amrita.te.-nd@disney.com"),
    ("Dawid Godzic", "Dawid.Godzic.-ND@disney.com"),
    ("Fernando C Rivero", "fernando.c.rivero@disney.com"),
]

_RCA_SECTION_RE = re.compile(
    r"Root\s+Cause\s+Analysis\s+Summary</h2>\s*(.*?)(?=<h2>|$)",
    re.IGNORECASE | re.DOTALL,
)

DESC_FIELD_RE = re.compile(
    r"^(PIPELINE|SOURCE_SYSTEM|DAG)\s*:\s*(.*)$",
    re.IGNORECASE | re.MULTILINE,
)

_INVALID_ASSIGNEE = frozenset({"", "unassigned", "none", "unknown"})


def extract_adinc_keys_from_text(text: str) -> list[str]:
    if not text:
        return []
    keys = {m.group(0).upper() for m in _ADINC_KEY_RE.finditer(text)}
    return sorted(keys, key=lambda k: int(k.split("-")[1]))


def parse_description_fields(description: str | None) -> dict[str, str]:
    out: dict[str, str] = {}
    if not description:
        return out
    for m in DESC_FIELD_RE.finditer(description):
        out[m.group(1).upper()] = (m.group(2) or "").strip()
    return out


def notes_plain(body) -> str:
    """Minimal ADF/plain extraction when MCP does not populate `notes`."""
    if body is None:
        return ""
    if isinstance(body, str):
        return body.strip()
    if isinstance(body, dict):

        def walk(node) -> str:
            if node.get("type") == "text":
                return str(node.get("text", ""))
            return "".join(walk(c) for c in node.get("content") or [] if c)

        return walk(body).strip()
    return str(body).strip()


def is_rca_needing_chase(notes: str | None) -> tuple[bool, str]:
    """True when General → Notes lacks substantive RCA text (URL-only fails)."""
    if notes is None or not str(notes).strip():
        return True, "Notes empty"
    s = str(notes).strip()
    u = s.upper()
    if u in ("#N/A", "N/A", "NA"):
        return True, "Placeholder (#N/A)"
    if u in ("RCA:", "RCA"):
        return True, "Label only"

    body = re.sub(r"^RCA\s*:\s*", "", s, flags=re.IGNORECASE).strip()
    if not body or body.upper() in ("#N/A", "N/A", "NA"):
        return True, "Label only"

    without_links = _URL_RE.sub(" ", body)
    without_links = _SMART_LINK_RE.sub(" ", without_links)
    without_links = re.sub(r"\s+", " ", without_links).strip()

    if len(without_links) >= 10:
        return False, "Substantive RCA text present"

    if _URL_RE.search(body) or _SMART_LINK_RE.search(body):
        return True, "URL only (no substantive RCA text)"

    if len(body) < 10:
        return True, "Too short for RCA"

    return True, "Missing substantive RCA"


def resolve_dev_fleet_rollup(summary: str, description: str | None = None) -> str:
    """Map ADINC to ADM | ODS | BI Linear | BI Addressable | Unidentified."""
    title = (summary or "").strip()
    fields = parse_description_fields(description)
    pipeline = fields.get("PIPELINE", "")
    source_system = fields.get("SOURCE_SYSTEM", "")
    dag = fields.get("DAG", "")

    m = _TITLE_BRACKETS.match(title)
    if m:
        team = m.group(1).strip().upper()
        if team == "ODS":
            return "ODS"
        if team == "ADM":
            return "ADM"
        if team == "LINEAR":
            return "BI Linear"

    report_fleet, _ = resolve_report_fleet(
        pipeline=pipeline,
        source_system=source_system,
        summary=title,
        dag=dag if dag and dag.upper() not in {"NA", "N/A"} else None,
    )
    if report_fleet in ("BI Linear", "BI Addressable"):
        return report_fleet

    blob = f"{title} {pipeline} {source_system}".upper()
    if "ADM -" in blob or "[ADM]" in title.upper():
        return "ADM"
    if "ODS -" in blob or "ODS " in blob or "[ODS]" in title.upper():
        return "ODS"

    if report_fleet.startswith("ADM"):
        return "ADM"
    if report_fleet.startswith("ODS"):
        return "ODS"

    return "Unidentified"


def dev_team_lead_emails(fleet_rollup: str) -> list[str]:
    return list(DEV_TEAM_LEADS.get(fleet_rollup, DEV_TEAM_LEADS["Unidentified"]))


def strip_html_to_text(html: str | None) -> str:
    if not html:
        return ""
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"&mdash;|&amp;|&quot;|&#39;", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def extract_confluence_rca_section(storage_html: str | None) -> str:
    """Text under ADSO Incident History heading Root Cause Analysis Summary."""
    if not storage_html:
        return ""
    m = _RCA_SECTION_RE.search(storage_html)
    if not m:
        return ""
    return strip_html_to_text(m.group(1))


def confluence_has_substantive_rca(storage_html: str | None) -> bool:
    section = extract_confluence_rca_section(storage_html)
    if not section:
        return False
    needs, _ = is_rca_needing_chase(section)
    return not needs


def resolve_chase_kind(
    *,
    jira_notes: str | None,
    confluence_storage_html: str | None,
    confluence_page_url: str | None,
) -> str:
    """
    Return chase path:
    - ``none`` — Jira Notes already have substantive RCA
    - ``dataops_jira_sync`` — Confluence page has RCA; Jira Notes do not
    - ``dev_chase`` — ask assignee/reporter/dev leads (no Confluence RCA, or no page)
    """
    jira_needs, _ = is_rca_needing_chase(jira_notes)
    if not jira_needs:
        return "none"
    if (
        confluence_page_url
        and confluence_storage_html
        and confluence_has_substantive_rca(confluence_storage_html)
    ):
        return "dataops_jira_sync"
    return "dev_chase"


def _norm_email(email: str | None) -> str:
    return (email or "").strip().lower()


def _display_label(display: str | None, email: str | None) -> str:
    d = (display or "").strip()
    if d and d.lower() not in _INVALID_ASSIGNEE:
        return d
    if email:
        return _name_from_email(email)
    return ""


def _name_from_email(email: str) -> str:
    local = email.split("@", 1)[0]
    parts = re.split(r"[._-]+", local)
    return " ".join(p.capitalize() for p in parts if p)


def _person_present(display: str | None, email: str | None) -> bool:
    d = (display or "").strip().lower()
    if d and d not in _INVALID_ASSIGNEE:
        return True
    return bool(_norm_email(email))


def _dedupe_people(people: list[dict[str, str]]) -> list[dict[str, str]]:
    seen: set[str] = set()
    out: list[dict[str, str]] = []
    for p in people:
        key = _norm_email(p.get("email")) or (p.get("display") or "").strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(p)
    return out


def resolve_message_audience(
    *,
    assignee_display: str | None,
    assignee_email: str | None,
    reporter_display: str | None,
    reporter_email: str | None,
    fleet_rollup: str,
) -> tuple[list[str], list[str]]:
    """
    Return (hello_names, cc_lead_emails).

    Rules:
    - No assignee → greet reporter only.
    - No reporter → greet assignee only.
    - Neither → greet Development Team Leads (no CC line).
    - CC dev leads not already in the Hello line (same email once).
    """
    people: list[dict[str, str]] = []
    if _person_present(assignee_display, assignee_email):
        people.append(
            {
                "display": _display_label(assignee_display, assignee_email),
                "email": _norm_email(assignee_email),
            }
        )
    if _person_present(reporter_display, reporter_email):
        people.append(
            {
                "display": _display_label(reporter_display, reporter_email),
                "email": _norm_email(reporter_email),
            }
        )
    people = _dedupe_people(people)

    hello = [p["display"] for p in people if p["display"]]
    addressed_emails = {p["email"] for p in people if p["email"]}

    if not hello:
        hello = [_name_from_email(e) for e in dev_team_lead_emails(fleet_rollup)]
        return hello, []

    cc = [
        e
        for e in dev_team_lead_emails(fleet_rollup)
        if _norm_email(e) not in addressed_emails
    ]
    return hello, cc


def build_jira_notes_sync_message(
    *,
    confluence_page_url: str,
    html: bool = True,
) -> str:
    """RCA on Confluence; Jira General → Notes missing — message DataOps owners."""
    names = [name for name, _ in DATAOPS_JIRA_NOTES_SYNC]
    greeting = ", ".join(names)

    if html:
        return "\n".join(
            [
                f"<p>Hello {greeting},</p>",
                "",
                "<p>RCA for the above ticket is on the "
                f'<a href="{confluence_page_url}">Incident History Confluence</a> '
                "page, but the Jira ticket <strong>General → Notes</strong> field "
                "does not have it. Please look into it.</p>",
            ]
        ).strip()

    return "\n".join(
        [
            f"Hello {greeting},",
            "",
            "RCA for the above ticket is on the Incident History Confluence page, "
            "but the Jira ticket General → Notes field does not have it. Please look into it.",
            f"Incident History Confluence: {confluence_page_url}",
        ]
    )


def build_chase_message(
    *,
    assignee_display: str | None,
    assignee_email: str | None,
    reporter_display: str | None,
    reporter_email: str | None,
    fleet_rollup: str,
    confluence_page_url: str | None = None,
    html: bool = True,
) -> str:
    """
    Draft RCA chase reply for the input MS Teams thread.

    Do not repeat ticket key/title/Jira URL — the thread already has context.
    Search Incident History under INCIDENT_HISTORY_URL before calling; pass
    confluence_page_url when a page exists for the ADINC key.
    """
    hello_names, cc_leads = resolve_message_audience(
        assignee_display=assignee_display,
        assignee_email=assignee_email,
        reporter_display=reporter_display,
        reporter_email=reporter_email,
        fleet_rollup=fleet_rollup,
    )
    greeting = ", ".join(hello_names)

    if confluence_page_url:
        link = confluence_page_url
        if html:
            body = (
                f"<p>Please provide root-cause analysis for the above ticket in "
                f'<a href="{link}">Incident History Confluence</a>.</p>'
            )
        else:
            body = (
                "Please provide root-cause analysis for the above ticket in "
                f"Incident History Confluence ({link})."
            )
    else:
        if html:
            body = (
                "<p>Please add substantive RCA in Jira <strong>General → Notes</strong> "
                "for this ticket (a URL alone is not sufficient).</p>"
            )
        else:
            body = (
                "Please add substantive RCA in Jira General → Notes for this ticket "
                "(a URL alone is not sufficient)."
            )

    if html:
        parts = [f"<p>Hello {greeting},</p>", "", body]
        if cc_leads:
            parts.append(
                f"<p>CC Development Team Lead(s): {', '.join(cc_leads)}</p>"
            )
        return "\n".join(parts).strip()

    lines = [f"Hello {greeting},", "", body.strip()]
    if cc_leads:
        lines.extend(["", f"CC Development Team Lead(s): {', '.join(cc_leads)}"])
    return "\n".join(lines)


if __name__ == "__main__":
    import json

    if len(sys.argv) < 2:
        print("Usage: adinc_rca_chase.py notes-check '<notes text>'")
        print("       adinc_rca_chase.py fleet '<summary>' ['<description>']")
        print("       adinc_rca_chase.py conf-rca-check '<storage html file>'")
        sys.exit(2)
    cmd = sys.argv[1]
    if cmd == "notes-check":
        need, reason = is_rca_needing_chase(sys.argv[2] if len(sys.argv) > 2 else "")
        print(json.dumps({"needs_chase": need, "reason": reason}))
    elif cmd == "fleet":
        summary = sys.argv[2] if len(sys.argv) > 2 else ""
        desc = sys.argv[3] if len(sys.argv) > 3 else ""
        fleet = resolve_dev_fleet_rollup(summary, desc)
        print(json.dumps({"fleet": fleet, "cc": dev_team_lead_emails(fleet)}))
    elif cmd == "conf-rca-check":
        path = sys.argv[2] if len(sys.argv) > 2 else ""
        html = Path(path).read_text(encoding="utf-8") if path else ""
        print(
            json.dumps(
                {
                    "has_rca": confluence_has_substantive_rca(html),
                    "section_chars": len(extract_confluence_rca_section(html)),
                }
            )
        )
    else:
        sys.exit(2)