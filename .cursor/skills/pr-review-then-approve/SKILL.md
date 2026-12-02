---
name: pr-review-then-approve
description: >-
  AUTO-TRIGGER: Run immediately when the user message is only (or mainly) a GitHub
  pull request URL or link (github.com, github.twdcgrid.net), or says review then
  approve / approve this PR. Fetch PR via gh, write review, append deploy-review-log,
  sync APSW Confluence folder, show a suggested approval comment, then approve only
  on explicit user yes. Always pair log + Confluence via deploy-review-log-sync.
  AUTO-TRIGGER on user text/images that Fernando already approved a GitHub PR —
  log + Confluence only (no gh approve).
disable-model-invocation: false
---

# PR review then optional approve

End-to-end workflow: **fetch PR → review → log → Confluence sync → suggested comment → stop → approve only on explicit instruction.**

## Auto-start (minimal input)

Start this skill **without** waiting for the user to name it when **any** of these match:

| Trigger | Examples |
|---------|----------|
| **Bare PR URL** | `https://github.twdcgrid.net/AdPlatformV2/ads-dataenb-dataops-skills/pull/15` |
| **URL + host path** | Same link with one short line (“check this”, “thoughts?”) |
| **Explicit phrase** | “review then approve”, “PR review and approve”, “review this PR” |

If the message is **only** a PR link, treat that as **full intent** to run this workflow (review + log + suggested comment; approve only after user confirms).

