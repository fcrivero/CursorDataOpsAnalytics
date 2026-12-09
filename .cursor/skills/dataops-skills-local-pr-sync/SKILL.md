---
name: dataops-skills-local-pr-sync
description: >-
  Compares Fernando's Data Ops skills (scripts/fernando_scan_list.txt) in
  ~/.cursor/skills to ads-dataenb-dataops-skills on github.twdcgrid.net. Skips
  ADIA/Analytics and team-only skills (e.g. dataops-pd-triage, jira-skrull-*).
  Shows diffs, optional multi-select PR sync. AUTO-TRIGGER on **dataops skills**.
---

# Data Ops skills — local vs team repo + optional PR

## Invocation

| Fernando says | Action |
|---------------|--------|
| **`dataops skills`** | Run this skill immediately (compare → report → optional PR selection). |
| `data ops skills` | Same |
| `dataops-skills-local-pr-sync` | Same (full skill name) |

**Direction:** local (`~/.cursor/skills`) → clone → feature branch → PR. Never repo → home unless Fernando explicitly asks.

**Team repo:** `AdPlatformV2/ads-dataenb-dataops-skills`  
**Default clone:** `~/Documents/AWS/Azure/ads-dataenb-dataops-skills`  
**Target path in repo:** `ads-dataops-skills/skills/<skill-name>/`

Scan list: [scripts/fernando_scan_list.txt](scripts/fernando_scan_list.txt). Paths: [reference.md](reference.md). **Never** scan team skills (Dmytro triage, `analyze-pd`, `jira-skrull-*`, `pagerduty-incident-identity`, …) unless Fernando adds them to the scan list.

---

## Step 0 — Preconditions

1. VPN / access to `github.twdcgrid.net`.
2. `gh auth status` includes `github.twdcgrid.net`.
3. If clone missing:

```powershell
gh repo clone AdPlatformV2/ads-dataenb-dataops-skills "$env:USERPROFILE\Documents\AWS\Azure\ads-dataenb-dataops-skills"
```

---

## Step 1 — Compare (always)

Run with pull so `main` is current:

```powershell
& "$env:USERPROFILE\.cursor\skills\dataops-skills-local-pr-sync\scripts\compare_dataops_skills.ps1" -Pull
```

Parse JSON. If `repoWarnings` is non-empty, fix (clone, fetch) before promising a PR.

---

## Step 2 — Present differences

Render a **summary table** for Fernando:

| Skill | Status | Files changed (summary) | Warning |
|-------|--------|-------------------------|---------|
| … | `in_sync` / `modified` / `new_local` / `local_missing` | counts or top paths from `diff` | `teamOverwriteWarning` if set |

**Status meanings**

- **`modified`** — local ≠ repo `main` (candidate for PR).
- **`new_local`** — folder on disk, not on repo `main` (candidate for PR).
- **`in_sync`** — nothing to publish for this skill.
- **`local_missing`** — on repo but not in local junction (informational only).

For each **`modified`** or **`new_local`** skill with a non-empty `diff`, show:

- `diff.addedInLocal` (new files locally)
- `diff.changed`
- `diff.onlyInRepo` (files only on repo — copying local does **not** delete these unless Fernando manually removes them)

Optionally run a short content preview for one file Fernando cares about:

```powershell
git -C "$env:USERPROFILE\Documents\AWS\Azure\ads-dataenb-dataops-skills" diff --no-index --ignore-cr-at-eol `
  "$env:USERPROFILE\.cursor\skills\<skill>\<file>" `
  "$env:USERPROFILE\Documents\AWS\Azure\ads-dataenb-dataops-skills\ads-dataops-skills\skills\<skill>\<file>"
```

Note `analyticsSkipped` from JSON (ADIA/Analytics — not scanned).

Do **not** show repo-only team skills (not on scan list). **`local_missing`** only if a scan-list name is on repo but missing locally (rare).

Sort the table: **`modified` / `new_local` first**, then `in_sync` (or collapse in_sync to a count if long).

If **no** skill has `selectableForPr: true`, stop after the table: **“All scanned Data Ops/SKRULL skills match team `main` (or only repo-only / local-missing gaps).”**

