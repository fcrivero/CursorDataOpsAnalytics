---
name: pr-review-log-sync
description: >-
  MANDATORY companion for every Fernando GitHub/Azure PR contribution: append or
  update deploy-review-log.md and publish APSW Confluence (two-page split). Run
  after GitHub PR review/approve or author open/merge (github-author-pr-contributions),
  after Azure reviews (azuredevops-author-pr-contributions), and after any
  status change on an existing log row. AUTO-TRIGGER when Fernando reports in text
  or images that he posted an Azure DevOps review/comment or approved a GitHub PR
  — update log + Confluence same turn without being asked. Never end the turn with
  log or Confluence out of date when a contribution was recorded this session.
disable-model-invocation: false
---

# Deploy-review-log + APSW Confluence (mandatory sync)

**No contribution may be skipped:** every **GitHub review**, **Azure ADO review**, and **authored GitHub PR** (opened, updated, or merged) must land in the markdown log **and** the correct APSW Confluence page in the **same assistant turn** when the agent performed that work.

## When to run (triggers)

| Workflow | Skill | Log moment |
|----------|--------|------------|
| GitHub **review** / approve | `github-author-pr-contributions` (Path B) | After Phase 2 (review row); again after Phase 3 approve |
| Azure **review** / skip / export | `azuredevops-author-pr-contributions` | Turn 1 open row; after Phase 3; on user ADO approve; on Skip |
| GitHub **author** PR | `github-author-pr-contributions` (Path A) | **Immediately after** `gh pr create` returns a URL (same turn); on merge (Path C) |
| **Manual fix** | User says log is missing a PR | Append row + Confluence in that turn |
| **User-reported GitHub approve** | Fernando says he **approved** on GitHub (text or screenshot) | Update/add row → **`Reviewed + approved (date)`** → Confluence **same turn** |
| **User-reported ADO review** | Fernando says he **posted comment / review** in ADO (text or screenshot) | Update/add row → **`Reviewed — ADO comment posted`** or **`Reviewed + approved`** if vote visible → Confluence **same turn** |
| **User-reported ADO approve** | Fernando says he **approved** in ADO or screenshot shows **Approve** vote | **`Reviewed + approved (date)`** → Confluence **same turn** |

### User-reported platform action (mandatory — no extra prompt)

Start **`pr-review-log-sync`** **immediately** when Fernando’s message (or **attached image**) indicates he already acted in the PR UI. **Do not** ask “should I update the log?” — **do it** and confirm in one short block.

| Platform | Text triggers (examples) | Image triggers |
|----------|---------------------------|----------------|
| **GitHub** | “I approved”, “approved #8”, “left approve on analytics#8”, “merged #19”, screenshot of **APPROVED** review | PR number, repo, approve/checks visible — infer link from thread or `gh pr view` |
| **Azure ADO** | “posted my comment in ADO”, “approved 92190”, “cast approve on 91904”, “review is in Overview” | Overview comment, **Approve** vote, PR id in URL bar |

**Procedure:**

1. **Identify PR** — URL in message, PR # + repo from chat history, or parse image; else ask **one** clarifying question (PR link or number only).
2. **`grep` / read** `deploy-review-log.md` — if row exists, **edit Status** on the **latest** row for that PR; else **append** full row (Purpose from history or one-line from user).
3. **`pr-review-log-sync`** — regenerate HTML + publish Confluence bucket page(s).
4. Reply: log line updated + Confluence link + version.

**Skills that may only run this block** (skip full review): user already completed the platform action — no re-review, no `gh pr review --approve` unless user asks to approve on their behalf.

If the agent **opened**, **reviewed**, or **merged** a Fernando-tracked PR in the thread and has not run this skill yet → **run now before the final user message**.

## Fixed paths

| Item | Path |
|------|------|
| **Log** | `C:\Users\rivef104\AppData\Local\Cursor\AgentStores\cursor_agent_stores\t15944373-u320312924\files\deploy-review-log.md` |
| **Confluence procedure** | `...\files\confluence-apsw-sync.md` |
| **HTML generator** | `python ...\files\build-split-confluence-pages.py` |

