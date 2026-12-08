"""Collect public repository metadata and byte-weighted language stats from GitHub."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

GITHUB_API_BASE = "https://api.github.com"


def _build_headers(token: str | None) -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "massabtw-engineering-dashboard",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _fetch_paginated_repos(
    session: requests.Session, username: str, timeout: int = 20
) -> list[dict[str, Any]]:
    repos: list[dict[str, Any]] = []
    page = 1
    while True:
        url = f"{GITHUB_API_BASE}/users/{username}/repos"
        params = {
            "per_page": 100,
            "page": page,
            "type": "owner",
            "sort": "updated",
        }
        resp = session.get(url, params=params, timeout=timeout)
        resp.raise_for_status()
        batch = resp.json()
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos


def _fetch_repo_languages(
    session: requests.Session, username: str, repo_name: str, timeout: int = 20
) -> dict[str, int]:
    url = f"{GITHUB_API_BASE}/repos/{username}/{repo_name}/languages"
    resp = session.get(url, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    return {str(k): int(v) for k, v in data.items()}


def collect_github_data(
    username: str, token: str | None = None, timeout: int = 20
) -> dict[str, Any]:
    """Collect public repository inventory and language byte distributions."""
    resolved_token = token if token is not None else os.environ.get("GITHUB_TOKEN")
    session = requests.Session()
    session.headers.update(_build_headers(resolved_token))

    raw_repos = _fetch_paginated_repos(session, username, timeout=timeout)
    public_repos = [r for r in raw_repos if not r.get("private", False)]

    collected: list[dict[str, Any]] = []
    for repo in public_repos:
        name = repo["name"]
        is_fork = bool(repo.get("fork", False))
        is_profile_repo = name.lower() == username.lower()

        languages: dict[str, int] = {}
        if not is_fork and not is_profile_repo:
            languages = _fetch_repo_languages(session, username, name, timeout=timeout)

        collected.append(
            {
                "name": name,
                "description": repo.get("description") or "",
                "fork": is_fork,
                "archived": bool(repo.get("archived", False)),
                "stars": int(repo.get("stargazers_count", 0)),
                "forks": int(repo.get("forks_count", 0)),
                "primary_language": repo.get("language") or "",
                "topics": list(repo.get("topics") or []),
                "updated_at": repo.get("updated_at") or "",
                "pushed_at": repo.get("pushed_at") or "",
                "languages": languages,
            }
        )

    return {
        "username": username,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "owned_public_count": len(public_repos),
        "repos": collected,
    }


def save_snapshot(snapshot: dict[str, Any], path: Path) -> None:
    """Persist collected GitHub snapshot as formatted JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
