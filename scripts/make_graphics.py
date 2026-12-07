#!/usr/bin/env python3
"""Regenerates the diagrams in assets/ (light and dark SVG). No dependencies: python3 scripts/make_graphics.py"""
# ── svg kit: a small, dependency-free set of helpers for clean, Apple-style diagrams ─────────────────────────
# Light and dark themes, system font stack, soft cards, Apple system colours. Every graphic is generated, so it
# can be reproduced and, where it shows data, regenerated from that data.
from __future__ import annotations

import html
from pathlib import Path

SANS = '-apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Segoe UI", Inter, Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, "SF Mono", SFMono-Regular, Menlo, Consolas, monospace'

THEMES = {
    "light": dict(
        bg0="#fbfbfd", bg1="#f2f2f7", card="#ffffff", edge="#e5e5ea", text="#1d1d1f", sub="#6e6e73", faint="#aeaeb2",
        track="#e8e8ed", shadow=0.07, chip="#f5f5f7",
        blue="#007aff", green="#34c759", orange="#ff9500", pink="#ff2d55", purple="#af52de", teal="#30b0c7",
        indigo="#5856d6", yellow="#d4a000", red="#ff3b30", mint="#00a99d", cyan="#32ade6", brown="#a2845e",
        ink=dict(blue="#0062cc", green="#248a3d", orange="#b25000", pink="#d30f45", purple="#8944ab", teal="#00809a",
                 indigo="#4a48c0", yellow="#8a6500", red="#d70015", mint="#007a72", cyan="#0071a4", brown="#7f6a4d", faint="#6e6e73"),
    ),
    "dark": dict(
        bg0="#1c1c1e", bg1="#000000", card="#2c2c2e", edge="#3a3a3c", text="#f5f5f7", sub="#a1a1a6", faint="#636366",
        track="#3a3a3c", shadow=0.5, chip="#38383a",
        blue="#0a84ff", green="#30d158", orange="#ff9f0a", pink="#ff375f", purple="#bf5af2", teal="#40c8e0",
        indigo="#5e5ce6", yellow="#ffd60a", red="#ff453a", mint="#63e6e2", cyan="#64d2ff", brown="#ac8e68",
        ink=dict(blue="#0a84ff", green="#30d158", orange="#ff9f0a", pink="#ff375f", purple="#bf5af2", teal="#40c8e0",
                 indigo="#7d7aff", yellow="#ffd60a", red="#ff453a", mint="#63e6e2", cyan="#64d2ff", brown="#ac8e68", faint="#a1a1a6"),
    ),
}


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def wrap(text: str, width: int) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    if line:
        lines.append(line)
    return lines


def text_width(s: str, size: float, mono: bool = False, weight: int = 400) -> float:
    k = 0.60 if mono else (0.56 if weight < 600 else 0.585)
    return len(s) * size * k


