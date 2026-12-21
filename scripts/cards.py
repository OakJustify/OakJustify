#!/usr/bin/env python3
"""
Build the visual cards used by README.md so the whole profile shares the same
Jane Doe palette and panel language as header.svg and chess.svg:

    assets/about.svg              -> about panel
    assets/work-title.svg         -> selected work section bar
    assets/work-learn-cpp.svg     -> project card 01
    assets/work-learn-cg.svg      -> project card 02
    assets/work-learn-godot.svg   -> project card 03
    assets/work-cpp-projects.svg  -> project card 04

The Jane Doe icon is embedded as a base64 data URI, so each card stays
self-contained when GitHub serves it through Camo.

    python3 cards.py
"""

from __future__ import annotations

import base64
import pathlib
from xml.sax.saxutils import escape

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"

BG = "#08080d"
PANEL = "#0d0d16"
BORDER = "#2a2a3c"
INK = "#e9e9f5"
MUTED = "#8a8aa6"
GOLD = "#ffd23f"
RED = "#e4324b"
PINK = "#ff5c8a"

DISPLAY = "Impact, 'Arial Black', 'Helvetica Neue', Helvetica, sans-serif"
MONO = "'Fira Code', 'JetBrains Mono', 'Courier New', monospace"
BODY = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"


def data_uri(path: pathlib.Path) -> str:
    mime = "image/webp" if path.suffix == ".webp" else "image/png"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def defs(w: int, h: int, radius: int) -> str:
    return (
        "<defs>"
        f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{PANEL}"/>'
        f'<stop offset="1" stop-color="{BG}"/>'
        "</linearGradient>"
        f'<linearGradient id="accent" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{RED}"/>'
        f'<stop offset="1" stop-color="{GOLD}"/>'
        "</linearGradient>"
        f'<radialGradient id="glow" cx="1" cy="0" r="1">'
        f'<stop offset="0" stop-color="{RED}" stop-opacity="0.22"/>'
        f'<stop offset="0.55" stop-color="{RED}" stop-opacity="0"/>'
        "</radialGradient>"
        f'<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M24 0H0V24" fill="none" stroke="{MUTED}" stroke-opacity="0.10" '
        'stroke-width="1"/>'
        "</pattern>"
        f'<clipPath id="clip"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>'
        "</defs>"
    )


def frame(w: int, h: int, radius: int) -> list[str]:
    return [
        f'<g clip-path="url(#clip)">',
        f'<rect width="{w}" height="{h}" fill="url(#bg)"/>',
        f'<rect width="{w}" height="{h}" fill="url(#grid)"/>',
        f'<rect width="{w}" height="{h}" fill="url(#glow)"/>',
        "</g>",
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{radius - 1}" '
        f'fill="none" stroke="{BORDER}" stroke-width="2"/>',
    ]


def about_svg() -> str:
    w, h = 1200, 176
    icon = data_uri(ASSETS / "jane-icon.webp")
    s = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        'aria-label="About OakJustify: learning computer science in public, low-level C++, game development from scratch">',
        defs(w, h, 18),
        *frame(w, h, 18),
        f'<rect x="24" y="24" width="4" height="{h - 48}" rx="2" fill="url(#accent)"/>',
        f'<g transform="translate(48,28)">'
        f'<rect width="64" height="64" rx="8" fill="{BG}" stroke="{RED}" stroke-width="2"/>'
        f'<image x="4" y="4" width="56" height="56" preserveAspectRatio="xMidYMid meet" '
        f'xlink:href="{icon}" href="{icon}"/>'
        "</g>",
        f'<text x="132" y="48" font-family="{MONO}" font-size="12" letter-spacing="3" '
        f'fill="{PINK}">AGENT FILE  //  ABOUT</text>',
        f'<text x="132" y="80" font-family="{BODY}" font-size="16" fill="{INK}">'
        f'Learning computer science in public — mostly through '
        f'<tspan fill="{GOLD}" font-weight="700">low-level C++</tspan> and '
        f'<tspan fill="{GOLD}" font-weight="700">building games from scratch</tspan>.'
        "</text>",
        f'<text x="132" y="106" font-family="{BODY}" font-size="16" fill="{INK}">'
        "I often draft with AI (vibe coding), then review and rebuild the code myself,"
        "</text>",
        f'<text x="132" y="132" font-family="{BODY}" font-size="16" fill="{INK}">'
        "because understanding it is the point."
        "</text>",
        f'<path d="M{w - 34} {22} h12 v12" fill="none" stroke="{PINK}" '
        'stroke-width="2" opacity="0.75"/>',
        f'<path d="M34 {h - 22} h-12 v-12" fill="none" stroke="{PINK}" '
        'stroke-width="2" opacity="0.75"/>',
        "</svg>",
    ]
    return "\n".join(s)


def work_title_svg() -> str:
    w, h = 1200, 56
    s = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="Selected work">',
        defs(w, h, 12),
        *frame(w, h, 12),
        f'<rect x="22" y="16" width="4" height="24" rx="2" fill="url(#accent)"/>',
        f'<text x="42" y="38" font-family="{DISPLAY}" font-size="28" letter-spacing="1.5" '
        f'fill="{INK}">SELECTED WORK</text>',
        f'<text x="{w - 24}" y="35" text-anchor="end" font-family="{MONO}" font-size="11" '
        f'letter-spacing="3" fill="{PINK}">REPOS  //  04</text>',
        "</svg>",
    ]
    return "\n".join(s)


PROJECTS = [
    ("01", "LEARN_CPP", "C++ learning journey", "work-learn-cpp.svg"),
    ("02", "LEARN_CG", "Computer graphics track", "work-learn-cg.svg"),
    ("03", "LEARN_GODOT", "Godot & GDScript experiments", "work-learn-godot.svg"),
    ("04", "CPP-PROJECTS", "C++ practice projects", "work-cpp-projects.svg"),
]


def project_svg(index: str, title: str, desc: str) -> str:
    w, h = 560, 136
    s = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="{escape(title)} — {escape(desc)}">',
        defs(w, h, 16),
        *frame(w, h, 16),
        f'<rect x="22" y="24" width="4" height="88" rx="2" fill="url(#accent)"/>',
        f'<text x="42" y="42" font-family="{MONO}" font-size="11" letter-spacing="3" '
        f'fill="{PINK}">REPO {index}</text>',
        f'<text x="42" y="78" font-family="{DISPLAY}" font-size="34" letter-spacing="1" '
        f'fill="{INK}">{escape(title)}</text>',
        f'<text x="42" y="104" font-family="{BODY}" font-size="14" fill="{MUTED}">'
        f"{escape(desc)}</text>",
        f'<text x="{w - 34}" y="108" text-anchor="end" font-family="{DISPLAY}" '
        f'font-size="26" fill="{GOLD}">↗</text>',
        f'<path d="M{w - 30} 22 h10 v10" fill="none" stroke="{PINK}" '
        'stroke-width="2" opacity="0.75"/>',
        "</svg>",
    ]
    return "\n".join(s)


def main() -> None:
    outputs: list[tuple[str, str]] = [
        ("about.svg", about_svg()),
        ("work-title.svg", work_title_svg()),
    ]
    for index, title, desc, filename in PROJECTS:
        outputs.append((filename, project_svg(index, title, desc)))

    for filename, content in outputs:
        out = ASSETS / filename
        out.write_text(content, encoding="utf-8")
        print(f"wrote {out}  ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
