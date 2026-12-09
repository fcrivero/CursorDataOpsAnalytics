---
name: azuredevops-author-pr-contributions
description: >-
  AUTO-TRIGGER: Azure DevOps pull request URL (dev.azure.com/.../pullrequest/...).
  TURN 1: AskQuestion + export script. Questions **Review PR** selection = auto Phase 1.5+3
  next turn (no "proceed" text). Skip = log only. Turn 2+ after gate: verify SHA, review,
  ADO comment, deploy-review-log, APSW Confluence sync via pr-review-log-sync.
  AUTO-TRIGGER when Fernando reports in text/images he posted an ADO review comment
  or cast Approve — log + Confluence same turn (skip Questions gate).
disable-model-invocation: false
---

# Azure DevOps PR review (local diff + ADO comment)

End-to-end: **ingest ADO PR metadata → PowerShell export script → user runs clone/diff → Review or Skip → technical review + ADO paste block → `pr-review-log-sync` (log + Confluence).**

ADO has no agent API here; the user clones and diffs locally, then points the agent at the repo path or `.diff` file.

## FIRST RESPONSE CONTRACT (non-negotiable)

On the **first turn** after an ADO PR URL (until the user selects **Review PR** or says **clone completed / proceed**), the assistant message **must** follow this **exact order**. **Violation = skill failure** (user retries until this appears).

| # | Section heading (use these) | Required content |
|---|----------------------------|------------------|
| 1 | **Questions card** | **`AskQuestion`** — approved layout; full ```powershell inside `prompt`; see template. |
| 2 | `## Step 2 — Clone status` | `Test-Path` for `{WorkRoot}\{RepoName}\.git`, branch, HEAD if known. |
| 3 | `## Step 1 — Clone and export diff` (chat backup) | **Same** filled-in Phase 1 script as inside the Questions `prompt`. |
| 4 | *(one line)* | Copy helper: path to `ado-pr-{n}-copy.html` + optional `Start-Process` one-liner (see **Copy helper**). |

**Forbidden on turn 1:** Phase 3 review, ADO comment draft, long Teams narrative before the gate, AskQuestion **without** fenced ```powershell **inside** `prompt`, **short** prompts that omit the script, Clipboard/.ps1-only UX replacing the Questions layout.

**Turn 2 (gate answered):** When **`AskQuestion` returns `review`** (user picked **Review PR**), the **very next assistant turn** runs Phase 1.5 → Phase 3 → log **without** asking the user to type **proceed**, **clone completed**, or send another message. The Questions choice **is** the gate.

**Also valid (same auto-continue):** user replies **Review PR** / **proceed** / **clone completed** in chat if the form was unavailable.

**Skip:** `AskQuestion` returns `skip` → update log **Logged only — export script shown**; no Phase 3.

## Questions UI template (mandatory turn 1)

This is the **approved layout** (Fernando). Every ADO PR auto-start **must** call `AskQuestion` in the **same turn** as clone status (after `Test-Path`).

| AskQuestion field | Value |
|-------------------|--------|
| **title** | `ADO PR {PrNumber}` |
| **questions** | Exactly **one** question |
| **questions[0].id** | `gate` |
| **questions[0].options** | `review` → label `Review PR (technical review + ADO comment draft)`; `skip` → label `Skip (export only)` |

**questions[0].prompt** — **exact** structure (fill braces; keep newlines). This matches Fernando’s approved screenshot (syntax-highlighted block in the card):

```text
Copy script (button top-left): file:///C:/Users/rivef104/Desktop/ado-pr-{PrNumber}-copy.html

1. Run this in PowerShell first (ADO PR {PrNumber} — {RepoName}, {SourceBranch} → {TargetBranch}):

```powershell
{full Phase 1 script — Phase 1 block below}
```

Clone: {ClonePath} ({present | not yet}). Match PR Commits to HEAD.

Then choose:
```

**Copy UX (Fernando):** Cursor’s **Questions** card has **no agent-controlled Copy control** on the code block (product UI). Turn 1 **must** also write **`CopyHelperFile`** (HTML page, **Copy PowerShell** button **top-left** above the script). The `file:///` line is the bridge from the prompt to that button until Cursor adds native copy on Questions code blocks.

**Agent turn order (turn 1):**

