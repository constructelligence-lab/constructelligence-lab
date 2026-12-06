"""Draws assets/family-light.svg and family-dark.svg: python scripts/make_family.py"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from diagram_kit import PALETTES, Svg  # noqa: E402

COLUMNS = [
    ("Learn", "blue", [
        ("ai-in-construction", "What works, what your|data needs, a 90-day plan"),
        ("construction-data-migration", "Move between systems|without losing a cent")]),
    ("Data and records", "green", [
        ("construction-data", "Cost codes, units, waste|factors and glossary"),
        ("construction-project-records", "RFIs, submittals, change|events, daily logs, checker")]),
    ("Build with", "purple", [
        ("bim2data", "IFC, DXF, DWG to Excel, SQL,|take-off and estimates"),
        ("revit-mcp", "Revit for Claude: renders,|export, safe edits"),
        ("construction-mcp", "Offline MCP: CPM, pay apps,|calculators")]),
    ("Work with AI", "amber", [
        ("construction-agent-skills", "28 installable skills|for coding agents"),
        ("construction-prompts", "28 prompts for ChatGPT,|Claude and Gemini"),
        ("constructbench", "Open benchmark of AI|on construction work")]),
    ("Find more", "grey", [
        ("open-source-construction-tools", "Verified open source tools,|each with a caveat"),
        ("awesome-construction-takeoff-|and-estimating-ai", "Takeoff and estimating|projects, verified"),
        ("awesome-construction-|mcp-servers", "MCP servers for Revit, IFC,|Procore and more")]),
]


def family(p):
    s = Svg(1200, 650, p, "The Constructelligence open source family",
            "Open source repositories grouped as guides, data and records, tools to build with, AI helpers, and lists to find more.")
    s.text(48, 70, "Open source for people who run jobs", 34, 700)
    s.text(48, 100, "Guides, data, tools, prompts and skills. Free, and honest about their limits.", 16, 400, "sub")
    w, gap, x0, y0 = 212, 15, 40, 140
    for i, (title, col, repos) in enumerate(COLUMNS):
        x = x0 + i * (w + gap)
        s.pill(x, y0, title, col + "_t", col, 13, 700, 14, 30)
        if i < len(COLUMNS) - 1:
            s.arrow(x + w - 6, y0 + 15, x + w + gap + 6, y0 + 15, "line", w=2)
        for j, (name, desc) in enumerate(repos):
            y = y0 + 50 + j * 128
            s.rect(x, y, w, 118, 20, "card")
            s.dot(x + 20, y + 27, 4.5, col)
            nl = name.split("|")
            for k, ln in enumerate(nl):
                s.text(x + 32 if k == 0 else x + 32, y + 31 + k * 16, ln, 11.5, 700)
            base = y + 31 + (len(nl) - 1) * 16
            for k, line in enumerate(desc.split("|")):
                s.text(x + 20, base + 30 + k * 18, line, 12.5, 400, "sub")
    s.rect(40, 596, 1120, 36, 14, "card")
    s.text(600, 619, "Every repository is open source (MIT or CC BY 4.0) and states its limits.", 13.5, 500, "sub", "middle")
    return s.render()


if __name__ == "__main__":
    out = os.path.join(HERE, "..", "assets")
    for mode, pal in PALETTES.items():
        with open(os.path.join(out, f"family-{mode}.svg"), "w", encoding="utf-8") as f:
            f.write(family(pal))
    print("wrote family-light.svg and family-dark.svg")
