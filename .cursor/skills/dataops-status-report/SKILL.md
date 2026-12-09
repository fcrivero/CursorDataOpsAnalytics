---
name: dataops-status-report
description: >-
  Generates the Foundations Engineering weekly **Data Operations** narrative:
  **DataOps Wins** (executive synthesis), Work Accomplished and Work in Progress by workload
  area, **Incidents** ADINC table, and Incidents volume snapshot (ADINC count and
  high-severity PagerDuty pages for Foundations). Synthesizes SKRULL Jira Epics and child
  tickets, ADINC incidents, Cerebro-ingested DataOps meeting notes (SKRULL DSU,
  Standardization, ADINC dashboard, Incident Review, RCA), and squad GitHub delivery
  (merged PRs and in-flight PRs with no SKRULL ticket). Use when the user asks
  for DataOps weekly status, Data Operations section, Foundations weekly Data Ops
  summary, or the format in the Data Enablement thread reference message.
---

# Data Operations — Weekly Status (Foundations)

Produce the **Data Operations** subsection for the [Foundations Engineering - Weekly Status](https://teams.microsoft.com/l/channel/19%3Ade9c52b337d443f285a6a0d14ac03f53%40thread.tacv2/Foundations%20Engineering%20-%20Weekly%20Status?groupId=dbe9c893-2d06-4b1c-8179-47e659184434) rollup — same style as the **Data Operations** block in [this reference message](https://teams.microsoft.com/l/message/19:de9c52b337d443f285a6a0d14ac03f53@thread.tacv2/1794507388972).

**Not** a ticket-by-ticket SKRULL export. Lead with **DataOps Wins** (synthesis), then **executive narrative prose** by workload area, then a **structured Incidents table** with ADINC keys (only in that table).

Companion narratives: [analytics-status-report](../analytics-status-report/SKILL.md) (Analytics platform), [adia-status-report](../adia-status-report/SKILL.md) (ADIA ticket list).

## Configuration

| Setting | Value |
|---------|--------|
| Jira — delivery work | `SKRULL` on [deept.atlassian.net](https://deept.atlassian.net/) |
| Jira — incidents | `ADINC` (Notes = RCA → [adinc-jira-notes.md](../adinc-jira-notes.md)) |
| MCP | `user-jira-server` / `jira_search_issues`, `jira_get_issue`, `fields: "*all"` |
| PagerDuty MCP | `user-pagerduty-mcp-manual` / `browse_incidents` — default **High Urgency** `P7OFL7L` |
| Default SKRULL scope | **Whole project** (Data Ops squad); optional assignee filter from user |
| Cerebro MCP | `user-ads-cerebro-qa` (VPN); fetch via [cerebro-meeting-push-log.md](../cerebro-meeting-push-log.md) |
| Push log | `~/.cursor/skills/meeting-push-log.jsonl` — user-pushed `dataops` notes only |
| GitHub delivery | `github.twdcgrid.net` via `gh` — see [reference.md](reference.md) **GitHub delivery (Step 2e)** |
| Foundations post channel | [teams-posting.md](teams-posting.md) — 3-message thread (not adia ticket-list format) |
| Reference excerpt | Message `1794507463414` (reply under `1794507388972`) |

## Inputs

1. **Period** — date range or week ending today. Default: **current reporting week** (typically Wed–Tue or user dates). See [reference.md](reference.md).
2. **SKRULL scope** — default all SKRULL activity in period; user may restrict assignees or Epic labels.
3. **Deliverable** — **Data Operations section only** (paste into parent weekly doc) unless user asks to post.

## Workflow (strict order)

```
Step 0   Teams connectivity (read optional channel + optional post)
Step 1   Parse period → start_date, end_date, period_label
Step 2   Jira SKRULL — Epics + child rollups + ticket queries (synthesis)
Step 3   Jira ADINC — incidents for the reporting week → table rows
Step 3b  Operations snapshot — ADINC + PagerDuty counts (Foundations / Vijaya)
Step 2e  GitHub delivery — merged + open PRs (Data Ops repos; no SKRULL required)
Step 4   User-pushed Cerebro notes (meeting-push-log.jsonl → fetch each mn-*)
Step 5   Optional — Teams calendar cross-check only when log rows exist
Step 6   Synthesize narrative + Incidents table (Jira + minutes + GitHub delivery)
Step 6a  DataOps Wins — executive synthesis (mandatory for Foundations posts)
Step 7   WRITE FULL SECTION in chat
Step 8   AskQuestion — post or copy-only
Step 9   Post if confirmed (brief outcome only)
```

### Step 0 — Microsoft Teams

Same as [adia-status-report Step 0](../adia-status-report/SKILL.md): `teams --agent auth status`, refresh if needed.

### Steps 2–4 — Gather sources (run in parallel when possible)

**SKRULL (Step 2)** — Same **two-layer model** as [analytics-status-report](../analytics-status-report/SKILL.md): **Epics (strategic)** + **children (tactical)** + orphan tickets. See [reference.md](reference.md) **SKRULL Epic hierarchy**.

**2a — Epics in scope** (run in parallel):

1. **Active Epics** — open `issuetype = Epic` with activity in the reporting window or children in flight.
2. **Epics closed in period** — `statusCategory = Done` with resolution in range.
3. **Epics with child activity in period** — any Epic whose children were resolved, updated, or moved status in range (even if the Epic issue is unchanged).
4. **Minutes call-outs** — Epics named in SKRULL DSU / Standardization / ADINC dashboard notes.

For each Epic in scope: read `summary`, `description`, `status`, `labels`, `updated`.

**2b — Children per Epic** — For every Epic in scope:

```jql
project = SKRULL AND parent = {EPIC-KEY} AND issuetype != Epic ORDER BY status ASC, key ASC
```

On deept SKRULL, **`parent` is the authoritative Epic→child link** (verify `epic_link` only if `parent` returns empty). Paginate with `start_at`.

Classify each child into Accomplished / In Progress / Blocked using the same rules as ticket queries. Compute a short **initiative health** line per Epic (internal only — e.g. “FY26 Qlik observability: 2 children done this week; DR testing epic still open”).

**2c — Ticket queries** ( `issuetype != Epic` ), scoped per user or whole project:

```jql
project = SKRULL AND statusCategory = "In Progress" AND status != Blocked AND issuetype != Epic
```

```jql
project = SKRULL AND statusCategory = Done AND resolved >= "{start}" AND resolved <= "{end}" AND issuetype != Epic
```

```jql
project = SKRULL AND status = Blocked AND issuetype != Epic
```

Add optional `AND assignee in (...)` when user narrows scope.

**2d — Rollup into workload buckets** — Map Epic-led and orphan items into **Linear Workloads**, **Addressable Workloads**, **Linear Cloud**, **Other** using Epic title, child summaries, labels, and minutes — see [reference.md](reference.md).

**2e — GitHub delivery (parallel with 2c when possible)** — Capture squad **code and playbook** work that may have **no SKRULL/ADINC ticket** (e.g. monthly Incident Insights HTML, skills sync). Full rules: [reference.md](reference.md) **GitHub delivery (Step 2e)**.

1. Set `GH_HOST=github.twdcgrid.net`; require `gh auth status` for that host.
2. For each repo in the default allowlist (and any user extensions), query **merged** PRs in the **accomplished** window and **open** PRs created or updated in the **full report** window.
3. Read `title`, `body` (first ~500 chars), and changed paths if needed — classify into workload rubrics using keyword map in reference (e.g. `adinc-incident-insights` → **Other / Incident insights**).
4. **Include without a Jira key** when the repo is allowlisted and classification matches Data Ops. A linked `SKRULL-` or `DATAINF-` in the PR is a bonus signal, not a gate.
5. Synthesize **outcome prose only** in Step 6 — **never** PR numbers, repo names, branch names, or “merged PR” in the Foundations HTML.

**Do not** output raw SKRULL lists or Epic keys in narrative sections. **Do** use **Epic summary text** to frame initiative bullets (e.g. under **Pipeline cost & performance optimization:** roll up children of *DataOps - Pipeline Cost & Performance Optimization*).

**Synthesis order (Step 6):** **DataOps Wins (6a)** → Epic-framed initiative bullets → rotation/orphan operational bullets → **operations snapshot (3b)** → ADINC table.

**ADINC (Step 3)** — Populate **Incidents** table from live Jira (same JQL as Step 3b ADINC scope).

```jql
project = ADINC AND (
  (cf[10489] >= "{start}" AND cf[10489] <= "{end}")
  OR (created >= "{start}" AND created <= "{end}" 23:59)
  OR (resolved >= "{start}" AND resolved <= "{end}")
)
ORDER BY key DESC
```

For each issue fetch: `summary`, `status`, `description`, `customfield_10253` (Notes / RCA), `customfield_10489` (Start DatePick), `resolved`, `created`.

Parse description lines `PIPELINE:` and `DAG:` for the **Pipeline and DAG** column. **Date** column: prefer **Start DatePick** (`YYYY-MM-DD`); else `created`.

**RCA column:** Compress Notes (`customfield_10253`) to 2–4 sentences covering cause, resolution, and business impact — match tone in the reference table. If Notes empty but status is Done, say `RCA pending in Notes` and flag for follow-up.

If no ADINC rows qualify, output the Incidents heading, operations snapshot with zero counts where applicable, then `NA` instead of the table (no empty table).

**Operations snapshot (Step 3b) — mandatory for Foundations** — [reference.md](reference.md) **Incidents — operations snapshot (Vijaya)**. Leadership (Vijaya Kumar Hosamani) expects **count metrics** in the **Incidents** section **before** the detail table, not buried in narrative alone.

1. Use the **same ADINC window** as Step 3. Compute from live results (do not hand-count table rows in prose without re-querying):
   - **ADINC in summary window** — total issues returned by Step 3 JQL.
   - **Resolved in window** / **still open** — `statusCategory` Done vs not Done within that set.
   - **Optional:** count with `MISSED_SLA: Y` in description or priority P1 when present (only if fields are populated; omit sub-line if zero or unknown).
2. **PagerDuty pages** — `browse_incidents` / `action: list`, `service_ids: ["P7OFL7L"]`, `since` / `until` = report window (UTC ISO). **Paginate** until not `truncated` — report **total high-urgency incidents** in the window.
   - **Open at cutover** — count with status `triggered` or `acknowledged` at query time (state briefly in one phrase).
   - **“Etc.” (recommended):** from PD titles in window, counts of **Fail**, **Long Run**, and **Not Running** (and other common monitor tokens when obvious); **Low urgency** count on `P3CUKVY` only when user asks for both/all urgencies (else omit Low line).
3. Render as **2–4 short HTML bullets** immediately under `<h2>Incidents</h2>`, then the table. Plain language with date span — **no** PD incident numbers, **no** service IDs in the published body.
4. **Distinction:** this snapshot is **weekly volume** for Foundations; **monthly Incident Insights HTML** stays under **Other / Incident insights** (Step 2e).

**Cerebro minutes — complement only (Step 4)** — After Steps 2–3 (Jira) complete, add color from **your** pushed notes via [cerebro-meeting-push-log.md](../cerebro-meeting-push-log.md). VPN required. **Jira/ADINC remain primary**; minutes refine wording and rotation windows where present.

1. `teams --agent user me` → current user email (default: **only notes this user pushed**).
2. Read `~/.cursor/skills/meeting-push-log.jsonl`; select rows where:
   - `squad` = **`dataops`**
   - `meeting_date` ∈ `[start_date, end_date]`
   - `pusher_email` matches the current user (unless user asks for all pushers)
3. For **each** `cerebro_id`, fetch full content via `search_knowledge` (query: `{cerebro_id} full meeting notes action items decisions`) or documented `run_platform_tool` meeting fetch — **no substitute for a missing row**.
4. **Do not** use broad `search_meetings` / fuzzy `search_knowledge` over the whole KB as a substitute when the log is empty — state *"No user-pushed DataOps meeting notes in period in meeting-push-log.jsonl"* and rely on Jira (+ optional Step 5 calendar tie-out).
5. **Step 5 (optional):** If log rows exist, `teams --agent meeting list` may confirm titles/dates only; it does not replace log + `mn-*` fetch.

**Minutes in synthesis:** Only content from fetched **user-pushed** `dataops` notes (plus Jira/ADINC). **Do not invent** meeting content.

### Step 6a — DataOps Wins (mandatory)

Place **immediately under** `<h1>Data Operations</h1>` and **before** `<h2>Work Accomplished</h2>`. Full rules and HTML shape: [reference.md](reference.md) **DataOps Wins**.

1. **One opening `<p>`** — compress **Step 3b** headline outcomes (ADINC total/resolved at cutover, high-urgency PagerDuty page total, open/ack at cutover) in plain language; **no** PD `#` or service IDs.
2. **`<ul>` with 3–5 `<li>` wins** — each starts with `<strong>{Theme}:</strong>`; outcome prose only.
3. **Source wins from** (priority order when picking themes):
   - **Step 2e** — merges, stakeholder handoffs, first deliveries (e.g. monthly **Incident Insights** HTML to leadership / named partner team); **no** repo or PR numbers in HTML.
   - **ADINC** — material hypercare or risk removed (themes only; **no** `ADINC-####` in Wins).
   - **SKRULL / minutes** — playbook, self-service tooling, cost/monitoring closures that leadership should notice.
4. **No repetition with Work Accomplished** — see [reference.md](reference.md) **Wins vs Work Accomplished**. Each **theme** (Insights handoff, playbook/ADSO, hypercare cluster, monitoring composite work, rotation week, etc.) gets **one primary home**. Wins = headline **why it mattered**; Accomplished = **operational ledger** (dates, rotations, rubric detail) **without repeating the same outcome sentence**.
5. **Stakeholder names** — OK when user, minutes, or delivery notes confirm (e.g. handoff to another team lead); omit if uncertain.
6. **Distinction:** weekly **ADINC/PagerDuty ops dashboard** work stays in **Addressable / Monitoring** in Accomplished; **monthly Incident Insights HTML** first delivery belongs in **Wins**; if also in Accomplished/WIP, only **in-flight follow-on** (charts, automation) — never the same “delivered v1 to {team}” line twice.
7. **Before finalizing HTML:** skim Wins bullets against each Accomplished rubric line; if two sentences would sound interchangeable to leadership, **shorten or drop** the Accomplished clause (keep SKRULL/rotation facts Wins did not cover).

### Step 6 — Synthesis rules

| Source | Maps to section |
|--------|-----------------|
| Steps 3b + 2e + ADINC themes + priority SKRULL/minutes | **DataOps Wins** (Step 6a) |
| Epic **done** in period or children resolved | **Work Accomplished** → initiative-led bullet in workload subsection |
| Epic **open** + children in progress | **Work in Progress** → initiative status + what moved |
| Epic **blocked** or majority of children blocked | WIP bullet with `(blocked)` |
| SKRULL resolved / in flight (orphan, no Epic) | Same buckets by theme |
| SKRULL `Blocked` | Work in Progress bullet ending with `(blocked)` — **no separate Blockers heading** |
| ADINC in range | **Incidents** operations snapshot (3b) + **Incidents** table |
| PagerDuty in window (3b) | **Incidents** operations snapshot only |
| Minutes | Color weekly support windows, on-call themes, standardization decisions; **minutes win** for nuance |
| GitHub delivery (Step 2e) | **Wins** for first delivery / stakeholder handoff / highest-leadership item (one bullet max per theme); **Work Accomplished** for operational detail only if not already the Wins headline; **WIP** for open follow-on; map rubric to **Other** or **Addressable / Monitoring** |
| User / shipped product correction | Overrides stale SKRULL summary or description text (e.g. metric renamed in dashboard but ticket title still wrong) |

**Writing style (mandatory):**

- **Synthesize from SKRULL + ADINC + user-pushed DataOps Cerebro notes** (push log) **+ GitHub delivery (Step 2e)** for the requested period. The Foundations reference thread is for **layout and rubric names**, not wording — **never** copy prior weekly posts (including Vijaya’s) sentence-for-sentence.
- Under each workload `<h3>`, use **HTML `<ul><li>` bullets** with **`<strong>{Rubric}:</strong>`** leaders (see [reference.md](reference.md)). No single-paragraph walls of text per subsection.
- Dense Foundation Engineering prose inside each bullet; semicolon-separated detail is fine.
- **No** `SKRULL-####` keys in Work Accomplished / Work in Progress (Epic **names** allowed).
- **ADINC-####** appears **only** in the Incidents table (and `Incident` column title text).
- Use **four workload subsections** under both Work Accomplished and Work in Progress: **Linear Workloads**, **Addressable Workloads**, **Linear Cloud**, **Other** — even when a subsection is `NA` or one short bullet (`<ul><li>NA</li></ul>`).
- Weekly support lines: include date span for the **prior** completed week in Accomplished and **current** week in Progress when minutes or squad convention use `MM/DD–MM/DD` windows (see reference).
- **Wins vs Accomplished:** Wins opening may cite **3b** totals once; **Incidents** still carries full **3b** bullets + table (that is not Wins duplication). Do **not** restate Wins themes verbatim under Work Accomplished rubrics.
- **Do not** include draft banners or **Sources used** in the Teams-published body (chat preview may include Sources used).

### Step 7 — Display in chat

Output the complete section using [reference.md](reference.md) template (HTML for Teams-ready copy). **Do** include **Step 6a DataOps Wins**, then workload rubric, then Step **3b** count bullets under **Incidents** (Foundations expectation). **Do not** append **Sources used** or draft banners to the published body.

When the user needs to see **what changed** vs a prior draft, add a short **readable** markdown block before the HTML: full sentence bullets for any narrative driven primarily by **Step 2e** (Incident insights, on-call playbook, triage automation). **Do not** truncate those bullets mid-sentence in code fences — show complete rubric lines. Chat may mention source counts when Cerebro is empty or data is thin.

### Step 8 — AskQuestion

- **Copy only** — section for pasting into Foundations report (Recommended)
- **Post to Foundations channel** — new thread per [teams-posting.md](teams-posting.md) (parent title + HTML reply + CC Vijaya)
- **Do not post**

### Step 9 — Posting (optional)

See [teams-posting.md](teams-posting.md): **3 messages** — root HTML parent (date + **Fleet:** Data Platform Enablement + **Squad:** DataOps), HTML report reply, then `CC: Hosamani, Vijaya Kumar`. Never a lone report `channel send` without the parent thread.

## Relationship to other skills

| Skill | Output |
|-------|--------|
| `dataops-status-report` | **DataOps Wins** + **Data Operations** narrative + **Incidents snapshot counts** + ADINC table |
| `analytics-status-report` | **Analytics platform** narrative |
| `jira-skrull-audit` | SKRULL hygiene audit (not weekly prose) |
| `jira-adinc-audit` | ADINC field/RCA audit |
| `meeting-notes-ingest` | Push Teams transcripts → Cerebro (upstream of Step 4) |
| Action items by attendee (not weekly status) | [cerebro-meeting-push-log.md](../cerebro-meeting-push-log.md) **Action items by attendee rollup** — not `meeting-action-items-report` |

## Anti-patterns

- **Recycling** last week’s Foundations Data Operations text instead of rebuilding from Jira/minutes.
- Ignoring **SKRULL Epics** and reporting only orphan tickets (loses strategic view).
- Querying `issuetype != Epic` but never fetching Epic parents or `parent =` children.
- **Sources used** or draft banners in the Teams/Foundations body.
- **Paragraph-only** workload subsections when rubric bullets are required.
- Ticket bullet list with SKRULL keys in narrative (wrong deliverable).
- Omitting Incidents table when ADINC tickets exist in-period.
- **Omitting Step 6a** DataOps Wins on Foundations posts.
- **Omitting Step 3b** operations snapshot (ADINC count + high-urgency PagerDuty pages) in Foundations posts.
- Table-only Incidents with **no** volume lines when leadership expects weekly metrics (Vijaya).
- Skipping Step 4 when `meeting-push-log.jsonl` has in-range `dataops` rows.
- Using fuzzy Cerebro search instead of push log + per-`mn-*` fetch (unless user widens scope).
- Fabricating RCA or accomplishments unsupported by Jira or minutes.
- Adding a **Blockers** `<h2>` (Data Operations embeds blocked work in WIP).
- Duplicating Analytics platform content (different skill).
- **Omitting Step 2e** when allowlisted repos have merged/open PRs in the report window (especially insights/skills with no SKRULL ticket).
- **Repeating Wins headlines** in Work Accomplished (same outcome, two sections) — e.g. full playbook + ADSO paragraph under **Other** after Wins already said it.
- PR numbers, repo slugs, or “merged #…” wording in the **published** HTML body.

## Additional resources

- Output template, workload mapping, ADINC table: [reference.md](reference.md)
- Optional Teams post: [teams-posting.md](teams-posting.md)
