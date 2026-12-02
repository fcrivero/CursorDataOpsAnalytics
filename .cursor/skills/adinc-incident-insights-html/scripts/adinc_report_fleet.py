"""Report fleet buckets for Incident Insights (ADSO Data Pipelines + title brackets).

Authority: https://disney-enterprise.atlassian.net/wiki/spaces/ADSO/pages/192841195/Data+Pipelines
Title brackets: jira-adinc-audit adinc_title_format.py / jira-adinc-tickets reference.
"""
from __future__ import annotations

import re
from collections import defaultdict

WAITING_FOR_RCA = "Waiting for RCA"
OTHER_FLEET_LABEL = "Other"  # legacy; report HTML does not roll named fleets into Other

# PIPELINE values that always map to a fixed report label (not raw Jira string).
PIPELINE_REPORT_FLEET: dict[str, str] = {
    "Goldmine - Delivery/Supply/Prg": "BI Addressable",
    "Disney O&O - DRR": "BI Linear",
    "BI Goldmine": "BI Addressable",
    "BI Ralph": "BI Addressable",
    "D+ - International - Ralph": "BI Addressable",
}

TITLE_BRACKETS = re.compile(
    r"^\[AP\]\[([^\]]+)\]\[([^\]]+)\]",
    re.IGNORECASE,
)

# Substrings in summary/DAG when PIPELINE is Waiting for RCA / blank / NA.
_LINEAR_SUMMARY_HINTS = (
    "[linear]",
    "unified_cpm_linear",
    "uaplinear",
    "linear_",
    "drr",
    "dhxp",
    "datg_digital",
)


def _from_title_brackets(summary: str) -> str | None:
    m = TITLE_BRACKETS.match((summary or "").strip())
    if not m:
        return None
    team, sub = m.group(1).strip().upper(), m.group(2).strip().upper()
    if team == "LINEAR" or sub == "LINEAR" or sub.startswith("LINEAR"):
        return "BI Linear"
    # [AP][BI][DRR], [AP][BI][DRR-DHXP], etc. — always BI Linear (not raw pipeline).
    if team == "BI" and (sub == "DRR" or sub.startswith("DRR") or "DRR" in sub):
        return "BI Linear"
    if sub.endswith("DHXP") or "-DHXP" in sub:
        return "BI Linear"
    return None


def _is_bi_addressable_pipeline(pipeline: str, source_system: str) -> bool:
    pipe = (pipeline or "").strip()
    src = (source_system or "").strip()
    if pipe in PIPELINE_REPORT_FLEET and PIPELINE_REPORT_FLEET[pipe] == "BI Addressable":
        return True
    if src in {"BI Goldmine", "BI Ralph"}:
        return True
    blob = f"{pipe} {src}"
    if "Goldmine" in blob or "Ralph" in blob or pipe.startswith("D+"):
        return True
    return False


def fleet_all_buckets(
    issues: list[dict],
    *,
    internal_only: bool = True,
) -> list[tuple[str, list[dict]]]:
    """One bucket per report fleet label (PIPELINE / Data Pipelines mapping) — no top-N Other rollup."""
    by_fleet: dict[str, list[dict]] = defaultdict(list)
    for i in issues:
        if internal_only and not i.get("internal"):
            continue
        by_fleet[i.get("fleet") or "Unspecified"].append(i)
    if not by_fleet:
        return []
    return sorted(by_fleet.items(), key=lambda x: (-len(x[1]), x[0]))


def fleet_summary_buckets(
    issues: list[dict],
    *,
    internal_only: bool = True,
) -> list[tuple[str, list[dict]]]:
    """Alias for table, drill-down, and donuts — every fleet keeps its own bucket."""
    return fleet_all_buckets(issues, internal_only=internal_only)


def _from_summary_heuristic(summary: str, dag: str | None) -> str | None:
    blob = f"{summary or ''} {dag or ''}".lower()
    if any(h in blob for h in _LINEAR_SUMMARY_HINTS):
        return "BI Linear"
    return None


def resolve_report_fleet(
    *,
    pipeline: str,
    source_system: str,
    summary: str,
    dag: str | None = None,
) -> tuple[str, str]:
    """Return (report_fleet_label, fleet_raw_key)."""
    pipe = (pipeline or "").strip()
    src = (source_system or "").strip()

    if pipe in PIPELINE_REPORT_FLEET:
        return PIPELINE_REPORT_FLEET[pipe], pipe

    if pipe.startswith("Linear - "):
        return "BI Linear", pipe

    if src in {"Linear BI", "BI DRR"}:
        return "BI Linear", src or pipe

    if _is_bi_addressable_pipeline(pipe, src):
        return "BI Addressable", pipe or src

    # Title / summary: DRR, Linear, DHXP → BI Linear even when PIPELINE is set (INC monthly review rule).
    hit = _from_title_brackets(summary) or _from_summary_heuristic(summary, dag)
    if hit:
        return hit, pipe or hit

    if pipe == WAITING_FOR_RCA or not pipe or pipe.upper() in {"NA", "N/A"}:
        if src:
            return src, src
        return WAITING_FOR_RCA if not pipe else pipe, pipe or "NA"

    if pipe:
        return pipe, pipe

    if src:
        return src, src
    return "Unspecified", "Unspecified"