Do **not** confuse with **dataops-pd-incident-analysis** (bare **PD#** / PagerDuty URL) — those are incident IDs, not GitHub PR URLs.

## Auto-start — user already approved on GitHub (text or image)

When Fernando reports he **already approved** (or image shows **APPROVED** / green review), **do not** re-run a full review or `gh pr review --approve` unless he asks.

| Trigger | Examples |
|---------|----------|
| **Text** | “I approved #8”, “approved the GitHub PR”, “approve is done on analytics#8” |
| **Image** | Screenshot of GitHub PR with **Approved** review state |
| **Text + URL** | PR link + “already approved” |

**Same turn:**

1. Optional: `gh pr view` to confirm `APPROVED` / `mergedAt` (do not block on auth failure — user report stands).
2. Update or append **`deploy-review-log.md`** → **`Reviewed + approved (YYYY-MM-DD)`** (or **`Merged`** if merged).
3. Run **`deploy-review-log-sync`**.
4. One-line confirmation with Confluence link — **no** approve gate question.

## Prerequisites

- Shell with **`gh`** authenticated for the PR’s host (e.g. set `GH_HOST` for `github.twdcgrid.net`).
- User rules apply: only create git commits when asked; **approving a PR mutates GitHub** — do it only in **Phase 3**.
- **Deploy & review log** (personal store — always update):

  `C:\Users\rivef104\AppData\Local\Cursor\AgentStores\cursor_agent_stores\t15944373-u320312924\files\deploy-review-log.md`

- **Log + Confluence (mandatory):** follow skill **`deploy-review-log-sync`** and `confluence-apsw-sync.md` in the personal agent store. Folder: [F.Rivero's Code Contributions](https://disney-enterprise.atlassian.net/wiki/spaces/APSW/folder/3221644493).

## Phase 1 — Ingest the PR

1. From the user message, take the **PR URL** or `owner/repo` + number.
2. Set host if needed, for example:

   ` $env:GH_HOST='github.twdcgrid.net' ` (PowerShell) when the URL is on TWDC Grid.

3. Fetch at least:
   - `gh pr view <url|n> --repo <repo> --json number,title,state,url,author,isDraft,createdAt,mergedAt,commits,reviewRequests,reviews,statusCheckRollup,body`
   - `gh pr diff …` (or `gh api` if diff is huge — summarize by file and highlight risky hunks).
   - Optional: `gh api repos/{owner}/{repo}/pulls/{n}/comments` for inline threads.
4. If the PR is **merged/closed** or **draft**, say so and do not offer approve unless the user still wants a retrospective review only.

## Jenkins check — waive for SKRULL / AIDA

Fernando’s teams **do not use Jenkins** as a real merge gate for **SKRULL** or **AIDA** work. Norfolk often still reports **`continuous-integration/jenkins/branch`** (or “This commit cannot be built”) on TWDC Grid PRs — **treat as informational only** unless the user says otherwise.

| Do | Don’t |
|----|--------|
| Note Jenkins fail in one line under **Check status** with **waived** | Flag Jenkins as **Important**, block approve, or say merge is blocked **because of Jenkins** |
| Run `gh pr checks` and report Scraap, CodeIQ, required **human** reviews | Suggest fixing Jenkins before approve/merge for SKRULL/AIDA PRs |
| Log: `Jenkins ERROR — waived (SKRULL/AIDA)` when applicable | Imply the user must get Jenkins green for yearly review credit |

**Repos commonly in scope** (not exhaustive — use judgment from PR title/Jira `SKRULL-*`, `ADIA-*`, team repo names):

- `AdPlatformV2/ads-dataenb-dataops-skills` and other **Data Ops skills** repos
- Work tied to **SKRULL** or **AIDA** Jira / Confluence / analytics deliverables Fernando owns

**Out of scope for waive:** If the user explicitly asks to fix Jenkins, or the repo is clearly a **Norfolk/Jenkins-gated** service (not SKRULL/AIDA), report failing Jenkins normally.

## Phase 2 — Review output (mandatory stop)

Produce a concise review for the user. Use this structure:

1. **Summary** — what the PR does in one or two sentences (include **purpose**: why the change exists, not only file names).
2. **Strengths** — bullet list when applicable.
3. **Risks / issues** — severity labels: Critical / Important / Minor / Question (or the user’s usual scale).
4. **Check status** — Scraap, CodeIQ, required reviewers; apply **Jenkins waive** (see above) for SKRULL/AIDA repos.
5. **Suggested approval comment** — **Always include.** Short GitHub-ready block for the approve box: positive summary + optional non-blocking follow-ups. This is **mandatory every run**; never skip because the user only pasted a URL. The user may edit or replace it entirely before approve.

Then **always** append one row to **`deploy-review-log.md`** (same table format as existing rows):

| Column | How to fill |
|--------|-------------|
| **Date** | Today (`YYYY-MM-DD`) |
| **PR** | Markdown link to the PR |
| **Platform** | `GitHub` for `github.twdcgrid.net` (and AIX); `Azure` for `dev.azure.com` ADO PRs |
| **Purpose** | One line — business/ops or engineering goal |
| **Submitted by** | PR author login + display name if available |
| **Your role** | `Reviewer` (or `Author` if Fernando opened it) |
| **Status** | `Reviewed — pending your approve` (or `Reviewed only` if user already said skip approve). After Phase 3 approve, **edit this row** to `Reviewed + approved (YYYY-MM-DD)`. |

If the PR is already in the log, **add a new row** for this review pass (do not delete history).

**Immediately run Phase 2b — Confluence sync** (same turn, before the approve question).

Then **stop and ask** exactly:

> Do you want to **approve** this PR on GitHub?
> - Reply **`no`** / **`skip`** to leave it at the review only (log row stays as reviewed, not approved).
> - Reply **`yes`** and paste the **exact comment body** you want on the approval (copy/edit **Suggested approval comment**).
> - Or reply **`yes, use suggested`** to approve with the **Suggested approval comment** verbatim.

Do **not** run `gh pr review --approve` until Phase 3 conditions are met.

## Phase 2b — Log + Confluence sync (mandatory)

Run **every time** Phase 2 adds or edits a log row. Run skill **`deploy-review-log-sync`** (same turn). Do **not** skip because the user did not ask. If MCP fails, say so and continue with review + approve gate.

## Phase 3 — Approve (only after explicit yes + body)

**Precondition:** **Suggested approval comment** was already shown in Phase 2 in this thread. If the user jumps straight to “approve” without a prior suggestion in this run, output the suggestion **first**, then ask once for confirmation or pasted body.

Run only when **both** are true:

1. The user clearly approves going ahead (e.g. “yes”, “approve”, “yes use suggested”).
2. Either:
   - they pasted the **final** comment body for the approval, or
   - they said **use suggested** / **use the suggested comment** and the agent still has that exact text.

Command (adapt URL/repo/number):

```powershell
$env:GH_HOST='github.twdcgrid.net'   # if applicable
gh pr review <number-or-url> --repo owner/repo --approve --body @'
<paste user’s final approval comment verbatim>
'@
```

Use a here-string or file for multi-line bodies so quotes stay faithful.

After success:

1. Confirm PR link and **APPROVED** review state.
2. **Update the log row** for this PR pass to `Reviewed + approved (YYYY-MM-DD)`.
3. **Run Phase 2b — Confluence sync** again for the approval status change.
4. One-line reminder that merge may still require other reviewers or non-waived checks (not Jenkins for SKRULL/AIDA unless user cares).

## Edge cases

- **Wrong host / auth errors**: say what failed; do not retry auth flows repeatedly; user fixes `gh auth`.
- **User approves without pasting body and does not say “use suggested”**: show **Suggested approval comment** again and ask once for exact comment or “use suggested”.
- **Partial reuse**: user’s pasted text wins even if it only reuses part of the draft.
- **Enterprise**: respect existing user rules (e.g. Disney `github.twdcgrid.net`); never push or merge unless explicitly asked (this skill only approves when instructed).
- **ADO / Azure DevOps PR URLs**: if `gh` cannot fetch, say so; still add a log row noting ADO and that review was offline.

## What not to do

- Do not approve without explicit post-review confirmation.
- Do not approve **without having shown** **Suggested approval comment** in this conversation (same skill run).
- Do not skip the **deploy-review-log** append after Phase 2.
- Do not skip **`deploy-review-log-sync`** after any log append or status edit.
- Do not substitute paraphrased approval text for what the user pasted unless they asked for “suggested verbatim”.
- Do not request or store secrets; PR bodies stay in the chat or `gh` output only.