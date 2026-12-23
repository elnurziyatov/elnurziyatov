"""Draws assets/banner.svg. Text becomes outlines, because GitHub does not load web fonts in images.

    pip install fonttools brotli
    python scripts/build_banner.py <folder with the .ttf files>

Fonts: JetBrains Mono and Instrument Serif, both under the SIL Open Font License.
"""

import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS = Path(sys.argv[1])
BG, LINE, TEXT, SOFT, DIM, ACCENT = "#0c0d0b", "#24281f", "#ebe6d6", "#c6c1b1", "#8f8b7a", "#d4ff3a"


class Face:
    def __init__(self, file: str) -> None:
        self.font = TTFont(FONTS / file)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm

    def draw(self, text: str, x: float, y: float, size: float, fill: str) -> tuple[str, float]:
        scale, pen = size / self.upm, SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for char in text:
            glyph = self.glyphs[self.cmap[ord(char)]]
            glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
            x += glyph.width * scale
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>', x


bold = Face("jetbrains-mono-800-normal.ttf")
medium = Face("jetbrains-mono-500-normal.ttf")
serif = Face("instrument-serif-400-italic.ttf")

parts = []
first, end = bold.draw("Elnur", 64, 178, 124, TEXT)
last, end = serif.draw("Ziyatov", end + 22, 178, 168, ACCENT)
parts += [first, last, f'<rect x="{end + 14:.0f}" y="66" width="16" height="120" fill="{ACCENT}"/>']
parts.append(medium.draw("Python Backend Engineer", 68, 258, 30, TEXT)[0])
parts.append(medium.draw("APIs, Telegram bots and payment flows, tested and shipped in containers.", 68, 300, 20, SOFT)[0])
status = [medium.draw("PDP University", 68, 361, 16, BG)[0]]
_, width = medium.draw("Uzbekistan, UTC+5", 0, 0, 16, BG)
status.append(medium.draw("Uzbekistan, UTC+5", 1200 - 68 - width, 361, 16, BG)[0])

Path("assets/banner.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 376" role="img" '
    'aria-label="Elnur Ziyatov, Python Backend Engineer">'
    '<clipPath id="c"><rect width="1200" height="376" rx="12"/></clipPath><g clip-path="url(#c)">'
    f'<rect width="1200" height="376" fill="{BG}"/>'
    f'<path stroke="{LINE}" d="M40.5 0V340"/>'
    f'<rect y="340" width="1200" height="36" fill="{ACCENT}"/>'
    + "".join(parts + status)
    + "</g></svg>\n",
    encoding="utf-8",
)
