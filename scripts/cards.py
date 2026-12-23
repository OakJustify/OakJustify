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
import re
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


_FONT_FILES = {
    (False, False): (
        "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ),
    (True, False): (
        "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ),
    (False, True): (
        "/usr/share/fonts/liberation/LiberationSans-Italic.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Oblique.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
    ),
    (True, True): (
        "/usr/share/fonts/liberation/LiberationSans-BoldItalic.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-BoldOblique.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf",
    ),
}
_FONT_CACHE: dict[tuple[int, bool, bool], object] = {}


def _font(size: int, bold: bool = False, italic: bool = False):
    key = (size, bold, italic)
    if key not in _FONT_CACHE:
        font = None
        try:
            from PIL import ImageFont

            for candidate in _FONT_FILES[(bold, italic)]:
                if pathlib.Path(candidate).exists():
                    font = ImageFont.truetype(candidate, size)
                    break
        except ImportError:
            pass
        _FONT_CACHE[key] = font
    return _FONT_CACHE[key]


def _measure(text: str, size: int, bold: bool = False, italic: bool = False) -> float:
    font = _font(size, bold, italic)
    if font is not None:
        return float(font.getlength(text))
    return len(text) * size * (0.56 if bold else 0.52)


def _parse_inline(markup: str) -> list[tuple[str, bool, bool]]:
    """Split **bold** and *italic* markers into styled runs."""
    runs: list[tuple[str, bool, bool]] = []
    pos = 0
    for match in re.finditer(r"\*\*(.+?)\*\*|\*(.+?)\*", markup):
        if match.start() > pos:
            runs.append((markup[pos : match.start()], False, False))
        if match.group(1) is not None:
            runs.append((match.group(1), True, False))
        else:
            runs.append((match.group(2), False, True))
        pos = match.end()
    if pos < len(markup):
        runs.append((markup[pos:], False, False))
    return runs


def _words(markup: str) -> list[list[tuple[str, bool, bool]]]:
    words: list[list[tuple[str, bool, bool]]] = []
    current: list[tuple[str, bool, bool]] = []

    def flush() -> None:
        nonlocal current
        if not current:
            return
        merged: list[tuple[str, bool, bool]] = []
        for text, bold, italic in current:
            if merged and merged[-1][1:] == (bold, italic):
                merged[-1] = (merged[-1][0] + text, bold, italic)
            else:
                merged.append((text, bold, italic))
        words.append(merged)
        current = []

    for text, bold, italic in _parse_inline(markup):
        for char in text:
            if char == " ":
                flush()
            else:
                current.append((char, bold, italic))
    flush()
    return words


def _word_width(word: list[tuple[str, bool, bool]], size: int) -> float:
    return sum(_measure(text, size, bold, italic) for text, bold, italic in word)


def _wrap(words: list[list[tuple[str, bool, bool]]], size: int, max_width: float):
    space = _measure(" ", size)
    lines: list[list[list[tuple[str, bool, bool]]]] = []
    line: list[list[tuple[str, bool, bool]]] = []
    width = 0.0
    for word in words:
        ww = _word_width(word, size)
        extra = ww if not line else space + ww
        if line and width + extra > max_width:
            lines.append(line)
            line = [word]
            width = ww
        else:
            line.append(word)
            width += extra
    if line:
        lines.append(line)
    return lines


def _svg_line(
    line: list[list[tuple[str, bool, bool]]],
    size: int,
    x_start: float,
    x_end: float,
    y: float,
    justify: bool,
) -> str:
    space = _measure(" ", size)
    widths = [_word_width(word, size) for word in line]
    gap = space
    if justify and len(line) > 1:
        gap = (x_end - x_start - sum(widths)) / (len(line) - 1)
    parts: list[str] = []
    x = x_start
    for index, word in enumerate(line):
        if index:
            parts.append(" ")
        inner: list[str] = []
        for text, bold, italic in word:
            if bold:
                inner.append(
                    f'<tspan fill="{GOLD}" font-weight="700">{escape(text)}</tspan>'
                )
            elif italic:
                inner.append(
                    f'<tspan fill="{PINK}" font-style="italic">{escape(text)}</tspan>'
                )
            else:
                inner.append(escape(text))
        parts.append(f'<tspan x="{x:.1f}">{"".join(inner)}</tspan>')
        x += widths[index] + gap
    return (
        f'<text y="{y}" font-family="{BODY}" font-size="{size}" '
        f'fill="{INK}">{"".join(parts)}</text>'
    )


ABOUT_PARAGRAPHS = [
    (28, 36, "Have you ever wondered what **magic** truly is?"),
    (
        19,
        31,
        "In the worlds of fantasy, magic is often portrayed as an **extraordinary force**—an "
        "art capable of bending reality, breathing life into the impossible, and turning the "
        "wildest of dreams into something tangible.",
    ),
    (19, 31, "But perhaps, in our world, magic has never been as far away as we might imagine."),
    (
        19,
        31,
        "To me, **programming** is one of its closest incarnations. It may lack enchanted "
        "spells, mystical symbols, and supernatural forces, yet it possesses something just "
        "as remarkable: the ability to transform abstract thoughts into tangible creations "
        "through nothing but **logic, knowledge, and imagination**.",
    ),
    (
        19,
        31,
        "Much like the world of *Witch Hat Atelier*, where magic is not a divine gift reserved "
        "for a chosen few but an intricate craft that anyone can learn, programming follows a "
        "similar philosophy.",
    ),
    (
        19,
        31,
        "For perhaps, magic was never about possessing extraordinary powers. It was always "
        "about learning how to turn what exists only in our **imagination** into "
        "**something real**.",
    ),
]


def about_svg() -> str:
    w = 1200
    icon = data_uri(ASSETS / "jane-icon.webp")
    x_start, x_end = 132, 1068
    max_width = x_end - x_start
    para_gap = 16

    blocks: list[tuple[int, int, list[str]]] = []
    y = 126.0
    for index, (size, line_height, markup) in enumerate(ABOUT_PARAGRAPHS):
        lines = _wrap(_words(markup), size, max_width)
        rendered: list[str] = []
        for line_index, line in enumerate(lines):
            is_last = line_index == len(lines) - 1
            rendered.append(
                _svg_line(line, size, x_start, x_end, y, justify=not is_last and size < 24)
            )
            y += line_height
        blocks.append((size, line_height, rendered))
        if index != len(ABOUT_PARAGRAPHS) - 1:
            y += para_gap
    h = int(round(y + 38))

    s = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        'aria-label="About OakJustify: a reflection on magic, programming, and Witch Hat Atelier">',
        defs(w, h, 18),
        *frame(w, h, 18),
        f'<rect x="24" y="24" width="4" height="{h - 48}" rx="2" fill="url(#accent)"/>',
        f'<g transform="translate(48,28)">'
        f'<rect width="64" height="64" rx="8" fill="{BG}" stroke="{RED}" stroke-width="2"/>'
        f'<image x="4" y="4" width="56" height="56" preserveAspectRatio="xMidYMid meet" '
        f'xlink:href="{icon}" href="{icon}"/>'
        "</g>",
        f'<text x="{x_start}" y="48" font-family="{MONO}" font-size="12" letter-spacing="3" '
        f'fill="{PINK}">AGENT FILE  //  ABOUT</text>',
    ]
    for _, _, rendered in blocks:
        s.extend(rendered)
    s.extend(
        [
            f'<path d="M{w - 34} {22} h12 v12" fill="none" stroke="{PINK}" '
            'stroke-width="2" opacity="0.75"/>',
            f'<path d="M34 {h - 22} h-12 v-12" fill="none" stroke="{PINK}" '
            'stroke-width="2" opacity="0.75"/>',
            "</svg>",
        ]
    )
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
