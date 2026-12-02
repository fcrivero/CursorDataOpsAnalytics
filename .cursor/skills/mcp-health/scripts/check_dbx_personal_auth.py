#!/usr/bin/env python3
"""Check Databricks CLI auth as the interactive user (distinct from ads-databricks MCP)."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_PROFILES = ["gen-dev-uw2"]
LOGIN_HINT_RE = re.compile(
    r"databricks auth login(?:\s+--profile\s+(\S+))?",
    re.IGNORECASE,
)


def skill_root() -> Path:
    return Path(__file__).resolve().parent.parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--profiles-file",
        default=str(skill_root() / "dbx_profiles.json"),
        help="JSON file with {\"profiles\": [\"gen-dev-uw2\", ...]} (default: skill dbx_profiles.json)",
    )
    parser.add_argument(
        "--profile",
        action="append",
        dest="profiles_override",
        metavar="NAME",
        help="Check only this profile (repeatable); overrides dbx_profiles.json",
    )
    parser.add_argument(
        "--audit-all-dbx",
        action="store_true",
        help="Deep: list valid/total for every profile in `dbx --agent profiles` (not used in routine health)",
    )
    parser.add_argument(
        "--skip-probe",
        action="store_true",
        help="Auth describe only; skip current-user API probe",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    return parser.parse_args()


def load_health_profiles(args: argparse.Namespace) -> tuple[list[str], str]:
    if args.profiles_override:
        return list(dict.fromkeys(args.profiles_override)), "cli --profile"

    env_list = os.environ.get("MCP_HEALTH_DBX_PROFILES")
    if env_list:
        names = [p.strip() for p in env_list.split(",") if p.strip()]
        if names:
            return names, "MCP_HEALTH_DBX_PROFILES"

    config_path = Path(args.profiles_file)
    if config_path.is_file():
        try:
            data = json.loads(config_path.read_text(encoding="utf-8"))
            names = [str(p).strip() for p in (data.get("profiles") or []) if str(p).strip()]
            if names:
                return names, str(config_path)
        except (json.JSONDecodeError, OSError):
            pass

    return list(DEFAULT_PROFILES), "built-in default"


def which(name: str) -> str | None:
    return shutil.which(name)


def run_capture(cmd: list[str], timeout: int = 90) -> tuple[int, str, str]:
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
        return result.returncode, (result.stdout or "").strip(), (result.stderr or "").strip()
    except subprocess.TimeoutExpired:
        return -1, "", "timed out"
    except OSError as exc:
        return -1, "", str(exc)


def run_json_cli(cli: str, args: list[str], timeout: int = 60) -> tuple[dict[str, Any] | None, str | None]:
    code, stdout, stderr = run_capture([cli, *args], timeout=timeout)
    if not stdout:
        return None, stderr or f"exit {code}"
    try:
        payload = json.loads(stdout)
    except json.JSONDecodeError:
        return None, stdout[:200] or stderr[:200]
    if code != 0 and payload.get("status") != "success":
        return payload, str(payload.get("error") or stderr or f"exit {code}")
    return payload, None


def extract_login_hint(text: str) -> str | None:
    match = LOGIN_HINT_RE.search(text)
    if not match:
        return None
    profile = match.group(1)
    if profile:
        return f"databricks auth login --profile {profile}"
    return "databricks auth login"


def check_profile(databricks_cli: str, profile: str, skip_probe: bool) -> dict[str, Any]:
    row: dict[str, Any] = {
        "profile": profile,
        "health": "Unknown",
        "auth": "Unknown",
        "connectivity": "Not tested" if skip_probe else "Unknown",
        "host": "",
        "account": "",
        "notes": "",
        "remediation": "",
    }

    code, _stdout, stderr = run_capture(
        [databricks_cli, "auth", "describe", "--profile", profile],
        timeout=45,
    )
    combined = "\n".join(part for part in (_stdout, stderr) if part)

    if "host:" in combined:
        for line in combined.splitlines():
            if "host:" in line:
                row["host"] = line.split("host:", 1)[1].strip().split(" ", 1)[0]
                break

    if code == 0 and "refresh token is invalid" not in combined.lower():
        row["auth"] = "Valid"
    else:
        row["auth"] = "Needs Auth"
        row["health"] = "Needs Auth"
        row["connectivity"] = "Blocked"
        hint = extract_login_hint(combined) or f"databricks auth login --profile {profile}"
        row["remediation"] = hint
        row["notes"] = (
            "Personal CLI OAuth (SQL warehouse / dbx as you). "
            "Independent of ads-databricks MCP service auth."
        )
        if "refresh token is invalid" in combined.lower():
            row["notes"] += " Refresh token invalid."
        return row

    if skip_probe:
        row["health"] = "Authenticated"
        row["connectivity"] = "Skipped"
        row["notes"] = "Auth describe OK. Run without --skip-probe for current-user probe."
        return row

    code, stdout, stderr = run_capture(
        [databricks_cli, "current-user", "me", "--profile", profile],
        timeout=60,
    )
    if code == 0 and stdout:
        try:
            me = json.loads(stdout)
            row["account"] = str(me.get("userName") or me.get("emails", [{}])[0] or "")
        except json.JSONDecodeError:
            row["account"] = ""
        row["health"] = "Healthy"
        row["connectivity"] = "OK"
        row["notes"] = "Live API as you (current-user me)."
        return row

    combined = "\n".join(part for part in (stdout, stderr) if part)
    row["health"] = "Degraded"
    row["connectivity"] = "Probe failed"
    hint = extract_login_hint(combined)
    if hint:
        row["remediation"] = hint
    row["notes"] = (combined.splitlines()[0] if combined else "current-user probe failed")[:200]
    return row


def audit_all_dbx_profiles(dbx_cli: str) -> dict[str, Any] | None:
    payload, err = run_json_cli(dbx_cli, ["--agent", "profiles"], timeout=45)
    if not payload or payload.get("status") != "success":
        return {"error": err or "profiles command failed", "valid_count": 0, "total": 0, "profiles": []}
    profiles = (payload.get("data") or {}).get("profiles") or []
    valid = sum(1 for p in profiles if p.get("valid"))
    return {
        "valid_count": valid,
        "total": len(profiles),
        "profiles": [
            {"name": p.get("name"), "valid": bool(p.get("valid")), "host": p.get("host")}
            for p in profiles
        ],
    }


def main() -> int:
    args = parse_args()
    dbx_cli = which("dbx")
    databricks_cli = which("databricks")
    profile_names, profile_source = load_health_profiles(args)

    platform: dict[str, Any] = {
        "dbx_on_path": bool(dbx_cli),
        "databricks_on_path": bool(databricks_cli),
        "dbx_cli": dbx_cli,
        "databricks_cli": databricks_cli,
    }

    if not databricks_cli:
        rows = [
            {
                "profile": name,
                "health": "Not Installed",
                "auth": "CLI missing",
                "connectivity": "N/A",
                "host": "",
                "account": "",
                "notes": "Install Databricks CLI or ensure `databricks` is on PATH.",
                "remediation": "Install official Databricks CLI (dbx delegates to it).",
            }
            for name in profile_names
        ]
        out = {
            "scanned_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "platform": platform,
            "profile_source": profile_source,
            "profiles_checked": profile_names,
            "mcp_note": "user-ads-databricks MCP may still be Healthy; it uses platform HTTP auth, not CLI profiles.",
            "profiles": rows,
            "audit_all_dbx": None,
            "summary": {
                "healthy": 0,
                "total": len(profile_names),
                "needs_attention": profile_names,
            },
        }
        print(json.dumps(out, indent=2))
        return 0

    rows = [check_profile(databricks_cli, name, args.skip_probe) for name in profile_names]
    healthy = sum(1 for r in rows if r["health"] in ("Healthy", "Authenticated"))
    needs = [r["profile"] for r in rows if r["health"] not in ("Healthy", "Authenticated")]

    audit = None
    if args.audit_all_dbx and dbx_cli:
        audit = audit_all_dbx_profiles(dbx_cli)

    out = {
        "scanned_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "platform": platform,
        "profile_source": profile_source,
        "profiles_checked": profile_names,
        "mcp_note": (
            "Compare with catalog `user-ads-databricks`: MCP ready = metadata/service OAuth; "
            "this section = SQL and dbx commands as your user for profiles listed in dbx_profiles.json only."
        ),
        "profiles": rows,
        "audit_all_dbx": audit,
        "summary": {
            "healthy": healthy,
            "total": len(profile_names),
            "needs_attention": needs,
        },
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())