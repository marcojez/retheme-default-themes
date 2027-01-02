"""Title bars and window frames, one function per relief family.

Each returns the sizes, a function that draws a whole window frame, and one for a button.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable
from dataclasses import dataclass, replace
from itertools import pairwise

from default_themes.colour import BLACK, WHITE, legible, mix
from default_themes.svg import Box, Canvas, card, draw_box
from default_themes.theme import Theme

GLYPHS: dict[str, tuple[str, ...]] = {
    "close": ("##....##", ".##..##.", "..####..", "...##...", "..####..", ".##..##.", "##....##"),
    "minimize": ("######", "######"),
    "maximize": ("#########", "#########", *("#.......#",) * 6, "#########"),
    "restore": ("..######", "..######", "..#....#", "######.#", "######.#", "#....###", "#....#..",
                "#....#..", "######.."),
    "alldesktops": ("..##..", ".####.", "######", "######", ".####.", "..##.."),
    "keepabove": ("...#...", "..###..", ".#####.", "#######"),
    "keepbelow": ("#######", ".#####.", "..###..", "...#..."),
    "shade": ("#######", ".......", "...#...", "..###..", ".#####."),
    "help": (".####.", "##..##", "....##", "...##.", "..##..", "......", "..##.."),
    "appmenu": ("#######", ".......", "#######", ".......", "#######"),
}  # fmt: skip
#: glyphs that sit on the button's lower edge rather than in its middle
LOW = {"minimize": 1}


@dataclass(frozen=True)
class Lines:
    """A pattern across the title bar that stops short of the title. Aurorae cannot do that: it
    has one picture for the whole bar and writes on it. ``decoration`` can. The frame itself
    has pale lines instead, which text stays readable on."""

    #: the title area's rows from top to bottom, active and inactive: pixels as in ``GLYPHS``,
    #: repeated from left to right, and "o" for white
    rows: tuple[tuple[str, ...], tuple[str, ...]]
    ink: tuple[str, str]  # active, inactive
    inset: int  # from the window's edge


@dataclass(frozen=True)
class Tab:
    """The title in a tab as wide as itself, with nothing beside it."""

    side: int  # left and right of what is in it
    height: int
    draw: Callable[[Canvas, int, int, bool], None]


@dataclass(frozen=True)
class Frame:
    """An Aurorae frame's sizes; ``pad`` is the room around it for a glow or shadow."""

    top: int
    side: int
    bottom: int
    title: int  # text height
    edge: tuple[int, int]  # above and below the text
    button: tuple[int, int]
    gap: int = 0
    button_top: int = 0
    align: str = "Left"
    pad: int = 0
    title_side: int = 4  # between the frame and the buttons
    text_gap: int = 4
    close_width: int = 0  # of the close button, if not like the others
    #: the title area's rows from top to bottom, active and inactive, for maximised windows
    rows: tuple[tuple[str, ...], tuple[str, ...]] | None = None
    lines: Lines | None = None
    corner: int = 0  # how much wider a round corner is than the sides: what is between corners is repeated
    middle: bool = False  # Aurorae's titles in the middle of the window, not of what the buttons leave; long ones are cut earlier
    #: What follows is only for the decoration of our own (``decoration.py``), which ``lines`` also need
    own: bool = False  # to use it without them
    round: bool = False  # corners that the desktop shows at; with a ``pad`` it does anyway
    menu: bool = False  # a box for the window's menu, drawn by the button's function, instead of the window's icon
    icon: int = 0  # the room for that icon, if not as wide as a button. In Aurorae its size, which is 16 otherwise
    tab: Tab | None = None
    pill: int = 0  # how far the title's box is from the bar's edges, with a line around it; only with ``lines``
    through: bool = False  # the pattern goes on behind the title; only with ``lines``
    raised: int = 0  # how much higher than the middle the title is
    notches: int = 0  # how far those of the bar below are from the corners; only with ``lines``


Draw = Callable[[Canvas, int, int, bool], None]


def _win95(t: Theme) -> tuple[Frame, Draw, Callable]:
    face = t.button
    soft, shadow = mix(face, WHITE, 0.5), mix(face, BLACK, 1 / 3)
    f = Frame(top=23, side=4, bottom=4, title=18, edge=(4, 1), button=(16, 14), button_top=2,
              title_side=2, close_width=18)  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, face)
        for i, (tl, br) in enumerate(((soft, BLACK), (WHITE, shadow))):
            c.rect(i, i, w - 2 * i, 1, tl)
            c.rect(i, i, 1, h - 2 * i, tl)
            c.rect(i, h - 1 - i, w - 2 * i, 1, br)
            c.rect(w - 1 - i, i, 1, h - 2 * i, br)
        c.rect(4, 4, w - 8, 18, t.title if active else t.caption)

    def button(c: Canvas, name: str, state: str) -> None:
        w, h = f.button
        down = state.startswith("pressed")
        rings = ((BLACK, WHITE), (shadow, soft)) if down else ((WHITE, BLACK), (soft, shadow))
        if name == "close":  # apart from the others
            c = c.moved(2, 0)
        c.rect(0, 0, w, h, face)
        for i, (tl, br) in enumerate(rings):
            c.rect(i, i, w - 2 * i, 1, tl)
            c.rect(i, i, 1, h - 2 * i, tl)
            c.rect(i, h - 1 - i, w - 2 * i, 1, br)
            c.rect(w - 1 - i, i, 1, h - 2 * i, br)
        ink = shadow if state.startswith("deactivated") else BLACK
        rows = GLYPHS[name]
        x, y = (w - max(map(len, rows))) // 2, (h - len(rows)) // 2
        if name in LOW:
            x, y = 4, h - len(rows) - 3
        c.bitmap(rows, x + down, y + down, ink)

    return f, draw, button


def _presenter(t: Theme) -> tuple[Frame, Draw, Callable]:
    """OS/2: the title lies in a trough between the window's icon and flat buttons in outline."""
    face, grey, side, cell, high = t.button, t.border, 4, 18, 18
    f = Frame(top=side + 1 + high + 3, side=side, bottom=5, title=high, edge=(side + 1, 3), button=(cell, high), title_side=2,
              text_gap=12, corner=3 * cell + 6)  # fmt: skip

    def fill(active: bool) -> str:
        return t.title if active else t.caption

    f = replace(f, rows=tuple((*(fill(active),) * high, WHITE, face, face) for active in (True, False)))

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, face)
        _rings(c, 0, 0, w, h, ((grey, BLACK), (WHITE, grey)))
        left, right = side + 20, w - side - 2 - 3 * cell - 2
        c.rect(left, side, right - left, 1, grey)
        c.rect(left, side, 1, high + 1, grey)
        c.rect(left + 1, side + 1, right - left - 1, high, fill(active))
        c.rect(left, side + 1 + high, right - left, 1, WHITE)
        c.rect(right - 1, side + 1, 1, high, WHITE)

    def button(c: Canvas, name: str, state: str) -> None:
        down, paper = state.startswith("pressed"), t.hover if state.startswith("hover") else face
        ink = mix(face, BLACK, 0.18) if state.startswith("deact") else mix(grey, BLACK, 0.35) if state.startswith("hover") else grey
        c.rect(0, 0, cell, high, paper)
        if name == "minimize":  # only the corners of a small square
            for x, y, dx, dy in ((4, 4, 1, 1), (13, 4, -1, 1), (4, 13, 1, -1), (13, 13, -1, -1)):
                for i in range(4):
                    c.rect(x + dx * i, y, 1, 1, WHITE if (dy > 0) != down else ink)
                    c.rect(x, y + dy * i, 1, 1, WHITE if (dx > 0) != down else ink)
            return
        _rings(c, 2, 2, 14, 14, ((ink, WHITE) if down else (WHITE, ink),))
        if name in ("close", "maximize", "restore"):
            near = 4 if name != "restore" else 6
            _rings(c, near, near, 18 - 2 * near, 18 - 2 * near, ((WHITE, ink) if down else (ink, WHITE),))
            for i in range(7) if name == "close" else ():
                c.rect(12 - i, 5 + i, 1, 1, WHITE)
                c.rect(12 - i, 6 + i, 1, 1, ink)
        else:
            _centred(c, GLYPHS[name], cell, high, ink)

    return f, draw, button


def _marble(wide: int, high: int, share: float, seed: int) -> tuple[str, ...]:
    """Rows of spots in small flocks, that go on at the other end; the first row is white."""
    rand = random.Random(seed)
    near = [[sum(rand.random() for _ in range(2)) for _ in range(wide)] for _ in range(high)]
    soft = [[2 * near[y][x] + near[y][(x + 1) % wide] + near[y][x - 1] + near[y - 1][x] + near[(y + 1) % high][x] for x in range(wide)]
            for y in range(high)]
    limit = sorted(v for row in soft for v in row)[int((1 - share) * wide * high)]
    return ("o" * wide, *("".join("#" if v > limit else "." for v in row) for row in soft[1:]))


def _slab(t: Theme) -> tuple[Frame, Draw, Callable]:
    """RISC OS 3.5: a black line around slabs, the title on marble, which is cream where one types. What sent a window
    behind the others is what minimizes it here."""
    wide, high, dark = 20, 21, t.border
    rows = _marble(96, high, 0.55, 35)
    f = Frame(top=high + 3, side=2, bottom=2, title=high, edge=(1, 2), button=(wide, high), gap=1, align="Center", title_side=-1,
              lines=Lines((rows, rows), (mix(t.title, BLACK, 0.12), "#b0b0b0"), 2), through=True)  # fmt: skip
    f = replace(f, rows=tuple((*(colour,) * high, dark, BLACK) for colour in (t.title, t.caption)))

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, BLACK)
        c.rect(1, 1, w - 2, h - 2, t.bg)
        _rows(c, 1, 1, w - 2, f.rows[not active])

    def button(c: Canvas, name: str, state: str) -> None:
        face = t.hover if "inactive" not in state else "#b0b0b0"
        if state.startswith("hover"):
            face = mix(face, WHITE, 0.45)
        down, ink = state.startswith("pressed"), mix(face, BLACK, 0.2 if state.startswith("deact") else 0.6)
        lit, low = ("#f0f0f0", mix(face, BLACK, 0.45))[:: -1 if down else 1]
        c.rect(0, 0, wide, high, face)
        _rings(c, 0, 0, wide, high, ((lit, low),))
        c.rect(0 if name in ("maximize", "restore") else wide - 1, 0, 1, high, BLACK)
        marks = _SLAB_MARKS.get(name) or GLYPHS[name]
        x, y = (wide - len(marks[0])) // 2, (high - len(marks)) // 2
        c.bitmap(marks, x + 1, y + 1, mix(face, WHITE, 0.8))
        c.bitmap(marks, x, y, ink)

    return f, draw, button


