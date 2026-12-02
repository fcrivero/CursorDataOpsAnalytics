---
name: dataops-skrull-leads-weekly
description: >-
  Builds a weekly DataOps Leads SKRULL progress message: open initiative Epics
  and linked Story/Task roll-up per lead (Praveen Alur, Deepthi Konda, Pawan
  Bhagwan, Praveen Sadineni, Fernando Rivero last), epic-level % complete,
  Quarter from Affects Version, excluding support Epics. Omits leads with no
  initiative Epics. Use for weekly SKRULL epic progress, DataOps leads status,
  or Teams preview. Always fetch live Jira first. By default posts HTML to the DataOps
  Roadmap weekly meeting chat unless the user names another destination or preview-only.
---

# DataOps SKRULL — weekly leads epic progress

Weekly **executive** SKRULL update: **Epic-level** progress only (no story/task lists).

Companion: `jira-skrull-audit`; `jira-skrull-tickets` (quarter naming).

## Configuration

| Setting | Value |
|---------|--------|
| Project | `SKRULL` |
| MCP | `user-jira-server` |
| Script | [scripts/epic_progress.py](scripts/epic_progress.py) |
| Reference | [reference.md](reference.md) |

## Skill inputs

| Input | Default | Notes |
|-------|---------|-------|
| `leads` | Five assignees | DataOps four + **Fernando Rivero last** — [reference.md](reference.md) |
| `exclude_support` | `true` | Epic summary `(?i)support` |
| `post_to_teams` | `true` | Set `false` or say *preview only* to skip send |
| `teams_chat_id` | `19:meeting_OTdhMzY4MWItNzk1Yi00Y2M4LWE3YTEtMTUxOWQwNjVjMDY5@thread.v2` | Override when user names another chat/channel |
| `include_initiatives` | `false` | Unassigned `DataOps:*` pillar Epics |

## Workflow

```
Weekly leads progress:
- [ ] Step 1 — Fetch live Jira
- [ ] Step 2 — Filter support; drop leads with zero initiative Epics
- [ ] Step 3 — Quarter, progress, rollups
- [ ] Step 4 — Render Teams HTML (no methodology/support footnotes)
- [ ] Step 5 — Post to default meeting chat (or user override / preview-only)
```

### Step 1 — Fetch

**Preferred:** `scripts/epic_progress.py` when Jira REST credentials are configured.

**MCP:** open Epics per [reference.md](reference.md) JQL. Per Epic, child counts via `max_results: 0` and Jira `total` (all children + done filter). Resolve **Affects Version** per [reference.md](reference.md).

Never reuse stale JSON for a user-facing message.

### Step 2 — Scope

1. Map Epic assignee → lead; **Fernando Rivero** section is always **after** the four DataOps leads.
2. Exclude support Epics (title); **no** message footnote about what was excluded.
3. **Omit a lead’s entire heading** when they have **no** non-support Epics (e.g. Pawan when only support Epics are open).

### Step 3 — Progress and sort

- Table columns: **Quarter | Epic | Status | Progress**
- Sort rows by quarter: **current fiscal quarter first**, then later quarters in FY order, then **—**.
- Rollup line per lead: weighted `sum(done)/sum(total)`; when `sum(total) = 0`, show **`0% (0/0 stories)`**.
- Progress cell: `**{pct}%** ({done}/{total})` or **`⚠️ No stories linked`**.

### Step 4 — Teams HTML body (required)

Build **one** HTML message (not Markdown tables — epic titles can contain `|`). Content rules match [reference.md](reference.md).

**Title block**

```html
<p><b>SKRULL — DataOps Leads weekly epic progress</b><br/>
Week of <b>{YYYY-MM-DD}</b> (PT)</p>
```

Omit *draft for review* on the default production post; add it only when sending to **`48:notes`** or when the user asks for a draft.

**Table — canonical formatting (do not change without user request)**

Teams 1:1 and meeting chats strip CSS `style=`. Use legacy HTML only:

| Element | Markup |
|---------|--------|
| Table | `border="1" cellpadding="2" cellspacing="0" width="100%"` |
| Column header | `tr bgcolor="#D9E2F3"` + `<th align="left"><b>Quarter|Epic|Status|Progress</b></th>` |
| Lead band | `tr bgcolor="#C5D9F1"` + `<td colspan="4"><b>{Lead} — rollup {pct}% ({done}/{total} stories)</b></td>` |
| Data rows | Alternate `bgcolor="#FFFFFF"` / `#EEF3FA` |
| Epic links | `<a href="https://deept.atlassian.net/browse/{KEY}">…</a>` |
| Lead separator | `<tr bgcolor="#000000"><td colspan="4" height="5"></td></tr>` between leads (not after last) |

Do **not** nest tables, `<hr>`, or dark header bars for separators. Do **not** attach HTML files unless the user asks.

Reference implementation: `%TEMP%\skrull-leads-weekly-draft.html` when regenerating in-session.

Do **not** include a separate “no linked stories” list, methodology legends, support exclusion counts, or excluded-Epic lists.

### Step 5 — Teams post (default on)

Read `teams-cli`.

**Default destination** — DataOps Roadmap weekly meeting chat:

| Field | Value |
|-------|--------|
| `teams_chat_id` | `19:meeting_OTdhMzY4MWItNzk1Yi00Y2M4LWE3YTEtMTUxOWQwNjVjMDY5@thread.v2` |
| Link | [Open in Teams](https://teams.microsoft.com/l/chat/19%3Ameeting_OTdhMzY4MWItNzk1Yi00Y2M4LWE3YTEtMTUxOWQwNjVjMDY5%40thread.v2/conversations?context=%7B%22contextType%22%3A%22chat%22%7D) |

**When to post**

| User intent | Action |
|-------------|--------|
| Normal invoke (`@dataops-skrull-leads-weekly`, weekly update, etc.) | Fetch Jira → build HTML → **send** to default `teams_chat_id` |
| *preview only*, *draft*, *notes*, *don’t post* | Build HTML → send to `48:notes` (or show in chat only) |
| Names another chat/channel/URL | Resolve `chat-id` → send there instead |
| *edits first* | Apply edits, then post per above |

On **Windows**, pass HTML via Python so `;` is not split by PowerShell:

```powershell
python -c "import subprocess, pathlib; c=pathlib.Path('draft.html').read_text(encoding='utf-8'); subprocess.run(['teams','--agent','message','send','--chat-id','19:meeting_OTdhMzY4MWItNzk1Yi00Y2M4LWE3YTEtMTUxOWQwNjVjMDY5@thread.v2','--content-type','html','--content',c], check=True)"
```

After send, confirm message id / channel in one line to the user.

## Example invocations

```text
@dataops-skrull-leads-weekly weekly epic progress for DataOps leads
@dataops-skrull-leads-weekly SKRULL leads update (preview only → 48:notes)
@dataops-skrull-leads-weekly post weekly progress
```

## Guardrails

- Live Jira every run.
- No per-ticket tables.
- No lead section when they have no initiative Epics.
- Fernando Rivero always last among assignees.
- Default Teams post goes to the Roadmap weekly meeting `teams_chat_id` unless the user overrides or requests preview-only.