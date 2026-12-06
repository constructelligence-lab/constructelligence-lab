"""Tiny SVG kit for clean, Apple-style diagrams with explicit light and dark palettes.

Each diagram is a function of a palette, so make_diagrams.py writes <name>-light.svg and <name>-dark.svg
and the README picks one with <picture>. No dependencies.
"""

from __future__ import annotations

from html import escape as esc

FONT = '-apple-system,BlinkMacSystemFont,"SF Pro Display","SF Pro Text","Helvetica Neue",Helvetica,Arial,sans-serif'
MONO = 'ui-monospace,"SF Mono",SFMono-Regular,Menlo,Consolas,monospace'

PALETTES = {
    "light": dict(bg="#ffffff", card="#f5f5f7", tile="#ffffff", line="#d2d2d7", ink="#1d1d1f", sub="#6e6e73",
                  blue="#0071e3", blue_t="#e8f1fc", green="#248a3d", green_t="#e3f6e8", red="#d70015", red_t="#fde7e9",
                  amber="#b25000", amber_t="#fff1d6", purple="#8944ab", purple_t="#f3e8f8", grey="#8e8e93", grey_t="#ececf0",
                  shadow="rgba(0,0,0,.06)"),
    "dark": dict(bg="#000000", card="#1c1c1e", tile="#2c2c2e", line="#48484a", ink="#f5f5f7", sub="#a1a1a6",
                 blue="#2997ff", blue_t="#0a2a4a", green="#30d158", green_t="#0f2e1a", red="#ff6961", red_t="#3a1519",
                 amber="#ffb340", amber_t="#3a2a0d", purple="#bf5af2", purple_t="#2e1738", grey="#98989d", grey_t="#2c2c2e",
                 shadow="rgba(0,0,0,.4)"),
}


class Svg:
    def __init__(self, w, h, pal, title, desc):
        self.w, self.h, self.p, self.parts = w, h, pal, []
        self.title, self.desc = title, desc

    def add(self, s):
        self.parts.append(s)

    # ---- primitives
    def rect(self, x, y, w, h, r=16, fill="card", stroke=None, sw=1.5, shadow=False):
        p = self.p
        st = f' stroke="{p[stroke]}" stroke-width="{sw}"' if stroke else ""
        f = ' filter="url(#sh)"' if shadow else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{p[fill]}"{st}{f}/>')

    def text(self, x, y, s, size=14, weight=400, fill="ink", anchor="start", mono=False, spacing=0):
        fam = MONO if mono else FONT
        ls = f' letter-spacing="{spacing}"' if spacing else ""
        self.add(f'<text x="{x}" y="{y}" font-family=\'{fam}\' font-size="{size}" font-weight="{weight}" '
                 f'fill="{self.p[fill]}" text-anchor="{anchor}"{ls}>{esc(s)}</text>')

    def label(self, x, y, s):  # small caps section label
        self.text(x, y, s.upper(), 12, 600, "sub", spacing=1)

    def line(self, x1, y1, x2, y2, color="line", w=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{self.p[color]}" stroke-width="{w}" stroke-linecap="round" fill="none"{d}/>')

    def arrow(self, x1, y1, x2, y2, color="blue", dash=None, w=2.5):
        """Straight or elbow arrow with a small open head at the end."""
        c, d = self.p[color], (f' stroke-dasharray="{dash}"' if dash else "")
        if y1 == y2:
            path = f"M{x1} {y1}H{x2}"
            head = f"M{x2 - 7} {y2 - 5.5}L{x2} {y2}L{x2 - 7} {y2 + 5.5}"
        elif x1 == x2:
            path = f"M{x1} {y1}V{y2}"
            s = 1 if y2 > y1 else -1
            head = f"M{x2 - 5.5} {y2 - 7 * s}L{x2} {y2}L{x2 + 5.5} {y2 - 7 * s}"
        else:  # elbow: horizontal, vertical, horizontal
            mx = (x1 + x2) / 2
            path = f"M{x1} {y1}H{mx}V{y2}H{x2}"
            head = f"M{x2 - 7} {y2 - 5.5}L{x2} {y2}L{x2 - 7} {y2 + 5.5}"
        self.add(f'<path d="{path}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"{d}/>')
        self.add(f'<path d="{head}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')

    def dot(self, x, y, r=5, fill="blue"):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{self.p[fill]}"/>')

    def pill(self, x, y, s, fill="blue_t", ink="blue", size=12, weight=600, pad=10, h=24):
        w = round(len(s) * size * 0.6 + pad * 2)
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="{self.p[fill]}"/>')
        self.text(x + w / 2, y + h / 2 + size * 0.35, s, size, weight, ink, "middle")
        return w

    def chips(self, x, y, items, maxw, fill="tile", ink="ink", size=12, h=24, gap=6):
        cx, cy = x, y
        for s in items:
            w = round(len(s) * size * 0.54 + 18)
            if cx + w > x + maxw:
                cx, cy = x, cy + h + gap
            self.rect(cx, cy, w, h, h / 2, fill)
            self.text(cx + w / 2, cy + h / 2 + size * 0.35, s, size, 500, ink, "middle")
            cx += w + gap
        return cy + h

    def card(self, x, y, w, h, title, sub=None, r=20, fill="card", accent=None, tsize=18, ssize=13.5):
        self.rect(x, y, w, h, r, fill)
        ty = y + 32
        if accent:
            self.dot(x + 24, y + 27, 5, accent)
            self.text(x + 40, ty - 1, title, tsize, 600)
        else:
            self.text(x + 22, ty, title, tsize, 600)
        if sub:
            self.text(x + (40 if accent else 22), ty + 24, sub, ssize, 400, "sub")

    def render(self):
        p = self.p
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                f'role="img" aria-labelledby="t d"><title id="t">{esc(self.title)}</title><desc id="d">{esc(self.desc)}</desc>'
                f'<defs><filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="2" stdDeviation="6" '
                f'flood-color="#000" flood-opacity="0.07"/></filter></defs>'
                f'<rect width="{self.w}" height="{self.h}" fill="{p["bg"]}"/>' + "".join(self.parts) + "</svg>")
