"""The large icons of GEOS for PCs, of 48 by 30 and 64 by 40 pixels in the sixteen colours of EGA.

``tools/build_icons.py`` cuts them out of the source of PC/GEOS. What it lacks is put together here.
"""

from __future__ import annotations

from collections.abc import Callable

from default_themes.icons import pixels
from default_themes.icons.greys import _POINTER
from default_themes.icons.pixels import Grid, Look, Picture

SIZE = 48
CREDITS = """The pictures of 48 by 48 pixels and some of 16 by 16 are those of PC/GEOS: Copyright (c) Berkeley Softworks,
GeoWorks, NewDeal and Breadbox, under the Apache License, version 2.0 (LICENSE-PC-GEOS). Changed for retheme: made into
SVG files, and signs put on folders. https://github.com/bluewaysw/pcgeos"""
#: paper that looks out of the bin
_PAPER = """.....####......
...##oooo##.###
..#oo-oooo##oo#
.#oooo-ooo-ooo#
#oo-oooo-ooo-o#
#ooo-ooooo-ooo#""".split("\n")


def _dots(rows: list[str] | Picture, x0: int, y0: int) -> dict[tuple[int, int], str]:
    return {(x0 + x, y0 + y): c for y, row in enumerate(rows) for x, c in enumerate(row) if c != "."}


def _middle(picture: Picture) -> tuple[int, int, int, int]:
    """The first and the last column and row in which there is something."""
    across = [x for row in picture for x, c in enumerate(row) if c != "."]
    down = [y for y, row in enumerate(picture) if set(row) != {"."}]
    return min(across), max(across), min(down), max(down)


def larger(file: str, name: str) -> Picture | None:
    """Of 64 by 40, which not all have: the others are made from those of 48."""
    own = pixels.pictures(file)
    if (name, 64) in own:
        return own[name, 64]
    if name.startswith("folder-"):
        folder = own["folder", 64]
        sign = pixels.sign(name, 32)
        alone = tuple("".join(sign.get((x, y), ".") for x in range(32)) for y in range(32))
        sign = _dots(pixels.larger(alone, 42), 0, 0)
        left, right, top, bottom = _middle(folder)
        xs, ys = zip(*sign, strict=True)
        dx, dy = (left + right - 1 - min(xs) - max(xs)) // 2, (top + bottom + 7 - min(ys) - max(ys)) // 2
        return pixels.onto(folder, {(x + dx, y + dy): c for (x, y), c in sign.items()})
    found = picture(file, name)
    return pixels.larger(found, 64) if found else None


def picture(file: str, name: str) -> Picture | None:
    own = pixels.pictures(file)
    if (name, SIZE) in own:
        return own[name, SIZE]
    if name.startswith("folder-"):
        folder, sign = own["folder", SIZE], pixels.sign(name, 32)
        left, right, top, bottom = _middle(folder)
        xs, ys = zip(*sign, strict=True)
        # in the middle of its front, which is below the tab and beside the shadow
        dx, dy = (left + right - 1 - min(xs) - max(xs)) // 2, (top + bottom + 5 - min(ys) - max(ys)) // 2
        return pixels.onto(folder, {(x + dx, y + dy): c for (x, y), c in sign.items()})
    if name == "browser-pointer":
        return pixels.onto(own["browser", SIZE], _dots(_POINTER, 27, 24))
    if name == "browser-window":
        return pixels.onto(own["program", SIZE], _dots(pixels.pictures("pixels.txt")["browser", 16], 15, 18))
    if name == "trash-full":
        bin_ = own["trash", SIZE]
        left, right, top, _ = _middle(bin_)
        rows = pixels.onto(bin_, _dots(_PAPER, (left + right - 15) // 2, top - 4))
        return tuple(row if y > top + 1 else mixed for y, (row, mixed) in enumerate(zip(bin_, rows, strict=True)))
    return None


def large(file: str) -> Callable[[str, Look, int], Grid | None]:
    def draw(name: str, look: Look, size: int) -> Grid | None:
        found = {SIZE: picture, 64: larger}[size](file, name) if size >= SIZE else None
        return pixels.painted(found, look) if found else None

    return draw
