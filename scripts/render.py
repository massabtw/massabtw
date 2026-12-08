"""Render Uchiha Crimson Engineering Intelligence SVGs for GitHub Dark Mode."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

WIDTH = 880
FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', monospace"
FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif"

LANGUAGE_PALETTE = [
    "#DC2626",  # Crimson
    "#EF4444",  # Bright Red
    "#F87171",  # Light Crimson
    "#991B1B",  # Deep Red
    "#E4E4E7",  # Silver
    "#A1A1AA",  # Muted Zinc
    "#71717A",  # Slate Zinc
    "#3F3F46",  # Dark Zinc
]


def _esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def _grid_defs() -> str:
    return (
        "<defs>"
        '<pattern id="tech-grid" width="24" height="24" patternUnits="userSpaceOnUse">'
        '<path d="M 24 0 L 0 0 0 24" fill="none" stroke="#141418" stroke-width="1"/>'
        "</pattern>"
        "</defs>"
    )


def _frame(height: int) -> str:
    return (
        f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1}" rx="10" '
        'fill="#09090B" stroke="#27272A" stroke-width="1"/>'
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{height - 2}" rx="10" '
        'fill="url(#tech-grid)" opacity="0.65"/>'
    )


def _section_header(index: str, label: str, right_label: str) -> str:
    return (
        f'<rect x="24" y="22" width="34" height="20" rx="4" fill="#1F0A0A" stroke="#7F1D1D" stroke-width="1"/>'
        f'<text x="41" y="35.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#EF4444">{_esc(index)}</text>'
        f'<text x="68" y="35.5" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="#EF4444" letter-spacing="1.2">{_esc(label)}</text>'
        f'<text x="{WIDTH - 24}" y="35.5" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="#71717A">{_esc(right_label)}</text>'
    )


def _truncate(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 1].rstrip() + "…"


def render_overview_svg(metrics: dict[str, Any]) -> str:
    """Render card 01: Engineering Intelligence Overview."""
    height = 314
    username = str(metrics.get("username", "massabtw")).upper()
    eligible = int(metrics.get("eligible_count", 0))
    owned = int(metrics.get("owned_public_count", eligible))
    forks_excluded = int(metrics.get("fork_count", 0))
    archived = int(metrics.get("archived_count", 0))
    stars = int(metrics.get("total_stars", 0))
    community_forks = int(metrics.get("total_forks", 0))
    lang_count = int(metrics.get("language_count", 0))
    total_vol = str(metrics.get("formatted_total_bytes", "0 B"))
    top_lang = (metrics.get("languages") or [{}])[0].get("name", "N/A")
    recent = metrics.get("most_recent_repo")

    cards = [
        (
            "ELIGIBLE REPOS",
            str(eligible),
            f"{owned} public · {forks_excluded} forks · {archived} archived",
        ),
        (
            "TOTAL STARS",
            str(stars),
            f"Across {eligible} original projects",
        ),
        (
            "ACTIVE LANGUAGES",
            str(lang_count),
            f"Primary by bytes: {top_lang}",
        ),
        (
            "CODEBASE VOLUME",
            total_vol,
            f"{community_forks} community forks",
        ),
    ]

    card_w = 196
    gap = 16
    start_x = 24
    card_y = 114
    card_h = 128

    cards_svg = []
    for idx, (title, value, sub) in enumerate(cards):
        cx = start_x + idx * (card_w + gap)
        cards_svg.append(
            f'<rect x="{cx}" y="{card_y}" width="{card_w}" height="{card_h}" rx="8" fill="#0F0F12" stroke="#27272A" stroke-width="1"/>'
            f'<line x1="{cx + 1}" y1="{card_y + 1}" x2="{cx + card_w - 1}" y2="{card_y + 1}" stroke="#7F1D1D" stroke-width="1.5"/>'
            f'<text x="{cx + 16}" y="{card_y + 28}" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="#A1A1AA" letter-spacing="0.8">{_esc(title)}</text>'
            f'<text x="{cx + 16}" y="{card_y + 72}" font-family="{FONT_SANS}" font-size="28" font-weight="700" fill="#FAFAFA">{_esc(value)}</text>'
            f'<text x="{cx + 16}" y="{card_y + 106}" font-family="{FONT_SANS}" font-size="11" fill="#71717A">{_esc(_truncate(sub, 28))}</text>'
        )

    recent_text = (
        f"LATEST ACTIVITY: {recent['name']} ({recent['date']})"
        if recent and recent.get("name")
        else "LATEST ACTIVITY: NO PUBLIC REPOS"
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" '
        f'role="img" aria-label="{_esc(username)} — Engineering Intelligence Overview">'
        f"<title>{_esc(username)} — Engineering Intelligence Overview</title>"
        f"{_grid_defs()}"
        f"{_frame(height)}"
        f"{_section_header('01', f'{username} — ENGINEERING INTELLIGENCE', 'GITHUB TELEMETRY')}"
        f'<text x="24" y="68" font-family="{FONT_SANS}" font-size="21" font-weight="700" fill="#FAFAFA" letter-spacing="-0.3">Gabriel Massa</text>'
        f'<text x="24" y="90" font-family="{FONT_SANS}" font-size="12.5" fill="#A1A1AA">Backend architecture, developer tooling, distributed engines &amp; AI automation.</text>'
        + "".join(cards_svg)
        + f'<rect x="24" y="258" width="{WIDTH - 48}" height="34" rx="6" fill="#0F0F12" stroke="#27272A" stroke-width="1"/>'
        f'<circle cx="42" cy="275" r="4" fill="#DC2626"/>'
        f'<text x="56" y="279" font-family="{FONT_MONO}" font-size="11" fill="#E4E4E7">{_esc(recent_text)}</text>'
        f'<text x="{WIDTH - 40}" y="279" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="#71717A">BYTE-WEIGHTED TELEMETRY</text>'
        "</svg>"
    )


def render_languages_svg(metrics: dict[str, Any]) -> str:
    """Render card 02: Byte-Weighted Language Distribution."""
    languages = metrics.get("languages") or []
    top_langs = languages[:8]
    rows = (len(top_langs) + 1) // 2 if top_langs else 1
    height = 172 + rows * 34

    total_vol = str(metrics.get("formatted_total_bytes", "0 B"))
    bar_x = 24
    bar_y = 112
    bar_w = WIDTH - 48
    bar_h = 14

    segments_svg = []
    if top_langs:
        total_pct = sum(float(l.get("percentage", 0.0)) for l in top_langs) or 100.0
        cur_x = float(bar_x)
        for idx, lang in enumerate(top_langs):
            pct = float(lang.get("percentage", 0.0))
            seg_w = (pct / total_pct) * bar_w
            if idx == len(top_langs) - 1:
                seg_w = max(0.0, (bar_x + bar_w) - cur_x)
            color = LANGUAGE_PALETTE[idx % len(LANGUAGE_PALETTE)]
            if seg_w > 0.5:
                segments_svg.append(
                    f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="{bar_h}" fill="{color}"/>'
                )
            cur_x += seg_w
    else:
        segments_svg.append(
            f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="#27272A"/>'
        )

    items_svg = []
    col_w = 408
    col_gap = 16
    list_y = 152
    for idx, lang in enumerate(top_langs):
        col = idx % 2
        row = idx // 2
        lx = 24 + col * (col_w + col_gap)
        ly = list_y + row * 34
        color = LANGUAGE_PALETTE[idx % len(LANGUAGE_PALETTE)]
        name = _truncate(str(lang.get("name", "")), 20)
        pct = f"{float(lang.get('percentage', 0.0)):.1f}%"
        fbytes = str(lang.get("formatted_bytes", "0 B"))
        items_svg.append(
            f'<rect x="{lx}" y="{ly}" width="{col_w}" height="26" rx="5" fill="#0F0F12" stroke="#1F1F23" stroke-width="1"/>'
            f'<circle cx="{lx + 14}" cy="{ly + 13}" r="4.5" fill="{color}"/>'
            f'<text x="{lx + 28}" y="{ly + 17}" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="#FAFAFA">{_esc(name)}</text>'
            f'<text x="{lx + col_w - 78}" y="{ly + 17}" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="#71717A">{_esc(fbytes)}</text>'
            f'<text x="{lx + col_w - 14}" y="{ly + 17}" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="#EF4444">{_esc(pct)}</text>'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" '
        f'role="img" aria-label="Language Distribution (Byte-Weighted)">'
        "<title>Language Distribution (Byte-Weighted)</title>"
        f"{_grid_defs()}"
        f"{_frame(height)}"
        f"{_section_header('02', 'LANGUAGE DISTRIBUTION', f'{total_vol} TOTAL')}"
        f'<text x="24" y="72" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="#FAFAFA">Byte-Weighted Code Composition</text>'
        f'<text x="24" y="92" font-family="{FONT_SANS}" font-size="12" fill="#A1A1AA">Aggregated strictly by byte count from GitHub Languages API across eligible repositories.</text>'
        f'<clipPath id="bar-clip"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4"/></clipPath>'
        f'<g clip-path="url(#bar-clip)">{"".join(segments_svg)}</g>'
        + "".join(items_svg)
        + "</svg>"
    )


def render_domains_svg(metrics: dict[str, Any]) -> str:
    """Render card 03: Engineering Domains Classification."""
    domains = metrics.get("domains") or []
    rows = (len(domains) + 1) // 2 if domains else 1
    card_h = 74
    row_gap = 14
    height = 120 + rows * card_h + max(0, rows - 1) * row_gap + 22

    cards_svg = []
    col_w = 408
    col_gap = 16
    start_y = 110

    for idx, dom in enumerate(domains):
        col = idx % 2
        row = idx // 2
        dx = 24 + col * (col_w + col_gap)
        dy = start_y + row * (card_h + row_gap)
        title = _truncate(str(dom.get("name", "")), 34)
        repos = list(dom.get("repos") or [])
        count_label = f"{len(repos)} REPO" if len(repos) == 1 else f"{len(repos)} REPOS"
        repo_line = _truncate(" · ".join(repos), 52)
        cards_svg.append(
            f'<rect x="{dx}" y="{dy}" width="{col_w}" height="{card_h}" rx="8" fill="#0F0F12" stroke="#27272A" stroke-width="1"/>'
            f'<rect x="{dx + 1}" y="{dy + 12}" width="2.5" height="{card_h - 24}" rx="1" fill="#DC2626"/>'
            f'<text x="{dx + 16}" y="{dy + 28}" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="#FAFAFA">{_esc(title)}</text>'
            f'<rect x="{dx + col_w - 76}" y="{dy + 14}" width="62" height="18" rx="4" fill="#1F0A0A" stroke="#7F1D1D" stroke-width="1"/>'
            f'<text x="{dx + col_w - 45}" y="{dy + 26.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#EF4444">{_esc(count_label)}</text>'
            f'<text x="{dx + 16}" y="{dy + 53}" font-family="{FONT_MONO}" font-size="11" fill="#A1A1AA">{_esc(repo_line)}</text>'
        )

    dom_count = len(domains)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" '
        f'role="img" aria-label="Engineering Domains">'
        "<title>Engineering Domains</title>"
        f"{_grid_defs()}"
        f"{_frame(height)}"
        f"{_section_header('03', 'ENGINEERING DOMAINS', f'{dom_count} DOMAINS')}"
        f'<text x="24" y="72" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="#FAFAFA">Architectural &amp; System Capabilities</text>'
        f'<text x="24" y="92" font-family="{FONT_SANS}" font-size="12" fill="#A1A1AA">Repository classification grounded in project architecture, runtime stack, and metadata.</text>'
        + "".join(cards_svg)
        + "</svg>"
    )


def render_freshness_svg(metrics: dict[str, Any]) -> str:
    """Render card 04: Data Freshness Footer Bar."""
    height = 54
    eligible = int(metrics.get("eligible_count", 0))
    owned = int(metrics.get("owned_public_count", eligible))
    generated_at = str(metrics.get("generated_at", ""))
    updated_str = generated_at.replace("T", " ").replace("Z", " UTC") if generated_at else "UNKNOWN"

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" '
        f'role="img" aria-label="Data Freshness">'
        "<title>Data Freshness</title>"
        f"{_grid_defs()}"
        f"{_frame(height)}"
        f'<circle cx="28" cy="27" r="4" fill="#DC2626"/>'
        f'<text x="42" y="31" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="#E4E4E7">'
        f'PROCESSED: {eligible} ELIGIBLE / {owned} OWNED</text>'
        f'<text x="480" y="31" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" fill="#71717A">SOURCE: GITHUB REST API</text>'
        f'<text x="{WIDTH - 24}" y="31" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="#EF4444">{_esc(updated_str)}</text>'
        "</svg>"
    )


def render_all(metrics: dict[str, Any], output_dir: Path) -> list[Path]:
    """Render all 4 dashboard SVGs into output_dir and return created paths."""
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = {
        "overview.svg": render_overview_svg(metrics),
        "languages.svg": render_languages_svg(metrics),
        "domains.svg": render_domains_svg(metrics),
        "freshness.svg": render_freshness_svg(metrics),
    }
    paths: list[Path] = []
    for filename, content in outputs.items():
        target = output_dir / filename
        target.write_text(content + "\n", encoding="utf-8")
        paths.append(target)
    return paths
