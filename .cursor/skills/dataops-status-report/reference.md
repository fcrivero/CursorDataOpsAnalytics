# Data Operations Status Report — Reference

## Output template (Data Operations section only)

Match the structure inside the Foundations weekly message. Reference: [Vijaya's 2026-11-12 Data Enablement reply](https://teams.microsoft.com/l/message/19:de9c52b337d443f285a6a0d14ac03f53@thread.tacv2/1794507463414) (parent thread `1794507388972`).

Teams delivery uses HTML. Post with `teams channel reply` and **`--content-type html`**.

## Reference thread — format only (not a content source)

You **may** read the latest Foundations **Data Operations** reply (e.g. message `1794507463414`) to confirm **heading order, rubric labels, bullet layout, and table columns**.

You **must not** copy, paraphrase closely, or recycle Vijaya’s (or any prior week’s) sentences. Every narrative bullet must be **new prose** derived from **SKRULL**, **ADINC**, and **user-pushed DataOps notes** (push log) for the requested period. If Jira/minutes are thin, say so in **Sources used** — do not backfill from last week’s Teams post.

## Narrative layout — rubric bullets (mandatory)

Under each workload `<h3>`, use a **`<ul>` of `<li>` items**. Each bullet starts with a **bold rubric** (`<strong>{Rubric}:</strong>`) followed by one dense clause (semicolons inside the clause are fine). **Do not** use a single `<p>` wall of text for a workload subsection.

**Typical rubrics by subsection** (use what applies; add others when SKRULL/minutes warrant):

| Subsection | Common rubrics |
|------------|----------------|
| Linear Workloads | `EDW:` `Qlik Replicate:` `Sunshine Validator:` `BOE:` `ProdOps & Linear support:` `Security findings:` |
| Addressable Workloads | `Pipeline analysis & optimization:` `Support:` `Monitoring:` `File operations:` |
| Linear Cloud | Often one bullet without a rubric, or `Weekly ELSA production and non-production support ({dates}):` |
| Other | `ADINC automation:` `Monitoring improvements:` `Knowledge & tooling:` `Routine upkeep:` |

```html
<h1>Data Operations</h1>
<h2>DataOps Wins</h2>
<p>{opening — ADINC + high-urgency PD totals from Step 3b; 1–2 sentences}</p>
<ul>
  <li><strong>{Theme}:</strong> {outcome — leadership-readable}</li>
  <li><strong>{Theme}:</strong> {outcome}</li>
</ul>
<h2>Work Accomplished</h2>
<h3>Linear Workloads</h3>
<ul>
  <li><strong>EDW:</strong> Weekly EDW support (11/02–11/08); …</li>
  <li><strong>Qlik Replicate:</strong> Weekly replication, monitoring, and flow analysis (11/02–11/08)…</li>
</ul>
<h3>Addressable Workloads</h3>
<ul>
  <li><strong>Pipeline analysis &amp; optimization:</strong> Completed analyses for …</li>
  <li><strong>Support:</strong> Weekly ODS support … (11/02–11/08)…</li>
  <li><strong>Monitoring:</strong> Daily ADM, BI, DRR, Ralph and DBX pipeline monitoring …</li>
  <li><strong>File operations:</strong> Ralph OP1 file download …</li>
</ul>
<h3>Linear Cloud</h3>
<ul>
  <li>Weekly ELSA production and non-production support (11/02–11/08) across the on-call rotation; ELSA and Traffic support.</li>
</ul>
<h3>Other</h3>
<ul>
  <li><strong>Routine upkeep:</strong> …</li>
</ul>
<h2>Incidents</h2>
<ul>
  <li><strong>ADINC volume ({start}–{end}):</strong> {N} tickets in summary; {R} resolved in window; {O} still open at cutover; {optional SLA/P1 clause}.</li>
  <li><strong>High-severity PagerDuty pages ({start}–{end}):</strong> {H} pages on Data Ops high-urgency path; {open clause}; {optional Fail / Long Run / Not Running mix}.</li>
</ul>
<table>
  <thead>
    <tr>
      <th>ADINC</th>
      <th>Incident</th>
      <th>Date</th>
      <th>Status</th>
      <th>Pipeline and DAG</th>
      <th>RCA</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>ADINC-918</td>
      <td>{summary}</td>
      <td>2026-11-07</td>
      <td>Done</td>
      <td>{PIPELINE} / {DAG} (task: {TASK})</td>
      <td>{compressed Notes}</td>
    </tr>
  </tbody>
</table>
<h2>Work in Progress</h2>
<h3>Linear Workloads</h3>
<ul>
  <li>Weekly EDW, BOE and Linear support (11/09–11/15), including …</li>
  <li>Security findings remediation for Tidal … (blocked pending validation).</li>
</ul>
<h3>Addressable Workloads</h3>
<ul>
  <li>Weekly ODS support … (11/09–11/15)…</li>
  <li><strong>Pipeline cost and performance optimization:</strong> …</li>
</ul>
<h3>Linear Cloud</h3>
<ul>
  <li>Weekly ELSA … (11/09–11/15)…</li>
</ul>
<h3>Other</h3>
<ul>
  <li><strong>ADINC automation:</strong> … (both blocked) …</li>
</ul>
```

**When zero ADINC incidents qualify:** Still render **3b** PagerDuty counts if any pages fired; ADINC line shows **0 tickets**. If both ADINC and PD are zero for the window: `<h2>Incidents</h2><ul><li><strong>ADINC volume:</strong> 0 …</li><li><strong>High-severity PagerDuty pages:</strong> 0 …</li></ul><p>NA</p>` (no table).

**When zero ADINC incidents qualify (table only):** legacy `NA` paragraph without snapshot is an anti-pattern for Foundations.

**No Blockers section** — unlike Analytics platform. Blocked SKRULL or automation work is called out inside Work in Progress with `(blocked)`.

**No Others / Incidents NA under Work Accomplished** — Incidents is its own section with ADINC data only.

## DataOps Wins (Step 6a)

**Placement:** After `<h1>Data Operations</h1>`, before Work Accomplished.

**Audience:** Foundations leadership scan — **impact first**, then rubric detail.

| Rule | Detail |
|------|--------|
| Length | One `<p>` plus **3–5** `<li>` items (not a duplicate of Work Accomplished) |
| Opening line | Step **3b** totals: ADINC in summary, resolved/open at cutover; high-urgency PD page count; brief open/ack at cutover |
| Themes | Step **2e** handoffs/first deliveries (Insights HTML); major ADINC themes (no keys); playbook/self-service; cost/monitoring |
| Forbidden in HTML | `SKRULL-####`, `ADINC-####` (except none in Wins), PD `#`, repo names, PR numbers, “merged PR” |
| Stakeholders | Named teams/leads allowed when confirmed (user, minutes, or delivery note) |

### Wins vs Work Accomplished — no repetition

| Layer | **DataOps Wins** | **Work Accomplished** |
|-------|------------------|------------------------|
| Purpose | Leadership **headlines** — what moved the needle | Squad **ledger** — what closed, who rotated, which rubrics |
| Incidents volume | Opening `<p>` may summarize **3b** once | **Do not** put ADINC/PD counts here — use **Incidents** section only for full **3b** + table |
| Hypercare / ADINC themes | One bullet: cluster theme + business outcome | **No** repeat of that outcome; table carries ticket detail |
| Step **2e** (playbook, Insights, triage) | **First delivery**, handoff to named team, or flagship ship | Merged work **not** already in Wins: rotation-specific closes, **other** rubrics in same subsection (e.g. **Knowledge & tooling** without re-stating playbook/ADSO if Wins owns playbook) |
| Monitoring / cost | One synthesized bullet if leadership-relevant | Per-rubric closes (CPM, Datadog, composite PD) — **facts Wins did not state** (ticket themes, date windows) |
| WIP | Wins are **accomplished-leaning** only; optional single “momentum” bullet if user asks — default **no** WIP in Wins | All in-progress and blocked detail |

**Write order (Step 6):** Draft **Wins** → mark each win **theme key** (internal) → build Accomplished rubrics → for each rubric clause, if theme key already used in Wins, keep **only** dates, names, rotation spans, or **omit** the overlapping phrase.

**Accomplished-only examples** (safe when Wins already covered the headline):

- `Support:` weekly ODS/BI rotations with **dates** and assignees — Wins does not list rotations.
- `EDW:` / `Qlik:` closure detail — Wins does not duplicate Linear rubrics unless one Win is explicitly “cleared EDW conformance blocker.”
- `Other` **ADINC automation:** ingestion cadence closes — not the same line as Wins “Incident Insights to Shield’s team.”

**Anti-pattern:** Wins bullet “refreshed on-call skill pack and ADSO self-service” + Accomplished **Other** “On-call playbook: refreshed skill pack…” + **Knowledge & tooling** “published ADSO guide…” — **pick one home for the headline**; Accomplished keeps **Monte Carlo**, **ADINC automation ingestion**, or other **Other** items only.

**Same bold label in both sections:** If **DataOps Wins** and **Work Accomplished** use the identical **`<strong>Rubric:</strong>`** leader and a reader would treat them as the same delivery, **delete or rename** the Accomplished bullet (use “follow-on”, dates, or a different rubric). **Cross-skill:** Analytics **Wins for Analytics** follows the same rule — [reference-wins.md](../analytics-status-report/reference-wins.md).

**Example (style only — regenerate each week):**

```html
<h2>DataOps Wins</h2>
<p>During 11/23–12/02, DataOps closed <strong>15 ADINC tickets</strong> in the weekly summary (all resolved at cutover) while absorbing <strong>207 high-urgency PagerDuty pages</strong> with only <strong>two Long Run alerts</strong> still acknowledged at report time.</p>
<ul>
  <li><strong>Incident Insights (leadership):</strong> Delivered the <strong>first version</strong> of the monthly Incident Performance HTML to <strong>Chris Shield’s team</strong>—trend-oriented leadership readout, separate from the weekly operational ADINC/PagerDuty dashboard.</li>
  <li><strong>Atlas / ACP hypercare:</strong> Cleared concentrated ODS metadata and metrics mapping work through ACP rollout.</li>
  <li><strong>On-call leverage:</strong> Shipped ADSO self-service onboarding and refreshed the shared on-call skill pack.</li>
</ul>
```

### Example excerpt (layout only — text must be regenerated from Jira each week)

**Addressable Workloads — Work Accomplished** (bullets, not one paragraph):

- **Pipeline analysis & optimization:** …
- **Support:** …
- **Monitoring:** …
- **File operations:** …

**Incidents table** — ADINC keys, full summary in Incident column, RCA from Notes (live `customfield_10253`).

**Other — Work in Progress** — blocked inline: `… deploy … (blocked) …`

## Incidents — operations snapshot (Vijaya / Foundations)

**Audience:** Foundations Engineering weekly rollup (Vijaya Kumar Hosamani). She expects **scan-friendly counts** for **INC (ADINC)** and **high-severity PagerDuty pages**, plus light **“etc.”** breakdown — **not** only a long table.

**Placement:** Immediately under `<h2>Incidents</h2>`, **before** the `<table>`. Same date span as the Incidents table JQL.

**Published style:** Leadership prose with **numbers**; no PagerDuty `#`, no `P7OFL7L`, no repo/PR jargon.

### Mandatory lines

| Line | Source | Notes |
|------|--------|--------|
| **ADINC volume** | Step 3 JQL result set | Total in window; resolved vs open at cutover |
| **High-severity PagerDuty pages** | PD MCP, service **`P7OFL7L`** only (default) | Total incidents in window; paginate all results |

### Recommended “etc.” (include when data is available)

| Line | Source |
|------|--------|
| **Alert mix** | Parse PD `title` / `summary` for `[Fail]`, `[Long Run]`, `[Not Running]` (and Linear `DataOps\|PROD\|Fail` patterns) |
| **Open pages at cutover** | PD `status` in (`triggered`, `acknowledged`) |
| **SLA / priority** | ADINC `MISSED_SLA: Y` or Jira priority P1 counts — one short clause only |
| **Low urgency pages** | Service `P3CUKVY` — **only** if user asks for Low / both / all urgencies |

### PagerDuty MCP (Step 3b)

```json
CallDynamicTool user-pagerduty-mcp-manual browse_incidents
{
  "request": {
    "action": "list",
    "service_ids": ["P7OFL7L"],
    "since": "<start_utc>",
    "until": "<end_utc>",
    "limit": 20,
    "offset": null
  }
}
```

Repeat with `offset` while `truncated: true`. Sum record count for **high-severity pages** in window.

For Low urgency, add `"P3CUKVY"` to `service_ids` only when scope widens.

### ADINC counts (align with table)

Use the **same** issues as Step 3 — do not use a different JQL for the headline total.

Internal tallies (worksheet only):

- `total = len(issues)`
- `resolved = count(statusCategory Done)`
- `open = total - resolved` (within fetched set; separate JQL for “open ADINC project-wide” only if user asks)

### Example snapshot (style — regenerate each week)

- **ADINC volume (11/23–12/02):** 15 tickets in summary; all resolved in window; no P1 re-prioritizations in the same span.
- **High-severity PagerDuty pages (11/23–12/02):** 52 pages on the Data Ops high-urgency path; 2 acknowledged at cutover (Long Run on ODS Metrics and STAQ); mix skewed toward Long Run and Fail on ODS and BI Goldmine pipelines.

### Not this

- Replacing the table with counts only — **both** snapshot and table are required when ADINC rows exist.
- Monthly **Incident Insights** leadership HTML — that belongs under **Other**, not the weekly Incidents snapshot.

## Workload mapping (SKRULL → subsection)

Classify using Epic title, summary keywords, labels, PIPELINE themes from linked ADINC, and meeting minutes.

| Subsection | Typical themes |
|------------|----------------|
| **Linear Workloads** | EDW, BOE, BusinessObjects, Qlik Replicate, Sunshine Validator, LDB, ASR, ProdOps, Linear support trackers, Tidal, SAP GL, Travel & Concur, GoldenGate, DMRT, TWL DR, MicroStrategy playbook (Linear) |
| **Addressable Workloads** | ODS support, Addressable BI, ADM/BI/DRR/Ralph/DBX monitoring, PagerDuty, Datadog composite monitors, pipeline optimization/cost, Ralph/BI file ops, GAM/DRR, DQ jobs, pipeline documentation |
| **Linear Cloud** | ELSA prod/non-prod support, ELSA traffic, DATG/ELSA optimization, Linear Cloud rotations |
| **Other** | ADINC automation/dashboard, RCA tooling, Confluence/Jira sync, AIX/skills, WSR/dashboard metrics, standardization, learning modules, cross-cutting monitoring improvements |

When uncertain, prefer **Other** — note ambiguity in chat only (never in the published body).

**Published body:** no **Sources used** or draft banners. **Exception:** **Incidents** section includes Step **3b** volume counts (Foundations / Vijaya) — not a footer, not SKRULL ticket totals.

## SKRULL Epic hierarchy (strategic layer)

On **deept SKRULL**, child Stories/Tasks link via **`parent = {EPIC-KEY}`** (next-gen). MCP `epic_link` may be null — still run `parent =` JQL.

### Epic queries

**Active epics:**

```jql
project = SKRULL
AND issuetype = Epic
AND statusCategory != Done
ORDER BY key ASC
```

**Epics with children resolved in the reporting period** (discover parents from children):

```jql
project = SKRULL
AND issuetype != Epic
AND statusCategory = Done
AND resolved >= "{start}" AND resolved <= "{end}"
AND parent IS NOT EMPTY
```

Collect distinct `parent` keys from results, then fetch each Epic.

**Epics completed in period:**

```jql
project = SKRULL
AND issuetype = Epic
AND statusCategory = Done
AND resolved >= "{start}" AND resolved <= "{end}"
ORDER BY key ASC
```

**Children of one Epic:**

```jql
project = SKRULL AND parent = {EPIC-KEY} AND issuetype != Epic ORDER BY key ASC
```

Story points: `customfield_10047` (internal rollup only).

### Initiative rollup (internal worksheet — not in published narrative)

| Signal | Rule |
|--------|------|
| Children resolved in period | `statusCategory = Done` and resolved in `[start, end]` |
| In progress | `statusCategory = In Progress` and not Blocked |
| Blocked children | `status = Blocked` |
| Epic status | Drives whether initiative appears under Accomplished vs WIP |

Use Epic **description** for scope when summarizing; roll child outcomes into one initiative bullet (no Epic keys in prose).

### Example active Epic initiatives (SKRULL — changes over time)

| Epic (title only in prose) | Typical workload subsection |
|----------------------------|----------------------------|
| EDW \| FY26 \| Support | Linear Workloads |
| BOE \| FY26 \| Support | Linear Workloads |
| DataOps \| Linear Support \| QLIK REPLICATOR \| FY26 | Linear Workloads |
| DataOps \| Linear Support \| SUNSHINE VALIDATOR \| FY26 | Linear Workloads |
| FY26 - Build Observability for Qlik Replication tool | Linear Workloads |
| ELSA Support \| FY26 | Linear Cloud |
| DataOps \| Addressable Support \| ODS \| FY26 \| Support | Addressable Workloads |
| DataOps \| Support \| Monitoring/Observability Improvements | Addressable Workloads |
| DataOps - Pipeline Cost & Performance Optimization | Addressable Workloads |
| Databricks Job Cost Optimization - Cluster Right-Sizing & Autoscaling | Addressable Workloads |
| Standardize Data Pipeline Documentation Structure and Monitors | Addressable / Other |
| DataOps \| Automation \| ADINC DBX Dashboard \| FY26 | Other |
| DataOps \| Automation \| Incident Lifecycle & Pipeline Monitoring \| FY27 | Other |

### Orphan tickets

After Epic rollups, tickets from the standard three queries with **no** `parent` (or parent not in Epic scope) → thematic rubric bullets (rotations, one-off analyses, file ops).

## ADINC Incidents table — field rules

| Column | Source |
|--------|--------|
| ADINC | `key` |
| Incident | `summary` |
| Date | `customfield_10489` (Start DatePick) → else `created` (date portion) |
| Status | `status.name` |
| Pipeline and DAG | Parse `PIPELINE:` and `DAG:` from description; append `(task: {TASK})` when `TASK:` present |
| RCA | `customfield_10253` (Notes) — see [adinc-jira-notes.md](../adinc-jira-notes.md) |

Compress RCA for the table: root cause; resolution; SLA/customer impact. Preserve factual content; remove markdown noise.

**Sort order:** descending by Date (most recent first), then key.

## User-pushed DataOps meeting notes (mandatory)

Read [cerebro-meeting-push-log.md](../cerebro-meeting-push-log.md). **Only** notes you pushed (`pusher_email` = current user) with `squad: dataops` and `meeting_date` in the reporting window.

1. Parse `~/.cursor/skills/meeting-push-log.jsonl` → list of `cerebro_id` for the period.
2. Fetch each note by ID (VPN):

```text
CallDynamicTool user-ads-cerebro-qa search_knowledge
  query: "mn-eb7882ab full meeting notes action items decisions"
  limit: 5
```

3. If the log has **no** in-range `dataops` rows, say so in chat — do **not** backfill from open-ended Cerebro search unless the user requests it.

Upstream: [meeting-notes-ingest](../meeting-notes-ingest/SKILL.md) appends each successful push to the log.

## GitHub delivery (Step 2e)

Squad engineering and playbook work often lands in GitHub **without** a SKRULL child (e.g. monthly **Incident Insights** HTML generator). The weekly report must still reflect it when PR activity falls in the window.

### Host and auth

```powershell
$env:GH_HOST = 'github.twdcgrid.net'
gh auth status
```

### Default repo allowlist (Data Ops)

| Repo | Typical delivery |
|------|------------------|
| `AdPlatformV2/ads-dataenb-dataops-skills` | On-call skills, PD triage, status-report skills, **adinc-incident-insights-html**, meeting-notes ingest, AIX docs |

User may add repos (e.g. pipeline repos) for the run only. **Do not** scan all of `AdPlatformV2` by default.

### Queries

**Merged (accomplished window `[start_accomplished, end_accomplished]`):**

```powershell
gh search prs --repo AdPlatformV2/ads-dataenb-dataops-skills `
  --merged-at "{start}..{end}" `
  --json title,closedAt,body,author
```

**Open or active in full report window** (WIP — open state, or `updated` in range):

```powershell
gh search prs --repo AdPlatformV2/ads-dataenb-dataops-skills state:open `
  --json title,createdAt,updatedAt,body
```

Fetch `gh pr view` when title alone is ambiguous.

### Classification (no Jira required)

| Signals in title/body/paths | Rubric | Section |
|-----------------------------|--------|---------|
| `adinc-incident-insights`, `Incident Insights`, `INC_Monthly_Review`, `insights_charts` | **Incident insights (monthly leadership report):** | **Other** — separate from weekly **ADINC dashboard** ops bullets |
| `dataops-pd-triage`, `pd-triage`, PagerDuty triage | **On-call automation:** | **Other** or **Addressable / Monitoring** |
| `dataops-status-report`, `meeting-notes`, `skrull`, skills sync, `aix`, install guide | **Wins** (headline) or **Knowledge & tooling:** / **On-call playbook:** in Accomplished **only if not already in Wins** | **Other** |
| `analytics-status-report`, MSTR, ADIA-only paths | Exclude from Data Ops unless user widens scope |

**Distinction (mandatory in prose):**

- **Weekly ADINC / PagerDuty dashboard** — Databricks workbook, ingestion, P1–P5 validation (SKRULL + minutes).
- **Monthly Incident Insights HTML** — leadership performance deck from `adinc-incident-insights-html` (often **GitHub-only**).

### Narrative rules

- Write what **shipped** or **is in review** in plain outcomes — readable by engineering leadership without knowing GitHub.
- **Published HTML:** no PR `#`, no repo name, no file paths, no “merged”.
- **Wins vs Accomplished:** flagship Step **2e** outcomes (Insights v1 handoff, playbook refresh, ADSO guide) default to **DataOps Wins**; **Work Accomplished** carries **other** rubric closures in the same week, not the same sentence — see **Wins vs Work Accomplished — no repetition**.
- **Chat:** when helpful, list how many delivery items came from GitHub (count only); optional “highlights” block with **full-length** bullets for insights/playbook lines.

### Example outcome lines (style only — regenerate each week)

- **Incident insights (monthly leadership report):** Reworking the monthly Incident Performance HTML for leadership readouts with refreshed trend charts and aligned incident timestamps so detection, mitigation, and recovery storylines read consistently month over month.
- **Knowledge & tooling:** Published a self-service install and sign-in guide so engineers outside the squad can run Data Ops triage and audit skills without a live walkthrough.

## Date parsing

Same rules as [adia-status-report/reference.md](../adia-status-report/reference.md): inclusive `YYYY-MM-DD` bounds and `period_label` `M/D-M/D` for thread titles if posting.

**Weekly support windows:** When minutes say "weekly X support (11/02–11/08)", Accomplished uses the **completed** window; Work in Progress uses the **current** window (often the week after).

**Foundations thread root (Step A, not in report HTML file):** bold **`{YYYY-MM-DD} WEEKLY REPORT & SUMMARY`**, then **Fleet:** Data Platform Enablement, **Squad:** DataOps (all three lines in HTML `<strong>` as in [teams-posting.md](teams-posting.md)) — align with Analytics Platform parent formatting.

## Foundations channel IDs

Same as [adia-status-report/teams-posting.md](../adia-status-report/teams-posting.md):

| Setting | Value |
|---------|--------|
| Team ID | `dbe9c893-2d06-4b1c-8179-47e659184434` |
| Channel ID | `19:de9c52b337d443f285a6a0d14ac03f53@thread.tacv2` |

## Reading the reference thread via CLI

```bash
teams --agent channel replies \
  --team-id "dbe9c893-2d06-4b1c-8179-47e659184434" \
  --channel-id "19:de9c52b337d443f285a6a0d14ac03f53@thread.tacv2" \
  --message-id "<weekly-root-message-id>" \
  --limit 20
```

Use the reply whose `content` contains `Data Operations` (example: message id `1794507463414` under root `1794507388972` for 2026-11-12).
