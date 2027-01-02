"""Veranda, a desktop for the Commander X16: its own pictures, and what they lack in their manner.

``tools/build_icons.py`` takes the pictures from its source. Ours get what those have: edges that are lit from the left, and a
grey shadow of one dot.
"""

from __future__ import annotations

import functools
import re

from default_themes import icons
from default_themes.icons import pixels
from default_themes.icons.pixels import Picture

CREDITS = """The pictures of 32 by 32 and 16 by 16 pixels that Veranda has are its own: Copyright (c) 2026 Marcin Spoczynski, under the
MIT License (LICENSE-Veranda). Changed for retheme: made into SVG files. https://github.com/veranda-x16/veranda"""
#: its colours, by our letters; D is a darker grey
COLOURS = {"#": "#222233", "o": "#ffffff", "-": "#ddddee", "=": "#9999aa", "D": "#555566", "y": "#ffee55", "Y": "#ffaa33", "R": "#aa5522",
           "r": "#ee4444", "c": "#99ddff", "b": "#4488dd", "B": "#223377", "C": "#4488dd", "g": "#99ee66", "G": "#33aa55", "m": "#cc99ff",
           "M": "#7733cc"}  # fmt: skip
#: in the dark it draws pale lines, and halves the parts of all other colours, which have one digit there
DARK = {sign: "#" + "".join(f"{int(part, 16) // 2:x}" * 2 for part in colour[1::2]) for sign, colour in COLOURS.items()} | {"#": "#eeeeff"}
#: their folder of 16 pixels with four more rows and columns
_MIDDLE = ("." * 20, ".########...........", "#yyyyyyyy##########.", "#yYYYYYYYyyyyyyyyyy#", *("#yYYYYYYYYYYYYYYYYR#",) * 2, "#yRRRRRRRRRRRRRRRRR#",
           "#" * 20, *("#oyyyyyyyyyyyyyyyyY#",) * 9, "#oYYYYYYYYYYYYYYYYY#", ".##################=", "..==================")
#: what a colour becomes at an edge in the light, and in the shade
_LIT = {"-": "o", "=": "-", "b": "c", "y": "o", "G": "g", "r": "o", "M": "m"}
_SHADY = {"o": "-", "-": "=", "=": "D", "y": "Y", "Y": "R", "b": "B", "r": "R", "c": "b", "g": "G", "m": "M"}


def _at(rows: list[str] | Picture, x: int, y: int) -> str:
    return rows[y][x] if 0 <= y < len(rows) and 0 <= x < len(rows[y]) else "."


def shaded(picture: Picture) -> Picture:
    """One of our flat pictures with edges and a shadow. Only surfaces of some size have edges, and none at 16 pixels."""
    size = len(picture)

    def run(x: int, y: int, i: int, j: int) -> int:
        own, n = picture[y][x], 1
        for way in (1, -1):
            k = way
            while _at(picture, x + k * i, y + k * j) == own:
                n, k = n + 1, k + way
        return n

    def dot(x: int, y: int) -> str:
        own = picture[y][x]
        if own == ".":
            return "=" if _at(picture, x - 1, y - 1) not in ".=" else "."
        if own == "#" or size < 32 or min(run(x, y, 1, 0), run(x, y, 0, 1)) < 5:
            return own
        if "#" in (_at(picture, x + 1, y), _at(picture, x, y + 1)):
            return _SHADY.get(own, own)
        return _LIT.get(own, own) if "#" in (_at(picture, x - 1, y), _at(picture, x, y - 1)) else own

    return tuple("".join(dot(x, y) for x in range(size)) for y in range(size))


