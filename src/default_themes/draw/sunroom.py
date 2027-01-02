"""The desktop pictures of Veranda, drawn again for wide screens from the shapes and colours of its own (``tools/wall_*.py`` there):
Copyright (c) 2026 Marcin Spoczynski, MIT License. Each has the same shapes by day and by night.

It draws them dot by dot, 640 by 480. Here dots are single ones on a screen of 1920 by 1080, and there is more to see at the sides.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import TYPE_CHECKING

from default_themes.theme import Theme

if TYPE_CHECKING:
    from PIL import Image

ABOUT = "Drawn after a picture of Veranda, Copyright (c) 2026 Marcin Spoczynski, MIT License"

WIDE, HIGH = 1920, 1080
UNIT = HIGH / 480  # of a dot of the original
ACROSS = WIDE / UNIT / 640  # how much wider it is
#: where lines of the next band soften the edge of one above it: this far up
_FADE = (2, 3, 4, 5, 6, 12, 13, 14, 22, 23)

Bands = tuple[tuple[int, int], ...]  # (where it ends, its colour's number)
Humps = tuple[tuple[float, float, float], ...]  # (middle, half the width, height)


def _colours(words: str) -> tuple[str, ...]:
    return tuple("#" + "".join(2 * c for c in word.lower()) for word in words.split())


def _band(y: float, bands: Bands, fade: bool = True) -> int:
    for i, (end, colour) in enumerate(bands):
        if y < end:
            return bands[i + 1][1] if fade and i + 1 < len(bands) and int(end - y) in _FADE else colour
    return bands[-1][1]


def _bell(away: float, half: float) -> float:
    return 0.5 + 0.5 * math.cos(math.pi * away / half) if abs(away) < half else 0.0


class _Page:
    """A picture whose measures are the original's."""

    def __init__(self, colours: tuple[str, ...]) -> None:
        from PIL import Image, ImageDraw

        self.image = Image.new("RGB", (WIDE, HIGH))
        self.pen, self.colours = ImageDraw.Draw(self.image), colours

    def bands(self, bands: Bands, top: float = 0, fade: bool = True) -> None:
        for y in range(round(top * UNIT), HIGH):
            self.pen.line((0, y, WIDE, y), self.colours[_band(y / UNIT, bands, fade)])

    def below(self, top: Callable[[float], float], colour: int, foot: float = 480) -> None:
        for x in range(WIDE):
            y = round(top((x + 0.5) / UNIT) * UNIT)
            if y < foot * UNIT:
                self.pen.line((x, y, x, round(foot * UNIT) - 1), self.colours[colour])

    def bar(self, x0: float, x1: float, y: float, high: float, colour: int, radius: float = 0) -> None:
        box = tuple(round(v * UNIT) for v in (x0, y, x1, y + high))
        self.pen.rounded_rectangle((box[0], box[1], box[2] - 1, max(box[3] - 1, box[1])), radius * UNIT, self.colours[colour])

    def disc(self, x: float, y: float, radius: float, colour: int) -> None:
        self.pen.ellipse(tuple(v * UNIT for v in (x - radius, y - radius, x + radius, y + radius)), self.colours[colour])

    def done(self) -> Image.Image:
        return self.image.resize((2 * WIDE, 2 * HIGH), 0)


def dusk(t: Theme) -> Image.Image:
    """A sky from deep blue to pink, a purple range and two green ridges before it. Each goes on with the same peaks."""
    page = _Page(_colours("012 123 134 235 324 434 323 132 121 010" if t.dark else "248 36A 58C 7AD A9C DAC 76A 486 364 243"))
    page.bands(((96, 0), (160, 1), (216, 2), (264, 3), (304, 4), (480, 5)))
    for colour, base, period, peaks in (
        (6, 336, 320, ((64, 128, 60), (208, 104, 40), (296, 64, 22))), (7, 376, 160, ((56, 96, 34), (136, 56, 14))),
        (8, 424, 320, ((160, 192, 34),)), (9, 460, 640, ((480, 288, 22),)),
    ):  # fmt: skip

        def top(x: float, base=base, period=period, peaks=peaks) -> float:
            return base - max(high * _bell(x % period - at - k * period, half) for at, half, high in peaks for k in (-1, 0, 1))

        page.below(top, colour)
    return page.done()


