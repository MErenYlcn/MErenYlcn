"""Profil panelleri için küçük SVG araç takımı.

Yazılar fonttan glif yollarına (path) çevrilir; böylece GitHub'ın <img> olarak
gösterdiği SVG'ler her cihazda aynı fontla görünür. Fontlar: Inter ve
JetBrains Mono (SIL OFL, .github/fonts). İkonlar: Simple Icons (CC0, .github/icons).
"""
import json
import os
import re
from html import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FONT_DIR = os.path.join(ROOT, ".github", "fonts")
ICON_DIR = os.path.join(ROOT, ".github", "icons")

# ---------------------------------------------------------------- temalar
THEMES = {
    "dark": {
        "text": "#f0f6fc", "muted": "#9198a1", "faint": "#3d444d",
        "card": "#151b23", "line": "#3d444d", "cell0": "#1f2630",
    },
    "light": {
        "text": "#1f2328", "muted": "#59636e", "faint": "#d1d9e0",
        "card": "#f6f8fa", "line": "#d1d9e0", "cell0": "#eff2f5",
    },
}
# Küp renkleri: kırmızı, turuncu, sarı, yeşil, mavi, beyaz
CUBE = ["#ef4444", "#f97316", "#facc15", "#22c55e", "#3b82f6", "#e5e7eb"]
ACCENT = "#f97316"


# ---------------------------------------------------------------- fontlar
class Font:
    def __init__(self, family, weight):
        self.parts = []
        for sub in ("latin", "latin-ext"):
            f = TTFont(os.path.join(FONT_DIR, f"{family}-{sub}-{weight}-normal.woff2"))
            self.parts.append((f, f.getBestCmap(), f.getGlyphSet()))
        self.upm = self.parts[0][0]["head"].unitsPerEm
        self.key = f"{family[:2]}{weight}"

    def glyph(self, ch):
        for i, (f, cmap, gs) in enumerate(self.parts):
            name = cmap.get(ord(ch))
            if name:
                return i, name, f["hmtx"][name][0], gs
        # bilinmeyen karakter: boşluk gibi davran
        f, cmap, gs = self.parts[0]
        name = cmap[32]
        return 0, name, f["hmtx"][name][0], gs

    def width(self, s, size):
        return sum(self.glyph(c)[2] for c in s) * size / self.upm


_fonts = {}


def font(weight=400, mono=False):
    k = ("jetbrains-mono" if mono else "inter", 400 if mono else weight)
    if k not in _fonts:
        _fonts[k] = Font(*k)
    return _fonts[k]


class Doc:
    """Bir SVG belgesi: glif tanımlarını tekrar kullanır."""

    def __init__(self, w, h, label):
        self.w, self.h, self.label = w, h, label
        self.defs, self.body, self.glyphs, self.style = [], [], set(), []

    def add(self, s):
        self.body.append(s)

    def text(self, x, y, s, size=16, weight=400, fill="#000", anchor="start", mono=False, extra=""):
        f = font(weight, mono)
        w = f.width(s, size)
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        sc = size / f.upm
        out, cx = [], 0.0
        for ch in s:
            part, name, adv, gs = f.glyph(ch)
            gid = f"g{f.key}{part}-{re.sub(r'[^A-Za-z0-9_]', '_', name)}"
            if ch != " ":
                if gid not in self.glyphs:
                    pen = SVGPathPen(gs)
                    gs[name].draw(pen)
                    d = pen.getCommands()
                    if d:
                        self.defs.append(f'<path id="{gid}" d="{d}"/>')
                    self.glyphs.add(gid)
                out.append(f'<use href="#{gid}" x="{cx:.0f}"/>')
            cx += adv
        self.add(
            f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({sc:.5f} {-sc:.5f})"{extra}>'
            + "".join(out) + "</g>"
        )
        return w

    def svg(self):
        style = f"<style>{''.join(self.style)}</style>" if self.style else ""
        lab = escape(self.label, quote=True)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{lab}"><title>{lab}</title>'
            f"<defs>{''.join(self.defs)}</defs>{style}{''.join(self.body)}</svg>\n"
        )


def wrap(s, size, maxw, weight=400):
    f = font(weight)
    lines, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if f.width(t, size) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- ikonlar
_icon_meta = None


def icon_hex(slug):
    global _icon_meta
    if _icon_meta is None:
        with open(os.path.join(ICON_DIR, "colors.json"), encoding="utf-8") as f:
            _icon_meta = json.load(f)
    return _icon_meta[slug]["hex"]


def icon(doc, slug, x, y, size, color=None):
    """Simple Icons ikonunu (24x24) verilen kutuya çizer."""
    with open(os.path.join(ICON_DIR, slug + ".svg"), encoding="utf-8") as f:
        d = re.search(r' d="([^"]+)"', f.read()).group(1)
    color = color or icon_hex(slug)
    s = size / 24
    doc.add(f'<path transform="translate({x:.1f} {y:.1f}) scale({s:.4f})" fill="{color}" d="{d}"/>')


def cube_icon(doc, x, y, size, pattern, gap=1.6):
    """3x3 mini küp yüzü. pattern: 9 renk indeksi (CUBE listesinde)."""
    pad = max(1.2, size * 0.07)
    doc.add(f'<rect x="{x - pad:.1f}" y="{y - pad:.1f}" width="{size + 2 * pad:.1f}" height="{size + 2 * pad:.1f}" rx="{size * 0.18:.1f}" fill="#111318"/>')
    c = (size - 2 * gap) / 3
    r = c * 0.22
    for i, p in enumerate(pattern):
        cx, cy = x + (i % 3) * (c + gap), y + (i // 3) * (c + gap)
        doc.add(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{c:.1f}" height="{c:.1f}" rx="{r:.1f}" fill="{CUBE[p]}"/>')


def write(path, doc):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc.svg())
