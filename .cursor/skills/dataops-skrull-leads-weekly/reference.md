# DataOps SKRULL leads weekly — reference

## Jira

| Setting | Value |
|---------|--------|
| Site | `https://deept.atlassian.net` |
| Project | `SKRULL` |
| Board | [489](https://deept.atlassian.net/jira/software/c/projects/SKRULL/boards/489) |
| MCP | `user-jira-server` |
| Browse URL | `https://deept.atlassian.net/browse/{KEY}` |
| Affects versions | Jira field `versions` (Affects Version / `affectedVersion` in JQL) |

## People in scope (Epic assignee)

| Lead (message) | Jira `assignee.displayName` | Section order |
|----------------|-----------------------------|---------------|
| Praveen Alur | `Praveen Alur` | 1 |
| Deepthi Konda | `Deepthi Konda Konda` (also `Deepthi Konda`) | 2 |
| Pawan Bhagwan | `Pawan Bhagwan` | 3 — **omit entire section** if no non-support Epics |
| Praveen Sadineni | `Praveen Sadineni` | 4 — omit if no non-support Epics |
| Fernando Rivero | `Fernando Rivero` | **Last** (after DataOps leads) |

Roll-up assignee search:

```jql
project = SKRULL AND issuetype = Epic
AND status not in (Done, Closed, Resolved, Cancelled)
AND assignee in ("Praveen Alur", "Deepthi Konda Konda", "Pawan Bhagwan", "Praveen Sadineni", "Fernando Rivero")
```

## Support exclusion

Drop an Epic (and do not query its children) when the Epic **summary** matches `(?i)support`.

Do **not** print footnotes listing excluded Epics in the weekly message.

## Quarter column

- Read **Affects Version** from the Epic (`versions` / `affectedVersion`).
- Prefer the value matching `SKRULL.{FY}.Q{n}` (e.g. `SKRULL.2027.Q1`).
- If multiple quarter versions, use the one that sorts **earliest** in the quarter sort below.
- If none set, show **—** (sort after `SKRULL.2027.Q4`, before older FY-only names unless they match `SKRULL.YYYY.Qn`).

**Current quarter (for sort anchor):** compute with `jira-skrull-tickets` → `fiscal_quarter_affects_version()` (calendar-driven).

**Row sort within each lead:** ascending quarter from **current Q** forward (`Q1 → Q2 → Q3 → Q4` for the active FY), then older `SKRULL.*.Q*` versions, then **—**.

Implement quarter ordering with a tuple `(fy, q_index)`; map unset to `(9999, 9)`.

When MCP omits `versions` on search, resolve via JQL:

```jql
key = {EPIC_KEY} AND affectedVersion = "SKRULL.2027.Q1"
```

(paginate `SKRULL.2027.Q1` … `SKRULL.2027.Q4`, then other `SKRULL.*` affects names from `jira_get_project_versions`.)

## Progress math

**Population (children):** `Story` and `Task` linked via `"Epic Link" = {EPIC}` OR `parent = {EPIC}` (all statuses).

**Terminal (done):** `Done`, `Closed`, `Resolved`, `Cancelled`.

**Epic progress %:** `round(100 * done_children / total_children)`. If `total_children = 0`, show **`⚠️ No stories linked`** in the Progress column (do not show `—` alone).

**Lead rollup %:** weighted by child count across that lead’s non-support Epics (`sum(done) / sum(total)`). If `sum(total) = 0`, show **`0% (0/0 stories)`** (same format as other leads).

Use `max_results: 0` on MCP `jira_search_issues` and read **`total`** for counts.

## Epics with no stories

Show only in the table Progress column as **`⚠️ No stories linked`**. Do **not** add a separate Flags section.

## Parent “initiative” Epics (optional)

Unassigned umbrella Epics such as `DataOps: Run and Operate` are out of scope unless the user sets `include_initiatives: true`.

## Teams posting

1. Read `teams-cli` skill.
2. **Default chat** (post on every invoke unless user says otherwise):

   | | |
   |---|---|
   | **Name** | DataOps Roadmap weekly meeting |
   | **`teams_chat_id`** | `19:meeting_OTdhMzY4MWItNzk1Yi00Y2M4LWE3YTEtMTUxOWQwNjVjMDY5@thread.v2` |
   | **URL** | https://teams.microsoft.com/l/chat/19%3Ameeting_OTdhMzY4MWItNzk1Yi00Y2M4LWE3YTEtMTUxOWQwNjVjMDY5%40thread.v2/conversations?context=%7B%22contextType%22%3A%22chat%22%7D |

3. **Preview override:** `48:notes` when the user says *preview only*, *draft*, *notes*, or *don’t post* to the meeting chat.
4. **HTML formatting (canonical)** — Teams strips CSS `style=`:

   - `border="1" cellpadding="2" cellspacing="0" width="100%"`
   - Header `bgcolor="#D9E2F3"` + `<b>` labels (not dark bg)
   - Leader `bgcolor="#C5D9F1"` + `<b>` rollup line, `colspan="4"`
   - Data bands `#FFFFFF` / `#EEF3FA`
   - Between leads: `<tr bgcolor="#000000"><td colspan="4" height="5"></td></tr>` (no nested table / `<hr>`)
   - One outer `<table>`; epic links to `https://deept.atlassian.net/browse/{KEY}`
   - Production post: no *draft for review* line; include that line only for `48:notes`

5. **Send:** `teams --agent message send --chat-id {id} --content-type html --content {body}` — on Windows, pipe body through Python `subprocess` (see `SKILL.md`).
6. Do **not** attach HTML files unless the user explicitly asks.
7. If the user names a different team/channel/meeting, resolve `chat-id` and post there instead of the default.