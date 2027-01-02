"""GEOS's icons, as large as its own: 24 by 21 dots, each of two by two pixels, with programs and files in a box.

Folders, disks, the computer, the printer and the bin stand for themselves and are in ``geos.txt``; in the boxes are our
pictures of 16 dots.
"""

from __future__ import annotations

from default_themes.icons import pixels
from default_themes.icons.pixels import Grid, Look, Picture

DOTS, _BOX = 24, 21


def _small(name: str) -> Picture:
    own = pixels.pictures("geos.txt")
    if (name, 16) in own:
        return own[name, 16]
    if name.startswith("folder-"):
        return pixels.onto(own["folder", 16], pixels.best(own["folder", 16], name), around="o")
    return pixels.pictures("pixels.txt")[name, 16]


def _boxed(picture: Picture) -> Picture:
    empty, line = "." * DOTS, "#" * DOTS
    left, top = (DOTS - 16) // 2, (_BOX - 16) // 2
    rows = ["#" + "o" * (DOTS - 2) + "#" for _ in range(_BOX - 2)]
    for y, row in enumerate(picture):
        inside = "".join("o" if c == "." else c for c in row)
        rows[y + top - 1] = rows[0][:left] + inside + rows[0][left + 16 :]
    above = (DOTS - _BOX) // 2
    return (*[empty] * above, line, *rows, line, *[empty] * (DOTS - _BOX - above))


def large(name: str) -> Picture:
    own = pixels.pictures("geos.txt")
    if (name, DOTS) in own:
        return own[name, DOTS]
    if name.startswith("folder-"):
        sign = pixels.sign(name, 32)  # of about 12 dots
        middle = [(min(at) + max(at) + 1) // 2 for at in zip(*sign, strict=True)]
        return pixels.onto(own["folder", DOTS], {(x - middle[0] + DOTS // 2, y - middle[1] + DOTS // 2 + 2): c for (x, y), c in sign.items()})
    return _boxed(_small(name))


def painted(name: str, look: Look, size: int) -> Grid | None:
    """At 48 and 32 pixels: every dot four times."""
    grid = pixels.painted(large(name) if size == 2 * DOTS else _small(name), look)
    return [[dot for dot in row for _ in (0, 1)] for row in grid for _ in (0, 1)]
