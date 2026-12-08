"""Unit tests for the Engineering Intelligence dashboard pipeline."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.process import process_snapshot
from scripts.render import render_all


def _sample_snapshot() -> dict:
    return {
        "username": "massabtw",
        "generated_at": "2026-12-08T01:00:00Z",
        "owned_public_count": 6,
        "repos": [
            {
                "name": "massabtw",
                "description": "Profile repo",
                "fork": False,
                "archived": False,
                "stars": 0,
                "forks": 0,
                "languages": {},
                "pushed_at": "2026-12-08T00:00:00Z",
            },
            {
                "name": "some-fork",
                "description": "Forked repo",
                "fork": True,
                "archived": False,
                "stars": 99,
                "forks": 10,
                "languages": {"Rust": 999999},
                "pushed_at": "2026-12-07T00:00:00Z",
            },
            {
                "name": "specter",
                "description": "Semantic & Cross-Stack <Verifier>",
                "fork": False,
                "archived": False,
                "stars": 3,
                "forks": 1,
                "languages": {"C#": 60000, "TypeScript": 40000},
                "pushed_at": "2026-12-06T00:00:00Z",
            },
            {
                "name": "token-diet-mcp",
                "description": "MCP Server",
                "fork": False,
                "archived": False,
                "stars": 5,
                "forks": 0,
                "languages": {"TypeScript": 60000},
                "pushed_at": "2026-12-05T00:00:00Z",
            },
            {
                "name": "aether-db",
                "description": "DB Engine",
                "fork": False,
                "archived": False,
                "stars": 2,
                "forks": 0,
                "languages": {"TypeScript": 40000},
                "pushed_at": "2026-12-04T00:00:00Z",
            },
            {
                "name": "SmartBulk",
                "description": "Batch ingestion",
                "fork": False,
                "archived": True,
                "stars": 2,
                "forks": 0,
                "languages": {"C#": 40000},
                "pushed_at": "2026-11-15T00:00:00Z",
            },
        ],
    }


def test_process_excludes_profile_and_forks() -> None:
    metrics = process_snapshot(_sample_snapshot())
    assert metrics["owned_public_count"] == 6
    assert metrics["eligible_count"] == 4
    assert metrics["fork_count"] == 1
    assert metrics["archived_count"] == 1
    assert metrics["total_stars"] == 12
    assert metrics["total_forks"] == 1
    assert metrics["most_recent_repo"] == {"name": "specter", "date": "2026-12-06"}


def test_byte_weighted_languages_sum_and_order() -> None:
    metrics = process_snapshot(_sample_snapshot())
    langs = metrics["languages"]
    assert [l["name"] for l in langs] == ["TypeScript", "C#"]
    assert langs[0]["bytes"] == 140000
    assert langs[0]["percentage"] == 58.3
    assert langs[1]["bytes"] == 100000
    assert langs[1]["percentage"] == 41.7
    assert "Rust" not in [l["name"] for l in langs]


def test_domains_grouping() -> None:
    metrics = process_snapshot(_sample_snapshot())
    domain_map = {d["name"]: d["repos"] for d in metrics["domains"]}
    assert domain_map["Backend Architecture & Cross-Stack"] == ["specter"]
    assert domain_map["Developer Tooling & MCP"] == ["token-diet-mcp"]
    assert domain_map["Database & Distributed Systems"] == ["aether-db"]
    assert domain_map["Data Processing & Observability"] == ["SmartBulk"]
    assert metrics["unclassified_count"] == 0


def test_render_all_produces_valid_xml_svgs(tmp_path: Path) -> None:
    metrics = process_snapshot(_sample_snapshot())
    paths = render_all(metrics, tmp_path)
    assert len(paths) == 4
    for path in paths:
        content = path.read_text(encoding="utf-8")
        root = ET.fromstring(content)
        assert root.tag.endswith("svg")
        assert root.attrib["width"] == "880"
