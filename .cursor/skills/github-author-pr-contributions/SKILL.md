---
name: github-author-pr-contributions
description: >-
  AUTO-TRIGGER when the user asks to prepare, open, create, or push a GitHub PR
  they authored (e.g. sync skills to ads-dataenb-dataops-skills, gh pr create), or
  when the agent successfully runs gh pr create for Fernando. After the PR URL
  exists, mandatory deploy-review-log Author row and APSW Confluence sync via
  deploy-review-log-sync. Use with deploy-review-log-sync on merge follow-ups.
disable-model-invocation: false
---

# GitHub author PR — log + Confluence

Runs **after** branch push and **`gh pr create`** (or when the user pastes a PR they just opened that the agent prepared in-thread).

Sister skills: **`deploy-review-log-sync`** (procedure), **`pr-review-then-approve`** (when Fernando **reviews** someone else’s PR).

## Auto-start

| Trigger | Examples |
|---------|----------|
| Prepare / open PR | “open a PR”, “prepare the push to ads-dataenb-dataops-skills”, “create PR for this branch” |
| Agent completes create | Agent returns a `github.twdcgrid.net/.../pull/{n}` link after `gh pr create` |

**Not** this skill: bare **review** URLs with no author intent → `pr-review-then-approve`.

## Workflow

1. Complete git work user asked for (branch, commit, push, `gh pr create`) — user rules on commits still apply.
2. **`gh pr view`** — title, author, url, head SHA, state (for Purpose and Status).
3. **`deploy-review-log-sync`** — append row:

   | Your role | **Author** |
   | Status | **`Open`** — until merged |

4. Return PR URL to user **with** Confluence sync confirmation.

## Merge / close follow-up

When the user says merged, or agent verifies `state: MERGED` via `gh pr view`:

1. Append or update row → **`Merged`** with merge date from `mergedAt`.
2. Run **`deploy-review-log-sync`** again.

## What not to do

- Do not finish a “PR prepared” turn without log + Confluence.
- Do not use this skill for **Azure DevOps** author work (ADO is usually infra owned by others; log via `azure-devops-review` if Fernando reviews).