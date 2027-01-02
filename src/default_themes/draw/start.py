"""The picture on the application menu's button, as an SVG as high as the panel has room for."""

from __future__ import annotations

import functools
from collections.abc import Callable

from default_themes.draw.skins import Skin, skin_for
from default_themes.draw.skins_bevel import bevel
from default_themes.colour import BLACK, WHITE, legible, mix
from default_themes.svg import Box, Canvas, Sheet, draw_box
from default_themes.theme import (
    APPLE, BAY, BEDSTEAD, CAMPUS_QUAD, CAMPUS_SLIM, CGA, Font, MDA_TALL, MERLIN, MSX, OPERATOR, SLANTED, SWISS, VGA_TALL, Theme, shell_theme,
)  # fmt: skip

FILE = "retheme/start.svg"

#: a picture's width, and what draws it
Picture = tuple[float, Callable[[Canvas], None]]


@functools.cache
def pixels(text: str, file: str, size: int) -> tuple[str, ...]:
    """Text in a pixel font, one string for each row."""
    from PIL import Image, ImageDraw

    from default_themes.draw.wallpaper import _font

    face = _font(file, size)
    width = int(face.getlength(text)) + 4
    image = Image.new("1", (width, size * 2))
    pen = ImageDraw.Draw(image)
    pen.fontmode = "1"
    pen.text((0, 0), text, 1, font=face)
    box = image.getbbox() or (0, 0, 1, 1)
    image = image.crop(box)
    return tuple("".join("#" if image.getpixel((x, y)) else "." for x in range(image.width))
                 for y in range(image.height))  # fmt: skip


BEDSTEAD_FILE = "../bedstead/RethemeBedstead-Regular.otf"


def _file(font: Font) -> str:
    """The bundled font's file."""
    if font.family == BEDSTEAD:
        return BEDSTEAD_FILE
    if font.family in (APPLE, BAY, CAMPUS_QUAD, CAMPUS_SLIM, CGA, MDA_TALL, MERLIN, MSX, OPERATOR, SLANTED, SWISS, VGA_TALL):  # as in "Retheme Swiss Slanted 3"
        words = font.family.removeprefix("Retheme ").split()
        folder = next(w for w in reversed(words) if w.isalpha()).lower()
        bold = font.weight >= 700 and font.family in (MERLIN, OPERATOR, SLANTED, SWISS)
        return f"../{folder}/Retheme{''.join(w.capitalize() for w in words)}-{'Bold' if bold else 'Regular'}.ttf"
    name = font.family.removeprefix("Retheme ").replace(" ", "-")
    bold = "-Bold" if font.weight >= 700 and name == "W95FA" else ""
    return f"Retheme-{name}{bold}.ttf"


def _size(font: Font) -> int:
    return font.pixels or round(font.points * 96 / 72)


