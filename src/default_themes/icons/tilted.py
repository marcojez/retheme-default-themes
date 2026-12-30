"""IRIX's kind of icons: seen from the side, white and grey in turns, with a black line around and a shadow.

Made from the signs in ``data/icons/lines.txt``: sheared, a little thick, and drawn in pixels for each size. Closed
shapes in a sign get a colour. In whole pixels, so that it is the same everywhere.
"""

from __future__ import annotations

import functools
import math
import re

from default_themes.icons import vectors
from default_themes.icons.pixels import Grid, Look, Picture, painted as coloured

SIZES = (32, 48)
#: how much it rises to the right, as in the original (13 pixels for 38)
RISE = 0.34
#: outline, white, grey, shadow; then the colours of its pictures of films, sounds and disks
COLOURS: Look = {"#": "#000000", "o": "#ffffff", "-": "#adadad", "=": "#525252", "p": "#8c398c", "r": "#c67373",
                 "t": "#729c9c", "b": "#5680ab", "y": "#ffff00", "g": "#5f9f5f"}  # fmt: skip
_COLOUR = {
    "p": "sound music video player folder-music folder-videos headphones speaker microphone", "y": "warning key lock folder-locked mail letter folder-mail",
    "r": "slides drawing calendar error trash-full book reader folder-favorites paint", "g": "sheet battery monitor usage game folder-games calculator",
    "b": "browser browser-pointer browser-window web network folder-remote help information question chat clock folder-recent "
         "wireless editor contact user folder-public",
}  # fmt: skip
_OF = {name: colour for colour, names in _COLOUR.items() for name in names.split()}
_FOLDER = "M3 27v-18l1-2h7l2 3h15l1 1v16z"
_PAGE = "M6 29v-26h14l6 6v20z"
_TILE = "M4 28v-24h24v24z"
Point = tuple[float, float]
_PART = re.compile(r"[MmLlHhVvAaCcSsZz]|-?(?:\d+\.?\d*|\.\d+)")