class Canvas:
    def __init__(self, w: int, h: int, theme: str, title: str, desc: str, radius: int = 28):
        self.w, self.h, self.t, self.name = w, h, THEMES[theme], theme
        self.title, self.desc, self.radius = title, desc, radius
        self.parts: list[str] = []
        self.defs: list[str] = []

    # primitives ---------------------------------------------------------------------------------------------
    def add(self, s: str):
        self.parts.append(s)

    def text(self, x, y, s, size=16, weight=400, fill=None, anchor="start", mono=False, opacity=None, spacing=None):
        fill = fill or self.t["text"]
        fam = MONO if mono else SANS
        extra = (f' opacity="{opacity}"' if opacity is not None else "") + (f' letter-spacing="{spacing}"' if spacing is not None else "")
        self.add(f'<text x="{x}" y="{y}" font-family=\'{fam}\' font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{esc(s)}</text>')

    def lines(self, x, y, rows: list[str], size=15, weight=400, fill=None, anchor="start", lh=1.35, mono=False):
        for i, row in enumerate(rows):
            self.text(x, y + i * size * lh, row, size, weight, fill, anchor, mono)

    def rect(self, x, y, w, h, r=16, fill=None, stroke=None, sw=1, shadow=False, opacity=None):
        fill = fill or self.t["card"]
        attrs = f'fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{sw}"' if stroke else "") + (f' opacity="{opacity}"' if opacity is not None else "") + (' filter="url(#sh)"' if shadow else "")
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" {attrs}/>')

    def card(self, x, y, w, h, r=20, fill=None):
        # Default cards: soft vertical fill and a gradient hairline (lit top edge in dark mode).
        self.rect(x, y, w, h, r, fill=fill or "url(#cf)", stroke="url(#ce)", shadow=True)

    def dot(self, cx, cy, r, color):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>')

    def pill(self, x, y, label, color=None, size=13, weight=600, mono=False, pad=12, h=None, fill=None, anchor="start", text_fill=None):
        w = text_width(label, size, mono, weight) + pad * 2
        h = h or size + 14
        x0 = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x)
        color = color or self.t["sub"]
        self.rect(x0, y, w, h, r=h / 2, fill=fill or self.t["chip"])
        self.text(x0 + w / 2, y + h / 2 + size * 0.35, label, size, weight, text_fill or color, "middle", mono)
        return w

    def badge(self, x, y, label, color, size=12):
        w = text_width(label, size, False, 700) + 18
        self.rect(x, y, w, size + 10, r=(size + 10) / 2, fill=color, opacity=0.14)
        self.text(x + w / 2, y + (size + 10) / 2 + size * 0.35, label, size, 700, color, "middle")
        return w

    def arrow(self, x1, y1, x2, y2, color=None, sw=2, head=7):
        color = color or self.t["faint"]
        import math
        a = math.atan2(y2 - y1, x2 - x1)
        bx, by = x2 - math.cos(a) * 1.5, y2 - math.sin(a) * 1.5
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{bx}" y2="{by}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>')
        p1 = (x2 - head * math.cos(a - 0.5), y2 - head * math.sin(a - 0.5))
        p2 = (x2 - head * math.cos(a + 0.5), y2 - head * math.sin(a + 0.5))
        self.add(f'<path d="M{p1[0]:.1f} {p1[1]:.1f} L{x2} {y2} L{p2[0]:.1f} {p2[1]:.1f}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')

    def elbow(self, x1, y1, x2, y2, color=None, sw=2):
        """Right, then up/down, then right into the target, with rounded corners."""
        color = color or self.t["faint"]
        mid = (x1 + x2) / 2
        r = min(10, abs(y2 - y1) / 2)
        sgn = 1 if y2 > y1 else -1
        d = f"M{x1} {y1} H{mid - r} Q{mid} {y1} {mid} {y1 + sgn * r} V{y2 - sgn * r} Q{mid} {y2} {mid + r} {y2} H{x2 - 2}"
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>')
        self.add(f'<path d="M{x2 - 7} {y2 - 4} L{x2} {y2} L{x2 - 7} {y2 + 4}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')

    # output -------------------------------------------------------------------------------------------------
    def svg(self) -> str:
        t, dark = self.t, self.name == "dark"
        # kit v2: layered shadow, gradient card fill and hairline, faint two-colour glow behind everything.
        a1, a2 = (0.55, 0.6) if dark else (0.075, 0.06)
        glow = (0.2, 0.12) if dark else (0.07, 0.05)
        card_top, card_bot = (("#323234", "#28282a") if dark else ("#ffffff", "#fcfcfd"))
        edge_top, edge_bot = (("#5a5a5e", "#323234") if dark else ("#e3e3e8", "#d6d6dc"))
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{esc(self.title)}</title><desc id="d">{esc(self.desc)}</desc>'
            f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["bg0"]}"/><stop offset="1" stop-color="{t["bg1"]}"/></linearGradient>'
            f'<radialGradient id="g1" cx="0.12" cy="0" r="0.75"><stop offset="0" stop-color="{t["blue"]}" stop-opacity="{glow[0]}"/><stop offset="1" stop-color="{t["blue"]}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="g2" cx="0.95" cy="0.05" r="0.6"><stop offset="0" stop-color="{t["purple"]}" stop-opacity="{glow[1]}"/><stop offset="1" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="cf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{card_top}"/><stop offset="1" stop-color="{card_bot}"/></linearGradient>'
            f'<linearGradient id="ce" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{edge_top}"/><stop offset="1" stop-color="{edge_bot}"/></linearGradient>'
            f'<filter id="sh" x="-10%" y="-12%" width="120%" height="140%">'
            f'<feGaussianBlur in="SourceAlpha" stdDeviation="14" result="b1"/><feOffset in="b1" dy="10" result="o1"/>'
            f'<feComponentTransfer in="o1" result="s1"><feFuncA type="linear" slope="{a1}"/></feComponentTransfer>'
            f'<feGaussianBlur in="SourceAlpha" stdDeviation="1" result="b2"/><feOffset in="b2" dy="1" result="o2"/>'
            f'<feComponentTransfer in="o2" result="s2"><feFuncA type="linear" slope="{a2}"/></feComponentTransfer>'
            f'<feMerge><feMergeNode in="s1"/><feMergeNode in="s2"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            + "".join(self.defs)
            + "</defs>"
            f'<rect width="{self.w}" height="{self.h}" rx="{self.radius}" fill="url(#bg)"/>'
            f'<rect width="{self.w}" height="{self.h}" rx="{self.radius}" fill="url(#g1)"/>'
            f'<rect width="{self.w}" height="{self.h}" rx="{self.radius}" fill="url(#g2)"/>'
            f'<rect x=".5" y=".5" width="{self.w - 1}" height="{self.h - 1}" rx="{self.radius}" fill="none" stroke="{t["edge"]}"/>'
        )
        return head + "".join(self.parts) + "</svg>\n"


