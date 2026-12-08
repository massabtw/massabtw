"""CLI entry point to collect GitHub telemetry and generate Uchiha dashboard SVGs."""

from __future__ import annotations

import os
from pathlib import Path

from scripts.collect import collect_github_data, save_snapshot
from scripts.process import process_snapshot
from scripts.render import render_all


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    username = os.environ.get("GITHUB_USERNAME", "massabtw")
    token = os.environ.get("GITHUB_TOKEN")

    snapshot = collect_github_data(username=username, token=token)
    save_snapshot(snapshot, root / "data" / "repository_snapshot.json")

    metrics = process_snapshot(snapshot)
    render_all(metrics, root / "assets" / "dashboard")


if __name__ == "__main__":
    main()
