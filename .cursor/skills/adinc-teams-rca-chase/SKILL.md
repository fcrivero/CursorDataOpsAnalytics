---
name: adinc-teams-rca-chase
description: >-
  Reads a Microsoft Teams thread, finds ADINC ticket key(s), loads Jira General →
  Notes (customfield_10253), searches Incident History Confluence, and posts an
  RCA chase reply on the same thread by default when Notes lack substantive text
  (URL-only does not count). Addresses assignee/reporter per audience rules and
  CCs Development Team Leads by fleet. Preview in chat only when user says draft
  or do not post. Use for Teams thread URLs or ADINC RCA chase from Teams.
---

# ADINC Teams RCA chase

Read a **Teams thread** and linked **ADINC**, then **post** an RCA chase reply on that thread (**default**). Preview in chat only when the user says draft / preview / do not post.

## Prerequisites

| Tool | Use |
|------|-----|
| `teams-cli` | Read thread (`message list --from-url` or `--chat-id`) |
| `user-jira-server` | `jira_get_issue` — never Comments for RCA |
| [reference.md](reference.md) | Dev lead CC table, RCA rules, fleet mapping |
| [adinc-jira-notes.md](../adinc-jira-notes.md) | Notes field `customfield_10253` |
| `~/.cursor/rules/dev-team-leads.mdc` | Canonical Development Team Lead emails |

**RCA validation for this skill:** stricter than `jira-adinc-audit` — **URL-only Notes are not valid RCA.** Run `python scripts/adinc_rca_chase.py notes-check '<notes>'` or use `is_rca_needing_chase()` in [scripts/adinc_rca_chase.py](scripts/adinc_rca_chase.py).

## Workflow

### 1 — Load Teams thread

1. If the user pasted a **Teams message or thread URL**, run:
   ```bash
   teams --agent message list --from-url "<url>" --limit 50
   ```
2. Otherwise use `--chat-id` (and `--since` if needed) from the user.
3. Concatenate message bodies (newest context last) for ADINC discovery.

**Default:** post a **channel reply** on the input thread (step 6). **Preview only** when the user says draft / preview / do not post.

### 2 — Identify ADINC

1. Extract keys with `ADINC-\d+` and `deept.atlassian.net/browse/ADINC-\d+`.
2. **One key:** continue.
3. **Multiple keys:** show the list; chase the user-named key or the most recently mentioned in the thread.
4. **None:** stop and ask for `ADINC-###` or a Jira URL.

### 3 — Load Jira ticket

`jira_get_issue` with fields:

`summary,status,assignee,reporter,description,customfield_10253`

Resolve Notes text per [adinc-jira-notes.md](../adinc-jira-notes.md) (`notes` key, then `customfield_10253`, ADF → plain).

Extract assignee and reporter **display names** and **email** when the MCP returns them.

### 4 — Confluence Incident History lookup and read

Search under [Incident History](https://disney-enterprise.atlassian.net/wiki/spaces/ADSO/pages/192843672/Incident+History) (`page_id` **192843672**):

```text
space = ADSO AND type = page AND ancestor = 192843672 AND title ~ "ADINC-###"
```

If a page is found, `confluence_get_page` with `expand=body.storage` and evaluate **Root Cause Analysis Summary** via `confluence_has_substantive_rca()` in [scripts/adinc_rca_chase.py](scripts/adinc_rca_chase.py) (same substance rules as Jira Notes; URL-only fails).

### 5 — Route message (`resolve_chase_kind`)

| Jira Notes | Confluence RCA section | Action |
|------------|------------------------|--------|
| Substantive RCA | (any) | **`none`** — do not post |
| Missing / URL-only | **Substantive RCA on page** | **`dataops_jira_sync`** → step 6a |
| Missing / URL-only | No page or empty RCA section | **`dev_chase`** → step 6b |

### 6a — DataOps Jira sync message (Confluence has RCA, Notes do not)

**Hello:** `Amrita TE, Dawid Godzic, Fernando C Rivero` (fixed list — see [reference.md](reference.md)).

**Body:** RCA is on the [Incident History Confluence](page URL) page, but Jira **General → Notes** does not have it — please look into it.

Build: `build_jira_notes_sync_message(confluence_page_url=..., html=True)`.

**Do not** use the dev assignee/reporter chase for this branch.

### 6b — Dev RCA chase (no substantive Confluence RCA)

1. `fleet = resolve_dev_fleet_rollup(summary, description)`.
2. `build_chase_message(...)` with audience rules below.

**Audience rules (mandatory):**

| Assignee | Reporter | Hello line | CC dev leads |
|----------|----------|------------|--------------|
| Yes | Yes | `Hello {Assignee}, {Reporter}` | Fleet lead email(s) **except** anyone already in Hello |
| Yes | No | `Hello {Assignee}` | Fleet leads not already addressed |
| No | Yes | `Hello {Reporter}` | Fleet leads not already addressed |
| No | No | `Hello {Team Lead names}` | **Omit CC line** (leads are the primary audience) |

**Dedup:** Same person as assignee, reporter, or dev lead appears **once** (typically in Hello; drop from CC).

**Body:**

| Confluence page exists? | Message |
|-------------------------|---------|
| **Yes** (but RCA section empty) | Ask for RCA in **Incident History Confluence** (hyperlink to page) |
| **No** | Ask for substantive RCA in **Jira General → Notes** (URL alone not sufficient) |

### 7 — Post reply to the input Teams thread (default)

**Default deliverable:** reply on the **same MS Teams thread** the user gave (preview in chat only when they say draft / do not post).

1. Use HTML from step **6a** or **6b**.
2. **Do not** repeat ticket key, title, or Jira URL — the thread already has context.
3. **Do not** append status or Notes-audit footers.

```bash
teams --agent channel reply \
  --team-id 3d4f02b8-61b5-4761-8e3e-38a44e26ffba \
  --channel-id "19:d71ee7efdb43430490dccbd12e80abf7@thread.tacv2" \
  --message-id <threadRootId / parentMessageId> \
  --content-type html \
  --content "<html from build_chase_message>"
```

Also show the same HTML (or readable plain) in chat when the user asks to see output.

### 8 — Optional personal chat preview

If the user says **personal chat**, post the draft to chat `48:notes` per `teams-routing.md` (HTML optional).

## Guardrails

- **Read-only Jira** unless the user asks to update Notes.
- Do not use Jira **Comments** as RCA.
- Do not substitute `@dataops-leads` for **Development Team Leads** on this workflow.
- Do not chase when substantive RCA text is already in Notes.

## Related skills

| Skill | Relationship |
|-------|----------------|
| `jira-adinc-audit` | Shares Notes field; audit may treat Confluence URL as valid — **this skill does not** |
| `jira-adinc-tickets` | ADINC field templates |
| `dataops-pd-incident-analysis` | PD/on-call handoff; different audience than dev lead RCA chase |

## Examples

See [examples.md](examples.md).