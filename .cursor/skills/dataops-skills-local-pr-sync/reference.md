# Data Ops skills local ↔ team repo — reference

## Paths (defaults)

| Role | Path |
|------|------|
| Local skills | `%USERPROFILE%\.cursor\skills` |
| Team repo clone | `%USERPROFILE%\Documents\AWS\Azure\ads-dataenb-dataops-skills` |
| Skills tree in repo | `ads-dataops-skills/skills/<skill-name>/` |
| TWDC GitHub | `github.twdcgrid.net` / `AdPlatformV2/ads-dataenb-dataops-skills` |

Override: `DATAOPS_SKILLS_LOCAL`, `DATAOPS_SKILLS_REPO`.

## Scan policy (`compare_dataops_skills.ps1`)

**Included**

1. Every skill **folder** on team `main` under `ads-dataops-skills/skills/`.
2. Every **local** folder whose name matches Data Ops / SKRULL / ADINC team work:
   - Prefixes: `dataops-`, `jira-skrull-`, `jira-adinc-`, `adinc-`, `oncall-handoff`
   - Standalone names: `analyze-pd`, `pd-triage`, `runbook-lookup`, `pagerduty-incident-identity`, `confluence-adinc-history`, `pipeline-docs-audit`

Examples picked up only locally today: `dataops-status-report`, `dataops-shift-summary`, `dataops-skrull-leads-weekly`, `adinc-teams-rca-chase`, `dataops-skills-local-pr-sync`.

**Excluded (never scan, never PR to this repo)**

ADIA / Analytics only:

`adia-status-report`, `analytics-status-report`, `jira-adia-tickets`, `rds-query`, `analytics-scripts-sync`

Other local folders (AIX CLIs, `github-*`, `deploy-*`, etc.) are **out of scope** unless they also appear on team repo `main`.

## Status values

| Status | Meaning |
|--------|---------|
| `in_sync` | Local matches repo `main` for that folder |
| `modified` | Both exist; content differs — PR candidate (local → repo) |
| `new_local` | Local only — not on repo `main` yet — PR candidate |
| `local_missing` | On repo `main` but no local folder — informational |

## PR conventions

- Branch: `sync/<topic>-YYYY-MM-DD`
- **README.md**: only if Fernando selects it (many PRs skip — #18, #20).
- After `gh pr create`: **`github-author-pr-contributions`** + **`pr-review-log-sync`**.

## Files never copied

`.env`, `*.pyc`, `__pycache__/`, `.DS_Store`, `node_modules/`