def _arc(a: Point, b: Point, r: float, large: bool, sweep: bool) -> list[Point]:
    """A circle's part between two points, as short lines."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    half = math.hypot(dx, dy) / 2
    if not half:
        return [b]
    r = max(r, half)
    away = math.sqrt(max(r * r - half * half, 0)) * (1 if large == sweep else -1)
    cx, cy = (a[0] + b[0]) / 2 + away * dy / (2 * half), (a[1] + b[1]) / 2 - away * dx / (2 * half)
    start, end = math.atan2(a[1] - cy, a[0] - cx), math.atan2(b[1] - cy, b[0] - cx)
    turn = (end - start) % math.tau if sweep else -((start - end) % math.tau)
    return [*((cx + r * math.cos(start + turn * i / 12), cy + r * math.sin(start + turn * i / 12)) for i in range(1, 12)), b]


def lines(path: str) -> list[tuple[list[Point], bool]]:
    """An SVG path as corners, and whether each part is closed."""
    out: list[tuple[list[Point], bool]] = []
    parts, at, op, i = _PART.findall(path), (0.0, 0.0), "", 0
    before = at  # the last curve's second handle, which "s" goes on from

    def take(n: int) -> list[float]:
        nonlocal i
        i += n
        return [float(v) for v in parts[i - n:i]]

    while i < len(parts):
        if parts[i].isalpha():
            op = parts[i]
            i += 1
        kind, near = op.lower(), op.islower()
        ox, oy = at if near else (0.0, 0.0)
        if kind == "z":
            out[-1] = (out[-1][0], True)
            at = out[-1][0][0]
            continue
        if kind == "m":
            x, y = take(2)
            at = (ox + x, oy + y)
            out.append(([at], False))
            op = "l" if near else "L"
            continue
        if out[-1][1]:  # goes on where a closed part began
            out.append(([at], False))
        if kind in "hv":
            (v,) = take(1)
            new = [(ox + v, at[1]) if kind == "h" else (at[0], oy + v)]
        elif kind == "l":
            x, y = take(2)
            new = [(ox + x, oy + y)]
        elif kind == "a":
            r, _, _, large, sweep, x, y = take(7)
            new = _arc(at, (ox + x, oy + y), r, bool(large), bool(sweep))
        else:
            v = take(6 if kind == "c" else 4)
            knots = [at, *((ox + v[k], oy + v[k + 1]) for k in range(0, len(v), 2))]
            if kind == "s":
                knots.insert(1, (2 * at[0] - before[0], 2 * at[1] - before[1]))
            before = knots[2]
            new = []
            for step in range(1, 9):
                level = knots
                while len(level) > 1:
                    level = [(p[0] + (q[0] - p[0]) * step / 8, p[1] + (q[1] - p[1]) * step / 8)
                             for p, q in zip(level, level[1:], strict=False)]
                new.append(level[0])
        out[-1][0].extend(new)
        at = new[-1]
    return out


@functools.cache
def picture(name: str, size: int) -> Picture:
    from PIL import Image, ImageDraw

    if name in ("trash", "trash-full"):
        return _bin(name == "trash-full", size)
    text = vectors._lines()[name]
    front, sign, deep = (
        (_FOLDER, "" if name == "folder-open" else vectors.path(name, "@folder"), 2) if "folder" in name
        else (_PAGE, vectors.path(name, "@page"), 1) if text.startswith("@page")
        else (vectors.path(name), "", 2) if name in vectors._DEVICES else (_TILE, vectors.path(name), 4))
    small = front == _TILE  # the sign has to be within it
    unit, deep = size / 32, max(1, deep * size // 48)
    wide, high = unit * 1.02, unit * 0.98
    image = Image.new("L", (size, size), ord("."))
    pen = ImageDraw.Draw(image)

    def place(p: Point, dx: int = 0, dy: int = 0, inner: bool = False) -> tuple[int, int]:
        x, y = (16 + (p[0] - 16) * 0.72, 16 + (p[1] - 16) * 0.72) if inner else p
        x = (x - 16) * wide * 0.86 + size / 2 - unit
        return round(x) + dx, round(y * high * 0.72 - (x - size / 2) * RISE + size * 0.12) + dy

    shapes = lines(front)
    solid = [part for part, closed in shapes if closed] or [part for part, _ in shapes]
    points = [p for part in solid for p in part]
    left, right, foot = min(p[0] for p in points), max(p[0] for p in points), max(p[1] for p in points)
    a, b = place((left, foot)), place((right, foot))
    drop, out = round(1.5 * unit), round(2 * unit)
    pen.polygon([(a[0] - 1, a[1] + drop + out), (b[0] - 1, b[1] + drop), (b[0] + out, b[1] + drop + 1),
                 (a[0] + out + 1, a[1] + drop + out + 1)], fill=ord("="))  # fmt: skip

    def face(part: list[Point], dx: int, dy: int, fill: str) -> None:
        pen.polygon([place(p, dx, dy) for p in part], fill=ord(fill), outline=ord("#"))

    _thick(image, [[place(p, step, -step) for p in solid[0]] for step in range(deep + 1)])
    colour = _OF.get(name, "t")
    for n, (part, closed) in enumerate(shapes):
        there = [place(p) for p in part]
        if closed or there[0] == there[-1]:
            face(part, 0, 0, "o" if n == 0 or name not in vectors._DEVICES else colour)
        else:
            if len(part) > 3:  # open at one side
                pen.polygon(there, fill=ord("o"))
            pen.line(there, fill=ord("#"))
    if name == "folder-open":  # its front leans to the right
        lid = [(3, 27), (9, 14), (32, 14), (28, 27)]
        face(lid, 0, 0, "o")
    for part, closed in lines(sign) if sign else ():
        there = [place(p, inner=small) for p in part]
        if len(part) > 2 and (closed or there[0] == there[-1]):
            pen.polygon(there, fill=ord(colour), outline=ord("#"))
        else:
            pen.line(there, fill=ord("#"))
    return _dithered(image)


def _thick(image, copies: list[list[tuple[int, int]]]) -> None:
    """The room between the first and the last copy of a shape, light with a line around."""
    from PIL import Image, ImageDraw

    size = image.width
    mask = Image.new("1", image.size)
    for copy in copies:
        ImageDraw.Draw(mask).polygon(copy, fill=1, outline=1)

    def inside(x: int, y: int) -> bool:
        return 0 <= x < size and 0 <= y < size and bool(mask.getpixel((x, y)))

    for y in range(size):
        for x in range(size):
            if inside(x, y):
                edge = not all(inside(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                image.putpixel((x, y), ord("#" if edge else "O"))


def _dithered(image) -> Picture:
    size, rows = image.width, []
    for y in range(size):
        row = "".join(chr(image.getpixel((x, y))) for x in range(size))
        rows.append("".join("-" if c == "o" and (x + y) % 2 else "o" if c == "O" else c for x, c in enumerate(row)))
    return tuple(rows)


#: a bin on wheels with its lid open, for 48 pixels: what is painted, and how
_BIN = (
    ("=", ((6, 40), (20, 46), (45, 36), (44, 32), (20, 42))), ("o", ((8, 21), (2, 9), (17, 3), (26, 15))),
    ("#", ((8, 21), (26, 14), (43, 20), (21, 28))), ("o", ((8, 21), (21, 28), (21, 42), (8, 35))),
    ("o", ((21, 28), (43, 20), (43, 33), (21, 42))), ("-", ((11, 26), (17, 29), (17, 34), (11, 31))),
)  # fmt: skip


def _bin(full: bool, size: int) -> Picture:
    from PIL import Image, ImageDraw

    image = Image.new("L", (size, size), ord("."))
    pen = ImageDraw.Draw(image)

    def at(points) -> list[tuple[int, int]]:
        return [(round(x * size / 48), round(y * size / 48)) for x, y in points]

    for n, (paint, points) in enumerate(_BIN):
        pen.polygon(at(points), fill=ord(paint), outline=None if paint == "=" else ord("#"))
        if n == 2 and full:
            pen.polygon(at(((13, 22), (20, 12), (27, 9), (34, 14), (38, 21), (21, 28))), fill=ord("t"), outline=ord("#"))
    pen.line(at(((23, 33), (41, 26))), fill=ord("#"))
    for x, y in at(((9, 37), (22, 43), (41, 35))):
        pen.rectangle((x - 1, y - 1, x + 1, y + 1), fill=ord("#"))
    return _dithered(image)


def painted(name: str, look: Look, size: int) -> Grid | None:  # noqa: ARG001 (as all of them)
    return coloured(picture(name, size), COLOURS) if size in SIZES else None
