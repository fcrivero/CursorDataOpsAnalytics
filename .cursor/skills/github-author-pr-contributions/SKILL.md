---
name: github-author-pr-contributions
description: >-
  AUTO-TRIGGER for all Fernando GitHub PR work on github.com / github.twdcgrid.net:
  (A) author — prepare/open/create/push/gh pr create → log Author + Confluence;
  (B) reviewer — bare PR URL, review then approve, or already approved (text/image)
  → gh review, deploy-review-log, suggested approval comment, optional gh approve;
  (C) merge follow-up — update log to Merged. Always pr-review-log-sync same turn.
  Not for bare PD# (dataops-pd-incident-analysis) or Azure DevOps PRs
  (azuredevops-author-pr-contributions). Former pr-review-then-approve is merged here.
disable-model-invocation: false
---

# GitHub PR contributions (author + reviewer)

One skill for **GitHub** pull requests Fernando **authors** or **reviews**.  
Companion: **`pr-review-log-sync`** (log + APSW Confluence). Sister: **`azuredevops-author-pr-contributions`** (ADO).

## Route first (mandatory)

| Signal | Path |
|--------|------|
| “Open/create/push PR”, branch work + `gh pr create`, agent just created PR URL | **Path A — Author** |
| Bare **GitHub PR URL**, “review”, “review then approve”, “thoughts on PR”, screenshot of **Approved** | **Path B — Reviewer** |
| “Merged” / `mergedAt` on a PR already in log | **Path C — Merge update** (after A or B) |

Do **not** route **PagerDuty** numbers/URLs here → **`dataops-pd-incident-analysis`**.

**Log file:** `C:\Users\rivef104\AppData\Local\Cursor\AgentStores\cursor_agent_stores\t15944373-u320312924\files\deploy-review-log.md`  
**Confluence:** `pr-review-log-sync` + personal store `confluence-apsw-sync.md` → [F.Rivero's Code Contributions](https://disney-enterprise.atlassian.net/wiki/spaces/APSW/folder/3221644493).

---

## Path A — Author

### Auto-start

| Trigger | Examples |
|---------|----------|
| Prepare / open PR | “open a PR”, “create PR for this branch”, skills repo sync |
| Agent completes create | `gh pr create` returns TWDC Grid PR URL in-thread |

### Workflow

1. Git work user asked for (branch, commit, push, `gh pr create`) — commits only when user rules allow.
2. `gh pr view` — title, author, url, head SHA, state.
3. **`pr-review-log-sync`** — row: **Your role** = **Author**, **Status** = **Open**.
4. Return PR URL + Confluence sync confirmation.

---

## Path B — Reviewer

End-to-end: **fetch PR → review → log → Confluence → suggested comment → stop → approve only on explicit yes.**

### Auto-start

| Trigger | Examples |
|---------|----------|
| **Bare PR URL** | `https://github.twdcgrid.net/AdPlatformV2/.../pull/N` |
| **URL + short line** | Link + “check this”, “thoughts?” |
| **Explicit phrase** | “review then approve”, “review this PR” |

### Already approved on GitHub (text or image)

When Fernando **already approved** (or screenshot shows **APPROVED**), **do not** re-review or `gh pr review --approve` unless he asks.

**Same turn:** optional `gh pr view` → update log **`Reviewed + approved (date)`** or **`Merged`** → **`pr-review-log-sync`** → one-line confirmation (no approve gate).

### Prerequisites

- **`gh`** authenticated; set `GH_HOST` for `github.twdcgrid.net` when needed.
- **Approve mutates GitHub** — Path B Phase 3 only after explicit user yes.

### Phase 1 — Ingest

1. PR URL or `owner/repo` + number; set host.
2. `gh pr view … --json number,title,state,url,author,isDraft,createdAt,mergedAt,commits,reviewRequests,reviews,statusCheckRollup,body`
3. `gh pr diff` (summarize if huge).
4. Merged/closed/draft → say so; no approve offer unless retrospective review only.

### Jenkins — waive for SKRULL / AIDA

Treat **`continuous-integration/jenkins/branch`** as **informational** for SKRULL/AIDA/skills/analytics PRs — note **waived** in check status; do not block approve on Jenkins alone unless user asks.

### Phase 2 — Review (mandatory stop)

1. **Summary** (purpose, not just files)
2. **Strengths**
3. **Risks / issues** (Critical / Important / Minor / Question)
4. **Check status** (Scraap, CodeIQ, reviewers; Jenkins waive when applicable)
5. **Suggested approval comment** — **always**, GitHub-ready block

Append **`deploy-review-log.md`** row:

| Column | Value |
|--------|--------|
| **Date** | Today |
| **PR** | Link |
| **Platform** | `GitHub` |
| **AWS target** | `—` |
| **Purpose** | One line |
| **Submitted by** | Author login + name |
| **Your role** | `Reviewer` (or `Author` if Fernando opened it) |
| **Status** | `Reviewed — pending your approve` |

Then **`pr-review-log-sync`** (same turn). **Stop and ask:**

> Approve on GitHub? **`no`** / **`skip`** · **`yes`** + exact comment body · **`yes, use suggested`**

### Phase 3 — Approve

Only when user clearly approves **and** pasted body or **`yes, use suggested`**:

```powershell
$env:GH_HOST='github.twdcgrid.net'   # if applicable
gh pr review <n> --repo owner/repo --approve --body @'
<verbatim user or suggested comment>
'@
```

Then: confirm APPROVED → update log **`Reviewed + approved (date)`** → **`pr-review-log-sync`**.

### Reviewer edge cases

- **Analytics + LAAP:** GitHub source review ≠ ADO deploy PRs — cite **`azuredevops-author-pr-contributions`** + **`ado-laap-pr-promotion-model.md`**; log ADO rows with DEV/QA/PRD.
- Approve without body and without “use suggested” → show **Suggested approval comment** again, ask once.
- Auth errors → report; do not loop auth.

---

## Path C — Merge / close (author or any)

When user says merged or `gh pr view` shows `MERGED`:

1. Update log → **`Merged`** + merge date.
2. **`pr-review-log-sync`**.

---

## What not to do

- Finish author or review turn without **log + Confluence** when a contribution was recorded.
- **`gh pr review --approve`** without Path B Phase 2 suggestion + explicit Phase 3 yes.
- Skip log append after Path B Phase 2.
- Use this skill for **Azure DevOps** PR URLs (`azuredevops-author-pr-contributions`).
- Confuse GitHub PR URLs with **PD#** incident analysis.