def _plain(name: str, picture: Picture) -> Picture:
    """One of ours without what would be wrong in the dark, where black gets light: a black screen, signs without lines, and
    green on grey."""
    if name == "monitor":
        x0, x1, y0, y1 = (5, 27, 5, 21) if len(picture) == 32 else (2, 14, 3, 9)
        return tuple(row[:x0] + row[x0:x1].replace("#", "B") + row[x1:] if y0 <= y < y1 else row for y, row in enumerate(picture))
    if name in ("information", "question"):
        return tuple("".join("#" if c in "BG" and "." in (_at(picture, x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) else c.replace("G", "B")
                             for x, c in enumerate(row)) for y, row in enumerate(picture))  # fmt: skip
    return picture


@functools.cache
def _signs() -> dict[tuple[str, int], Picture]:
    out = {}
    for block in icons.data("veranda-signs.txt").split("\n\n")[1:]:
        heading, *rows = block.strip("\n").split("\n")
        name, size = heading.split()
        out[name, int(size)] = tuple(rows)
    return out


def _put(picture: Picture, sign: Picture, x0: int, y0: int) -> Picture:
    rows = [list(row) for row in picture]
    for y, row in enumerate(sign):
        for x, c in enumerate(row):
            if c != ".":
                rows[y0 + y][x0 + x] = c
    return tuple("".join(row) for row in rows)


def _in_front(folder: Picture, sign: Picture) -> Picture:
    """A thing in front of the folder, with an amber shade on its left and light on its right, as theirs."""
    size, wide, high = len(folder), len(sign[0]), len(sign)
    x0, y0 = (size - wide) // 2, {16: 8, 20: 10, 32: 14 + (11 - high + 1) // 2}[size]
    rows = [list(row) for row in _put(folder, sign, x0, y0)]
    for y, row in enumerate(sign, y0):
        filled = [x0 + x for x, c in enumerate(row) if c != "."]
        for x, colour in ((filled[0] - 1, "Y"), (filled[-1] + 1, "o")) if filled else ():
            if rows[y][x] == "y":
                rows[y][x] = colour
    return tuple("".join(row) for row in rows)


def _open(size: int) -> Picture:
    """The folder with its front leaning towards us."""
    rows = [list(row) for row in (_MIDDLE if size == 20 else pixels.pictures("veranda.txt")["folder", size])]
    first, last, left, right, lean = {16: (8, 14, 0, 15, 3), 20: (10, 18, 0, 19, 4), 32: (14, 28, 1, 30, 5)}[size]
    for y in range(first - 1, last):  # the inside of the back
        for x in range(left + 1, right - 2 if size == 32 else right):
            rows[y][x] = "R" if y == first - 1 else "Y"
    for y in range(first, last + 1):
        at = left + round(lean * (last - y) / (last - first))
        end = min(size - 1, right + round(lean * (last - y) / (last - first)) - (lean - 1 if size == 32 else lean))
        for x in range(left, size):
            if at < x < end:
                edge = y in (first, last)
                rows[y][x] = "#" if edge else "o" if x == at + 1 or y == first + 1 else "Y" if x == end - 1 or y == last - 1 else "y"
            elif x in (at, end):
                rows[y][x] = "#"
            elif x > end:
                rows[y][x] = "." if x > end + 1 or y == first else "="
    return tuple("".join(row) for row in rows)


@functools.cache
def pictures() -> dict[tuple[str, int], Picture]:
    """All that the usual pictures are replaced by."""
    usual, theirs, signs = pixels.pictures("pixels.txt"), pixels.pictures("veranda.txt"), _signs()
    out = {(name, size): shaded(_plain(name, picture)) for (name, size), picture in usual.items()
           if not name.startswith("folder") and (name, 16) not in theirs} | theirs  # fmt: skip
    for (name, size), sign in signs.items():
        if name == "trash-full":
            bin = theirs["trash", size]
            out[name, size] = (*sign, *bin[len(sign) :]) if size == 16 else (bin[0], *sign, *bin[9:])
        else:
            out[name, size] = _in_front(_MIDDLE if size == 20 else theirs["folder", size], sign)
    out["folder", 20] = _MIDDLE
    for size in (16, 20, 32):
        out["folder-open", size] = _open(size)
    for size in (16, 32):
        out["document", size] = tuple(re.sub("(?<=o)[=D]{3,}(?=[o-])", lambda m: "o" * len(m[0]), row) for row in theirs["text", size])
        pointer = pixels.added(usual["browser", size], usual["browser-pointer", size])
        globe = [list(row) for row in theirs["browser", size]]
        for (x, y), c in pointer.items():
            globe[y][x] = c
        out["browser-pointer", size] = tuple("".join(row) for row in globe)
    return out
