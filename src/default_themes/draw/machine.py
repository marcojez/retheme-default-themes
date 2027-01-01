"""WarGames (1983): the computer itself by day, in front of a bright wall.

A housing of grey sheet metal with doors, latches and lamps, as seen from the front. Its shape and colours were taken from a
photo of a model of it. No emblems.
"""

from __future__ import annotations

import functools
import random
from itertools import pairwise
from typing import TYPE_CHECKING

from default_themes.colour import mix, rgb
from default_themes.draw.warroom import H, K, W, font, glowing
from default_themes.theme import Theme

if TYPE_CHECKING:
    from PIL import Image

RED, YELLOW, OFF = "#ff3a2c", "#ffd23c", "#8c8078"
PAINT, DARK, EDGE = "#efece2", "#2f3235", "#84898c"
#: from top to foot, or from left to right: where, and the colour or how bright
Stops = tuple[tuple[float, str], ...]
Light = tuple[tuple[float, float], ...]

#: the letters on the tower, as lines in a square
LETTERS = {
    "W": (((0, 0), (0.27, 1), (0.5, 0.12), (0.73, 1), (1, 0)),),
    "P": (((0, 1), (0, 0), (0.55, 0), (0.8, 0.08), (0.86, 0.28), (0.8, 0.48), (0.55, 0.56), (0, 0.56)),),
    "R": (((0, 1), (0, 0), (0.55, 0), (0.8, 0.08), (0.86, 0.27), (0.8, 0.46), (0.55, 0.54), (0, 0.54)), ((0.45, 0.54), (0.9, 1))),
}  # fmt: skip


