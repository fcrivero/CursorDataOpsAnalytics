"""Apply Nov 2026 ADINC doc patches to Confluence storage HTML (stdout)."""
from __future__ import annotations

import sys

MISSED_SLA_BLOCK = (
    '<h3 local-id="3_1_missed_sla">3.1 MISSED_SLA and Jira Priority</h3>'
    '<p local-id="3_1_missed_sla_p"><code>MISSED_SLA</code> in the ADINC Description '
    '(<code>Y</code> / <code>N</code>) records whether a <strong>pipeline or data SLA</strong> '
    'was missed. It <strong>does not</strong> automatically set or audit Jira <strong>Priority</strong>. '
    'Assign <strong>P1&ndash;P5</strong> using Section 2 business criteria. DataOps does '
    '<strong>not</strong> treat <code>MISSED_SLA=Y</code> as requiring P1.</p>'
)

MARKER_PRIORITY = '<h2 local-id="0b9de266b407">4. References</h2>'

DBX_MANDATORY_LI = (
    '<li local-id="mandatory-metrics-nov2026">'
    '<p local-id="mandatory-metrics-text"><strong>Mandatory:</strong> Every ADINC ticket must '
    'populate all four <code>*_TIME</code> keys in the Description (any position). Missing '
    'timestamps fail DataOps audit and DBX ingestion — not optional pending backfill.</p></li>'
)

MARKER_DBX_SCOPE = (
    '<li local-id="dfdb98260384"><p local-id="a6e12c88e050">'
    'Standard follows TechOps practice ahead of broader ServiceNow adoption.</p></li>'
)

OLD_BACKFILL = (
    '<strong>Backfill:</strong> Dev/support leads back-populate historical ADINC tickets '
    'using this standard once documented (Chris Shields, squad leads).'
)
NEW_BACKFILL = (
    '<strong>Backfill (required):</strong> All ADINC tickets must include all four timestamp '
    'lines; squad leads own historical backfill in parallel with '
    '<ac:link><ri:page ri:content-title="ADINC Incident Priority Framework (P1–P5)" '
    'ri:version-at-save="5" /><ac:link-body>priority backfill</ac:link-body></ac:link>.'
)

DBX_MANDATORY_53 = (
    '<li local-id="mandatory-53-nov2026"><p local-id="mandatory-53-text">'
    '<strong>Required on every ticket:</strong> All four keys must be present before the '
    'ticket is metrics-complete; partial backfill fails Date/Time Verification.</p></li>'
)

MARKER_53_END = (
    '<li local-id="e72c04c33240"><p local-id="83c1c0188aea"><strong>Updates:</strong>'
)


def patch_priority(body: str) -> str:
    if "3.1 MISSED_SLA and Jira Priority" in body:
        return body
    if MARKER_PRIORITY not in body:
        raise SystemExit("priority page marker not found")
    return body.replace(MARKER_PRIORITY, MISSED_SLA_BLOCK + MARKER_PRIORITY, 1)


def patch_dbx(body: str) -> str:
    out = body
    if "mandatory-metrics-nov2026" not in out and MARKER_DBX_SCOPE in out:
        out = out.replace(MARKER_DBX_SCOPE, DBX_MANDATORY_LI + MARKER_DBX_SCOPE, 1)
    if OLD_BACKFILL in out:
        out = out.replace(OLD_BACKFILL, NEW_BACKFILL, 1)
    if "mandatory-53-nov2026" not in out and MARKER_53_END in out:
        out = out.replace(MARKER_53_END, DBX_MANDATORY_53 + MARKER_53_END, 1)
    return out


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit("usage: patch_confluence_storage.py priority|dbx < storage.html > out.html")
    mode = sys.argv[1]
    body = sys.stdin.read()
    if mode == "priority":
        sys.stdout.write(patch_priority(body))
    elif mode == "dbx":
        sys.stdout.write(patch_dbx(body))
    else:
        raise SystemExit(f"unknown mode {mode}")


if __name__ == "__main__":
    main()