#: engraved: a dark line, and a light one a pixel further
_SLAB_MARKS = {
    "close": ("#.......#", ".#.....#.", "..#...#..", "...#.#...", "....#....", "...#.#...", "..#...#..", ".#.....#.", "#.......#"),
    "minimize": ("#######...", "#.....#...", "#.....#...", "#..#######", "#..#.....#", "#..#.....#", "####.....#", "...#.....#",
                 "...#.....#", "...#######"),
    "maximize": ("########", *("#......#",) * 6, "########"),
    "restore": ("####", "#..#", "#..#", "####"),
}  # fmt: skip


def _outline(t: Theme) -> tuple[Frame, Draw, Callable]:
    """A one-pixel line in the theme's border colour, and a glow of it outside."""
    pad = 12
    f = Frame(top=28, side=1, bottom=1, title=20, edge=(4, 4), button=(20, 20), gap=2,
              button_top=0, align="Center", pad=pad, title_side=6)  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        line = t.accent if active else mix(t.border, t.bg, 0.6)
        strength = 0.55 if active else 0.12
        # the glow: rings of falling opacity around the frame
        for i in range(pad):
            a = strength * ((i + 1) / pad) ** 2.6
            c.rect(i, i, w - 2 * i, 1, line, a)
            c.rect(i, h - 1 - i, w - 2 * i, 1, line, a)
            c.rect(i, i + 1, 1, h - 2 * i - 2, line, a)
            c.rect(w - 1 - i, i + 1, 1, h - 2 * i - 2, line, a)
        x, y, fw, fh = pad, pad, w - 2 * pad, h - 2 * pad
        c.rect(x, y, fw, fh, line)
        c.rect(x + 1, y + 1, fw - 2, f.top - 2, t.title if active else t.caption)
        c.rect(x + 1, y + f.top, fw - 2, fh - f.top - 1, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        w, h = f.button
        ink = t.title_text if "inactive" not in state else t.caption_text
        if state.startswith(("hover", "pressed")):
            fill = t.accent if state.startswith("pressed") else mix(t.title, t.accent, 0.3)
            if name == "close":
                fill = t.accent2 if state.startswith("pressed") else mix(t.title, t.accent2, 0.45)
            c.rounded(1, 1, w - 2, h - 2, t.rounding, fill)
            ink = BLACK if state.startswith("pressed") else mix(ink, WHITE, 0.4)
        elif state.startswith("deactivated"):
            ink = t.dim
        rows = GLYPHS[name]
        c.bitmap(rows, (w - max(map(len, rows))) // 2, (h - len(rows)) // 2, ink)

    return f, draw, button


def _lcars(t: Theme) -> tuple[Frame, Draw, Callable]:
    """An LCARS elbow: a bar across the top turning into one down the left side."""
    f = Frame(top=32, side=14, bottom=8, title=26, edge=(2, 4), button=(30, 20), gap=4,
              button_top=3, align="Left", title_side=6, text_gap=10, own=True, round=True)  # fmt: skip
    outer = 14

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        bar = t.title if active else t.caption
        rail = t.caption if active else mix(t.caption, BLACK, 0.45)
        foot = t.highlight if active else mix(t.highlight, BLACK, 0.45)
        height = f.top - 2
        c.rect(outer, 0, w - 2 * outer, height + 1, bar)
        for x in (0, w - outer):  # half a pixel into the corner, which it would have a gap to on a scaled screen
            c.rect(x, outer - 0.5, outer, height - outer + 1.5, bar)
        c.path([("M", 0, outer), ("A", outer, 1, outer, 0), ("L", outer, outer), ("Z",)], bar)
        c.path([("M", w - outer, 0), ("A", outer, 1, w, outer), ("L", w - outer, outer),
                ("Z",)], bar)  # fmt: skip
        c.rect(0, height, w, 2, BLACK)
        c.rect(0, f.top, w, h - f.top - f.bottom, BLACK)
        c.rect(0, f.top, 8, h - f.top - f.bottom, rail)
        low = h - f.bottom
        c.rect(8, low, w - 8, f.bottom, BLACK)
        c.rect(8, low + 2, w - 8 - 6, f.bottom - 2, foot)
        c.rect(0, low, 8, 2, rail)
        c.path([("M", 0, low), ("L", 8, low), ("L", 8, h), ("A", 8, 1, 0, h - 8), ("Z",)], rail)

    def button(c: Canvas, name: str, state: str) -> None:
        w, h = f.button
        fill, ink = BLACK, t.title if "inactive" not in state else t.caption
        if state.startswith("hover"):
            fill, ink = t.heading, BLACK
        elif state.startswith("pressed"):
            fill, ink = t.highlight, BLACK
        elif state.startswith("deactivated"):
            ink = t.button
        if name == "close" and state.startswith("hover"):
            fill = t.border
        c.rounded(0, 0, w, h, h / 2, fill)
        rows = GLYPHS[name]
        c.bitmap(rows, (w - max(map(len, rows))) // 2, (h - len(rows)) // 2, ink)

    return f, draw, button


def _centred(c: Canvas, rows: tuple[str, ...], w: int, h: int, ink: str, dx: int = 0,
             dy: int = 0) -> None:  # fmt: skip
    c.bitmap(rows, (w - max(map(len, rows))) // 2 + dx, (h - len(rows)) // 2 + dy, ink)


def _rings(c: Canvas, x: int, y: int, w: int, h: int, rings: tuple[tuple[str, str], ...]) -> None:
    for i, (tl, br) in enumerate(rings):
        c.rect(x + i, y + i, w - 2 * i, 1, tl)
        c.rect(x + i, y + i, 1, h - 2 * i, tl)
        c.rect(x + i, y + h - 1 - i, w - 2 * i, 1, br)
        c.rect(x + w - 1 - i, y + i, 1, h - 2 * i, br)


def _rows(c: Canvas, x: int, y: int, w: int, colours: tuple[str, ...], radius: int = 0) -> None:
    """Rows of colour, the upper corners rounded: rectangles only, so that any piece of the
    frame can be cut from them. Each goes on behind those below it: side by side they would have gaps between them on a
    screen that is scaled by 120 %."""
    high = len(colours)
    for j, colour in enumerate(colours):
        cut = radius - math.sqrt(radius**2 - (radius - j - 0.5) ** 2) if j < radius else 0.0
        whole = math.ceil(cut)
        c.rect(x + whole, y + j, w - 2 * whole, high - j, colour)
        if whole - cut > 0.05:
            for at in (x + whole - 1, x + w - whole):
                c.rect(at, y + j, 1, 1, colour, whole - cut)


def _blend(n: int, *stops: tuple[float, str]) -> tuple[str, ...]:
    """``n`` rows running through (position, colour) stops."""
    out = []
    for i in range(n):
        at = i / max(n - 1, 1)
        (p, a), (q, b) = next(
            (lo, hi) for lo, hi in pairwise(stops) if at <= hi[0] or hi is stops[-1]
        )
        out.append(mix(a, b, (at - p) / (q - p) if q > p else 1))
    return tuple(out)


_DOWN = ("#######", ".#####.", "..###..", "...#...")
_UP = _DOWN[::-1]


def _win31(t: Theme) -> tuple[Frame, Draw, Callable]:
    """The box at the left has the window's menu, and closes it with two clicks: there was no button for that."""
    face = t.button
    shadow = mix(face, BLACK, 1 / 3)
    f = Frame(top=25, side=4, bottom=4, title=20, edge=(4, 1), button=(19, 20), align="Center",
              title_side=0, own=True, menu=True)  # fmt: skip
    marks = {"minimize": _DOWN, "maximize": _UP, "restore": (*_UP, ".......", *_DOWN)}

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, BLACK)
        c.rect(1, 1, w - 2, h - 2, face)
        c.rect(3, 3, w - 6, h - 6, BLACK)
        c.rect(4, 4, w - 8, 20, t.title if active else t.caption)
        c.rect(4, 25, w - 8, h - 29, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        w, h = f.button
        down = state.startswith("pressed")
        if name == "menu":
            c.rect(0, 0, w, h, mix(face, BLACK, 0.2) if down else face)
            c.rect(w - 1, 0, 1, h, BLACK)
            c.rect(4, 10, 13, 3, shadow)
            c.rect(3, 9, 13, 3, BLACK)
            c.rect(4, 10, 11, 1, WHITE)
            return
        c.rect(0, 0, w, h, BLACK)
        c.rect(1, 0, w - 1, h, face)
        if down:
            c.rect(1, 0, w - 1, 1, shadow)
            c.rect(1, 0, 1, h, shadow)
        else:
            _rings(c, 1, 0, w - 1, h, ((WHITE, shadow), (face, shadow)))
        ink = shadow if state.startswith("deactivated") else BLACK
        _centred(c, marks.get(name, GLYPHS[name]), w + 1, h, ink, down, down)

    return f, draw, button


def _motif(t: Theme) -> tuple[Frame, Draw, Callable]:
    """mwm's frame: all of it in the title's colour, every part raised. The box at the left has the window's menu."""
    from default_themes.draw.skins_bevel import edges

    f = Frame(top=28, side=6, bottom=6, title=21, edge=(6, 1), button=(21, 21), align="Center",
              title_side=0, own=True, menu=True)  # fmt: skip

    def colour(active: bool) -> str:
        return t.title if active else t.caption

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        fill = colour(active)
        light, dark = edges(fill)
        c.rect(0, 0, w, h, fill)
        _rings(c, 0, 0, w, h, ((light, dark), (light, dark)))
        _rings(c, 5, 27, w - 10, h - 32, ((dark, light),))
        c.rect(6, 6, w - 12, 1, light)  # no upright lines: this piece is repeated
        c.rect(6, 26, w - 12, 1, dark)
        c.rect(6, 28, w - 12, h - 34, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        fill = colour("inactive" not in state)
        light, dark = edges(fill)
        down = state.startswith("pressed")
        if state.startswith("hover"):
            fill = mix(fill, WHITE, 0.15)
        c.rect(0, 0, 21, 21, fill)
        _rings(c, 0, 0, 21, 21, ((dark, light) if down else (light, dark),))
        up, sunk = ((light, dark),), ((dark, light),)
        if name == "menu":
            _rings(c, 5, 8, 11, 4, up)
        elif name == "minimize":
            _rings(c, 8, 8, 5, 5, up)
        elif name in ("maximize", "restore"):
            _rings(c, 5, 5, 11, 11, up if name == "maximize" else sunk)
        else:
            ink = t.title_text if "inactive" not in state else t.caption_text
            _centred(c, GLYPHS[name], 21, 21, dark if state.startswith("deact") else ink, down, down)

    return f, draw, button


def _indigo(t: Theme) -> tuple[Frame, Draw, Callable]:
    """IRIX's 4Dwm: a frame of eight pixels with a cut near each corner, and in it the title, all in one colour."""
    from default_themes.draw.skins_bevel import bevel

    side, size, cut = 8, 23, 24
    f = Frame(top=side + size + 1, side=side, bottom=side, title=size - 2, edge=(side + 1, 2), button=(24, size - 2),
              title_side=0, text_gap=10, corner=cut, own=True, menu=True)  # fmt: skip

    def colour(active: bool) -> str:
        return t.title if active else t.caption

    def row(fill: str) -> tuple[str, ...]:
        (light, dark), (pale, dim) = bevel(fill)
        return (light, pale, *(fill,) * (size - 4), dim, dark, BLACK)

    f = replace(f, rows=(row(t.title), row(t.caption)))

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        fill = colour(active)
        rings = bevel(fill)
        c.rect(0, 0, w, h, fill)
        _rings(c, 0, 0, w, h, ((BLACK, BLACK), *rings))
        _rings(c, side - 2, side - 2, w - 2 * side + 4, h - 2 * side + 4, (rings[1][::-1], (BLACK, rings[0][1])))
        at = side + cut - 4  # the cuts
        for x in (at, w - at - 2):
            for y in (1, h - side + 1):
                c.rect(x, y, 1, side - 2, rings[0][1])
                c.rect(x + 1, y, 1, side - 2, rings[0][0])
        _rows(c, side, side, w - 2 * side, f.rows[not active])
        c.rect(side, f.top, w - 2 * side, h - f.top - side, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        fill = colour("inactive" not in state)
        if state.startswith("hover"):
            fill = mix(fill, WHITE, 0.2)
        ink = mix(fill, BLACK, 0.4) if state.startswith("deact") else BLACK
        wide, high = f.button
        c.rect(0, 0, wide, high, fill)
        _rings(c, 0, 0, wide, high, bevel(fill, down=state.startswith("pressed")))
        if name == "menu":
            _rings(c, 4, 8, 15, 4, ((ink, ink),))
            c.rect(5, 12, 15, 1, ink)
            c.rect(19, 9, 1, 4, ink)
        elif name == "minimize":
            _rings(c, 9, 8, 5, 5, ((ink, ink),))
            c.rect(10, 13, 5, 1, ink)
            c.rect(14, 9, 1, 5, ink)
        elif name in ("maximize", "restore"):
            less = 0 if name == "maximize" else 3
            _rings(c, 5 + less, 2 + less, 13 - 2 * less, 15 - 2 * less, ((ink, ink),))
            c.rect(6 + less, 17 - less, 13 - 2 * less, 1, ink)
            c.rect(18 - less, 3 + less, 1, 15 - 2 * less, ink)
        else:
            _centred(c, GLYPHS[name], wide, high, ink)

    return f, draw, button


def _beos(t: Theme) -> tuple[Frame, Draw, Callable]:
    """BeOS: a yellow tab, as wide as the title, on a grey frame of five pixels."""
    face, high = t.bg, 22
    line, grey = mix(t.border, BLACK, 0.25), mix(face, BLACK, 0.18)

    def colour(active: bool) -> str:
        return t.title if active else t.caption

    def tab(c: Canvas, w: int, h: int, active: bool) -> None:
        fill = colour(active)
        light, dark = mix(fill, WHITE, 0.6), mix(fill, BLACK, 0.2)
        c.rect(0, 0, w, h, line)
        _rows(c, 1, 1, w - 2, _blend(h - 1, (0, mix(fill, WHITE, 0.45)), (1, fill)))
        c.rect(1, 1, w - 2, 1, light)
        c.rect(1, 1, 1, h - 1, light)
        c.rect(w - 2, 2, 1, h - 2, dark)

    # the tab covers the frame's own line
    f = Frame(top=high + 5, side=5, bottom=5, title=20, edge=(2, 5), button=(15, 15), gap=4, button_top=2, title_side=0,
              text_gap=6, own=True, tab=Tab(6, high + 1, tab))  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, high, w, h - high, line)
        c.rect(1, high + 1, w - 2, h - high - 2, face)
        _rings(c, 1, high + 1, w - 2, h - high - 2, ((WHITE, grey),))
        _rings(c, 4, high + 4, w - 8, h - high - 8, ((line, line),))
        c.rect(5, f.top, w - 10, h - f.top - 5, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        fill = colour("inactive" not in state)
        down = state.startswith("pressed")
        light, dark = mix(fill, WHITE, 0.65), mix(fill, BLACK, 0.35)
        shade = (fill, light) if down else (light, fill)

        def gem(x: int, y: int, size: int) -> None:
            draw_box(c, x, y, size, size, Box(fill, ((dark, dark), (light, mix(fill, BLACK, 0.12))),
                                              shade=((0, shade[0]), (1, shade[1]))))  # fmt: skip

        if state.startswith("deactivated"):
            dark = mix(fill, BLACK, 0.15)
        if name == "close":
            gem(1, 1, 13)
        elif name in ("maximize", "restore"):  # a small and a large square
            gem(5, 5, 9)
            gem(1, 1, 7)
        elif name == "minimize":
            gem(4, 4, 8)
        else:
            _centred(c, GLYPHS[name], 15, 15, legible(dark, fill, 3))
        if state.startswith("hover") and name in ("close", "minimize"):
            _centred(c, GLYPHS[name], 15, 15, t.title_text)

    return f, draw, button


def _pattern(height: int, rows: dict[int, str]) -> tuple[str, ...]:
    return tuple(rows.get(y, ".") for y in range(height))


def _paper(t: Theme, *, line: int, stripes: str, size: int = 24) -> tuple[Frame, Draw, Callable]:
    """One-bit screens: a white bar with lines (Macintosh) or dots (GEM) on both sides of the
    title, black where it matters. Inactive bars are plain."""
    ink = t.text  # ``size``: the buttons are as high as the bar
    f = Frame(top=size + 2 * line, side=line, bottom=line, title=size, edge=(line, line),
              button=(size, size), align="Center",
              title_side=-line if stripes == "dots" else 3)  # fmt: skip
    grey = mix(t.title, ink, 0.3)
    lined = {"lines": range(4, size - 4, 2), "dots": range(4, 20, 3), "": ()}[stripes]

    def rows(active: bool) -> tuple[str, ...]:
        fill = t.title if active else t.caption
        return tuple(grey if active and y in lined else fill for y in range(size))

    f = replace(f, rows=(rows(True), rows(False)))
    if stripes:
        marks = {y: "#" for y in lined} if stripes == "lines" else {
            y: "##.." for y in range(3, 21) if (y - 3) % 4 < 2}  # fmt: skip
        f = replace(f, lines=Lines((_pattern(size, marks), _pattern(size, {})), (ink, ink), line))

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, ink)
        _rows(c, line, line, w - 2 * line, rows(active))
        c.rect(line, f.top, w - 2 * line, h - f.top - line, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        active = "inactive" not in state
        paper = t.title if active else t.caption
        colour = ink if active and not state.startswith("deact") else t.dim
        down = state.startswith("pressed")
        lit = down or state.startswith("hover")
        if stripes == "lines":  # a Macintosh box, clear of the lines
            box = size - 8
            c.rect(2, 3, size - 4, size - 6, paper)
            _rings(c, 4, 4, box, box, ((colour, colour),))
            if down:
                c.rect(5, 5, box - 2, box - 2, colour)
            elif name in ("maximize", "restore"):
                _rings(c, 4, 4, box * 2 // 3, box * 2 // 3, ((colour, colour),))
            elif name == "minimize":
                c.rect(5, 4 + box // 2 - 1, box - 2, 1, colour)
                c.rect(5, 4 + box // 2 + 1, box - 2, 1, colour)
            elif name != "close":
                _centred(c, GLYPHS[name], size, size, colour)
            if lit and not down and name == "close":
                _centred(c, GLYPHS[name], size, size, colour)
            return
        c.rect(0, 0, size, size, colour if down else paper)
        c.rect(0, 0, line, size, colour)
        c.rect(size - line, 0, line, size, colour)
        mark = {"maximize": _GEM_FULL, "restore": _GEM_FULL, "close": _GEM_CLOSE}.get(
            name, GLYPHS[name])  # fmt: skip
        _centred(c, mark, size, size, paper if down else colour)
        if lit and not down:
            _rings(c, line, 0, size - 2 * line, size, ((colour, colour),))

    return f, draw, button


_GEM_CLOSE = ("##........##", "###......###", ".###....###.", "..###..###..", "...######...",
              "....####....", "....####....", "...######...", "..###..###..", ".###....###.",
              "###......###", "##........##")  # fmt: skip
_GEM_FULL = (".....##.....", "....####....", "...######...", "..########..", "............",
             "##........##", "##........##", "............", "..########..", "...######...",
             "....####....", ".....##.....")  # fmt: skip


def _mac(t: Theme) -> tuple[Frame, Draw, Callable]:
    return _paper(t, line=1, stripes="lines", size=19)


def _gem(t: Theme) -> tuple[Frame, Draw, Callable]:
    return _paper(t, line=1, stripes="dots")


def _zx81(t: Theme) -> tuple[Frame, Draw, Callable]:
    return _paper(t, line=2, stripes="")


def _platinum(t: Theme) -> tuple[Frame, Draw, Callable]:
    """Mac OS 9: a grey frame with light and dark edges, six ridges on both sides of the title, and
    small sunken boxes. Windows behind are flat."""
    size, dark = 18, mix(t.title, BLACK, 0.42)
    f = Frame(top=size + 4, side=6, bottom=6, title=size, edge=(2, 2), button=(19, size), align="Center",
              title_side=0)  # fmt: skip
    ridges = range(3, 15, 2)

    def rows(active: bool) -> tuple[str, ...]:
        fill = t.title if active else t.caption
        return tuple(mix(fill, WHITE, 0.6) if active and y in ridges else fill for y in range(size))

    marks = {y: "o" for y in ridges} | {y + 1: "#" for y in ridges}
    f = replace(f, rows=(rows(True), rows(False)),
                lines=Lines((_pattern(size, marks), _pattern(size, {})), (dark, dark), f.side))  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        line = BLACK if active else mix(t.border, t.caption, 0.35)
        fill = t.title if active else t.caption
        inside = 4, f.top - 2, w - 8, h - f.top - 2
        c.rect(0, 0, w, h, line)
        c.rect(1, 1, w - 2, h - 2, fill)
        if active:
            _rings(c, 1, 1, w - 2, h - 2, ((WHITE, dark),))
        _rows(c, f.side, 2, w - 2 * f.side, rows(active))
        c.rect(*inside, fill)
        _rings(c, *inside, ((dark, WHITE) if active else (fill, fill), (line, line)))
        c.rect(f.side, f.top, w - 2 * f.side, h - f.top - f.bottom, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        active = "inactive" not in state
        paper = t.title if active else t.caption
        x, y, box = 3, 2, 13
        c.rect(0, 0, f.button[0], size, paper)
        if not active and not state.startswith(("hover", "pressed")):
            _rings(c, x + 1, y + 1, box - 2, box - 2, ((mix(paper, BLACK, 0.3),) * 2,))
            return
        down, ink = state.startswith("pressed"), t.dim if state.startswith("deact") else BLACK
        fill = mix(paper, BLACK, 0.4) if down else mix(paper, WHITE, 0.25)
        _rings(c, x, y, box, box, ((dark, WHITE), (ink, ink)))
        c.rect(x + 2, y + 2, box - 4, box - 4, fill)
        _rings(c, x + 2, y + 2, box - 4, box - 4, ((dark, fill) if down else (WHITE, dark),))
        if name in ("maximize", "restore"):
            c.rect(x + 7, y + 2, 1, 6, ink)
            c.rect(x + 2, y + 7, 6, 1, ink)
        elif name == "minimize":
            c.rect(x + 2, y + 5, box - 4, 1, ink)
            c.rect(x + 2, y + 7, box - 4, 1, ink)
        elif name != "close":
            c.bitmap(GLYPHS[name], x + (box - max(map(len, GLYPHS[name]))) // 2, y + (box - len(GLYPHS[name])) // 2, ink)
        elif state.startswith("hover"):
            for i in range(5):
                c.rect(x + 4 + i, y + 4 + i, 1, 1, ink)
                c.rect(x + 8 - i, y + 4 + i, 1, 1, ink)

    return f, draw, button


_NEXT_MARKS = {
    "close": ("#.......#", ".#.....#.", "..#...#..", "...#.#...", "....#....", "...#.#...", "..#...#..", ".#.....#.",
              "#.......#"),
    "minimize": (*("#########",) * 3, *("#.......#",) * 5, "#########"),
    "maximize": ("#########", *("#.......#",) * 7, "#########"),
    "restore": ("..#######", "..#.....#", "..#.....#", "#######.#", "#.....#.#", "#.....#.#", "#.....###", "#.....#..",
                "#######.."),
}  # fmt: skip


def _next(t: Theme) -> tuple[Frame, Draw, Callable]:
    """NeXTSTEP: a black bar of 23 pixels with buttons of 15, and a bar below for resizing. GNUstep and Window Maker
    have the same sizes."""
    size, dark = 19, t.border
    blank = _pattern(size, {})
    f = Frame(top=size + 4, side=1, bottom=9, title=size, edge=(2, 2), button=(19, size), align="Center",
              title_side=1, rows=((t.title,) * size, (t.caption,) * size), lines=Lines((blank, blank), (dark, dark), 2),
              notches=30)  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        fill = t.title if active else t.caption
        c.rect(0, 0, w, h, BLACK)
        c.rect(1, 1, w - 2, f.top - 2, fill)
        c.rect(1, 1, w - 2, 1, t.bg if active else WHITE)  # no upright lines: this piece is repeated
        c.rect(1, f.top - 2, w - 2, 1, dark)
        foot = h - f.bottom
        c.rect(1, f.top, w - 2, foot - f.top, t.bg)
        c.rect(1, foot, w - 2, 1, dark)
        c.rect(1, foot + 1, w - 2, 1, WHITE)
        c.rect(1, foot + 2, w - 2, f.bottom - 3, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        c.rect(0, 0, 19, size, t.caption if "inactive" in state else t.title)
        down, off = state.startswith("pressed"), state.startswith("deact")
        c.rect(2, 2, 15, 15, WHITE if down else t.hover if state.startswith("hover") else t.button)
        _rings(c, 2, 2, 15, 15, ((WHITE, BLACK),) if "inactive" not in state else ((WHITE, dark),))
        _rings(c, 3, 3, 13, 13, ((WHITE if down else t.button, dark),))
        rows = _NEXT_MARKS.get(name) or GLYPHS[name]
        c.bitmap(rows, 2 + (14 - max(map(len, rows))) // 2, 2 + (14 - len(rows)) // 2, dark if off else BLACK)

    return f, draw, button


#: as on a remote control
_KEYS = {"close": "bad", "maximize": "good", "restore": "good", "minimize": "warn"}


def _teletext(t: Theme) -> tuple[Frame, Draw, Callable]:
    """A headline: yellow on blue, and coloured keys. Of the eight colours, nothing in between."""
    f = Frame(top=24, side=2, bottom=2, title=20, edge=(2, 2), button=(20, 20), gap=2, title_side=0, text_gap=8)

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, t.accent if active else t.border)
        c.rect(2, 2, w - 4, 20, t.title if active else t.caption)
        c.rect(2, 24, w - 4, h - 26, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        key, off = t.states[_KEYS.get(name, "info")], state.startswith("deact")
        if state.startswith(("hover", "pressed")):
            key = WHITE
        full = "inactive" not in state or key == WHITE
        c.rect(0, 0, 20, 20, key if full and not off else BLACK)
        ink = t.dim if off else BLACK if full else key
        _centred(c, GLYPHS[name], 20, 20, ink)

    return f, draw, button


def _soft(c: Canvas, w: int, h: int, pad: int, r: int, dark: float) -> None:
    """A shadow around a window whose upper corners are this round. Each side fades outwards, and each corner in a
    quarter of a circle."""

    def fading(first: float, last: float) -> list[tuple[float, str, float]]:
        """Stops from ``first``, where the window ends, to ``last``."""
        steps = [i / 6 for i in range(7)]
        return [(first + (last - first) * at, BLACK, dark * (1 - at) ** 2.4) for at in steps]

    top, side = pad + r, h - 2 * pad - r
    # each goes on for a pixel behind the window, for screens that are scaled by 120 %
    for x, y, wide, high, ends in ((top, 0, w - 2 * top, pad + 1, (0, pad, 0, 0)), (pad, h - pad - 1, w - 2 * pad, pad + 1, (0, h - pad, 0, h)),
                                   (0, top, pad + 1, side, (pad, 0, 0, 0)), (w - pad - 1, top, pad + 1, side, (w - pad, 0, w, 0))):  # fmt: skip
        c.rect(x, y, wide, high, c.linear(*ends, fading(0, 1)))
    for x, y, cx, cy, inner in ((0, 0, top, top, r), (w - top, 0, w - top, top, r), (0, h - pad, pad, h - pad, 0),
                                (w - pad, h - pad, w - pad, h - pad, 0)):  # fmt: skip
        wide = pad + inner
        c.rect(x, y, wide, wide, c.radial(cx, cy, wide, [(0, BLACK, dark), *fading(inner / wide, 1)] if inner else fading(0, 1)))


#: for the modern themes' buttons: 10 dots in 24
_LARGER = {
    "minimize": ("..........",) * 4 + ("##########",) * 2 + ("..........",) * 4,
    "maximize": ("##########",) * 2 + ("#........#",) * 7 + ("##########",),
    "restore": ("..########", "..########", "..#......#", "########.#", "########.#", "#......#.#", "#......#.#", "#......###",
                "#......#..", "########.."),
    "close": ("##......##", ".##....##.", "..##..##..", "...####...", "....##....", "...####...", "..##..##..", ".##....##.", "##......##"),
}


def _flat(t: Theme) -> tuple[Frame, Draw, Callable]:
    """Modern and plain: a thin line, coloured around the active window, round upper corners and a soft shadow. The bar
    has the colour of the tool bar below it, and nothing between them. Its sizes are those of KDE's own title bars with
    letters of 11 points."""
    pad, r = 18, 7
    f = Frame(top=36, side=1, bottom=1, title=24, edge=(7, 5), button=(24, 24), gap=6, align="Center", pad=pad,
              title_side=6, corner=r, icon=22, middle=True)  # fmt: skip
    f = replace(f, rows=((t.title,) * 36, (t.caption,) * 36))

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        _soft(c, w, h, pad, r, 0.16 if active else 0.08)
        x, y, fw, fh = pad, pad, w - 2 * pad, h - 2 * pad
        line, bar = (t.accent, t.title) if active else (t.border, t.caption)
        _rows(c, x, y, fw, (line,) * f.top, r)
        c.rect(x, y + f.top, fw, fh - f.top, line)
        _rows(c, x + 1, y + 1, fw - 2, (bar,) * (f.top - 1), r - 1)
        c.rect(x + 1, y + f.top, fw - 2, fh - f.top - 1, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        ink = t.caption_text if "inactive" in state else t.title_text
        if state.startswith(("hover", "pressed")):
            fill = {"close": t.states["bad"], "minimize": t.states["warn"]}.get(name, t.states["good"])
            c.circle(12, 12, 11, mix(fill, BLACK, 0.2) if state.startswith("pressed") else fill)
            ink = legible(t.bg, fill)
        elif state.startswith("deact"):
            ink = mix(ink, t.caption, 0.6)
        _centred(c, _LARGER.get(name) or GLYPHS[name], 24, 24, ink)

    return f, draw, button


def _instrument(t: Theme) -> tuple[Frame, Draw, Callable]:
    """Two blue lines around everything, and a pale bar for the title of the active window."""
    f = Frame(top=29, side=4, bottom=4, title=20, edge=(6, 3), button=(20, 18), gap=1, align="Center", title_side=3)
    f = replace(f, rows=tuple((*(bar,) * 27, t.bg, t.border) for bar in (t.title, t.caption)))

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        line = t.border if active else mix(t.border, t.bg, 0.45)
        for i, colour in enumerate((line, t.bg, line, t.bg)):  # each on the one before
            at = (0, 1, 3, 4)[i]
            c.rect(at, at, w - 2 * at, h - 2 * at, colour)
        c.rect(3, 3, w - 6, 23, t.title if active else t.caption)
        c.rect(3, 26, w - 6, 2, t.bg)
        c.rect(3, 28, w - 6, 1, line)

    def button(c: Canvas, name: str, state: str) -> None:
        ink = t.caption_text if "inactive" in state else t.title_text
        if state.startswith(("hover", "pressed")):  # a key with a lamp in it
            c.rect(1, 1, 18, 16, mix(t.accent2, BLACK, 0.25) if state.startswith("pressed") else t.accent2)
            ink = BLACK
        elif state.startswith("deact"):
            ink = mix(ink, t.caption, 0.6)
        _centred(c, GLYPHS[name], 20, 18, ink)

    return f, draw, button


def _cells(t: Theme) -> tuple[Frame, Draw, Callable]:
    """A thick green line, and the title on a red block with black cells in it for the buttons."""
    f = Frame(top=30, side=2, bottom=2, title=20, edge=(6, 4), button=(22, 20), gap=2, align="Center", title_side=4)
    f = replace(f, rows=((*(t.title,) * 28, *(t.bg,) * 2), (*(t.caption,) * 28, *(t.border,) * 2)))

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        line = t.accent2 if active else mix(t.accent2, t.bg, 0.62)
        c.rect(0, 0, w, h, line)
        c.rect(2, 2, w - 4, h - 4, t.bg)
        c.rect(2, 2, w - 4, 26, t.title if active else t.caption)
        if not active:
            c.rect(2, 28, w - 4, 1, t.border)

    def button(c: Canvas, name: str, state: str) -> None:
        dull = "inactive" in state or state.startswith("deact")
        fill, ink = t.bg, t.caption_text if dull else t.text
        if state.startswith(("hover", "pressed")):
            fill, ink = mix(t.text, WHITE, 0.3) if state.startswith("pressed") else t.text, t.bg
        c.rounded(0, 1, 22, 18, 4, t.border if dull else t.bg)
        c.rounded(1, 2, 20, 16, 3, fill)
        _centred(c, GLYPHS[name], 22, 20, ink)

    return f, draw, button


#: signs of maps: a bomber that goes down, a place and a target
_MAP = {
    "minimize": ("#############", "##.........##", ".##.......##.", "..##.....##..", "...##...##...", "....##.##....", ".....###.....", "......#......"),
    "maximize": ("###########", *("#.........#",) * 9, "###########"),
    "restore": (".....#.....", "....#.#....", "...#...#...", "..#.....#..", ".#.......#.", "#.........#", ".#.......#.", "..#.....#..", "...#...#...", "....#.#....", ".....#....."),
    "close": ("....#####....", "..##.....##..", ".#.........#.", ".#.#.....#.#.", "#...#...#...#", "#....#.#....#", "#.....#.....#",
              "#....#.#....#", "#...#...#...#", ".#.#.....#.#.", ".#.........#.", "..##.....##..", "....#####...."),
}  # fmt: skip


def _war_room(t: Theme) -> tuple[Frame, Draw, Callable]:
    """The bright frame of the largest screen, with a blue glow around it; the others have a thin blue line."""
    pad = 16
    f = Frame(top=30, side=3, bottom=3, title=20, edge=(6, 4), button=(22, 20), gap=4, align="Left", pad=pad, title_side=5, text_gap=8)
    f = replace(f, rows=((*(t.title,) * 29, t.border), (*(t.caption,) * 29, mix(t.border, t.bg, 0.45))))

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        strength = 0.5 if active else 0.1
        for i in range(pad):
            a = strength * ((i + 1) / pad) ** 2.4
            c.rect(i, i, w - 2 * i, 1, t.border, a)
            c.rect(i, h - 1 - i, w - 2 * i, 1, t.border, a)
            c.rect(i, i + 1, 1, h - 2 * i - 2, t.border, a)
            c.rect(w - 1 - i, i + 1, 1, h - 2 * i - 2, t.border, a)
        x, y, fw, fh = pad, pad, w - 2 * pad, h - 2 * pad
        thick, line = (2, t.text) if active else (1, t.border)
        c.rect(x, y, fw, fh, line)
        c.rect(x + thick, y + thick, fw - 2 * thick, fh - 2 * thick, t.bg)
        c.rect(x + thick, y + thick, fw - 2 * thick, f.top - thick, t.border if active else mix(t.border, t.bg, 0.45))
        c.rect(x + thick, y + thick, fw - 2 * thick, f.top - thick - 1, t.title if active else t.caption)

    def button(c: Canvas, name: str, state: str) -> None:
        paint = {"minimize": t.accent, "maximize": t.states["good"], "restore": t.states["good"], "close": t.states["bad"]}.get(name, t.text)
        ink = mix(paint, t.caption, 0.35) if "inactive" in state else paint
        if state.startswith(("hover", "pressed")):
            c.rect(0, 0, 22, 20, WHITE if state.startswith("pressed") else paint)
            ink = legible(t.bg, paint)
        elif state.startswith("deact"):
            ink = mix(paint, t.caption, 0.65)
        _centred(c, _MAP.get(name) or GLYPHS[name], 22, 20, ink)

    return f, draw, button


#: lamps at the left of the active window's bar: red, yellow or dark
_LAMPS = ("ryo", "ory", "rro")


def _housing(t: Theme) -> tuple[Frame, Draw, Callable]:
    """Grey sheet metal; the round latches of the computer's doors; and lamps, which are off if the window is not active. They open the
    window's menu."""
    pad, r, high = 18, 8, 30
    f = Frame(top=high, side=1, bottom=1, title=24, edge=(3, 3), button=(22, 20), button_top=2, gap=2, align="Left", pad=pad, title_side=6, text_gap=9,
              corner=r + 2, own=True, menu=True)  # fmt: skip

    def rows(active: bool) -> tuple[str, ...]:
        metal = t.title if active else t.caption
        return (mix(metal, WHITE, 0.45), *_blend(high - 3, (0, mix(metal, WHITE, 0.16)), (0.35, metal), (1, mix(metal, BLACK, 0.1))),
                mix(metal, BLACK, 0.42))  # fmt: skip

    f = replace(f, rows=((rows(True)[0], *rows(True)), (rows(False)[0], *rows(False))))

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        _soft(c, w, h, pad, r, 0.2 if active else 0.1)
        x, y, fw, fh = pad, pad, w - 2 * pad, h - 2 * pad
        line = mix(t.title, BLACK, 0.45) if active else t.border
        _rows(c, x, y, fw, (line,) * high, r)
        c.rect(x, y + high, fw, fh - high, line)
        _rows(c, x + 1, y + 1, fw - 2, rows(active), r - 1)
        c.rect(x + 1, y + high, fw - 2, fh - high - 1, t.bg)

    def lamps(c: Canvas, active: bool, near: bool) -> None:
        back = t.title if active else t.caption
        lit = {"r": ("#ff4030", "#ffb0a0"), "y": ("#ffd23c", "#fff2b8"), "o": ("#4c4f51", "#85898b")}
        for j, row in enumerate(_LAMPS):
            for i, lamp in enumerate(row):
                colour, shine = lit[lamp] if active or near else (mix(back, BLACK, 0.24), mix(back, WHITE, 0.3))
                x, y, ring = 8 * i, 7 * j, mix(back, WHITE, 0.55) if near else mix(back, BLACK, 0.5 if active else 0.12)
                c.rect(x + 1, y, 4, 6, ring)
                c.rect(x, y + 1, 6, 4, ring)
                c.rect(x + 1, y + 1, 4, 4, colour)
                c.rect(x + 1, y + 1, 2, 1, shine)

    def button(c: Canvas, name: str, state: str) -> None:
        dull, off = "inactive" in state, state.startswith("deact")
        back = t.caption if dull else t.title
        if name == "menu":
            return lamps(c, not dull, state.startswith(("hover", "pressed")))
        plate, slot = mix(back, WHITE, 0.72 if not dull else 0.45), mix(back, BLACK, 0.62)
        if state.startswith(("hover", "pressed")):
            plate = {"close": "#ff5a48", "minimize": "#ffd23c"}.get(name, "#9fd08a")
            plate, slot = mix(plate, BLACK, 0.2) if state.startswith("pressed") else plate, "#241f1a"
        elif off:
            plate, slot = mix(back, WHITE, 0.2), mix(back, BLACK, 0.2)
        c.circle(11, 10.8, 9.2, mix(back, BLACK, 0.45))
        c.circle(11, 10, 9, mix(plate, WHITE, 0.35))
        c.circle(11, 10, 8, mix(plate, BLACK, 0.12))
        if name == "minimize":  # the latch itself
            c.rounded(5, 8, 12, 4, 1, slot)
            c.rect(6, 9, 10, 1, mix(plate, WHITE, 0.5))
            return
        _centred(c, {"maximize": _LATCH_FULL, "restore": _LATCH_BACK, "close": _LATCH_CLOSE}.get(name, GLYPHS[name]), 22, 20, slot)

    return f, draw, button


_LATCH_FULL = ("########", "########", "##....##", "##....##", "##....##", "##....##", "########", "########")
_LATCH_BACK = ("..######", "..######", "......##", "#####.##", "#####.##", "##.##...", "##.##...", "#####...")
_LATCH_CLOSE = ("##....##", "###..###", ".######.", "..####..", "..####..", ".######.", "###..###", "##....##")


def _sheet(t: Theme) -> tuple[Frame, Draw, Callable]:
    """A sheet with a thin line around it and no shadow; the active one is black, with a thick line below the title."""
    f = Frame(top=29, side=1, bottom=1, title=20, edge=(4, 5), button=(20, 20), gap=3, align="Center", title_side=5)
    f = replace(f, rows=((*(t.title,) * 27, *(t.accent,) * 2), (*(t.caption,) * 28, t.border)))

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, t.accent if active else t.border)
        _rows(c, 1, 1, w - 2, f.rows[not active][1:])
        c.rect(1, f.top, w - 2, h - f.top - 1, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        ink = t.caption_text if "inactive" in state else t.title_text
        if state.startswith(("hover", "pressed")):  # turned round, as on a reader
            c.rect(1, 1, 18, 18, t.dim if state.startswith("pressed") else t.highlight)
            ink = t.highlight_text
        elif state.startswith("deact"):
            ink = mix(ink, t.caption, 0.6)
        _centred(c, GLYPHS[name], 20, 20, ink)

    return f, draw, button


_CLEAR_MARKS = {
    "close": ("##........##", "###......###", ".###....###.", "..###..###..", "...######...", "....####....",
              "....####....", "...######...", "..###..###..", ".###....###.", "###......###", "##........##"),
    "minimize": ("............",) * 9 + ("############",) * 3,
    "maximize": (*("############",) * 3, *("##........##",) * 7, *("############",) * 2),
    "restore": ("...#########", "...#########", "...##.....##", "#########.##", "#########.##", "##.....##.##", "##.....##.##",
                "##.....#####", "##.....#####", "##.....##...", "#########...", "#########..."),
}  # fmt: skip


def _contrast(t: Theme) -> tuple[Frame, Draw, Callable]:
    """The active window's bar and frame are filled with the accent, the others have only a line around them. Buttons are
    large, and inverted under the mouse."""
    f = Frame(top=34, side=2, bottom=2, title=26, edge=(4, 4), button=(26, 26), gap=4, title_side=6,
              rows=((t.title,) * 34, (t.caption,) * 32 + (t.dim,) * 2))  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, t.title if active else t.dim)
        if not active:
            c.rect(2, 2, w - 4, 30, t.caption)
        c.rect(2, 34, w - 4, h - 36, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        ink, bar = (t.caption_text, t.caption) if "inactive" in state else (t.title_text, t.title)
        if state.startswith(("hover", "pressed")):
            c.rect(0, 0, 26, 26, ink)
            ink = bar
        elif state.startswith("deact"):
            ink = mix(ink, bar, 0.4)
        _centred(c, _CLEAR_MARKS.get(name) or GLYPHS[name], 26, 26, ink)

    return f, draw, button


_TAB_MARKS = {
    "close": _NEXT_MARKS["close"], "restore": _NEXT_MARKS["restore"],
    "minimize": ("#########", "#########"), "maximize": ("#########", *("#.......#",) * 7, "#########"),
}  # fmt: skip


def _tab(t: Theme) -> tuple[Frame, Draw, Callable]:
    """Smalltalk-80: the title in a tab of 20 pixels with lines of two, black on the active window. Its windows had a
    menu instead of buttons."""
    size, line = 18, t.border

    def tab(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, line)
        c.rect(2, 2, w - 4, size, t.title if active else t.caption)

    f = Frame(top=size + 4, side=2, bottom=2, title=size, edge=(2, 2), button=(size, size), title_side=0,
              text_gap=4, own=True, tab=Tab(2, size + 4, tab))  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, f.top - 2, w, h - f.top + 2, line)
        c.rect(2, f.top, w - 4, h - f.top - 2, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        paper, ink = (t.caption, t.caption_text) if "inactive" in state else (t.title, t.title_text)
        if state.startswith(("hover", "pressed")):
            paper, ink = ink, paper
        c.rect(0, 0, size, size, paper)
        rows = _TAB_MARKS.get(name) or GLYPHS[name]
        c.bitmap(rows, (size - max(map(len, rows))) // 2, (size - len(rows)) // 2, t.dim if state.startswith("deact") else ink)

    return f, draw, button


def _star(t: Theme) -> tuple[Frame, Draw, Callable]:
    """Xerox Star: the title and the commands in white boxes on every other pixel. Its second row, with commands, is
    what programs have as their toolbar. All windows looked the same; here the ones behind are of a lighter grey."""
    size, ink = 24, t.border
    # the last row is the line below the header where there is no toolbar
    f = Frame(top=size + 2, side=2, bottom=2, title=size, edge=(2, 0), button=(19, size), align="Center", title_side=1,
              rows=((mix(WHITE, ink, 0.3),) * size, (mix(WHITE, ink, 0.12),) * size),
              lines=Lines((("#.", ".#") * (size // 2), ("#...", "#...", "..#.", "..#.") * (size // 4)), (ink, ink), 2),
              pill=3)  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, ink)
        _rows(c, 2, 2, w - 4, f.rows[not active])
        c.rect(2, f.top, w - 4, h - f.top - 2, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        colour = t.dim if state.startswith("deact") or state == "inactive" else ink
        down = state.startswith("pressed")
        draw_box(c, 1, 3, 17, size - 6, Box(ink if down else t.hover if state.startswith("hover") else WHITE, ((colour, colour),), 3, 3))
        rows = _STAR_MARKS.get(name) or GLYPHS[name]
        c.bitmap(rows, 1 + (17 - max(map(len, rows))) // 2, (size - len(rows)) // 2, WHITE if down else colour)

    return f, draw, button


_STAR_MARKS = {
    "close": ("#.......#", ".#.....#.", "..#...#..", "...#.#...", "....#....", "...#.#...", "..#...#..", ".#.....#.", "#.......#"),
    "minimize": (".........",) * 6 + ("#########",) * 3,
    "maximize": ("#########", *("#.......#",) * 7, "#########"),
    "restore": ("...######", "...#....#", "######..#", "#....#..#", "#....#..#", "#....####", "#....#...", "######..."),
}  # fmt: skip


def _geos(t: Theme) -> tuple[Frame, Draw, Callable]:
    """GEOS: lines on both sides of the title, and boxes from edge to edge; the one that closes has a bar in it. Lines are
    two pixels thick, as all was drawn in dots of that size."""
    size, ink = 22, t.border
    marks = {y: "#" for y in range(size) if y % 4 > 1 and y < size - 2}
    pale = mix(t.title, ink, 0.25)
    f = Frame(top=size + 4, side=2, bottom=2, title=size, edge=(2, 2), button=(26, size), gap=0, align="Center", title_side=6,
              rows=(tuple(pale if y in marks else t.title for y in range(size)), (t.caption,) * size),
              lines=Lines((_pattern(size, marks), _pattern(size, {})), (ink, ink), 2))  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, ink)
        _rows(c, 2, 2, w - 4, f.rows[not active])
        c.rect(2, f.top, w - 4, h - f.top - 2, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        w, down = f.button[0], state.startswith("pressed")
        colour = t.dim if state.startswith("deact") or "inactive" in state else ink
        paper, mark = (colour, t.title) if down else (t.hover if state.startswith("hover") else t.title, colour)
        c.rect(0, 0, w, size, colour)
        c.rect(2, 0, w - 4, size, paper)
        _centred(c, _GEOS_MARKS.get(name) or GLYPHS[name], w, size, mark)

    return f, draw, button


def _ensemble(t: Theme) -> tuple[Frame, Draw, Callable]:
    """GeoWorks Ensemble: wide boxes with Motif's signs, dot by dot as in its source, at both ends of a dark bar. The
    frame has six pixels, with notches where the corners begin."""
    wide, high, line, thick = 26, 18, t.border, 6
    f = Frame(top=high + thick + 1, side=thick, bottom=thick, title=high, edge=(thick, 1), button=(wide, high), align="Center",
              title_side=0, own=True, menu=True, corner=wide + 2)  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, t.bg)
        _rings(c, 0, 0, w, h, ((WHITE, line),))
        _rings(c, thick - 1, thick - 1, w - 2 * thick + 2, h - 2 * thick + 2, ((line, WHITE),))
        c.rect(thick, thick, w - 2 * thick, high + 1, t.title if active else t.caption)
        for x in (thick + wide - 1, w - thick - wide - 1):  # those at the sides would be in a piece that is repeated
            for y in (1, h - thick + 1):
                c.rect(x, y, 1, thick - 2, line)
                c.rect(x + 1, y, 1, thick - 2, WHITE)
        for x in (1, w - thick + 1):
            c.rect(x, thick + high - 1, thick - 2, 1, line)
            c.rect(x, thick + high, thick - 2, 1, WHITE)

    def button(c: Canvas, name: str, state: str) -> None:
        down = state.startswith("pressed")
        c.rect(0, 0, wide, high, t.hover if state.startswith("hover") else t.button)
        _rings(c, 0, 0, wide, high, ((line, WHITE) if down else (WHITE, line),))
        up, sunk = ((WHITE, BLACK),), ((BLACK, WHITE),)
        if name == "menu":
            _rings(c, 4, 7, 18, 3, up)
        elif name == "minimize":
            _rings(c, 11, 7, 4, 4, up)
        elif name in ("maximize", "restore"):
            _rings(c, 4, 3, 18, 11, up if name == "maximize" else sunk)
        else:
            _centred(c, GLYPHS[name], wide, high, line if state.startswith("deact") else BLACK, down, down)

    return f, draw, button


def _mousedesk(t: Theme) -> tuple[Frame, Draw, Callable]:
    """MouseDesk: five lines of two rows, a box to close at the left, and nothing but the title if the window is not
    active. The box that made windows larger, two squares one behind the other, was at their foot; here it is at the
    right, next to one that puts them away."""
    size, ink = 22, t.text
    marks = {y: "#" for y in range(size) if y % 4 > 1}
    faint = mix(t.title, ink, 0.3)
    f = Frame(top=size + 4, side=1, bottom=2, title=size, edge=(2, 2), button=(19, size), gap=0, align="Center", title_side=9, text_gap=12,
              rows=(tuple(faint if y in marks else t.title for y in range(size)), (t.caption,) * size),
              lines=Lines((_pattern(size, marks), _pattern(size, {})), (ink, ink), 3))  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, ink)
        _rows(c, 1, 2, w - 2, f.rows[not active])
        c.rect(1, f.top, w - 2, h - f.top - 2, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        if state in ("inactive", "deactivated-inactive"):
            return  # it is there, and shows when the mouse is on it
        colour, down = t.dim if state.startswith("deact") else ink, state.startswith("pressed")
        paper = t.caption if "inactive" in state else t.title
        fill = colour if down else t.hover if state.startswith("hover") else paper
        mark = paper if down else colour
        c.rect(0, 0, 19, size, paper)

        def square(x: int, y: int, w: int, h: int, line: str, inner: str) -> None:
            c.rect(x, y, w, h, line)
            c.rect(x + 1, y + 2, w - 2, h - 4, inner)

        square(2, 2, 15, 18, colour, fill)
        if name in ("maximize", "restore"):
            square(8, 9, 6, 8, mark, fill)
            square(5, 5, 6, 8, mark, fill)
        elif name == "minimize":
            c.rect(5, 14, 9, 2, mark)
        elif name != "close":
            _centred(c, GLYPHS[name], 19, size, mark)

    return f, draw, button


_GEOS_MARKS = {
    "close": ("############",) * 6,
    "minimize": ("............",) * 4 + ("############",) * 2,
    "maximize": ("....##....", "...####...", "..######..", ".########.", "##########", "....##....", "....##....", "....##....", "....##....", "....##...."),
    "restore": ("....##....", "....##....", "....##....", "....##....", "....##....", "##########", ".########.", "..######..", "...####...", "....##...."),
}  # fmt: skip


def _cga(t: Theme) -> tuple[Frame, Draw, Callable]:
    """Four colours: every other dot beside the title is magenta, two pixels large, and behind other windows a few are cyan."""
    size, line = 22, t.border
    f = Frame(top=size + 4, side=2, bottom=2, title=size, edge=(2, 2), button=(22, size), gap=0, align="Center", title_side=0,
              rows=((mix(t.title, t.accent, 0.35),) * size, (t.caption,) * size),
              lines=Lines((("##..", "##..", "..##", "..##") * 5 + ("##..", "##.."), ("....", "....", "##......", "##......") * 5 + ("....", "....")),
                          (t.accent, t.hover), 2))  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        colour = line if active else mix(line, BLACK, 0.4)
        c.rect(0, 0, w, h, colour)
        _rows(c, 2, 2, w - 4, f.rows[not active])
        c.rect(2, f.top, w - 4, h - f.top - 2, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        paper, ink = t.title, t.title_text if "inactive" not in state else t.caption_text
        if state.startswith("pressed"):
            paper, ink = t.title_text, BLACK
        elif state.startswith("hover"):
            paper, ink = t.accent if name == "close" else line, BLACK
        c.rect(0, 0, 22, size, paper)
        _centred(c, GLYPHS[name], 22, size, ink)

    return f, draw, button


def _screen(t: Theme) -> tuple[Frame, Draw, Callable]:
    """A line of inverted text, and a line around the window where a screen had none."""
    size = 23
    # where the line has the bar's colour, one sees no line: the title is in the middle of both
    title, edge = {"msdos": (24, (2, 0)), "amstrad_cpc": (23, (1, 2))}.get(t.id, (size, (2, 1)))
    f = Frame(top=size + 3, side=2, bottom=2, title=title, edge=edge, button=(22, size), gap=0, title_side=0, text_gap=8)

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, t.border if active else mix(t.border, t.bg, 0.45))
        c.rect(2, 2, w - 4, size, t.title if active else t.caption)
        c.rect(2, f.top, w - 4, h - f.top - 2, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        active = "inactive" not in state
        paper, ink = (t.title, t.title_text) if active else (t.caption, t.caption_text)
        if state.startswith("hover"):
            paper, ink = ink, paper
        elif state.startswith("pressed"):
            paper, ink = t.accent, legible(t.highlight_text, t.accent)
        c.rect(0, 0, 22, size, paper)
        _centred(c, _DOS_MARKS[name] if name in ("minimize", "maximize", "restore") else GLYPHS[name], 22, size, ink)

    return f, draw, button


_DOS_MARKS = {
    "close": ("######",) * 6,
    "minimize": ("......", "......", "......", "######", ".####.", "..##.."),
    "maximize": ("..##..", ".####.", "######", "..##..", "..##..", "..##.."),
    "restore": ("..##..", ".####.", "######", "######", ".####.", "..##.."),
}


def _dos(t: Theme) -> tuple[Frame, Draw, Callable]:
    """A double line around the window; the buttons in brackets, "[■]"."""
    f = Frame(top=26, side=6, bottom=6, title=22, edge=(2, 2), button=(24, 22), align="Center",
              gap=0, title_side=2)  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        line = t.border if active else mix(t.border, t.bg, 0.45)
        c.rect(0, 0, w, h, t.bg)
        for i in (1, 3) if active else (2,):
            _rings(c, i, i, w - 2 * i, h - 2 * i, ((line, line),))
        c.rect(0, 0, w, 24, t.title if active else t.caption)
        _rings(c, 0, 0, w, h, ((line, line),))  # the title may have the desktop's colour
        c.rect(6, 24, w - 12, h - 30, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        active = "inactive" not in state
        back = t.title if active else t.caption
        ink = t.title_text if active else t.caption_text
        down = state.startswith("pressed")
        if down or state.startswith("hover"):
            fill = t.highlight if t.highlight != back else ink
            back, ink = fill, legible(t.highlight_text, fill)
            c.rect(0, 2, 24, 18, back)
        for x, way in ((2, 1), (20, -1)):
            c.rect(x, 5, 2, 12, ink)
            c.rect(min(x, x + 2 * way), 5, 4, 2, ink)
            c.rect(min(x, x + 2 * way), 15, 4, 2, ink)
        mark = ink
        if name == "close" and active and not down:
            mark = legible(mix("#55ff55", ink, 0), back, 2.5)
        _centred(c, _DOS_MARKS.get(name, GLYPHS[name]), 24, 22, mark)

    return f, draw, button


def _workbench(t: Theme) -> tuple[Frame, Draw, Callable]:
    """Amiga: a white bar with two blue lines, and gadgets of blue, white and orange. Workbench
    left out every fourth pixel of an inactive window's bar, which makes its lines wavy."""
    f = Frame(top=28, side=2, bottom=2, title=24, edge=(2, 2), button=(24, 24), align="Left",
              title_side=0, text_gap=8)  # fmt: skip
    lined = (5, 6, 7, 8, 15, 16, 17, 18)

    def rows(active: bool) -> tuple[str, ...]:
        fill = t.title if active else t.caption
        faint = mix(fill, t.bg if active else t.text, 0.28)
        return tuple(faint if y in lined else fill for y in range(24))

    wavy = {y: ".###" if y in (5, 6, 15, 16) else "##.#" for y in lined}
    f = replace(f, rows=(rows(True), rows(False)), lines=Lines(
        (_pattern(24, dict.fromkeys(lined, "#")), _pattern(24, wavy)),
        (t.bg, mix(t.caption, t.caption_text, 0.7)), 2))  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        c.rect(0, 0, w, h, t.text)
        _rows(c, 2, 2, w - 4, rows(active))
        c.rect(2, 26, w - 4, 2, t.text if active else mix(t.text, t.bg, 0.4))
        c.rect(2, 28, w - 4, h - 30, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        active = "inactive" not in state
        paper, blue = (t.text, t.bg) if active else (t.bg, t.text)
        hot = t.highlight if state.startswith(("hover", "pressed")) else blue
        if state.startswith("pressed"):
            paper, blue = blue, paper
        c.rect(0, 0, 24, 24, paper)
        c.rect(0, 0, 2, 24, blue)
        c.rect(22, 0, 2, 24, blue)
        if name == "close":
            c.rect(6, 6, 12, 12, blue)
            c.rect(8, 8, 8, 8, paper)
            c.rect(10, 10, 4, 4, hot if hot != blue else BLACK)
        elif name in ("maximize", "restore", "minimize"):  # the two depth gadgets
            front, back = ((9, 10), (5, 6)) if name != "minimize" else ((5, 6), (9, 10))
            for (x, y), fill in ((back, blue), (front, hot if hot != blue else BLACK)):
                c.rect(x, y, 10, 8, blue)
                c.rect(x + 2, y + 2, 6, 4, fill if (x, y) == front else paper)
        else:
            _centred(c, GLYPHS[name], 24, 24, blue)

    return f, draw, button


def _spectrum(t: Theme) -> tuple[Frame, Draw, Callable]:
    """A black bar over the Spectrum's four stripes."""
    f = Frame(top=34, side=2, bottom=2, title=26, edge=(1, 7), button=(20, 20), button_top=3, gap=0,
              title_side=2)  # fmt: skip
    stripes = ("#d70000", "#d7d700", "#00d700", "#00d7d7")

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        bar = t.title if active else t.caption
        c.rect(0, 0, w, h, bar)
        for i, colour in enumerate(stripes):
            c.rect(2, 28 + i, w - 4, 1, colour if active else mix(colour, bar, 0.6))
        c.rect(2, 32, w - 4, 2, bar)
        c.rect(2, 34, w - 4, h - 36, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        active = "inactive" not in state
        ink = t.title_text if active else t.caption_text
        if state.startswith(("hover", "pressed")):
            fill = stripes[0] if name == "close" else stripes[3]
            c.rect(1, 1, 18, 18, mix(fill, WHITE, 0.25) if state.startswith("pressed") else fill)
            ink = WHITE if name == "close" else BLACK
        elif state.startswith("deactivated"):
            ink = mix(ink, t.title if active else t.caption, 0.5)
        _centred(c, GLYPHS[name], 20, 20, ink)

    return f, draw, button


#: 13 dots in a button of 25, as 11 in one of 21 in the original
_LUNA = {
    "minimize": (".............",) * 10 + ("#########....",) * 3,
    "maximize": ("#############",) * 3 + ("#...........#",) * 9 + ("#############",),
    "restore": ("....#########", "....#########", "....#.......#", "....#.......#", "#########...#", "#########...#", "#.......#...#",
                "#.......#...#", "#.......#####", "#.......#....", "#.......#....", "#.......#....", "#########...."),
    "close": tuple("".join("#" if min(abs(x - y), abs(x + y - 12)) < 2 else "." for x in range(13)) for y in range(13)),
}


def _luna(t: Theme) -> tuple[Frame, Draw, Callable]:
    """Windows XP: a glossy blue bar with round corners and a red close button. The original's has 29 pixels, with
    buttons of 21, above text of 11 pixels. Ours is 1.2 times as large, and so is the rest (see ``heights.py``): our text is 1.15 times as wide."""
    high, size = 35, 25
    f = Frame(top=high, side=4, bottom=4, title=27, edge=(4, 4), button=(size, size), gap=2,
              button_top=1, title_side=2, own=True, round=True, icon=20)  # fmt: skip

    def rows(active: bool) -> tuple[str, ...]:
        c = t.title if active else t.caption
        deep = 0.22 if active else 0.1
        return _blend(high, (0, mix(c, BLACK, 0.12)), (0.05, mix(c, WHITE, 0.42)),
                      (0.14, mix(c, WHITE, 0.12)), (0.3, mix(c, BLACK, 0.06)), (0.75, c),
                      (0.9, mix(c, WHITE, 0.06)), (1, mix(c, BLACK, deep)))  # fmt: skip

    f = replace(f, rows=(rows(True), rows(False)))

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        side = t.title if active else t.caption
        edge, light = mix(side, BLACK, 0.4), mix(side, WHITE, 0.2)
        _rows(c, 0, 0, w, rows(active), 6)  # no wider than the frame
        c.rect(0, high, w, h - high, edge)
        c.rect(1, high, w - 2, h - high - 1, side)
        c.rect(1, high, 1, h - high - 2, light)
        c.rect(4, high, w - 8, h - high - 4, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        fill = mix(t.title, WHITE, 0.12) if name != "close" else mix(t.states["bad"], "#d02010", 0.4)
        if "inactive" in state:
            fill = mix(fill, t.caption, 0.55)
        if state.startswith("hover"):
            fill = mix(fill, WHITE, 0.22)
        elif state.startswith("pressed"):
            fill = mix(fill, BLACK, 0.25)
        rim = WHITE if "inactive" not in state else mix(WHITE, t.caption, 0.35)
        draw_box(c, 0, 0, size, size, Box(fill, ((rim, rim),), 4, 4, shade=(
            (0, mix(fill, WHITE, 0.45)), (0.35, fill), (0.8, fill), (1, mix(fill, WHITE, 0.25)))))
        ink = WHITE if not state.startswith("deact") else mix(WHITE, fill, 0.5)
        _centred(c, _LUNA.get(name, GLYPHS[name]), size, size, ink)

    return f, draw, button


def _aero(t: Theme) -> tuple[Frame, Draw, Callable]:
    """Glass: a shine over the bar, a bright line inside a dark one, and a soft shadow. The buttons are one piece that
    hangs from the window's edge."""
    pad = 20
    f = Frame(top=30, side=7, bottom=7, title=27, edge=(1, 2), button=(28, 19), title_side=0, text_gap=6, close_width=47,
              pad=pad, corner=1, own=True, icon=18)  # fmt: skip
    dark = t.caption_text == WHITE

    def glass(active: bool) -> str:
        return t.title if active else t.caption

    def rows(active: bool) -> tuple[str, ...]:
        c = glass(active)
        k = 0.5 if dark else 1.0
        return (mix(c, BLACK, 0.55), mix(c, WHITE, 0.7 if dark else 0.85), *_blend(
            28, (0, mix(c, WHITE, 0.55 * k)), (0.42, mix(c, WHITE, 0.25 * k)),
            (0.45, mix(c, BLACK, 0.12 if dark else 0.02)), (1, mix(c, WHITE, 0.2 * k)),
        ))  # fmt: skip

    f = replace(f, rows=(rows(True)[1:], rows(False)[1:]))

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        _soft(c, w, h, pad, 6, 0.42 if active else 0.24)
        x, y, w, h = pad, pad, w - 2 * pad, h - 2 * pad
        body = glass(active)
        edge, light = mix(body, BLACK, 0.55), mix(body, WHITE, 0.6 if dark else 0.75)
        _rows(c, x, y, w, (edge,) * 30, 6)
        _rows(c, x + 1, y + 1, w - 2, rows(active)[1:2] * 29, 5)
        _rows(c, x + 2, y + 2, w - 4, rows(active)[2:], 4)
        c.rect(x, y + 30, w, h - 30, edge)
        c.rect(x + 1, y + 30, w - 2, h - 31, light)
        c.rect(x + 2, y + 30, w - 4, h - 32, mix(body, WHITE, 0.1 if dark else 0.2))
        _rings(c, x + 5, y + 28, w - 10, h - 33, ((light, light), (edge, edge)))
        c.rect(x + 7, y + 30, w - 14, h - 37, t.bg)

    def button(c: Canvas, name: str, state: str) -> None:
        active = "inactive" not in state
        w, h = (f.close_width if name == "close" else f.button[0]), f.button[1]
        fill = mix(glass(active), WHITE, 0.15 if dark else 0.3)
        red = mix(t.states["bad"], BLACK, 0.12)
        if name == "close" and (active or state.startswith("hover")):
            fill = red
        if state.startswith("hover"):
            fill = mix(red, WHITE, 0.2) if name == "close" else mix(t.accent, WHITE, 0.35)
        elif state.startswith("pressed"):
            fill = mix(fill, BLACK, 0.3)
        rim, inner = mix(glass(active), BLACK, 0.55), mix(fill, WHITE, 0.5)
        shine = _blend(h - 2, (0, mix(fill, WHITE, 0.55)), (0.46, mix(fill, WHITE, 0.3)),
                       (0.5, mix(fill, BLACK, 0.12)), (1, mix(fill, WHITE, 0.25)))  # fmt: skip
        # neighbours share a line; the group's lower corners are round
        first, last = name == "minimize", name == "close"
        for depth, colours in ((0, (rim,) * h), (1, (inner,) * (h - 1)), (2, shine)):
            for y, colour in reversed(tuple(enumerate(colours))):  # behind those above, as in _rows
                cut = max(3 - depth - (len(colours) - y), 0)
                left, right = cut * first, cut * last
                end = w - depth if last else w - max(depth - 1, 0)
                c.rect(depth + left, 0, end - depth - left - right, y + 1, colour)
        halo = mix(fill, BLACK, 0.6)
        rows_ = GLYPHS[name]
        ink = WHITE if not state.startswith("deact") else mix(WHITE, fill, 0.5)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            _centred(c, rows_, w, h, halo, dx, dy)
        _centred(c, rows_, w, h, ink)

    return f, draw, button


#: dots across Veranda's title bars, from the eighth row on: more and more of them
_DENSER = {7: "#...", 9: "#.#.", 10: "...#", 11: "###.", 12: ".#.#", 13: "####"}


def _veranda(t: Theme) -> tuple[Frame, Draw, Callable]:
    """Veranda: corners cut off, a bar that gets darker downwards in dots, three square boxes, and a hard shadow of two
    dots and a fainter one. In the dark the bar is plain. All in its own size, as the letters are."""
    size, pad, box, ink = 14, 3, 11, t.border
    marks = {} if t.dark else _DENSER
    dots = mix(t.title, ink, 0.25)
    share = {y: row.count("#") / len(row) for y, row in marks.items()}  # for a picture that has no room for dots
    shaded = tuple(mix(t.title, dots, share.get(y, 0)) for y in range(size))
    f = Frame(top=size + 2, side=1, bottom=1, title=size, edge=(1, 1), button=(box + 4, size), align="Center", title_side=4, pad=pad,
              rows=(shaded, (t.caption,) * size), round=True, corner=5, through=True,
              own=True, raised=2,  # a low bar: the tail of a g would be on the line below
              lines=Lines((_pattern(size, marks), _pattern(size, {})), (dots, dots), 4) if marks else None)  # fmt: skip

    def draw(c: Canvas, w: int, h: int, active: bool) -> None:
        x, y, wide, high = pad, pad, w - 2 * pad, h - 2 * pad
        right, foot = x + wide, y + high
        for i, dark in ((0, 0.55), (1, 0.55), (2, 0.2)):
            c.rect(right + i, y + 3 + i, 1, high - 4 - (i == 2), BLACK, dark)
            c.rect(x + 3 + i, foot + i, wide - 3, 1, BLACK, dark)
        card(c, x, y, wide, high, ink, 4, 1)
        card(c, x + 1, y + 1, wide - 2, high - 2, t.bg, 3, 0)
        for i, colour in enumerate(f.rows[not active]):
            cut = max(3 - i, 0)
            c.rect(x + 1 + cut, y + 1 + i, wide - 2 - 2 * cut, size + 1 - i, colour)  # behind those below
        c.rect(x + 1, y + 1 + size, wide - 2, 1, ink)

    def button(c: Canvas, name: str, state: str) -> None:
        active, down = "inactive" not in state, state.startswith("pressed")
        colour = ink if active and not state.startswith("deact") else t.dim
        paper = colour if down else t.hover if state.startswith("hover") else t.title
        x, y = 2, (size - box) // 2
        c.rect(x, y, box, box, colour)
        c.rect(x + 1, y + 1, box - 2, box - 2, paper)
        mark = t.title if down else colour
        if name == "minimize":
            c.rect(x + 3, y + box - 4, box - 6, 1, mark)
        elif name in ("maximize", "restore"):
            n = 5 if name == "maximize" else 3
            _rings(c, x + (box - n) // 2, y + (box - n) // 2, n, n, ((mark, mark),))
        elif name == "close":
            for i in range(5):
                c.rect(x + 3 + i, y + 3 + i, 1, 1, mark)
                c.rect(x + 7 - i, y + 3 + i, 1, 1, mark)
        else:
            _centred(c, GLYPHS[name], box + 2, size, mark)

    return f, draw, button


FAMILIES: dict[str, Callable[[Theme], tuple[Frame, Draw, Callable]]] = {
    "win95": _win95, "presenter": _presenter, "win31": _win31, "motif": _motif, "indigo": _indigo, "beos": _beos, "mac": _mac, "gem": _gem,
    "platinum": _platinum, "next": _next, "tab": _tab, "star": _star, "slab": _slab, "teletext": _teletext, "flat": _flat, "paper": _sheet, "instrument": _instrument, "cells": _cells, "warroom": _war_room, "housing": _housing, "contrast": _contrast,
    "geos": _geos, "ensemble": _ensemble, "mousedesk": _mousedesk, "cga": _cga, "screen": _screen, "zx81": _zx81, "dos": _dos, "workbench": _workbench, "spectrum": _spectrum, "luna": _luna,
    "aero": _aero, "outline": _outline, "lcars": _lcars, "veranda": _veranda,
}  # fmt: skip