def _plain(text: str, down: int = 0) -> Callable[[Theme, Skin, int], Picture]:
    """Text in the panel's own colour, like the title of a menu."""

    def make(t: Theme, skin: Skin, height: int) -> Picture:
        rows = pixels(text, _file(t.recipe.title), _size(t.recipe.title))
        ink = legible(shell_theme(t).text, skin.panel["panel"].fill, 4.5)
        return len(rows[0]) + 12, lambda c: c.bitmap(rows, 6, (height - len(rows)) // 2 + down, ink)

    return make


def _glyph(rows: tuple[str, ...], pad: int = 7) -> Callable[[Theme, Skin, int], Picture]:
    def make(t: Theme, skin: Skin, height: int) -> Picture:
        ink = legible(shell_theme(t).text, skin.panel["panel"].fill, 4.5)
        return len(rows[0]) + 2 * pad, lambda c: c.bitmap(
            rows, pad, (height - len(rows)) // 2, ink)  # fmt: skip

    return make


#: a small computer
_COMPUTER = (
    ".###########.",
    "#...........#",
    "#.#########.#",
    "#.#.......#.#",
    "#.#.#...#.#.#",
    "#.#.......#.#",
    "#.#.#...#.#.#",
    "#.#..###..#.#",
    "#.#########.#",
    "#...........#",
    "#......####.#",
    "#...........#",
    "#############",
    ".#.........#.",
    ".###########.",
)


#: the Star's button for more commands, at the right end of every header
_MORE = (
    "..###########..", ".#...........#.", *("#..#########..#",) * 3, "#.............#",
    *("#..#########..#",) * 3, "#.............#", *("#..#########..#",) * 3, ".#...........#.", "..###########..",
)  # fmt: skip


#: what the computer of the film shows while it thinks: red, yellow, or a lamp that is off
_FACE = ("o.orro..rroo.o", "o.rryo..oyrr.o", "o.orrr..rrro.y", "y............o", "o..rrooory...o", "o..rrrrrrr...o")


def _display(t: Theme, skin: Skin, height: int) -> Picture:
    """A black pane with lamps, in a frame of sheet metal."""
    paint, metal = {"r": "#ff4030", "y": "#ffd23c", "o": "#55514d"}, skin.panel["panel"].fill

    def draw(c: Canvas) -> None:
        w, h = 4 * len(_FACE[0]) + 7, 4 * len(_FACE) + 5
        x, y = 4, (height - h) // 2
        c.rect(x, y, w, h, mix(metal, BLACK, 0.5))
        c.rect(x + 1, y + h - 1, w - 1, 1, mix(metal, WHITE, 0.35))
        c.rect(x + 1, y + 1, w - 2, h - 2, "#121111")
        for j, row in enumerate(_FACE):
            for i, lamp in enumerate(row):
                if lamp in paint:
                    c.rect(x + 4 + 4 * i, y + 3 + 4 * j, 3, 3, paint[lamp])

    return 4 * len(_FACE[0]) + 15, draw


def _game(t: Theme, skin: Skin, height: int) -> Picture:
    """Noughts and crosses, which ends in a draw."""
    signs = {"x": ("#...#", ".#.#.", "..#..", ".#.#.", "#...#"), "o": (".###.", "#...#", "#...#", "#...#", ".###.")}

    def draw(c: Canvas) -> None:
        top = (height - 25) // 2
        for i in (8, 16):
            c.rect(9 + i, top, 1, 25, t.dim)
            c.rect(9, top + i, 25, 1, t.dim)
        for i, sign in enumerate("xoxxoooxx"):
            c.bitmap(signs[sign], 10 + i % 3 * 8 + (i % 3 == 2), top + 1 + i // 3 * 8 + (i // 3 == 2), t.states["warn"] if sign == "x" else t.accent)

    return 43, draw


def _rainbow(t: Theme, skin: Skin, height: int) -> Picture:
    """The small computer in grey, with a colourful screen."""
    colours = ("#d9383a", "#f08a24", "#f5c728", "#5fb346", "#2f8fd8", "#8a4aa8")

    def draw(c: Canvas) -> None:
        x, y = 9, (height - len(_COMPUTER)) // 2
        for i, row in enumerate(_COMPUTER):
            solid = [j for j, pixel in enumerate(row) if pixel == "#"]
            c.rect(x + solid[0], y + i, solid[-1] - solid[0] + 1, 1, mix(t.bar, WHITE, 0.4))
        c.bitmap(_COMPUTER, x, y, t.text)
        for i, colour in enumerate(colours):
            c.rect(x + 3, y + 3 + i - (i > 4), 7, 1, colour)

    return 32, draw


#: a screen on its drive; dots twice as high as wide
_DESK = tuple(row for row in (
    ".###########.", "#...........#", "#..#######..#", "#..#.....#..#", "#..#######..#", ".###########.", "#############", "#..##...###.#", "#############",
) for _ in (0, 1))  # fmt: skip
_LINES = (
    "##############", "##############", "..............", "..............",
    "##############", "##############", "..............", "..............",
    "##############", "##############",
)  # fmt: skip
_PROMPT = (
    "##..........", ".##.........", "..##........", "...##.......", "..##........",
    ".##.........", "##...#######",
)  # fmt: skip
_CELL = (
    "....######....", "...##....##...", "..##......##..", ".##........##.", "##....##....##",
    "##...####...##", "##...####...##", "##....##....##", ".##........##.", "..##......##..",
    "...##....##...", "....######....",
)  # fmt: skip


def _window(c: Canvas, x: float, y: float, frame: str, title: str, large: bool = False) -> None:
    """A little window, 15 by 12, or a fourth larger."""
    w, h, bar = (19, 15, 4) if large else (15, 12, 3)
    c.rect(x, y, w, h, frame)
    c.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    c.rect(x + 1, y + 1, w - 2, bar, title)


def _win95(t: Theme, skin: Skin, height: int) -> Picture:
    word = pixels("Start", "Retheme-W95FA-Bold.ttf", 16)
    width = len(word[0]) + 34

    def draw(c: Canvas) -> None:
        draw_box(c, 1, 0, width - 2, height, skin.boxes["button"]["normal"])
        _window(c, 6, (height - 12) // 2, "#000000", t.title)
        c.bitmap(word, 25, (height - len(word)) // 2, t.text)

    return width, draw


def _win31(t: Theme, skin: Skin, height: int) -> Picture:
    """The window with all the programs in it, as an icon."""

    def draw(c: Canvas) -> None:
        x, y = 4, (height - 26) // 2
        c.rect(x, y, 32, 26, "#000000")
        c.rect(x + 1, y + 1, 30, 24, WHITE)
        c.rect(x + 1, y + 1, 30, 5, t.title)
        for i in range(6):
            left, top = x + 5 + 9 * (i % 3), y + 9 + 8 * (i // 3)
            c.rect(left, top, 5, 5, "#000000")
            c.rect(left + 1, top + 1, 3, 3, ("#808080", t.title)[i % 2])

    return 40, draw


def _luna(t: Theme, skin: Skin, height: int) -> Picture:
    """The word nearly fills the button."""
    width = 96

    def draw(c: Canvas) -> None:
        green = c.linear(0, 0, 0, height, [(0, "#79b957", 1), (0.12, "#4c9a3a", 1),
                                           (0.5, "#3c8a2e", 1), (0.9, "#357a28", 1),
                                           (1, "#245a1c", 1)])  # fmt: skip
        end, r = width - 6, height / 2
        c.path([("M", 0, 0), ("L", end - r, 0), ("A", r, 1, end - r, height), ("L", 0, height),
                ("Z",)], green)  # fmt: skip
        _window(c, 8, (height - 15) // 2, "#1c4a14", t.title, large=True)
        c.text(32, height / 2 + 6, "start", 18, "DejaVu Sans Condensed", WHITE, bold=True, italic=True)

    return width, draw


def _aero(t: Theme, skin: Skin, height: int) -> Picture:
    def draw(c: Canvas) -> None:
        middle, r = height / 2, height / 2
        c.circle(middle + 2, middle, r, "#0b1a2a", 0.6)
        ball = c.radial(middle + 2, middle + r * 0.5, r * 1.3, [
            (0, "#7fd0f5", 1), (0.5, "#2f7fc0", 1), (1, "#123a66", 1)])  # fmt: skip
        c.circle(middle + 2, middle, r - 1, ball)
        w, h = r * 1.05, r * 0.85
        c.rounded(middle + 2 - w / 2, middle - h / 2, w, h, 1.5, WHITE)
        c.rect(middle + 3 - w / 2, middle + 1.2 - h / 2 + h * 0.2, w - 2, h * 0.8 - 2.2, "#2f7fc0")
        shine = c.linear(0, middle - r, 0, middle, [(0, WHITE, 0.65), (1, WHITE, 0.08)])
        c.path([("M", middle + 2 - r * 0.86, middle - r * 0.1), ("A", r * 0.9, 1, middle + 2 + r * 0.86,
                middle - r * 0.1), ("Z",)], shine)  # fmt: skip

    return height + 4, draw


def _lcars(t: Theme, skin: Skin, height: int) -> Picture:
    """In a bar at the side ``height`` is its width."""

    def draw(c: Canvas) -> None:
        c.rounded(4, 4, height - 8, 32, 16, t.accent)
        c.text(height / 2, 27, "MENU", 18, "Retheme Antonio", legible("#000000", t.accent, 4.5),
               middle=True)  # fmt: skip

    return 40, draw


def _beos(t: Theme, skin: Skin, height: int) -> Picture:
    def draw(c: Canvas) -> None:
        c.text(height / 2, 16, "Menu", 13, "DejaVu Sans", t.text, bold=True, middle=True)
        c.rect(6, 22, height - 12, 3, t.title)

    return 28, draw


def _toolchest(t: Theme, skin: Skin, height: int) -> Picture:
    rows = pixels("Toolchest", _file(t.recipe.title), _size(t.recipe.title))

    def draw(c: Canvas) -> None:
        draw_box(c, 0, 0, height, 24, Box(t.title, bevel(t.title), 2))
        c.bitmap(rows, (height - len(rows[0])) // 2, 7, t.title_text)

    return 24, draw


def _spectrum(t: Theme, skin: Skin, height: int) -> Picture:
    def draw(c: Canvas) -> None:
        for i, colour in enumerate(("#d70000", "#d7d700", "#00d700", "#00d7d7")):
            x = 14 + 7 * i
            c.polygon([(x, 4), (x + 7, 4), (x - 3, height - 4), (x - 10, height - 4)], colour)

    return 48, draw


def _cursor(letter: str) -> Callable[[Theme, Skin, int], Picture]:
    """A letter in a block, as where the next key press would appear."""

    def make(t: Theme, skin: Skin, height: int) -> Picture:
        rows = pixels(letter, _file(t.recipe.title), _size(t.recipe.title))
        back = skin.panel["panel"].fill
        ink = legible(shell_theme(t).text, back, 4.5)

        def draw(c: Canvas) -> None:
            c.rect(7, (height - 16) // 2, 16, 16, ink)
            c.bitmap(rows, 7 + (16 - len(rows[0])) // 2, (height - len(rows)) // 2, back)

        return 30, draw

    return make


def _stripes(t: Theme, skin: Skin, height: int) -> Picture:
    """Three lines, as for any menu, in three colours."""

    def draw(c: Canvas) -> None:
        for i, colour in enumerate((t.states["bad"], t.highlight, t.states["info"])):
            c.rounded(9, height // 2 - 7 + i * 5, 16, 3, 1.5, colour)

    return 34, draw


def _contrast(t: Theme, skin: Skin, height: int) -> Picture:
    """The sign for contrast: a disc, half of it full."""

    def draw(c: Canvas) -> None:
        y = height / 2
        c.circle(22, y, 13, t.text)
        c.circle(22, y, 10, t.bar)
        c.path([("M", 22, y - 11), ("A", 11, 1, 22, y + 11), ("Z",)], t.accent)

    return 44, draw


def _keys(t: Theme, skin: Skin, height: int) -> Picture:
    """The four coloured keys of a remote control."""
    size = 9

    def draw(c: Canvas) -> None:
        for i, colour in enumerate(("#ff0000", "#00ff00", "#ffff00", "#00ffff")):
            c.rect(8 + i * (size + 3), (height - size) // 2, size, size, colour)

    return 4 * size + 9 + 16, draw


def _sixteen(t: Theme, skin: Skin, height: int) -> Picture:
    """The sixteen colours of RISC OS in a square, as on its icon bar."""
    colours = ("#f0f0f0", "#d0d0d0", "#b0b0b0", "#909090", "#707070", "#505050", "#303030", "#000000",
               "#004090", "#e0e000", "#00c000", "#d00000", "#e0e0b0", "#508000", "#f0b000", "#00b0f0")  # fmt: skip
    cell = 7

    def draw(c: Canvas) -> None:
        for i, colour in enumerate(colours):
            c.rect(9 + i % 4 * cell, (height - 4 * cell) // 2 + i // 4 * cell, cell, cell, colour)

    return 4 * cell + 18, draw


def _sunset(t: Theme, skin: Skin, height: int) -> Picture:
    """Half a sun in stripes, from yellow to pink."""
    rows = ((6, 9), (4, 13), (2, 17), (1, 19), (1, 19), (0, 21), None, (0, 21), (0, 21), None, (0, 21))

    def draw(c: Canvas) -> None:
        top = (height - len(rows) - 3) // 2
        for i, row in enumerate(rows):
            if row:
                c.rect(9 + row[0], top + i, row[1], 1, mix(t.states["warn"], t.accent, min(1, i / 8)))
        c.rect(6, top + len(rows) + 1, 27, 1, t.accent2)

    return 39, draw


def _dots(t: Theme, skin: Skin, height: int) -> Picture:
    """The same half of a sun in three colours: white dots in the upper half, more of them towards the top."""
    rows = ((8, 6), (4, 14), (2, 18), (2, 18), (0, 22), (0, 22), None, (0, 22), (0, 22), None, (0, 22))

    def draw(c: Canvas) -> None:
        top = (height - len(rows) - 4) // 2
        for i, row in enumerate(rows):
            if row:
                c.rect(8 + row[0], top + i, row[1], 1, t.accent)
        for i in range(5):
            c.bitmap(("".join("#" if (x + i) % (i + 1 if i < 2 else 2 * (i - 1)) == 0 else "." for x in range(rows[i][1])),), 8 + rows[i][0], top + i, t.text)
        c.rect(5, top + len(rows) + 2, 28, 2, t.accent2)

    return 38, draw


def _skyline(t: Theme, skin: Skin, height: int) -> Picture:
    """Four houses in outline over a line of light."""
    houses = ((0, 5, 6), (5, 11, 7), (11, 8, 6), (16, 13, 6))

    def draw(c: Canvas) -> None:
        low = (height + 14) // 2
        for i, (x, high, wide) in enumerate(houses):
            line = t.accent if i % 2 else t.accent2
            c.rect(8 + x, low - high, wide, high, line)
            c.rect(9 + x, low - high + 1, wide - 2, high - 1, skin.panel["panel"].fill)
            c.rect(11 + x, low - high + 3, 1, 1, t.states["warn"])
        c.rect(5, low, 28, 1, t.accent2)

    return 38, draw


#: where an instrument points
_AIM = (
    "####.........####", "#...............#", "#.......#.......#", "#.......#.......#", ".................", "....###...###....",
    ".................", "#.......#.......#", "#.......#.......#", "#...............#", "####.........####",
)  # fmt: skip


def _three(t: Theme, skin: Skin, height: int) -> Picture:
    """Three cells that decide together."""
    rows = ((3, 5), (2, 7), (1, 9), (0, 11), (0, 11), (0, 11), (0, 11), (0, 11), (1, 9), (2, 7), (3, 5))

    def draw(c: Canvas) -> None:
        top = height // 2 - 11
        for x, y, colour in ((8, 11, t.title), (20, 11, t.title), (14, 0, t.text)):
            for i, (left, wide) in enumerate(rows):
                c.rect(x + left, top + y + i, wide, 1, colour)

    return 39, draw


#: a roof on two posts, and the steps up to it
_PORCH = (".....##.....", "...######...", ".##########.", "############", *(".##......##.",) * 4, ".##########.", "############")


def _porch(t: Theme, skin: Skin, height: int) -> Picture:
    """In a box with the blue of its sign for the system, which is not ours to use."""

    def draw(c: Canvas) -> None:
        c.rect(0, 0, 16, height, "#227788" if t.dark else "#66ccee")
        c.bitmap(_PORCH, 2, (height - 1 - len(_PORCH)) // 2, t.text)

    return 16, draw


#: an open book
_BOOK = (
    ".######...######.", "#......#.#......#", *("#.####..#..####.#", "#.......#.......#") * 3, "#.####..#..####.#", "#.......#.......#",
    "#######.#.#######", "......#####......",
)  # fmt: skip


def _cube(t: Theme, skin: Skin, height: int) -> Picture:
    """The first tile of the Dock: a black cube."""

    def draw(c: Canvas) -> None:
        draw_box(c, 0, 0, height, height, skin.panel["normal"])
        x, y, wide, half, deep = height / 2, height * 0.2, height * 0.3, height * 0.15, height * 0.33
        top = [(x, y), (x + wide, y + half), (x, y + 2 * half), (x - wide, y + half)]
        c.polygon(top, t.dim)
        c.polygon([top[3], top[2], (x, y + 2 * half + deep), (x - wide, y + half + deep)], "#000000")
        c.polygon([top[2], top[1], (x + wide, y + half + deep), (x, y + 2 * half + deep)], "#2a2a2a")

    return height, draw


_MENU = {
    "M": ("#...#", "##.##", "#####", "#.#.#", "#...#", "#...#", "#...#"), "E": ("####", "#...", "#...", "###.", "#...", "#...", "####"),
    "N": ("#...#", "##..#", "###.#", "#.###", "#..##", "#...#", "#...#"), "U": ("#..#", "#..#", "#..#", "#..#", "#..#", "#..#", "####"),
}  # fmt: skip


def _menu(t: Theme, skin: Skin, height: int) -> Picture:
    """In the thick letters with a shadow of EXIT and HELP in the corners of GeoWorks Ensemble."""
    rows = [" ".join(_MENU[letter][y] for letter in "MENU").replace(" ", ".") for y in range(7)]
    width, top = 2 * len(rows[0]) + 20, (height - 16) // 2

    def draw(c: Canvas) -> None:
        for dx, dy, ink in ((2, 2, "#000000"), (1, 1, "#000000"), (0, 0, "#55ffff")):
            for y, row in enumerate(rows):
                for x, dot in enumerate(row):
                    if dot == "#":
                        c.rect(10 + 2 * x + dx, top + 2 * y + dy, 2, 2, ink)

    return width, draw


#: by the theme's own name, or by the recipe's relief; the others use an icon
DRAWN: dict[str, Callable[[Theme, Skin, int], Picture]] = {
    "win95": _win95, "win31": _win31, "luna": _luna, "aero": _aero, "lcars": _lcars, "beos": _beos, "indigo": _toolchest, "presenter": _plain("WarpCenter", down=2),
    "mousedesk": _glyph(_DESK), "mac": _glyph(_COMPUTER), "platinum": _rainbow, "workbench": _plain("Workbench"), "gem": _plain("Desk"),
    "dos": _glyph(_LINES), "spectrum": _spectrum, "zx81": _cursor("K"),
    "msdos": _plain("C:\\>"), "ibm5151": _plain("A>"), "msx": _plain("Ok"), "amstrad_cpc": _plain("Ready"), "minitel": _plain("Sommaire"),
    "c64": _plain("READY."), "apple2": _plain("]"), "apple2_amber": _plain("]"),
    "amber": _glyph(_PROMPT), "ibm3270": _glyph(_PROMPT), "digital_rain": _glyph(_PROMPT),
    "grid": _glyph(_CELL), "next": _cube, "tab": _plain("System"), "star": _glyph(_MORE, 5), "teletext": _keys,
    "slab": _sixteen, "veranda": _porch, "synthwave": _sunset, "synthwave_sunset": _sunset, "synthwave_night": _skyline, "cga": _dots, "geos": _plain("geos", down=3), "ensemble": _menu, "paper": _glyph(_BOOK), "instrument": _glyph(_AIM), "cells": _three, "warroom": _game, "housing": _display, "flat": _stripes, "contrast": _contrast,
}  # fmt: skip


ICONS = (16, 22, 32, 48, 64)


def draw(t: Theme, height: int) -> str | None:
    """The picture for a bar of this height (width, for one at the side)."""
    make = DRAWN.get(t.id) or DRAWN.get(t.recipe.relief)
    if not make:
        return None
    upright = t.recipe.relief in ("lcars", "beos", "next", "indigo")
    # at the side it gets as wide as the bar, and its letters with it: draw it in that width
    height = min(height, 64) if t.recipe.relief in ("lcars", "next") else height
    long, paint = make(t, skin_for(t), height)
    if long == height and height not in ICONS:  # Plasma shows a square one as small as the next size of icons
        long, paint = make(t, skin_for(t), height := max(n for n in ICONS if n < height))
    size = (height, long) if upright else (long, height)
    return Sheet().single(*size, paint)
