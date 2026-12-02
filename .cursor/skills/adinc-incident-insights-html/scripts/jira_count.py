"""Jira issue count for a JQL query (REST API v3 search/jql)."""
from __future__ import annotations

import json
from urllib.parse import quote
from urllib.request import Request, urlopen

from adinc_credentials import jira_auth_header, jira_base


def jira_count(jql: str, *, page_size: int = 100) -> int:
    """Count issues matching JQL (pages until nextPageToken is empty)."""
    total = 0
    page_token: str | None = None
    while True:
        params = [f"jql={quote(jql)}", f"maxResults={page_size}", "fields=key"]
        if page_token:
            params.append(f"nextPageToken={quote(page_token)}")
        url = f"{jira_base()}/rest/api/3/search/jql?{'&'.join(params)}"
        req = Request(
            url,
            headers={"Authorization": jira_auth_header(), "Accept": "application/json"},
            method="GET",
        )
        with urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        batch = data.get("issues") or []
        total += len(batch)
        page_token = data.get("nextPageToken")
        if not page_token or not batch:
            break
    return total