"""Process GitHub snapshot into byte-weighted language metrics and engineering domains."""

from __future__ import annotations

from typing import Any

REPO_DOMAIN_MAP: dict[str, list[str]] = {
    "Backend Architecture & Cross-Stack": [
        "specter",
        "tessera",
        "InventoryOrderApi",
        "c--CryptoAPI",
        "NotifyHub",
        "controle-gastos",
    ],
    "Developer Tooling & MCP": [
        "token-diet-mcp",
        "dev-cortex-mcp",
        "tsukuyomi-focus",
    ],
    "Database & Distributed Systems": [
        "aether-db",
        "chronos-multiverse",
        "synapse-twin",
    ],
    "AI & Automation": [
        "nexus-os",
        "workflow-ia",
        "job-agent",
    ],
    "Data Processing & Observability": [
        "SmartBulk",
        "HealthCheck-Watcher",
        "banco-de-dados-compostaqui-",
    ],
    "Web & Creative Builds": [
        "universo-isabela",
        "portfolio-irala",
    ],
}


def format_bytes(num_bytes: int) -> str:
    """Format byte count into human-readable B / KB / MB string."""
    if num_bytes >= 1_048_576:
        return f"{num_bytes / 1_048_576:.2f} MB"
    if num_bytes >= 1_024:
        return f"{num_bytes / 1_024:.1f} KB"
    return f"{num_bytes} B"


def process_snapshot(snapshot: dict[str, Any]) -> dict[str, Any]:
    """Compute eligible repository metrics, byte-weighted languages, and domain groups."""
    username = snapshot.get("username", "massabtw")
    repos = snapshot.get("repos", [])
    owned_public_count = int(snapshot.get("owned_public_count", len(repos)))

    fork_count = sum(1 for r in repos if r.get("fork"))
    archived_count = sum(1 for r in repos if r.get("archived"))

    eligible_repos = [
        r
        for r in repos
        if not r.get("fork", False)
        and str(r.get("name", "")).lower() != username.lower()
    ]

    total_stars = sum(int(r.get("stars", 0)) for r in eligible_repos)
    total_forks = sum(int(r.get("forks", 0)) for r in eligible_repos)

    lang_totals: dict[str, int] = {}
    for repo in eligible_repos:
        for lang, byte_count in (repo.get("languages") or {}).items():
            lang_totals[lang] = lang_totals.get(lang, 0) + int(byte_count)

    total_bytes = sum(lang_totals.values())
    sorted_langs = sorted(lang_totals.items(), key=lambda kv: (-kv[1], kv[0]))

    languages: list[dict[str, Any]] = []
    for lang, byte_count in sorted_langs:
        pct = round((byte_count / total_bytes) * 100, 1) if total_bytes > 0 else 0.0
        languages.append(
            {
                "name": lang,
                "bytes": byte_count,
                "formatted_bytes": format_bytes(byte_count),
                "percentage": pct,
            }
        )

    eligible_by_name = {r["name"]: r for r in eligible_repos}
    domains: list[dict[str, Any]] = []
    classified: set[str] = set()

    for domain_name, ordered_repos in REPO_DOMAIN_MAP.items():
        matched = [name for name in ordered_repos if name in eligible_by_name]
        if matched:
            domains.append({"name": domain_name, "repos": matched})
            classified.update(matched)

    unclassified_count = sum(1 for name in eligible_by_name if name not in classified)

    most_recent_repo: dict[str, str] | None = None
    if eligible_repos:
        latest = max(
            eligible_repos,
            key=lambda r: (r.get("pushed_at") or "", r.get("updated_at") or "", r.get("name") or ""),
        )
        ts = latest.get("pushed_at") or latest.get("updated_at") or ""
        most_recent_repo = {
            "name": latest["name"],
            "date": ts[:10] if ts else "",
        }

    return {
        "username": username,
        "generated_at": snapshot.get("generated_at", ""),
        "owned_public_count": owned_public_count,
        "eligible_count": len(eligible_repos),
        "fork_count": fork_count,
        "archived_count": archived_count,
        "total_stars": total_stars,
        "total_forks": total_forks,
        "total_bytes": total_bytes,
        "formatted_total_bytes": format_bytes(total_bytes),
        "language_count": len(languages),
        "languages": languages,
        "domains": domains,
        "unclassified_count": unclassified_count,
        "most_recent_repo": most_recent_repo,
    }
