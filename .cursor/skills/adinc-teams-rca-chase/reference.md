# ADINC Teams RCA chase — reference

## Development Team Leads (CC)

Authoritative copy: `~/.cursor/rules/dev-team-leads.mdc` and personal store `dev-team-leads.md`.

| Fleet rollup | CC emails |
|--------------|-----------|
| ODS | Neal.Zhang@disney.com |
| ADM | Pratik.Prajapati@disney.com |
| BI Addressable | ARIF.N.SHARAFAT@disney.com |
| BI Linear | Sharad.Shrivastav@disney.com, Shamit.Jain@disney.com |
| Unidentified / other | fernando.c.rivero@disney.com |

Update the rule file first; then sync `DEV_TEAM_LEADS` in `scripts/adinc_rca_chase.py` if emails change.

## RCA field

See [adinc-jira-notes.md](../adinc-jira-notes.md):

| Property | Value |
|----------|--------|
| UI | General → **Notes** |
| Field ID | `customfield_10253` |

**This skill is stricter than `jira-adinc-audit` Check 4:** Confluence/wiki URLs alone **do not** satisfy RCA. The assignee must add **substantive root-cause text** (roughly ≥10 characters of explanation after stripping links).

| Needs chase | Examples |
|-------------|----------|
| Yes | Empty Notes; `#N/A`; `RCA:` only; `RCA: https://...` with no explanation |
| No | `RCA: Upstream delay; vendor restored file by 10:00 ET` |
| No | `RCA: Bad deploy — see https://...` (text + link) |

Implementation: `scripts/adinc_rca_chase.py` → `is_rca_needing_chase()`.

## Fleet rollup from ADINC title

Primary signal: Jira **Summary** (title) brackets, e.g. `[AP][ODS][METRICS]…`, `[AP][ADM][Segmentation]…`, `[AP][BI][DRR-DHXP]…`.

Fallback: description `PIPELINE:` / `SOURCE_SYSTEM:` / `DAG:` plus `resolve_report_fleet` (same rules as `adinc-incident-insights-html/scripts/adinc_report_fleet.py`).

Output labels used for CC: **ADM**, **ODS**, **BI Linear**, **BI Addressable**, **Unidentified**.

## Teams input

| Input | CLI |
|-------|-----|
| Thread / message URL | `teams --agent message list --from-url "<url>" --limit 50` |
| Chat or channel thread ID | `teams --agent message list --chat-id "<id>" --limit 50` |
| Reply in channel thread | `teams --agent channel reply --team-id … --channel-id … --message-id <root> --content "…"` |

ADINC key regex: `ADINC-\d+` and links containing `deept.atlassian.net/browse/ADINC-`.

If multiple keys appear in one thread, list them and ask which ticket to chase unless the user named one.

## Jira fields (read)

```
summary, status, assignee, reporter, description, customfield_10253
```

MCP: `user-jira-server` → `jira_get_issue`.

## Message audience (Hello vs CC)

Implemented in `resolve_message_audience()` / `build_chase_message()`.

1. **No assignee** → Hello **reporter** only.
2. **No reporter** → Hello **assignee** only.
3. **Neither** → Hello **Development Team Lead** name(s); **no CC line**.
4. **Dedup** by email: assignee, reporter, and dev leads each appear once (CC drops anyone already in Hello).
5. **Hello template:** `Hello <Assignee>, <Reporter>` (comma-separated; omit missing roles).

**Posted body** does not repeat ticket key/title/Jira URL (thread already has context). No status or Notes-audit footer.

## DataOps Jira ↔ Confluence sync audience

When **Confluence** has substantive **Root Cause Analysis Summary** but **Jira General → Notes** does not (`resolve_chase_kind` → `dataops_jira_sync`):

| Name | Email |
|------|--------|
| Amrita TE | `amrita.te.-nd@disney.com` |
| Dawid Godzic | `Dawid.Godzic.-ND@disney.com` |
| Fernando C Rivero | `fernando.c.rivero@disney.com` |

Message: RCA is on Incident History Confluence; Jira Notes missing — please look into it (`build_jira_notes_sync_message`).

## Dev chase (`dev_chase`)

- **Confluence page, empty RCA section:** ask dev audience to complete RCA on **Incident History Confluence** (page link).
- **No Confluence page:** ask for substantive RCA in **General → Notes** only.

## Confluence search (step 5b)

| Parameter | Value |
|-----------|--------|
| Root page id | `192843672` |
| CQL | `space = ADSO AND type = page AND ancestor = 192843672 AND title ~ "ADINC-###"` |

## Default deliverable — post to input thread

**Default:** `channel reply` on the **same** thread URL or IDs the user supplied (`--content-type html`).

**Preview only** when the user says draft / preview / do not post.

ADINC support channel (common input): team **Data Platform Enablement – Advertising Alliance**, channel `ap-dataenab-adinc-support`.

Team id (from flow doc): `3d4f02b8-61b5-4761-8e3e-38a44e26ffba`. Channel: `19:d71ee7efdb43430490dccbd12e80abf7@thread.tacv2`.