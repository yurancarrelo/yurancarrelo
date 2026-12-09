"""Azulejo: the visual identity generator.

Draws tile patterns and wordmarks as plain SVG (text converted to paths,
so the result does not depend on fonts installed on the reader's machine).
Standard library + fontTools only.
"""
import os
import random
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

# Fonts are looked up by file name, never by a fixed absolute path.
# Search order: $AZULEJO_FONTES, azulejo/fontes/, the usual system folders,
# and finally fontconfig (fc-match). See azulejo/README.md.
SERIF = "C059-Bold.otf"
SERIF_IT = "C059-Italic.otf"
MONO = "DejaVuSansMono.ttf"
MONO_B = "DejaVuSansMono-Bold.ttf"

_FAMILIES = {
    SERIF: "C059:bold", SERIF_IT: "C059:italic",
    MONO: "DejaVu Sans Mono", MONO_B: "DejaVu Sans Mono:bold",
}
_SYSTEM_DIRS = (
    "/usr/share/fonts", "/usr/local/share/fonts", "~/.local/share/fonts", "~/.fonts",
    "/Library/Fonts", "~/Library/Fonts", "/opt/homebrew/share/fonts",
    "C:/Windows/Fonts",
)


@lru_cache(maxsize=None)
def find_font(name):
    """Return the path of the font file called `name`, wherever it is installed."""
    candidates = []
    if os.environ.get("AZULEJO_FONTES"):
        candidates.append(Path(os.environ["AZULEJO_FONTES"]))
    candidates.append(Path(__file__).parent / "fontes")
    for folder in candidates:
        if (folder / name).is_file():
            return str(folder / name)
    for folder in _SYSTEM_DIRS:
        root = Path(folder).expanduser()
        if root.is_dir():
            for found in root.rglob(name):
                return str(found)
    if shutil.which("fc-match"):
        found = subprocess.run(["fc-match", "-f", "%{file}", _FAMILIES.get(name, name)],
                               capture_output=True, text=True).stdout.strip()
        if Path(found).name == name:
            return found
    raise SystemExit(
        f"Font file {name} not found. Install it (Debian/Ubuntu: "
        "sudo apt install fonts-urw-base35 fonts-dejavu-core) or point "
        "AZULEJO_FONTES at a folder that contains it."
    )

THEMES = {
    "light": dict(bg="#F6F3EC", ink="#10212B", blue="#1B4B8F", gold="#E8A917",
                  line="#D9D3C4", tile="#FFFFFF", soft="#5B6B76"),
    "dark": dict(bg="#0D1620", ink="#E9EEF2", blue="#7FB2E5", gold="#F2C14E",
                 line="#243444", tile="#13202D", soft="#93A4B3"),
}


@lru_cache(maxsize=None)
def _font(name):
    font = TTFont(find_font(name))
    return font, font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm


def text_width(text, size, font_path, tracking=0.0):
    font, glyphs, cmap, upm = _font(font_path)
    scale = size / upm
    return sum(glyphs[cmap.get(ord(c), ".notdef")].width * scale + tracking for c in text) - tracking


def text_path(text, x, y, size, font_path, fill, tracking=0.0, anchor="start", attrs=""):
    """Return an SVG <path> drawing `text` with its baseline at (x, y)."""
    font, glyphs, cmap, upm = _font(font_path)
    scale = size / upm
    if anchor == "end":
        x -= text_width(text, size, font_path, tracking)
    elif anchor == "middle":
        x -= text_width(text, size, font_path, tracking) / 2
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    cursor = x
    for char in text:
        glyph = glyphs[cmap.get(ord(char), ".notdef")]
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, cursor, y)))
        cursor += glyph.width * scale + tracking
    return f'<path fill="{fill}"{attrs} d="{pen.getCommands()}"/>'


# --- tiles (each drawn in a 100x100 box, then scaled) ----------------------

def _star(c):
    return (
        f'<rect width="100" height="100" fill="{c["tile"]}"/>'
        f'<g fill="{c["blue"]}">'
        '<path d="M0 0h40a40 40 0 0 1-40 40z"/><path d="M100 0v40a40 40 0 0 1-40-40z"/>'
        '<path d="M100 100h-40a40 40 0 0 1 40-40z"/><path d="M0 100v-40a40 40 0 0 1 40 40z"/>'
        '<path d="M50 20Q55 45 80 50Q55 55 50 80Q45 55 20 50Q45 45 50 20Z"/></g>'
        f'<g fill="{c["tile"]}"><path d="M0 0h20a20 20 0 0 1-20 20z"/><path d="M100 0v20a20 20 0 0 1-20-20z"/>'
        '<path d="M100 100h-20a20 20 0 0 1 20-20z"/><path d="M0 100v-20a20 20 0 0 1 20 20z"/></g>'
        f'<circle cx="50" cy="50" r="5.5" fill="{c["gold"]}"/>'
    )


