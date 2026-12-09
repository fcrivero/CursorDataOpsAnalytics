# Data Ops skills local ↔ team repo — reference

## Paths (defaults)

| Role | Path |
|------|------|
| Local skills | `%USERPROFILE%\.cursor\skills` |
| Team repo clone | `%USERPROFILE%\Documents\AWS\Azure\ads-dataenb-dataops-skills` |
| Skills tree in repo | `ads-dataops-skills/skills/<skill-name>/` |

Env: `DATAOPS_SKILLS_LOCAL`, `DATAOPS_SKILLS_REPO`.

## What `dataops skills` scans

**Authoritative list:** [scripts/fernando_scan_list.txt](scripts/fernando_scan_list.txt) — edit to add/remove folders.

| Included | Excluded |
|----------|----------|
| Your authored team-repo skills + local workflow (`dataops-status-report`, `dataops-skrull-leads-weekly`, …) | **ADIA/Analytics** (hard-coded) |
| | **Team skills not on the list** — e.g. `dataops-pd-triage`, `dataops-pd-triage-agent`, `analyze-pd`, `jira-skrull-audit` |

## Status values

| Status | Meaning |
|--------|---------|
| `in_sync` | Local matches repo `main` |
| `modified` | Both exist; content differs — PR candidate |
| `new_local` | Local only — PR candidate |
| `local_missing` | On scan list + on repo but no local folder |

## PR conventions

Branch `sync/<topic>-YYYY-MM-DD`; README optional; then `github-author-pr-contributions` + deploy log.

## Files never copied

`.env`, `__pycache__/`, `.DS_Store`, `node_modules/`