def _still_water(dark: bool) -> Image.Image:
    sky, sun, land, water = range(5), 5, 6, (7, 8, 9)
    page = _Page(_colours("123 134 235 245 346 DDB 122 235 124 013" if dark else "8BD ACE CDE EDD FDB FB7 8A9 BCD 9BC 7AB"))
    horizon, middle = 304, 640 * ACROSS - 80
    page.bands(((112, 0), (176, 1), (232, 2), (272, 3), (horizon, 4)))
    for y, x0, x1, high in ((146, 296, 520, 6), (154, 352, 456, 4), (206, 64, 232, 6), (246, 392, 472, 4)):
        page.bar(x0 * ACROSS, x1 * ACROSS, y - high / 2, high, sky[4] if y < 232 else sky[2], high / 2)
    shore = 296 * ACROSS

    def coast(x: float) -> float:
        u = x / shore
        return horizon - max(0.0, 18 * math.sin(math.pi * u) ** 0.7 + 6 * math.sin(3 * math.pi * u) * (1 - u)) if 0 < u < 1 else horizon

    page.below(coast, land, horizon)
    page.disc(middle, 300, 40, sun)
    page.bands(((336, water[0]), (392, water[1]), (480, water[2])), horizon, fade=False)
    for y, x0, x1, colour in (
        (318, 40, 216, sky[4]), (326, 248, 360, sky[4]), (352, 16, 160, water[0]), (364, 200, 344, water[0]), (376, 96, 248, water[0]),
        (410, 24, 136, water[1]), (424, 168, 400, water[1]), (446, 56, 248, water[1]), (462, 304, 448, water[1]),
    ):  # fmt: skip
        page.bar(x0 * ACROSS, x1 * ACROSS, y, 1, colour)
    y, k = horizon + 4, 0
    while y < 470:  # its light on the water, in lines that are wider and further apart towards us
        near = (y - horizon) / 176
        half = 14 + 34 * near + (10 if k % 3 == 1 else 0) - (8 if k % 4 == 3 else 0)
        page.bar(middle - half, middle + half, y, 2, sun)
        y, k = y + 6 + int(10 * near) + (2 if k % 2 else 0), k + 1
    return page.done()


def still_water(t: Theme) -> Image.Image:
    """A sunrise over calm water; in the dark, the moon."""
    return _still_water(t.dark)


def moon(t: Theme) -> Image.Image:
    """The same at night, for the lock screen of both themes."""
    return _still_water(True)


def low_hills(t: Theme) -> Image.Image:
    """Four rows of hills below a sun in a ring of light."""
    page = _Page(_colours("123 234 346 DDB 345 244 233 132 245" if t.dark else "ACE CDE EED FC8 BBD 9BB 7A8 587 FEC"))
    page.bands(((136, 0), (232, 1), (480, 2)))
    for radius, colour in ((46, 8), (34, 3)):
        page.disc(560 * ACROSS, 224, radius, colour)
    for colour, base, humps in (
        (4, 304, ((96, 216, 72), (560, 216, 72))), (5, 344, ((320, 232, 64), (-160, 232, 64), (800, 232, 64))),
        (6, 392, ((128, 208, 48), (608, 208, 48))), (7, 440, ((400, 288, 40), (-176, 288, 40))),
    ):  # fmt: skip

        def top(x: float, base=base, humps: Humps = humps) -> float:
            return base - max(high * _bell(x / ACROSS - at, half) for at, half, high in humps)

        page.below(top, colour)
    return page.done()


def sunroom_tiles(t: Theme) -> Image.Image:
    """Tiles with two quarters of a circle each, which meet in winding lines, from sky to sage; one circle is closed, and warm."""
    bands = ("224 335|234 345|244 355|243 354|233 344|232 343" if t.dark else "9CD ADE|ADD BEE|BDD CEE|BDC CED|ACB BDC|9BA ACB").split("|")
    page, cell, loop = _Page(()), 80, (9, 4)
    warm = _colours("864" if t.dark else "FC9")[0]
    size = round(cell * UNIT)
    for j, band in enumerate(bands):
        ground, line = _colours(band)
        page.pen.rectangle((0, j * size, WIDE, (j + 1) * size - 1), ground)
        for i in range(WIDE // size + 1):
            around = (i - loop[0], j - loop[1])
            mixed = (i * 7 + j * 13 + (i * j) % 5) % 3
            way = 0 if around in ((-1, -1), (0, 0)) else 1 if around in ((0, -1), (-1, 0)) else int(mixed != 0 and (i + j) % 4 != 1)
            for x, y in ((i, j), (i + 1, j + 1)) if way == 0 else ((i + 1, j), (i, j + 1)):
                start = {(0, 0): 0, (1, 0): 90, (1, 1): 180, (0, 1): 270}[x - i, y - j]
                outer = 44 * UNIT
                page.pen.arc((x * size - outer, y * size - outer, x * size + outer, y * size + outer), start, start + 90,
                             warm if (x, y) == loop else line, round(8 * UNIT))  # fmt: skip
    return page.done()


#: a word for its name, and the drawing
ALL = (("dusk", dusk), ("still-water", still_water), ("low-hills", low_hills), ("sunroom-tiles", sunroom_tiles))