class Studio:
    """What one sees, and the lamps alone. All measures are those of a screen of 1920 by 1080."""

    def __init__(self) -> None:
        from PIL import Image, ImageDraw

        self.day, self.lit = (Image.new("RGB", (1920 * K, 1080 * K)) for _ in range(2))
        self.d, self.e = ImageDraw.Draw(self.day), ImageDraw.Draw(self.lit)

    def part(self, x: float, y: float, w: float, h: float, stops: Stops, r: tuple[float, ...] = (0, 0, 0, 0), across: Light = ()) -> None:
        """A piece of sheet metal. ``r``: its corners, from the upper left one round to the lower left one."""
        from PIL import Image, ImageChops, ImageDraw

        size, at = (round(w * K), round(h * K)), (round(x * K), round(y * K))
        strip = Image.new("RGB", (1, 256))
        for i in range(256):
            (a, c), (b, e) = next(two for two in pairwise(stops) if i / 255 <= two[1][0])
            strip.putpixel((0, i), rgb(mix(c, e, (i / 255 - a) / (b - a))))
        im = strip.resize(size, Image.Resampling.BICUBIC)
        if across:
            row = Image.new("L", (256, 1))
            for i in range(256):
                (a, c), (b, e) = next(two for two in pairwise(across) if i / 255 <= two[1][0])
                row.putpixel((i, 0), round(255 * (c + (e - c) * (i / 255 - a) / (b - a))))
            im = ImageChops.multiply(im, row.resize(size, Image.Resampling.BICUBIC).convert("RGB"))
        mask = Image.new("L", size, 255)
        m = ImageDraw.Draw(mask)
        for right, low, corner in ((0, 0, r[0]), (1, 0, r[1]), (1, 1, r[2]), (0, 1, r[3])):
            c = round(corner * K)
            left, top = right * (size[0] - c), low * (size[1] - c)
            m.rectangle((left, top, left + c, top + c), fill=0 if c else 255)
            if c:
                left, top = right * (size[0] - 2 * c), low * (size[1] - 2 * c)
                m.ellipse((left, top, left + 2 * c, top + 2 * c), fill=255)
        self.day.paste(im, at, mask)
        self.lit.paste((0, 0, 0), (*at, at[0] + size[0], at[1] + size[1]), mask)

    def box(self, x: float, y: float, w: float, h: float, colour: str, r: float = 0) -> None:
        self.d.rounded_rectangle((x * K, y * K, (x + w) * K - 1, (y + h) * K - 1), r * K, fill=rgb(colour))

    def disc(self, x: float, y: float, r: float, colour: str, shines: bool = False) -> None:
        for d in (self.d, self.e) if shines else (self.d,):
            d.ellipse(((x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K), fill=rgb(colour))

    def line(self, points: list[tuple[float, float]], colour: str, width: float) -> None:
        self.d.line([(x * K, y * K) for x, y in points], fill=rgb(colour), width=round(width * K), joint="curve")

    def shade(self, x: float, y: float, w: float, h: float, blur: float, dark: float) -> None:
        """A soft shadow on what is there already."""
        from PIL import Image, ImageDraw, ImageFilter

        f = K / 8  # it needs no more than every eighth pixel
        mask = Image.new("L", (1920 * K // 8, 1080 * K // 8), 0)
        ImageDraw.Draw(mask).rectangle((x * f, y * f, (x + w) * f, (y + h) * f), fill=round(255 * dark))
        mask = mask.filter(ImageFilter.GaussianBlur(blur * f)).resize(self.day.size, Image.Resampling.BICUBIC)
        self.day.paste((28, 26, 24), (0, 0), mask)

    def door(self, x: float, y: float, w: float, h: float) -> None:
        self.box(x - 1.6, y - 1.6, w + 3.2, h + 3.2, DARK)
        self.box(x + 1, y + 1, w + 0.8, h + 0.8, EDGE)
        self.part(x + 0.6, y + 0.6, w - 1.2, h - 1.2, ((0, "#6a6f73"), (1, "#5d6266")))

    def latch(self, x: float, y: float) -> None:
        for down, r, colour in ((1.5, 17, "#41464a"), (0, 16, "#b4b2ad"), (0, 14, "#7c7c79"), (0, 12.6, "#9b9a96")):
            self.disc(x, y + down, r, colour)
        self.box(x - 12, y - 4, 24, 8, "#5c5c5a", 2)
        self.box(x - 11, y - 3.4, 22, 5.6, "#c4c2bc", 1.6)

    def lamp(self, x: float, y: float, colour: str, off: str = "#6f6a66", ring: str = "#4a4644") -> None:
        on = colour != OFF
        self.disc(x, y, 5, ring)
        self.disc(x, y, 4.2, colour if on else off, on)
        if not on:
            self.disc(x - 1, y - 1.2, 1.3, mix(off, "#ffffff", 0.35))

    def word(self, text: str, x: float, y: float, h: float, w: float, thick: float) -> None:
        for letter in text:
            wide, half = w * (1.3 if letter == "W" else 1), thick / 2
            if letter == "O":
                at = [edge * K for edge in (x - half, y - half, x + wide + half, y + h + half)]
                self.d.ellipse(at, outline=rgb(PAINT), width=round(thick * K))
            for points in LETTERS.get(letter, ()):
                self.line([(x + a * wide, y + b * h) for a, b in points], PAINT, thick)
            x += wide + thick * 1.9


def _room(s: Studio) -> None:
    """The wall, and the floor that it runs into."""
    from PIL import Image, ImageChops

    s.part(0, 0, 1920, 1080, ((0, "#dcd6c8"), (0.55, "#e9e4d8"), (0.76, "#e4dfd3"), (0.82, "#d3cdbf"), (0.9, "#dad5c8"), (1, "#c9c3b5")),
           across=((0, 1), (0.45, 1), (1, 0.8)))  # fmt: skip
    # grain, or one would see where a shade ends and the next begins
    grain = Image.frombytes("L", (1920, 1080), random.Random(7).randbytes(1920 * 1080)).point(lambda v: v // 52)
    grain = grain.resize(s.day.size, Image.Resampling.NEAREST)
    s.day.paste(ImageChops.add(s.day, Image.merge("RGB", (grain,) * 3), 1, -2))
    s.shade(330, 884, 1290, 22, 16, 0.75)
    s.shade(240, 896, 1480, 40, 40, 0.3)


def _console(s: Studio, rand: random.Random) -> None:
    """At the left: lamps below a canopy."""
    s.part(424, 402, 600, 90, ((0, "#8a8e90"), (0.18, "#6b7073"), (1, "#4c5053")), (44, 0, 0, 0))
    s.part(424, 500, 600, 124, ((0, "#35383b"), (0.4, "#4b5053"), (1, "#565b5f")))
    s.part(424, 512, 40, 100, ((0, "#b4401c"), (1, "#7a2c16")))
    s.part(430, 512, 10, 100, ((0, "#3c3230"), (1, "#4a3c36")))
    s.part(462, 514, 484, 96, ((0, "#7d6c64"), (0.25, "#b3a297"), (0.8, "#c4b6ab"), (1, "#8f8178")))
    s.part(384, 452, 640, 56, ((0, "#9a9ea0"), (0.1, "#7e8386"), (0.75, "#63686b"), (0.9, "#54595c"), (1, "#3b3f42")), (20, 0, 0, 8))
    s.shade(462, 508, 484, 10, 5, 0.5)
    for group in range(11):
        for row in range(5):
            colour = rand.choice((RED, RED, YELLOW, OFF))
            for i in range(3):
                on = rand.random() < 0.8
                s.lamp(481 + group * 42.6 + i * 12.2, 527 + row * 17.5, colour if on else OFF, OFF, "#6b5f58")


def _housing(s: Studio) -> None:
    s.part(352, 860, 1236, 46, ((0, "#2c2e30"), (0.3, "#4a4d50"), (1, "#3a3d3f")), (0, 0, 10, 10))
    s.part(300, 612, 1340, 256, ((0, "#9ca0a2"), (0.035, "#868b8e"), (0.07, "#6d7276"), (0.75, "#62676b"), (1, "#53585b")),
           (24, 60, 26, 12), ((0, 0.86), (0.03, 1), (0.9, 1), (0.95, 0.97), (1, 0.62)))  # fmt: skip
    for x, w in ((344, 196), (566, 212)):
        s.door(x, 664, w, 172)
        s.latch(x + w / 2, 692)
    s.door(838, 668, 84, 118)
    for x in (850, 910):
        for y in (680, 774):
            s.disc(x, y, 4, "#3a3e41")
            s.disc(x - 0.4, y - 0.4, 3.2, "#a3a29d")
            s.line([(x - 2, y - 2), (x + 2, y + 2)], "#4a4d4f", 1)


def _tower(s: Studio) -> None:
    """With the display, and the computer's name."""
    s.shade(1392, 440, 128, 170, 10, 0.35)
    s.part(1384, 428, 124, 186, ((0, "#a3a8ac"), (0.07, "#8b9195"), (0.16, "#767c81"), (1, "#62686c")), (14, 26, 16, 6),
           ((0, 0.72), (0.2, 0.95), (0.75, 1), (1, 0.72)))  # fmt: skip
    s.shade(990, 600, 400, 40, 10, 0.3)
    s.part(1362, 304, 34, 564, ((0, "#6f7478"), (0.1, "#4f5458"), (1, "#43474a")), (0, 26, 0, 0))
    sides = ((0, 0.9), (0.03, 1), (0.97, 1), (1, 0.9))
    s.part(1008, 296, 362, 322, ((0, "#a9acad"), (0.05, "#94989a"), (0.16, "#777b7e"), (0.26, "#64696c"), (1, "#5c6164")), (34, 10, 0, 0), sides)
    s.part(1002, 612, 372, 256, ((0, "#a2a6a8"), (0.03, "#83888b"), (0.06, "#686d71"), (1, "#565b5f")), (4, 4, 0, 0), sides)
    s.door(1052, 676, 276, 160)
    s.latch(1190, 706)

    s.box(1060, 378, 258, 140, "#8b9093", 3)
    s.part(1062, 380, 254, 136, ((0, "#3e4245"), (1, "#7b8083")))
    s.part(1070, 388, 238, 120, ((0, "#0b0b0c"), (1, "#1a1918")))
    for i in range(7):
        for x, hot in ((1086, 5), (1292, 4)):
            s.lamp(x, 402 + i * 15, YELLOW if i == hot else OFF)
    for left, turned in ((1112, False), (1214, True)):
        for column in range(5):
            at = 4 - column if turned else column
            for row in range(4):
                on = at > 0 and (at + row) % 4 != 0
                s.lamp(left + column * 13, 406 + row * 13, YELLOW if (at, row) == (1, 2) else RED if on else OFF)
    for column in range(6):
        for row in range(3):
            colour = {(5, 0): YELLOW, (2, 0): OFF, (3, 0): OFF}.get((column, row), RED)
            s.lamp(1157 + column * 13, 466 + row * 13, colour)
    s.word("WOPR", 1119, 540, 34, 26, 7.4)
    letters, text = font(16 * K), "WAR OPERATION PLAN RESPONSE"
    s.d.text((1190 * K - letters.getlength(text) / 2, 588 * K - 6), text, font=letters, fill=rgb("#dcd9cf"))


@functools.cache
def _seen() -> tuple[Image.Image, Image.Image]:
    from PIL import Image

    s = Studio()
    _room(s)
    s.part(1380, 392, 178, 300, ((0, "#5d6266"), (0.2, "#4d5256"), (1, "#43484b")), (0, 56, 0, 0))  # behind everything
    _console(s, random.Random(1983))
    _housing(s)
    _tower(s)
    return s.day.resize((W, H), Image.Resampling.LANCZOS), s.lit.resize((W, H), Image.Resampling.BOX)


def machine(t: Theme) -> Image.Image:
    from PIL import ImageChops

    day, lit = _seen()
    return ImageChops.screen(day, glowing(lit.point(lambda v: v * 47 // 100), (8, 0.8), (40, 0.35)))


def night(t: Theme) -> Image.Image:
    """For the lock screen: dark enough for the clock above it, with the light of the lamps on the metal."""
    from PIL import Image, ImageChops

    day, lit = _seen()
    dark = Image.merge("RGB", [band.point(lambda v, k=k: round(v * k)) for band, k in zip(day.split(), (0.13, 0.15, 0.2), strict=True)])
    near = ImageChops.multiply(day, glowing(lit, (60, 1.6), (220, 1.3)))  # what the lamps shine on
    return ImageChops.screen(ImageChops.screen(dark, near), glowing(lit, (10, 0.9), (44, 0.5)))