---

## Step 3 — Fernando selects what goes in the PR (required)

Use **`AskQuestion`** with **`allow_multiple: true`**.

**Question:** “Which skills should I copy into the team repo and open a PR for?”

**Options:** one option per skill where `selectableForPr` is true. Label pattern:

`(Recommended if only one changed) <skill-name> — <status> — <N> file(s) changed`

Always include:

- **`report_only`** — “Report only — do not open a PR” (default if user only asked to “check” / “show diff”)

**Second question** (only if at least one skill selected besides report_only):

“Include root **README.md** catalog update for selected skills?”

- **`no_readme`** — (Recommended) Skip README — matches PRs #18 and #20.
- **`yes_readme`** — Edit `README.md` catalog rows for selected skills.

Do **not** open a PR until Fernando selects at least one skill (and not `report_only` alone).

---

## Step 4 — Copy selection into clone

Dry-run first if Fernando asked to preview:

```powershell
& "$env:USERPROFILE\.cursor\skills\dataops-skills-local-pr-sync\scripts\copy_skills_to_repo.ps1" `
  -SkillNames @('skill-a','skill-b') -DryRun
```

Then copy:

```powershell
& "$env:USERPROFILE\.cursor\skills\dataops-skills-local-pr-sync\scripts\copy_skills_to_repo.ps1" `
  -SkillNames @('skill-a','skill-b')
```

**Never** copy `.env`, `__pycache__`, or ADIA/Analytics skills (copy script blocks analytics exclude list only).

If **`yes_readme`**: update `README.md` skill table minimally for selected skills; do not unrelated edits.

Show `git -C <repo> status` and `git diff --stat` before commit.

---

## Step 5 — Branch, commit, PR

1. `git -C <repo> checkout main` && `git pull origin main`
2. Branch: `sync/<topic>-YYYY-MM-DD` (e.g. `sync/adinc-audit-2026-12-08`)
3. **Ask Fernando** for commit message **or** propose one sentence focused on *why* (user git rules: commit only when confirmed for this PR flow — after selection, ask once: “Proceed with commit and PR?” with yes/no).
4. Stage only intended paths under `ads-dataops-skills/skills/` and optional `README.md`.
5. Commit; push:

```powershell
$env:GH_HOST = 'github.twdcgrid.net'
git -C <repo> push -u origin HEAD
gh pr create --repo AdPlatformV2/ads-dataenb-dataops-skills --title "..." --body "..."
```

PR body template:

```markdown
## Summary
- Sync local authored skill(s): …

## Skills included
- [ ] `skill-name` — new | updated

## Test plan
- [ ] `./install.sh` dry review (optional)
- [ ] Skill paths and cross-links intact under `ads-dataops-skills/skills/`
```

6. After PR URL exists, run **`github-author-pr-contributions`** then **`pr-review-log-sync`** (Author, Status **Open**).

---

## Step 6 — Safety

- If `teamOverwriteWarning` is set for a selected skill, repeat the warning in the PR description and confirm Fernando still selected it.
- Do **not** run `install.sh` repo → home.
- Team-maintained skills (`dataops-pd-triage`, etc.) may be included when Fernando selects them — surface `teamOverwriteWarning` if someone else last committed on `main`.
- Secrets: if diff touches `.env` or credentials, **block** PR and tell Fernando to remove them from local skill folders.

---

## Quick triggers

| User says | Action |
|-----------|--------|
| **`dataops skills`** | Steps 1–2; then AskQuestion (include **report_only** if they did not ask for a PR) |
| “check local skills vs dataops repo” | Steps 1–2, then AskQuestion with **report_only** default |
| “sync my skills to ads-dataenb-dataops-skills” | Full flow through PR |
| “what changed locally since my last PR” | Step 1 + compare to Fernando’s last merged PR via `gh pr list --author @me` (authored skills only) |

---

## Scripts

| Script | Purpose |
|--------|---------|
| [scripts/compare_dataops_skills.ps1](scripts/compare_dataops_skills.ps1) | JSON diff report |
| [scripts/copy_skills_to_repo.ps1](scripts/copy_skills_to_repo.ps1) | Copy selected folders into clone |