def _wave(c):
    arcs = "".join(
        f'<path d="M{r} 0a{r} {r} 0 0 1-{r} {r}"/><path d="M{100 - r} 100a{r} {r} 0 0 1 {r}-{r}"/>'
        for r in (26, 50, 74)
    )
    return (
        f'<rect width="100" height="100" fill="{c["tile"]}"/>'
        f'<g fill="none" stroke="{c["blue"]}" stroke-width="9">{arcs}</g>'
        f'<circle cx="50" cy="50" r="5.5" fill="{c["gold"]}"/>'
    )


def _vault(c):
    return (
        f'<rect width="100" height="100" fill="{c["tile"]}"/>'
        f'<rect x="10" y="10" width="80" height="80" fill="none" stroke="{c["blue"]}" stroke-width="8"/>'
        f'<rect x="28" y="28" width="44" height="44" fill="{c["blue"]}"/>'
        f'<path d="M50 34L66 50L50 66L34 50Z" fill="{c["tile"]}"/>'
        f'<circle cx="50" cy="50" r="5.5" fill="{c["gold"]}"/>'
    )


def _grid(c, gold_cell=4):
    cells = ""
    for i in range(9):
        cx, cy = 12 + (i % 3) * 27, 12 + (i // 3) * 27
        colour = c["gold"] if i == gold_cell else c["blue"]
        cells += f'<rect x="{cx}" y="{cy}" width="22" height="22" fill="{colour}"/>'
    return f'<rect width="100" height="100" fill="{c["tile"]}"/>{cells}'


MOTIFS = {"star": _star, "wave": _wave, "vault": _vault, "grid": _grid}



def ghost(c):
    """An empty place in the wall: outline and centre mark, no glaze."""
    return (f'<rect x="3" y="3" width="94" height="94" fill="none" stroke="{c["line"]}" stroke-width="2"/>'
            f'<circle cx="50" cy="50" r="3" fill="{c["line"]}"/>')


def defs(c, *motifs):
    """<defs> content: each motif once, as #name, plus #ghost. Tiles are then <use>d."""
    out = "".join(f'<g id="{m}">{MOTIFS[m](c)}</g>' for m in motifs)
    return out + f'<g id="ghost">{ghost(c)}</g>'


def use(ref, cx, cy, size, attrs=""):
    """Place the 100x100 drawing #ref centred on (cx, cy).

    The <use> sits at the origin of its own group, so a CSS scale() on it grows
    from the centre of the tile without needing transform-box.
    """
    return (f'<g transform="translate({cx:g} {cy:g}) scale({size / 100:g})">'
            f'<use href="#{ref}" x="-50" y="-50"{attrs}/></g>')


def tile(motif, x, y, size, c, ghost_=False, **kw):
    """A tile drawn inline (used where a motif has per-tile variations)."""
    inner = ghost(c) if ghost_ else MOTIFS[motif](c, **kw)
    return f'<g transform="translate({x:g} {y:g}) scale({size / 100:g})">{inner}</g>'


def field_states(cols, rows, seed=7, fade=True):
    """Which places of a cols x rows wall hold a tile, a ghost or nothing.

    The wall dissolves towards the left when `fade` is set. Returns
    {(col, row): "full" | "ghost" | None}.
    """
    rng = random.Random(seed)
    states = {}
    for col in range(cols):
        presence = (col + 1) / cols if fade else 1.0
        for row in range(rows):
            roll = rng.random()
            if roll < presence ** 1.6:
                states[col, row] = "full"
            elif roll < presence ** 0.5:
                states[col, row] = "ghost"
            else:
                states[col, row] = None
    return states


# Anyone who asks for less motion gets the finished drawing, standing still.
REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(width, height, body, c, title, bg=True, css="", defs_=""):
    """Wrap `body` in an <svg>. Without CSS support the drawing is the final state."""
    label = f' role="img" aria-label="{title}"' if title else ' aria-hidden="true"'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}"{label}>'
        + (f'<title>{title}</title>' if title else "")
        + (f'<style>{css}{REDUCED}</style>' if css else "")
        + (f'<defs>{defs_}</defs>' if defs_ else "")
        + (f'<rect width="{width}" height="{height}" fill="{c["bg"]}"/>' if bg else "")
        + f'{body}</svg>\n'
    )