**Confluence MCP:** `user-confluence-disney` — pages **3221691934** (Analytics), **3221718205** (Data Ops).

## Log row (table columns)

| Column | Rule |
|--------|------|
| **Date** | `YYYY-MM-DD` (PT); include `(merged)` in date cell when merged same day |
| **PR** | Markdown link — GitHub `github.twdcgrid.net` or ADO `dev.azure.com/.../pullrequest/{id}` |
| **Platform** | `GitHub` or `Azure` |
| **AWS target** | **`DEV`**, **`QA`**, or **`PRD`** for Azure/LAAP deploy or infra reviews — which **AWS environment** this review gates. **`—`** for GitHub-only (source) PRs. Infer using **`ado-laap-pr-promotion-model.md`** in the personal store (`...\files\ado-laap-pr-promotion-model.md`): `feature/*` → `develop` = **DEV**; `develop` → `main` promote = **PRD** by default (QA+UAT+PROD); **QA** only when purpose/tfvars are QA-scoped. |
| **Purpose** | One line — why the change exists; include `source` → `target` **branch** when known |
| **Submitted by** | Author login + display name; author PRs: Fernando |
| **Your role** | **`Author`** or **`Reviewer`** |
| **Status** | See status ladder below |

**History — separate rows per AWS target (mandatory):**

- **One row per review event** and per **AWS target**. Do **not** fold a **`DEV`** review and a **`PRD`** review into one row because they share a feature (e.g. ADO **92025** DEV + **92261** PRD = **two rows**).
- Same ADO PR number reviewed twice for different stated targets (rare) → **two rows** with same PR link but different **AWS target** and dates.
- Prefer **new row** per distinct review pass; do not delete prior rows. Update the **latest** row for the **same PR + same AWS target** when only refining status (e.g. drafted → approved).
- When answering “did I review PRD?” → filter **`AWS target` = PRD**, not Purpose/Teams wording alone.

### Status ladder

| Situation | Status text |
|-----------|----------------|
| Author PR just opened | **`Open`** — PR link; optional head SHA |
| Review done, no GH/ADO approve yet | **`Reviewed — pending your approve`** or **`Reviewed — ADO comment drafted`** |
| User posted ADO Overview comment (no vote yet) | **`Reviewed — ADO comment posted (YYYY-MM-DD)`** |
| Approved on platform | **`Reviewed + approved (YYYY-MM-DD)`** |
| Changes requested | **`CHANGES_REQUESTED (YYYY-MM-DD)`** |
| Merged | **`Merged`** — date/time PT if known |
| ADO turn 1 only | **`Open — export script sent`** |
| Skip ADO review | **`Logged only — export script shown`** |

## Confluence sync (always after log write/edit)

Follow **`confluence-apsw-sync.md`**:

1. Run `build-split-confluence-pages.py`.
2. Publish the **bucket** page(s) for the row — Analytics **3221691934**, Data Ops **3221718205** (classification in sync doc). If unsure, **update both**.
3. For **analytics/MSTR** status tied to inventory, ensure `mstr-traceability-sync.storage.txt` is current when editing traceability cells (optional surgical patch + re-run split).
4. **Confirm in chat** — one short block: log updated, page URL(s), version number(s), row counts.

**MCP failure:** State failure explicitly; log still counts; user can retry Confluence next message.

## Pre-close checklist (agent)

Before ending a turn that touched a PR contribution:

- [ ] Row exists in `deploy-review-log.md` for this PR **and** this action (open / review / approve / merge)
- [ ] `build-split-confluence-pages.py` ran after the last log edit this turn
- [ ] Matching Confluence page(s) published
- [ ] User sees **Confluence sync** bullet with links

## What not to do

- Do not defer log or Confluence to “after merge” for **author opens** — log **Open** when the PR is created.
- Do not skip Confluence because the user did not name Confluence.
- Do not publish Confluence without updating the markdown log first.