1. Build filled Phase 1 script; write **`CopyHelperFile`** (see **Copy helper HTML**).
2. Shell: `Test-Path` clone; optional `git fetch` for HEAD only (no Phase 3).
3. Append **deploy-review-log** row (`Open — export script sent`).
4. **`AskQuestion`** with title + prompt (fenced ```powershell inside `prompt`).
5. Chat: PR/Teams one-liner, `## Step 2`, `## Step 1` duplicate + one-line open helper:  
   `Start-Process "C:\Users\rivef104\Desktop\ado-pr-{n}-copy.html"`

## Copy helper HTML (mandatory turn 1)

Write UTF-8 file **`CopyHelperFile`** = `C:\Users\rivef104\Desktop\ado-pr-{PrNumber}-copy.html` with the **same** Phase 1 script. Minimal page: dark background, `<button>` **Copy PowerShell** at **top-left** (8px from top/left of content), `navigator.clipboard.writeText` on click, `<pre>` with script text only (no markdown fences). Do **not** replace the Questions card script with HTML-only flow.

## Auto-start (minimal input)

**Start immediately** when the message contains an **ADO PR URL**. The user does **not** need to name this skill.

```text
https://dev.azure.com/{org}/{project}/_git/{repo}/pullrequest/{id}
```

| User sends | Agent does |
|------------|------------|
| **Only the ADO URL** | Phase 1 + log; branches **`develop` → `main`** unless ADO/`ls-remote` shows **`feature/*` → `develop`**; purpose *“(see ADO Overview title)”*; classify **infra vs app** and **AWS target** per **LAAP model** below |
| **URL + purpose** | Non-URL text = **Purpose** |
| **URL + purpose + Teams link** | Any `teams.microsoft.com/l/message/...` or `.../l/chat/...` → log **Teams** |
| **Branch override** in text | Only then change defaults (e.g. `source: feature/x`) |

Do **not** ask for branches unless overridden or a screenshot shows otherwise.

Do **not** block on purpose when the message is URL-only.

Do **not** confuse with **GitHub** PR URLs — use `github-author-pr-contributions` (Path B).

## LDE-ELSA LAAP promotion model (mandatory context)

**Authoritative reference** (personal store):  
`C:\Users\rivef104\AppData\Local\Cursor\AgentStores\cursor_agent_stores\t15944373-u320312924\files\ado-laap-pr-promotion-model.md`  
(Sources: Foundations standup **2026-12-07** — [Teams notes](https://teams.microsoft.com/l/message/19%3A6_IiLP_8PEGMW5OWqHXh6pT8ydLCC-v-BN7gU_jNWqI1%40thread.tacv2/1796668026948?tenantId=56b731a8-a2ac-4c32-bf6b-616810e913c6&groupId=304914ee-8b0b-4eba-ad81-2adb8e26d05d&parentMessageId=1796667936891&teamName=Analytics%20Platform%20Foundation&channelName=analytics-platform-team&createdTime=1796668026948).)

Apply on **every** ADO review:

| Question | Rule |
|----------|------|
| **Infra or app?** | `*.infrastructure` → Terraform / Lambda **shell**; else **application** repo. |
| **How many PRs for this feature?** | Often **four** ADO PRs: infra DEV + infra promote + app DEV + app promote (plus optional GitHub `analytics` source PR). |
| **Branch → env** | `feature/*` → `develop` = **DEV** LAAP deploy; `develop` → `main` = promote through **QA, UAT, and Production** (one pipeline path—not separate prod PR type). |
| **AWS target column** | See **AWS target inference** — default `develop`→`main` promote to **`PRD`** unless purpose/tfvars are **QA-only**. |
| **Approvals** | **Two mandatory** ADO approvers on **code** (Dawid + Fernando). **Infra:** Fernando + Dawid both requested (confirm with Yuri/LDE that Fernando is required). Overview comment ≠ **Approve** vote. |
| **After merge** | Completing the PR merges git; **LDE runs** pipeline/apply—deploy is not fully automatic on merge alone. |

In Phase 3 review, state **PR slot** when known (e.g. “app **DEV** — 2 of 4” or “infra **PRD** promote — 4 of 4”) and list **sibling** ADO/GitHub PRs if the user named them.

## Auto-start — user already acted in ADO (text or image)

When Fernando says he **already posted** an Overview/review **comment** and/or cast **Approve** in Azure DevOps, **skip** turn-1 **AskQuestion** and full Phase 3 review unless he asks for a new technical review.

| Trigger | Examples |
|---------|----------|
| **Comment posted** | “posted my ADO comment”, “review is on 91904 Overview”, “comment drafted is live” |
| **Approve vote** | “approved 92190 in ADO”, “cast Approve on 91446”, screenshot with **Approve** |
| **Image** | ADO PR page showing comment and/or green **Approve**; extract PR **id** and repo from UI |

**Same turn:**

1. Resolve ADO PR URL (`dev.azure.com/.../pullrequest/{id}`) from message, image, or log.
2. Update or append **`deploy-review-log.md`**:
   - Comment only → **`Reviewed — ADO comment posted (YYYY-MM-DD)`** (or keep **`Reviewed — ADO comment drafted`** → **posted** if that was the prior state).
   - Approve vote → **`Reviewed + approved (YYYY-MM-DD)`**.
3. Run **`pr-review-log-sync`**.
4. Short confirmation — no export script unless he asks for another PR.

This path **does not** replace turn-1 Questions when the message is **only** a bare ADO URL with no “already posted/approved” signal.

## Inputs (defaults)

| Input | Required | Default / rule |
|-------|----------|----------------|
| **ADO PR URL** | Yes (auto-detected) | Parse `pullrequest/<id>` and `{repo}` |
| **Purpose** | No | From message; else *“See ADO Overview”* in log |
| **Source branch** | No | **`develop`** (if ADO shows **`feature/...`**, use that source and target **`develop`**) |
| **Target branch** | No | **`main`** (except **`feature/*` → `develop`** DEV PRs) |
| **MS Teams thread** | No | From message if present; else **Teams: pending** |

Parse repo clone URL from PR URL:

```text
https://dev.azure.com/{org}/{project}/_git/{repo}/pullrequest/{n}
→ CloneUrl = https://dev.azure.com/{org}/{project}/_git/{repo}
```

## Fixed paths (Fernando — do not change)

| Constant | Value |
|----------|--------|
| `WorkRoot` | `C:\Users\rivef104\Documents\AWS\Azure` |
| `OutFile` | `C:\Users\rivef104\Desktop\ado-pr-{PrNumber}.diff` |
| `CopyHelperFile` | `C:\Users\rivef104\Desktop\ado-pr-{PrNumber}-copy.html` |
| **Log** | `C:\Users\rivef104\AppData\Local\Cursor\AgentStores\cursor_agent_stores\t15944373-u320312924\files\deploy-review-log.md` |
| **Confluence sync** | `C:\Users\rivef104\AppData\Local\Cursor\AgentStores\cursor_agent_stores\t15944373-u320312924\files\confluence-apsw-sync.md` — [APSW folder 3221644493](https://disney-enterprise.atlassian.net/wiki/spaces/APSW/folder/3221644493) |

Prior reviews used the same root (e.g. `mstr-userdeactivation.infrastructure`, `mstr-tokenrotation.infrastructure`).

## Agent policy — formal steps (mandatory)

**Never** infer a review diff from an old clone state, a guessed branch name, or Teams text alone. **Always** complete **Phase 1 execution + Phase 1.5 verification** before Phase 3, even when `Test-Path` is true.

| Rule | Requirement |
|------|-------------|
| **Export** | Agent **may** run Phase 1 in shell in parallel, but the user-visible message **must still include** the full Step 1 PowerShell (FIRST RESPONSE CONTRACT). If shell fails, script in chat is the source of truth. |
| **ADO refs** | Before filling `$SourceBranch` / `$TargetBranch`, prefer `git ls-remote $CloneUrl refs/pull/{id}/*` + ADO UI; if unknown, use defaults `develop` → `main` and tell user to **edit the script** if ADO shows different branches. |
| **SHA match** | Phase 1.5 — only on turn 2+ after gate. ADO commit vs `git rev-parse HEAD`; user confirms PR **Commits** tab if no API auth. |
| **Gate** | Turn 1 ends with **AskQuestion** — no Phase 3 **in that same message**. **Immediately after** user picks **Review PR** in the form (= tool result `review`), auto-run Phase 1.5 + Phase 3; **never** pause for a second “proceed”. Teams “please review” is **not** gate skip on turn 1. |
| **PowerShell visibility** | The clone script is a **deliverable** for the user every time, not an internal agent step. Do **not** bury it under verification or review. |

## Phase 1 — Emit PowerShell (always)

Copy into user chat under **`## Step 1 — Clone and export diff`** (FIRST RESPONSE CONTRACT). Fill every variable; do not leave `{PrNumber}` placeholders.

```powershell
# ADO PR {PrNumber} — {short purpose}
# {SourceBranch} → {TargetBranch}

$PrNumber     = {PrNumber}
$RepoName     = '{RepoName}'
$SourceBranch = '{SourceBranch}'
$TargetBranch = '{TargetBranch}'
$WorkRoot     = 'C:\Users\rivef104\Documents\AWS\Azure'
$OutFile      = "C:\Users\rivef104\Desktop\ado-pr-$PrNumber.diff"
$CloneUrl     = '{CloneUrl}'

New-Item -ItemType Directory -Force -Path $WorkRoot | Out-Null
Set-Location $WorkRoot

if (-not (Test-Path (Join-Path $WorkRoot $RepoName))) {
    Write-Host "Cloning $RepoName (sign in if prompted)..."
    git clone $CloneUrl $RepoName
    if ($LASTEXITCODE -ne 0) { throw "Clone failed — complete ADO sign-in and retry." }
}

Set-Location (Join-Path $WorkRoot $RepoName)

git fetch origin
git checkout $SourceBranch
git pull origin $SourceBranch

Write-Host "`n--- diff stat ---"
git diff "origin/$TargetBranch...HEAD" --stat

git diff "origin/$TargetBranch...HEAD" | Set-Content -Path $OutFile -Encoding utf8
Write-Host "Wrote: $OutFile"
Write-Host "Clone path: $(Join-Path $WorkRoot $RepoName)"
Write-Host "Local HEAD: $(git rev-parse HEAD)"
```

**Prerequisites** (one line for user): Git, ADO sign-in (Git Credential Manager), VPN if required, run PowerShell outside `System32`.

After parsing inputs, append the **deploy-review-log** row (Phase 4) with URL, purpose, branches, Teams.

## Phase 1.5 — ADO vs local verification (always)

After Phase 1, agent outputs:

```text
ADO PR {n}: {sourceRefName} → {targetRefName}
ADO source commit: {sha}
Local HEAD:        {sha}
Match: YES | NO
Diff file: {OutFile} ({line count or stat summary})
```

Resolve source/target from ADO REST when possible (auth via existing browser/session may return 203/401 — then user pastes source commit from PR **Commits** tab once).

## Phase 2 — Gate (mandatory stop — end of turn 1)

After **Step 1 script** in chat (already shown — do not skip), run:

```powershell
Test-Path "C:\Users\rivef104\Documents\AWS\Azure\{RepoName}\.git"
```

Put result under **`## Step 2 — Clone status`** (`ClonePath = C:\Users\rivef104\Documents\AWS\Azure\{RepoName}`).

**Step 1 script appears in chat AND inside AskQuestion `prompt`.** If clone missing: note in Step 2. If clone exists: still show full script.

### AskQuestion (two options only)

See **Questions UI template** — options and labels are fixed.

If **AskQuestion** tool fails or is unavailable: chat **must** include full Step 1 + bold “Reply **Review PR** or **Skip**” (same script as would have been in the form prompt).

**Stop the assistant message** after `AskQuestion` on turn 1 only (before the user picks an option). Do not append review **before** the gate answer.

## Phase 2.5 — Gate answer → auto-continue (mandatory)

| Gate result | Next assistant turn (no extra user message required) |
|-------------|--------------------------------------------------------|
| **`review`** (Review PR in Questions) | Shell: fetch/checkout/diff if clone exists → **Phase 1.5** table → **Phase 3** (Summary, Strengths, Risks, Suggested ADO comment, voting reminder) → **`pr-review-log-sync`** |
| **`skip`** | Log **Logged only — export script shown** → **`pr-review-log-sync`**; one-line confirmation |
| **Review PR** in chat only (form failed) | Same as `review` |

**Forbidden after `review`:** “Reply **proceed** when ready”, “Say **clone completed** to continue”, or any second confirmation step.

If clone/diff missing but user chose **review**: still run Phase 3 from `.diff` on Desktop or partial clone; re-paste Step 1 only if there is **zero** local material.

## Quality check (agent self-check before sending turn 1)

- [ ] `CopyHelperFile` written; button label **Copy PowerShell**; button **top-left**
- [ ] `AskQuestion` **title** = `ADO PR {PrNumber}`
- [ ] `prompt` starts with `file:///...ado-pr-{n}-copy.html` then `1. Run this in PowerShell first`
- [ ] `prompt` contains fenced ```powershell with `git clone`, `Set-Content` to Desktop diff
- [ ] `prompt` ends with `Then choose:`
- [ ] Chat: `## Step 2` + `## Step 1` duplicate (no review sections)

## Phase 3 — Review (Review PR only)

1. Read local repo at `{WorkRoot}\{RepoName}`:
   - `git diff origin/{Target}...HEAD --stat`
   - Focus: `terraform/tfvars/qa.tfvars` (or env in purpose), `terraform/main.tf`, Lambda module `src.zip`, EventBridge, secrets, IAM, README.
2. Compare to prior MSTR infra PRs pattern: **placeholder `src.zip`**, Terraform `ignore_changes` on package → **app pipeline must deploy real code**.
3. Produce review sections:
   - **Summary** (purpose + what changes)
   - **Strengths** (bullets)
   - **Risks / questions** (severity)
   - **Suggested ADO comment** — paste-ready for Overview; mention **Approve with condition** if placeholder zip / pipeline go-live applies
4. **ADO voting reminder** (one short block): Overview comment ≠ approve; use **Reviewers → Approve** or comment dropdown **Approve**. See `reference.md`.

Do **not** click Approve in ADO for the user.

## Phase 4 — deploy-review-log (always after Phase 1; update after Phase 3)

Append one table row (do not delete history):

| Column | Content |
|--------|---------|
| Date | Today `YYYY-MM-DD` |
| PR | Markdown link to ADO PR URL |
| Platform | `Azure` (always for this skill) |
| **AWS target** | **`DEV`**, **`QA`**, or **`PRD`** — required. See **AWS target inference** below. |
| Purpose | User’s purpose line + branch (`source` → `target`) |
| Submitted by | Author from user/PR screenshot if known; else “(confirm in ADO)” |
| Your role | `Reviewer` |
| Status | `Open — export script sent` → after review: `Reviewed — ADO comment drafted` → after user approves in ADO: `Reviewed + approved (date)` |

### AWS target inference (ADO)

Full rules: **`ado-laap-pr-promotion-model.md`** (personal store path in **LDE-ELSA LAAP promotion model**).

| Signal | AWS target |
|--------|------------|
| **`feature/*` → `develop`**, or user/Teams says DEV, or purpose says **(DEV)** | **`DEV`** |
| **`develop` → `main`** promote (default LAAP path: QA+UAT+PROD together) | **`PRD`** |
| **`develop` → `main`** but purpose/title/tfvars **QA-only** (no prod), e.g. first QA infra land | **`QA`** |
| User says **“QA and PROD”** in one PR | **`PRD`** — note QA+UAT+PRD in Purpose |
| Ambiguous | Ask once in Phase 3 header; if `qa.tfvars` only → **`QA`**; if `prod.tfvars` or app promote → **`PRD`** |

**Do not** use branch `→ main` alone to mean “QA row” when standup policy treats promote PRs as higher-env gates (**default `PRD`**).

**Separate log rows:** If this PR is a **PRD** gate but an earlier **DEV** review for the same feature is already logged under a **different** ADO PR (e.g. 92025 DEV then 92261 PRD), **append a new row** — do not overwrite the DEV row or omit AWS target. Same for infra vs app: **different ADO PR numbers = different rows** even for one feature.

Include **Teams** in Status or appendix:

- If URL provided: `Teams: [label](url)`
- Else: `Teams: pending`

If PR already has a **Teams threads** subsection in the log, add a new `### ADO PR {n}` block under `## Teams threads (linked to log rows)` mirroring the 91446 / 91904 pattern (chat ID, message links, timeline when known).

After **every** Phase 4 append or status edit (turn 1 open row, Phase 3 review row, user-reported ADO approve, or **Skip**), run skill **`pr-review-log-sync`** in the **same turn** (turn 2+ always; turn 1 after initial log row).

## Phase 5 — Log + Confluence (mandatory)

Run **`pr-review-log-sync`** — do not defer unless MCP is down (report failure; local log still counts).

## Sisters / scope

- **GitHub PRs:** `github-author-pr-contributions`
- **Reviewer policy:** Fernando as reviewer before QA/UAT/PRD (same as token rotation / deactivation threads)
- **Jira:** link in Purpose when user provides key (e.g. DATAINF-9606)

## Reference

Detailed ADO UI steps (where to comment vs Approve): [reference.md](reference.md)

Confluence APSW folder sync: `confluence-apsw-sync.md` (personal agent store path in **Fixed paths** table).

## What not to do

- Do not skip **deploy-review-log** after Phase 1 or Phase 3.
- Do not skip **`pr-review-log-sync`** after any log change.

## Examples (user messages — no skill name)

**URL only**

```text
https://dev.azure.com/dtcise/LDE-ELSA/_git/mstr-tokenrotation.infrastructure/pullrequest/91904
```

**URL + purpose**

```text
https://dev.azure.com/dtcise/LDE-ELSA/_git/mstr-tokenrotation.infrastructure/pullrequest/91904
MSTR Token Rotation QA deployment (DATAINF-9606)
```

**URL + purpose + Teams**

```text
https://dev.azure.com/dtcise/LDE-ELSA/_git/mstr-userdeactivation.infrastructure/pullrequest/91446
Deploy User Deactivation Lambda to QA — DATAINF-8751
https://teams.microsoft.com/l/message/19%3A47b695b56f2d4cf08e6edfeed691807d%40thread.v2/1794842979563?...
```