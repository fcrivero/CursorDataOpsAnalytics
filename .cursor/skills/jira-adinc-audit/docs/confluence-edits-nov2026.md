# Confluence edits — paste into ADSO pages (Nov 2026)

Use when MCP page edit is not run. Fernando authored; apply via Confluence editor or approved publish.

## DBX Dashboard — Incident Metrics (page `3214953957`)

**Section 1 (Scope)** — add bullet:

- All four Description timestamp fields (`START_TIME`, `DETECT_TIME`, `MITIGATED_TIME`, `RESOLVED_TIME`) are **mandatory on every ADINC ticket** (including historical backfill). They are **not optional** for metrics or audit. Lines may appear **anywhere** in the Description as `KEY: value`.

**Section 5.1** — replace “optional seconds and EST or EDT” bot validation text with:

- FIELD is required and must look like `2026-11-20 09:42 EST` or `2026-11-20 09:42 ET` (`YYYY-MM-DD HH:MM`, optional `:SS`, **EST** or **ET** suffix for Ads Data audit).

**Section 5.3** — add bullet:

- **Mandatory:** No ADINC ticket is metrics-complete without all four keys populated. Partial backfill fails Date/Time Verification.

**Section 6 Backfill** — change to:

- **Backfill (required):** All ADINC tickets must receive all four timestamp lines; squad leads own backfill in parallel with priority (see Priority Framework).

## ADINC Incident Priority Framework (page `3216040216`)

**New subsection after Section 2 table (or Section 3 intro):**

### MISSED_SLA and Jira Priority

`MISSED_SLA` (`Y` / `N`) in the ADINC Description records whether a **pipeline or data SLA** was missed. It **does not** automatically set or audit Jira **Priority**. Assign **P1–P5** using the business criteria in Section 2 (revenue, customer impact, platform scale, etc.). DataOps does **not** treat `MISSED_SLA=Y` as “must be P1.”

**Cross-link:** [DBX Dashboard timestamps](https://disney-enterprise.atlassian.net/wiki/spaces/ADSO/pages/3214953957)