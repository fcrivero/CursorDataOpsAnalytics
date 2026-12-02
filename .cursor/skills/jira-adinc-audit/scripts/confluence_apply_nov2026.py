"""Fetch ADSO Confluence pages, apply Nov 2026 patches, publish (uses local .env — do not commit)."""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from patch_confluence_storage import patch_dbx, patch_priority

ENV_PATH = Path(
    r"C:\Users\rivef104\Documents\AI\MCP-Cursor\confluence-mcp-server-main\.env"
)


def load_env(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def api_request(
    base: str,
    auth: str,
    method: str,
    path: str,
    data: dict | None = None,
) -> dict:
    url = base.rstrip("/") + path
    body = None
    headers = {
        "Authorization": f"Basic {auth}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    if data is not None:
        body = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def basic_auth_header(username: str, token: str) -> str:
    import base64

    raw = f"{username}:{token}".encode("utf-8")
    return base64.b64encode(raw).decode("ascii")


def get_storage(page_id: str, base: str, auth: str) -> tuple[str, str, int]:
    page = api_request(
        base,
        auth,
        "GET",
        f"/wiki/rest/api/content/{page_id}?expand=body.storage,version",
    )
    title = page["title"]
    version = int(page["version"]["number"])
    storage = page["body"]["storage"]["value"]
    return title, storage, version


def update_page(
    page_id: str,
    title: str,
    storage: str,
    version: int,
    base: str,
    auth: str,
    message: str,
) -> int:
    payload = {
        "id": page_id,
        "type": "page",
        "title": title,
        "version": {"number": version + 1, "message": message},
        "body": {
            "storage": {
                "value": storage,
                "representation": "storage",
            }
        },
    }
    api_request(
        base,
        auth,
        "PUT",
        f"/wiki/rest/api/content/{page_id}",
        payload,
    )
    return version + 1


def main() -> int:
    env = load_env(ENV_PATH)
    username = env["CONFLUENCE_USERNAME"]
    token = env["CONFLUENCE_TOKEN"]
    base = env["CONFLUENCE_SERVER"]
    auth = basic_auth_header(username, token)

    pages = [
        (
            "3216040216",
            "priority",
            "ADINC Priority Framework: MISSED_SLA decoupled from Jira Priority (Nov 2026)",
        ),
        (
            "3214953957",
            "dbx",
            "DBX metrics: four timestamps mandatory on every ADINC ticket (Nov 2026)",
        ),
    ]
    for page_id, mode, msg in pages:
        title, storage, ver = get_storage(page_id, base, auth)
        if mode == "priority":
            new_body = patch_priority(storage)
        else:
            new_body = patch_dbx(storage)
        if new_body == storage:
            print(f"{page_id}: no changes")
            continue
        new_ver = update_page(page_id, title, new_body, ver, base, auth, msg)
        print(f"{page_id}: updated to version {new_ver}")

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except urllib.error.HTTPError as e:
        print(e.read().decode("utf-8", errors="replace"), file=sys.stderr)
        raise SystemExit(1)