def header(c: Canvas, title: str, subtitle: str, x=56, y=82, size=40):
    # Display type: tight tracking on the title, as Apple sets large headlines.
    c.text(x, y, title, size, 700, c.t["text"], spacing=round(-size * 0.022, 2))
    c.text(x, y + 34, subtitle, 18, 400, c.t["sub"], spacing=-0.1)


def build(out: Path, name: str, make, *args):
    """make(theme) -> Canvas. Writes <name>-light.svg and <name>-dark.svg."""
    out.mkdir(parents=True, exist_ok=True)
    for theme in ("light", "dark"):
        (out / f"{name}-{theme}.svg").write_text(make(theme, *args).svg(), encoding="utf-8")


def picture(name: str, alt: str, folder="assets", width="100%") -> str:
    return (
        f'<p align="center">\n  <picture>\n'
        f'    <source media="(prefers-color-scheme: dark)" srcset="{folder}/{name}-dark.svg">\n'
        f'    <img src="{folder}/{name}-light.svg" alt="{esc(alt)}" width="{width}">\n'
        f'  </picture>\n</p>\n'
    )


def ink(c, color):
    for k, v in c.t.items():
        if v == color and k != 'ink' and k in c.t['ink']:
            return c.t['ink'][k]
    return color


COLUMNS = [
    ("Learn", "blue", [
        ("AI in construction", "What works, what data|you need, a 90-day plan"),
        ("Data migration", "Move systems without|losing a cent")]),
    ("Data and records", "green", [
        ("Construction data", "Cost codes, units, waste|factors, glossary"),
        ("Project records", "RFIs, submittals, change|events, daily logs")]),
    ("Build with", "indigo", [
        ("bim2data", "IFC, DXF, DWG to Excel,|SQL, take-off, estimates"),
        ("revit-mcp", "Revit for any AI client:|renders, safe edits"),
        ("construction-mcp", "Offline MCP: CPM, pay|apps, calculators")]),
    ("Work with AI", "purple", [
        ("Agent skills", "46 skills for Claude|Code, Codex, Cursor"),
        ("Prompts", "28 prompts for ChatGPT,|Claude and Gemini"),
        ("ConstructBench", "Open benchmark of AI|on construction work")]),
    ("Find more", "orange", [
        ("Open source tools", "106 verified tools,|each with a caveat"),
        ("Takeoff AI", "44 projects for takeoff|and estimating, verified"),
        ("MCP servers", "Verified MCP servers for|Revit, IFC, Procore")]),
]


def make_ecosystem(theme):
    W, H = 1200, 640
    n = sum(len(r) for _, _, r in COLUMNS)
    c = Canvas(W, H, theme, "The Constructelligence open source family",
               f"{n} open source repositories in five groups: "
               + "; ".join(f"{g}: " + ", ".join(t for t, _ in r) for g, _, r in COLUMNS) + ".")
    t = c.t
    header(c, "Open source for people who run jobs",
           "Guides, data, tools, prompts and skills. Free, and honest about their limits.", y=84)
    w, gap = 206, 14
    x0 = (W - (5 * w + 4 * gap)) / 2
    for i, (group, col, repos) in enumerate(COLUMNS):
        x = x0 + i * (w + gap)
        # column head: a gradient glyph carrying the count, then the group name
        gid = f"gl{i}"
        c.defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t[col]}" stop-opacity=".75"/>'
                      f'<stop offset="1" stop-color="{t[col]}"/></linearGradient>')
        c.rect(x, 156, 30, 30, 9, fill=f"url(#{gid})")
        c.text(x + 15, 176, str(len(repos)), 14, 700, "#ffffff", "middle")
        c.text(x + 42, 176, group, 15, 650, t["text"], spacing=-0.2)
        for j, (title, desc) in enumerate(repos):
            y = 204 + j * 124
            c.card(x, y, w, 112, 18)
            c.rect(x + 18, y + 20, 22, 4, 2, fill=t[col])
            c.text(x + 18, y + 50, title, 16, 650, t["text"], spacing=-0.25)
            c.lines(x + 18, y + 74, desc.split("|"), 12.5, 400, t["sub"], lh=1.45)
    c.pill(W / 2, 584, f"{n} repositories · MIT or CC BY 4.0 · every one states its limits", t["sub"], 13, 500, pad=16, h=32, anchor="middle")
    return c


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets"
    build(out, "family", make_ecosystem)
