"""ZX Spectrum: its screen had two colours for each block of 8 by 8 pixels, and pictures have to live with that."""

from __future__ import annotations

from collections import Counter

from default_themes.icons.pixels import Grid, Picture

_BLOCK = 8
_COLOURS = {"#": "#000000", "=": "#000000", "o": "#ffffff", "-": "#ffffff", "y": "#ffff00", "Y": "#d7d700",
            "b": "#0000ff", "B": "#0000d7", "c": "#00ffff", "C": "#00d7d7", "r": "#ff0000", "R": "#d70000",
            "g": "#00ff00", "G": "#00d700", "m": "#ff00ff", "M": "#d700d7"}  # fmt: skip
_INK, _PAPER = _COLOURS["#"], _COLOURS["o"]
_DARK = set("bBrRGmMC")


def painted(picture: Picture) -> Grid:
    """Each block has its ink and one more colour. That fills all of the block if there is enough of it."""
    size = len(picture)
    out: Grid = [[None] * size for _ in range(size)]
    for top in range(0, size, _BLOCK):
        for left in range(0, size, _BLOCK):
            block = [(x, y, picture[y][x]) for y in range(top, top + _BLOCK) for x in range(left, left + _BLOCK)]
            here = Counter(_COLOURS[c] for _, _, c in block if c != ".")
            if not here:
                continue
            ink = _INK if _INK in here else here.most_common(1)[0][0]
            fill, much = max(((c, n) for c, n in here.items() if c != ink), key=lambda f: (f[1], f[0]), default=("", 0))
            clear = sum(c == "." for _, _, c in block)
            for x, y, character in block:
                if character != "." and _COLOURS[character] == ink:
                    out[y][x] = ink
                elif fill == _PAPER and character in _DARK:  # a sign on paper would be lost
                    out[y][x] = ink
                elif fill and much >= 0.6 * clear:
                    out[y][x] = fill
                elif character != ".":
                    out[y][x] = _PAPER
    return out
