"""WarGames (1983): a young hacker's bedroom at night, and the map of the war room that is on its screen.

The bedroom is drawn in layers: everything in the colours it has by day, the light that falls on it at night, and what
shines by itself. The map's lines have the colours of the film, measured in stills: blue for the United States, red for the
Soviet Union, green for everybody else. No brands and no emblems.
"""

from __future__ import annotations

import functools
import math
import random
from importlib import resources
from typing import TYPE_CHECKING

from default_themes.colour import mix, rgb
from default_themes.theme import Theme

if TYPE_CHECKING:
    from PIL import Image, ImageFont

W, H = 3840, 2160
#: The room is laid out for 1920 by 1080, and drawn four times as large
K = 4
GREETING = "SHALL WE PLAY A GAME?"


@functools.cache
def land() -> tuple[tuple[str, tuple[tuple[float, float], ...]], ...]:
    """The outlines of the world: a letter for whose they are, and their longitudes and latitudes."""
    text = resources.files("default_themes").joinpath("data/land.txt").read_text(encoding="utf-8")
    rows = (line.split(" ") for line in text.splitlines() if not line.startswith("#"))
    return tuple((kind, tuple(tuple(float(n) for n in at.split(",")) for at in points)) for kind, *points in rows)


def font(size: int) -> ImageFont.FreeTypeFont:
    from PIL import ImageFont

    file = resources.files("default_themes").joinpath("data/beam/RethemeBeam-Regular.ttf")
    return ImageFont.truetype(str(file), size)


def glowing(im: Image.Image, *rings: tuple[float, float]) -> Image.Image:
    """With a halo around what is bright. ``rings``: radius and strength."""
    from PIL import Image, ImageChops, ImageFilter

    out = im
    for radius, much in rings:
        step = max(1, round(radius / 4))  # a wide blur does not need every pixel
        small = im.resize((max(1, im.width // step), max(1, im.height // step)), Image.Resampling.BOX)
        halo = small.filter(ImageFilter.GaussianBlur(radius / step)).point(lambda v, much=much: min(255, round(v * much)))
        out = ImageChops.screen(out, halo.resize(im.size, Image.Resampling.BICUBIC))
    return out


def world(t: Theme, size: tuple[int, int], *, line: int, dot: int, top: float = 83, foot: float = -58) -> Image.Image:
    """The map, from edge to edge."""
    from PIL import Image, ImageDraw

    im = Image.new("RGB", size, rgb(t.desktop))
    d = ImageDraw.Draw(im)
    wide, high = size
    ink = {"o": rgb(t.states["good"]), "s": rgb(t.accent), "u": rgb(t.states["bad"])}

    def at(point: tuple[float, float]) -> tuple[float, float]:
        x = (point[0] + 180 + 11) % 360  # Siberia's end is not on the other side
        return x / 360 * wide, (top - point[1]) / (top - foot) * high

    for kind, points in land():
        if kind == "t":
            for x, y in map(at, points):
                d.ellipse((x - dot, y - dot, x + dot, y + dot), fill=rgb(t.text))
            continue
        run: list[tuple[float, float]] = []
        for place in map(at, points):
            if run and abs(place[0] - run[-1][0]) > wide / 2:
                d.line(run, fill=ink[kind], width=line, joint="curve")
                run = []
            run.append(place)
        if len(run) > 1:
            d.line(run, fill=ink[kind], width=line, joint="curve")
    return im


def screen(t: Theme) -> Image.Image:
    """The war room's largest screen, for the lock screen: the map in its bright frame, below the clock."""
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (W, H), rgb(t.desktop))
    d = ImageDraw.Draw(im)
    left, top, right, foot = 150, 670, W - 150, H - 190  # the date ends at 28 % of the height at most
    im.paste(world(t, (2660, 1130), line=6, dot=5, top=82, foot=-57), ((W - 2660) // 2 + 60, top + 50))
    d.text((left + 90, foot - 170), GREETING, font=font(112), fill=rgb(t.title_text))
    for x in (left - 1700, right + 50):  # the ones beside it
        d.rounded_rectangle((x, top + 30, x + 1650, foot - 30), 14, outline=rgb(mix(t.text, t.desktop, 0.45)), width=12)
    d.rounded_rectangle((left, top, right, foot), 16, outline=rgb(t.text), width=16)
    # the strip below the screens: what is ready, in lamps and numbers
    small, number, rand = font(32), font(64), random.Random(1983)
    names = ("COM", "GND", "SAC", "EXT", "PAC", "ADL", "NAV", "SAT", "RDR", "FUEL")
    for i, name in enumerate(names):
        x = left + 10 + i * 356
        d.text((x, foot + 38), f"{name} STS", font=small, fill=rgb(t.dim))
        if i % 3 == 1:
            d.text((x, foot + 78), f"{rand.randrange(3000, 9999)}", font=number, fill=rgb(t.accent2))
            continue
        for row, colour in enumerate(rand.sample((t.states["warn"], t.states["info"], t.states["good"], t.states["bad"]), 2)):
            d.rectangle((x, foot + 84 + row * 34, x + 190, foot + 106 + row * 34), fill=rgb(mix(colour, t.desktop, 0.15)))
    return glowing(im, (10, 0.75), (60, 0.55), (220, 0.4))


class Room:
    """The bedroom's layers. All measures are those of a screen of 1920 by 1080."""

    def __init__(self) -> None:
        from PIL import Image, ImageDraw

        self.day = Image.new("RGB", (1920 * K, 1080 * K))
        self.lit = Image.new("RGB", (1920 * K, 1080 * K))
        self.d, self.e = ImageDraw.Draw(self.day), ImageDraw.Draw(self.lit)

    def box(self, x: float, y: float, w: float, h: float, colour: str, r: float = 0, shines: bool = False) -> None:
        at = (round(x * K), round(y * K), round((x + w) * K) - 1, round((y + h) * K) - 1)
        for d, fill in ((self.d, colour), (self.e, colour if shines else "#000000")):  # what is behind shines no more
            d.rounded_rectangle(at, r * K, fill=rgb(fill))

    def area(self, points: list[tuple[float, float]], colour: str, shines: bool = False) -> None:
        at = [(x * K, y * K) for x, y in points]
        self.d.polygon(at, fill=rgb(colour))
        self.e.polygon(at, fill=rgb(colour if shines else "#000000"))

    def disc(self, x: float, y: float, r: float, colour: str, shines: bool = False, flat: float = 1.0) -> None:
        at = ((x - r) * K, (y - r * flat) * K, (x + r) * K, (y + r * flat) * K)
        self.d.ellipse(at, fill=rgb(colour))
        self.e.ellipse(at, fill=rgb(colour if shines else "#000000"))

    def line(self, points: list[tuple[float, float]], colour: str, width: float, shines: bool = False) -> None:
        at = [(x * K, y * K) for x, y in points]
        self.d.line(at, fill=rgb(colour), width=max(1, round(width * K)), joint="curve")
        self.e.line(at, fill=rgb(colour if shines else "#000000"), width=max(1, round(width * K)), joint="curve")


def bedroom(t: Theme) -> Image.Image:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    r, rand = Room(), random.Random(1983)
    r.box(0, 0, 1920, 800, "#7e84a2")  # the wall
    for x in range(0, 1920, 48):
        r.box(x, 0, 1.5, 780, "#70779a")
    r.box(0, 742, 1920, 34, "#a8abba")  # its foot, behind the desk
    _window(r)
    _wall(r, rand)
    _desk(r)
    _rack(r, rand)
    _monitor(r)
    _things(r, rand)

    small = (1920 // 4, 1080 // 4)

    def lamp(x: float, y: float, wide: float, high: float, colour: str, power: float = 1.6) -> Image.Image:
        spot = Image.radial_gradient("L").resize((round(wide / 2), round(high / 2)))
        spot = spot.point(lambda v: round(255 * max(0.0, 1 - v / 181) ** power))
        mask = Image.new("L", small, 0)
        mask.paste(spot, (round(x / 4 - wide / 4), round(y / 4 - high / 4)))
        return Image.composite(Image.new("RGB", small, rgb(colour)), Image.new("RGB", small), mask)

    light = Image.new("RGB", small, rgb("#181e40"))  # what the night leaves
    for more in (
        lamp(1310, 860, 1900, 900, "#6fb0ea", 1.5), lamp(1310, 560, 1500, 1100, "#2c5a9a", 1.4),  # the screen
        lamp(770, 590, 620, 360, "#5a1a14"), lamp(770, 455, 420, 240, "#4a3010"),  # small lamps
        lamp(1255, 330, 330, 200, "#4a2c0c"), lamp(300, 420, 1100, 1000, "#1a2f5c", 1.2),
    ):  # fmt: skip
        light = ImageChops.add(light, more)
    beams = Image.new("L", (1920, 1080), 0)  # the moon, through the shutters
    d = ImageDraw.Draw(beams)
    for i in range(13):
        y = 210 + i * 34
        d.polygon([(505, y), (505, y + 15), (1010, y + 335), (1010, y + 313)], fill=120 - i * 5)
    fade = Image.linear_gradient("L").rotate(90).resize((1920, 1080))
    beams = ImageChops.multiply(beams, fade.point(lambda v: max(0, 255 - abs(v - 72) * 4)))
    beams = beams.filter(ImageFilter.GaussianBlur(5)).resize(small, Image.Resampling.BOX)
    light = ImageChops.add(light, Image.composite(Image.new("RGB", small, rgb("#4a64a8")), Image.new("RGB", small), beams))

    day = r.day.resize((W, H), Image.Resampling.BOX)
    lit = r.lit.resize((W, H), Image.Resampling.BOX)
    _picture(t, lit)
    room = ImageChops.multiply(day, light.resize((W, H), Image.Resampling.BICUBIC))
    return ImageChops.screen(room, glowing(lit, (6, 0.5), (36, 0.42), (190, 0.3)))


def _window(r: Room) -> None:
    """At the left: one shutter is closed, the other one open to the night."""
    r.box(84, 84, 452, 560, "#d9d4c6", 3)
    r.box(98, 98, 424, 532, "#0d1430", shines=False)
    # the sky, with the neighbours' roof and a pole
    for i in range(44):
        r.box(312, 98 + i * 12.1, 208, 12.6, mix("#0c1536", "#24427c", (i / 43) ** 1.6), shines=True)
    rand = random.Random(7)
    for _ in range(26):
        x, y = rand.uniform(318, 514), rand.uniform(104, 470)
        r.disc(x, y, rand.choice((0.8, 1.0, 1.5)), "#c8d4f4", shines=True)
    r.disc(468, 190, 30, "#f0ecd8", shines=True)
    for x, y, size in ((459, 180, 7), (478, 199, 9), (475, 176, 4), (457, 203, 5)):
        r.disc(x, y, size, "#d6d2c0", shines=True)
    night = "#05070f"
    r.area([(312, 566), (372, 520), (446, 520), (512, 570), (520, 570), (520, 630), (312, 630)], night, shines=True)
    r.box(396, 494, 15, 34, night, shines=True)
    r.box(452, 548, 24, 22, "#d8a24a", shines=True)  # somebody else is awake
    r.box(463.2, 548, 1.6, 22, night, shines=True)
    r.box(338, 300, 4, 300, night, shines=True)
    r.box(318, 322, 44, 3, night, shines=True)
    for y, sag in ((324, 26), (330, 34)):
        r.line([(312 + i * 10.4, y + sag * math.sin(math.pi * (0.12 + i / 22))) for i in range(21)], night, 1.2, shines=True)
    r.box(412, 98, 7, 532, "#cbc6b8")
    r.box(312, 360, 208, 7, "#cbc6b8")
    for x, wide, step in ((100, 206, 22),):  # the closed one: slats, and moonlight between them
        r.box(x, 98, wide, 532, "#d9d4c6", 2)
        for y in (112, 376):
            r.box(x + 16, y, wide - 32, 240, "#5b7cc4", shines=False)
            for i in range(11):
                top = y + 3 + i * step
                r.area([(x + 16, top + 5), (x + wide - 16, top + 5), (x + wide - 16, top + 17.5), (x + 16, top + 17.5)], "#e4dfd2")
                r.box(x + 16, top + 17.5, wide - 32, 2.4, "#8a8678")
                r.box(x + 16, top + 0.6, wide - 32, 2.4, "#4c6cb8", shines=True)
            r.box(x + wide / 2 - 3, y, 6, 240, "#cfcabb")
    r.box(304, 98, 8, 532, "#b8b3a4")
    r.box(70, 640, 480, 16, "#e2ddd0", 2)
    r.box(70, 654, 480, 5, "#9a9688")


def _wall(r: Room, rand: random.Random) -> None:
    # a poster: a rocket, a planet and stripes of the time
    x, y, w, h = 610, 60, 214, 296
    r.box(x + 4, y + 5, w, h, "#5a607c")
    r.box(x, y, w, h, "#efe6cf")
    r.box(x + 10, y + 10, w - 20, h - 20, "#1d2b53")
    for i, colour in enumerate(("#e8b23a", "#e07a2c", "#c9482c", "#8c2f3a")):
        r.d.arc([(x + w / 2 - 88 + i * 13) * K, (y + 118 + i * 13) * K, (x + w / 2 + 88 - i * 13) * K, (y + 294 - i * 13) * K], 180, 360,
                fill=rgb(colour), width=13 * K)  # fmt: skip
    for _ in range(34):
        r.disc(rand.uniform(x + 16, x + w - 16), rand.uniform(y + 16, y + 150), rand.choice((0.7, 1.1)), "#efe6cf")
    cx = x + w / 2
    r.area([(cx, y + 40), (cx + 15, y + 82), (cx + 15, y + 176), (cx - 15, y + 176), (cx - 15, y + 82)], "#efe6cf")
    r.area([(cx, y + 40), (cx + 13, y + 76), (cx - 13, y + 76)], "#c9482c")
    r.area([(cx - 15, y + 140), (cx - 34, y + 184), (cx - 15, y + 176)], "#c9482c")
    r.area([(cx + 15, y + 140), (cx + 34, y + 184), (cx + 15, y + 176)], "#c9482c")
    r.disc(cx, y + 104, 7.5, "#1d2b53")
    r.area([(cx - 9, y + 178), (cx + 9, y + 178), (cx, y + 214)], "#e8b23a")
    r.box(x + 10, y + 206, w - 20, h - 216, "#152042")
    r.box(x + 24, y + 232, w - 48, 8, "#efe6cf")
    r.box(x + 24, y + 250, w - 92, 5, "#e8b23a")
    # a sheet with a game that nobody wins
    x, y = 868, 96
    r.area([(x + 3, y + 6), (x + 99, y), (x + 106, y + 122), (x + 10, y + 128)], "#5a607c")
    r.area([(x, y + 3), (x + 96, y - 3), (x + 103, y + 119), (x + 7, y + 125)], "#f2efe4")
    r.disc(x + 50, y + 8, 4, "#c9382c")
    ink = "#2a3a7a"
    for i in (1, 2):
        r.line([(x + 9 + i * 27, y + 24), (x + 13 + i * 27, y + 106)], ink, 2.2)
        r.line([(x + 14, y + 22 + i * 27), (x + 95, y + 18 + i * 27)], ink, 2.2)
    for i, sign in enumerate("XOXOXXOXO"):
        cx, cy = x + 25 + i % 3 * 27 + i // 3 * 1.6, y + 36 + i // 3 * 27 - i % 3 * 1.6
        if sign == "X":
            r.line([(cx - 7, cy - 7), (cx + 7, cy + 7)], "#c9382c", 2.4)
            r.line([(cx - 7, cy + 7), (cx + 7, cy - 7)], "#c9382c", 2.4)
        else:
            r.d.ellipse([(cx - 8) * K, (cy - 8) * K, (cx + 8) * K, (cy + 8) * K], outline=rgb(ink), width=round(2.4 * K))
    # a shelf with books, folders and a globe
    r.box(1030, 262, 800, 14, "#8a5a34", 1)
    r.box(1030, 274, 800, 5, "#5a3820")
    for x in (1090, 1760):
        r.area([(x, 279), (x + 12, 279), (x + 12, 312), (x, 292)], "#6a4428")
    x = 1050.0
    colours = ("#a33a2c", "#2c4f8a", "#c9a24a", "#3a6a4a", "#d8d2c0", "#5a3a6a", "#c46a2c", "#28303f", "#7a8aa0")
    while x < 1640:
        kind = rand.random()
        wide, high = (rand.uniform(26, 34), rand.uniform(122, 134)) if kind < 0.3 else (rand.uniform(10, 21), rand.uniform(84, 118))
        if 1330 < x < 1395:  # some space, and what leans into it
            r.area([(x + 6, 262), (x + 22, 262), (x + 52, 172), (x + 37, 167)], "#c9a24a")
            x += 58
            continue
        paint = rand.choice(colours)
        r.box(x, 262 - high, wide, high, paint, 1)
        r.box(x, 262 - high, 1.6, high, mix(paint, "#ffffff", 0.25))
        if kind < 0.3:  # a folder with its label and its hole
            r.box(x + 5, 262 - high + 14, wide - 10, 40, "#f0ebdc")
            r.disc(x + wide / 2, 262 - 22, 5, mix(paint, "#000000", 0.5))
        else:
            r.box(x + 2.5, 262 - high + 12, wide - 5, 2.5, mix(paint, "#ffffff", 0.6))
            r.box(x + 2.5, 262 - 20, wide - 5, 2.5, mix(paint, "#ffffff", 0.6))
        x += wide + 1.2
    r.box(1700, 250, 62, 12, "#4a3020", 3)
    r.box(1727, 236, 8, 16, "#b08a4a")
    r.disc(1731, 188, 47, "#3a6aa8")
    for points in (((1700, 160), (1722, 150), (1734, 164), (1722, 186), (1708, 184)), ((1716, 192), (1734, 196), (1730, 220), (1720, 226)),
                   ((1748, 162), (1768, 168), (1772, 192), (1758, 208), (1746, 190))):  # fmt: skip
        r.area(list(points), "#6a9a5a")
    r.d.arc([1678 * K, 135 * K, 1784 * K, 241 * K], 250, 70, fill=rgb("#b08a4a"), width=4 * K)


def _desk(r: Room) -> None:
    for i in range(54):
        r.box(0, 776 + i * 4, 1920, 4.5, mix("#784438", "#a4645a", i / 53))
    rand = random.Random(3)
    for _ in range(60):  # its grain
        y = rand.uniform(782, 986)
        x = rand.uniform(-200, 1800)
        r.box(x, y, rand.uniform(120, 620), 1.1, mix("#784438", "#4a2a24", rand.uniform(0.1, 0.5)))
    r.box(0, 992, 1920, 18, "#bc7c70")
    r.box(0, 1008, 1920, 72, "#4a2c28")
    for x in (70, 1480):
        r.box(x, 1022, 380, 58, "#5a3630", 2)
        r.box(x + 160, 1042, 60, 9, "#b08a4a", 3)


def _shadow(r: Room, x: float, y: float, w: float, h: float) -> None:
    for i in range(5):
        r.box(x - 10 + i * 4, y - 2 + i * 1.6, w + 26 - i * 8, h - i * 2.4, mix("#6a3e34", "#38201c", i / 4), 6)


def _rack(r: Room, rand: random.Random) -> None:
    """Stereo, computer and two drives for large disks, on top of each other."""
    _shadow(r, 588, 808, 380, 26)
    # the drives
    r.box(590, 676, 370, 144, "#b9b4a4", 3)
    r.box(590, 676, 370, 5, "#d8d3c4", 2)
    for x in (604, 780):
        r.box(x, 690, 166, 116, "#1d1e24", 3)
        r.box(x + 10, 742, 146, 12, "#08090c", 2)
        r.box(x + 10, 740, 146, 2, "#4a4c56")
        r.box(x + 62, 730, 42, 34, "#34363f", 3)
        r.box(x + 66, 734, 34, 4, "#5a5d68", 1)
        r.box(x + 14, 780, 12, 8, "#ff4a34" if x < 700 else "#4a1410", 1, shines=x < 700)
        for i in range(6):
            r.box(x + 98 + i * 10, 779, 5, 14, "#0c0d11")
    # the computer: two rows of lamps, and paddles in red and blue below
    r.box(586, 506, 378, 168, "#3a3d48", 3)
    r.box(586, 506, 378, 5, "#5a5e6c", 2)
    r.box(596, 516, 358, 148, "#0c0d12", 2)
    for i in range(8):
        r.box(612 + i * 42, 526, 30, 2, "#3f4454")
    for row, y in enumerate((540, 562, 584)):
        for i in range(16):
            if row == 2 and i % 8 > 3:
                continue
            on = rand.random() < (0.56, 0.42, 0.5)[row]
            r.disc(614 + i * 20.6 + (i // 8) * 6, y, 3.6, "#ff3a26" if on else "#3c0e0a", shines=on)
        r.box(606, y + 9, 336, 1, "#2a2e3a")
    for i in range(16):
        x, paint = 607 + i * 20.6 + (i // 8) * 6, "#c4302a" if i // 4 % 2 == 0 else "#2f55b8"
        up = rand.random() < 0.5
        r.box(x, 604, 15, 46, mix(paint, "#000000", 0.55), 1)
        r.box(x + 1, 604 if up else 624, 13, 26, paint, 1)
        r.box(x + 1, 604 if up else 646, 13, 4, mix(paint, "#ffffff", 0.35), 1)
    # the stereo
    r.box(596, 420, 358, 84, "#c8cad0", 3)
    r.box(596, 420, 358, 4, "#eceef2", 2)
    r.box(596, 496, 358, 8, "#6a4428", 1)
    for x in (614, 700):
        r.box(x, 434, 78, 40, "#1a140a", 2)
        r.box(x + 3, 437, 72, 34, "#c98a34", 2, shines=True)
        r.box(x + 3, 437, 72, 34, "#7a5220", 2, shines=True)
        r.d.arc([(x + 9) * K, 446 * K, (x + 69) * K, 506 * K], 215, 325, fill=rgb("#1a140a"), width=round(1.6 * K))
        r.line([(x + 39, 474), (x + 39 + (-16 if x < 650 else 11), 446)], "#1a0a04", 1.4, shines=True)
    for i, x in enumerate((806, 850, 894)):
        r.disc(x, 454, 16, "#8a8d96")
        r.disc(x, 453, 13.5, "#e2e4e8")
        r.line([(x, 453), (x + 10 * math.cos(-2 + i), 453 + 10 * math.sin(-2 + i))], "#4a4d56", 2)
    r.disc(930, 445, 7, "#8a8d96")
    r.disc(930, 467, 7, "#8a8d96")
    for i in range(7):
        r.box(616 + i * 24, 480, 16, 8, "#9a9da6", 1)
    r.box(796, 482, 8, 5, "#58e070", 1, shines=True)
    # paper on top
    for i, (left, wide, paint) in enumerate(((640, 250, "#e8e4d6"), (652, 232, "#c8c2ae"), (634, 262, "#f0ecdf"), (660, 214, "#b8c4d6"), (646, 240, "#e8e4d6"))):
        r.box(left, 413 - i * 7, wide, 7, paint, 1)
        r.box(left, 418.4 - i * 7, wide, 1.4, mix(paint, "#000000", 0.4))


#: the glass of the monitor: left, top, width, height
GLASS = (1112, 402, 396, 297)


def _monitor(r: Room) -> None:
    _shadow(r, 1076, 806, 470, 34)
    r.area([(1130, 776), (1490, 776), (1530, 822), (1090, 822)], "#34363e")
    r.box(1066, 362, 488, 418, "#5a5c66", 14)
    r.box(1070, 364, 480, 5, "#7c7f8a", 4)
    r.box(1084, 378, 452, 346, "#24252c", 12)
    x, y, w, h = GLASS
    r.box(x - 8, y - 8, w + 16, h + 16, "#0a0b10", 22)
    r.box(1084, 736, 452, 30, "#43454e", 4)
    for i in range(4):
        r.disc(1390 + i * 30, 751, 8.5, "#22232a")
        r.disc(1390 + i * 30, 750, 6.5, "#6a6d78")
    r.disc(1108, 751, 4, "#58e070", shines=True)
    for i in range(12):
        r.box(1150 + i * 14, 744, 7, 14, "#2e3038", 1)
    # a clock on top
    r.box(1170, 316, 170, 46, "#4a3222", 4)
    r.box(1180, 323, 150, 32, "#120806", 2)


def _picture(t: Theme, lit: Image.Image) -> None:
    """What the monitor shows, and the clock on it."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    x, y, w, h = (v * 2 for v in GLASS)
    im = Image.new("RGB", (w, h), rgb("#071022"))
    d = ImageDraw.Draw(im)
    im.paste(ImageChops.screen(world(t, (w - 44, 356), line=3, dot=2, top=80, foot=-56), Image.new("RGB", (w - 44, 356), rgb("#030812"))), (22, 34))
    d.text((40, h - 158), GREETING, font=font(48), fill=rgb(t.text))
    d.text((40, h - 88), "> ", font=font(48), fill=rgb(t.text))
    d.rectangle((40 + 42, h - 84, 40 + 62, h - 48), fill=rgb(t.text))
    for row in range(0, h, 4):  # its lines
        d.line([(0, row), (w, row)], fill=(3, 6, 14), width=1)
    im = glowing(im, (3, 0.6), (18, 0.45))
    shade = Image.radial_gradient("L").resize((w, h)).point(lambda v: 255 - round(110 * (v / 255) ** 2.2))
    im = ImageChops.multiply(im, Image.merge("RGB", (shade,) * 3))
    mask = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 64, fill=255)
    lit.paste(im, (x, y), mask.resize((w, h), Image.Resampling.BOX))
    glass = Image.new("L", (w, h), 0)  # a reflection of the window
    ImageDraw.Draw(glass).polygon([(60, 0), (250, 0), (110, h), (0, h), (0, 170)], fill=26)
    glass = ImageChops.multiply(glass.filter(ImageFilter.GaussianBlur(10)), mask.resize((w, h), Image.Resampling.BOX))
    lit.paste(ImageChops.add(lit.crop((x, y, x + w, y + h)), Image.merge("RGB", tuple(glass.point(lambda v, k=k: round(v * k)) for k in (0.5, 0.7, 1.0)))), (x, y))
    d = ImageDraw.Draw(lit)
    d.text((2 * 1187, 2 * 320), "11:59 PM", font=font(72), fill=rgb(t.accent2))


def _things(r: Room, rand: random.Random) -> None:
    # paper with holes and green bars, over the edge of the desk
    for i in range(7):
        r.area([(250 + i, 806 - i * 4), (500 + i, 806 - i * 4), (534 + i, 852 - i * 4), (232 + i, 852 - i * 4)], "#f4f2e6" if i % 2 else "#cfccbc")
    top = [(250 + 7, 778), (500 + 7, 778), (534 + 7, 824), (232 + 7, 824)]
    r.area(top, "#f6f4ea")
    r.area([(239, 824), (541, 824), (560, 992), (222, 992)], "#f6f4ea")
    r.area([(222, 992), (560, 992), (560, 1080), (222, 1080)], "#dcdacb")
    for i in range(12):
        y, z = 830 + i * 22, 840 + i * 22
        inset = lambda v: (min(v, 992) - 824) / 168 * 17  # noqa: E731
        r.area([(256 - inset(y), y), (524 + inset(y), y), (524 + inset(z), z), (256 - inset(z), z)], "#c4dcc0")
        for side in (246 - inset(y), 534 + inset(y)):
            r.disc(side, y - 4, 2.2, "#8a8878")
            r.disc(side, y + 7, 2.2, "#8a8878")
        for word in range(rand.randrange(3, 8)):
            r.box(264 + word * 34, y + 2.5, rand.uniform(12, 28), 3, "#5a5e78")
    # a mug with pencils
    _shadow(r, 548, 820, 40, 12)
    for x, lean, paint in ((556, -9, "#d8a83a"), (566, 2, "#c9382c"), (574, 11, "#3a6ac0")):
        r.line([(x, 790), (x + lean, 728)], paint, 5)
    r.box(544, 770, 42, 60, "#d8d4c8", 4)
    r.box(544, 786, 42, 10, "#2f55b8")
    # large floppy disks
    for x, y, paint in ((976, 880, "#1a1b22"), (992, 868, "#23242c")):
        r.area([(x + 14, y), (x + 116, y), (x + 128, y + 62), (x, y + 62)], paint)
        r.disc(x + 64, y + 31, 13, "#6a4a30", flat=0.6)
        r.disc(x + 64, y + 31, 8.5, "#a06a3c", flat=0.6)
        r.area([(x + 22, y + 5), (x + 62, y + 5), (x + 61, y + 17), (x + 20, y + 17)], "#efe8d0" if x < 980 else "#d8703a")
        r.area([(x + 60, y + 44), (x + 69, y + 44), (x + 69.6, y + 58), (x + 59.4, y + 58)], "#6a4a30")
    # a can
    _shadow(r, 1004, 826, 34, 12)
    r.box(1002, 772, 36, 62, "#b8322a", 5)
    r.box(1002, 794, 36, 14, "#f0ece0")
    r.disc(1020, 774, 17, "#c8cad0", flat=0.28)
    # the keyboard
    _shadow(r, 1120, 930, 390, 26)
    r.area([(1128, 858), (1488, 858), (1512, 940), (1104, 940)], "#2c3a66")
    r.area([(1104, 940), (1512, 940), (1512, 951), (1104, 951)], "#1a2342")
    for row in range(5):
        y, high = 864 + row * 14.6, 11.6
        grow = row * 4.1
        left, right = 1138 - grow, 1478 + grow
        keys = 15
        for i in range(keys):
            a, b = left + (right - left) * i / keys, left + (right - left) * (i + 1) / keys
            if row == 4 and 3 <= i <= 10:
                if i == 3:
                    b = left + (right - left) * 11 / keys
                else:
                    continue
            paint = "#d8d4c8" if 1 <= i <= 12 else "#8a94b4" if i else "#c4483a"
            r.area([(a + 1.6, y), (b - 1.6, y), (b - 1.2, y + high), (a + 1.2, y + high)], mix(paint, "#000000", 0.4))
            r.area([(a + 3, y), (b - 3, y), (b - 2.8, y + high - 3.4), (a + 2.8, y + high - 3.4)], paint)
    r.line([(1300, 858), (1296, 838), (1310, 822)], "#1a1b22", 4)
    # a list of passwords, all but the last one crossed out
    _shadow(r, 1590, 968, 150, 14)
    r.area([(1606, 898), (1732, 898), (1746, 982), (1588, 982)], "#e8d890")
    r.area([(1606, 898), (1732, 898), (1733.4, 906), (1604.4, 906)], "#b8402c")
    for i, wide in enumerate((44, 62, 38, 56, 50, 40)):
        y, left = 914 + i * 11.4, 1614 - i * 1.9
        r.line([(left + n * wide / 12, y + (2.4 if n % 2 else -2.4) * (0.6 + 0.4 * math.sin(n * 2.3 + i))) for n in range(13)], "#3a4a8a", 1.5)
        if i < 5:
            r.line([(left - 5, y + 1.5), (left + wide + 6, y - 1)], "#c9382c", 1.7)
        else:
            r.line([(left - 2, y + 6), (left + wide + 3, y + 5)], "#3a4a8a", 1.3)
    r.line([(1692, 972), (1752, 934)], "#d8a83a", 6)
    r.line([(1686, 976), (1692, 972)], "#2a2218", 3.5)
    r.line([(1750, 935), (1757, 931)], "#d88a8a", 6)
    # the telephone, with its receiver in the modem
    _shadow(r, 1600, 868, 210, 26)
    r.area([(1606, 822), (1800, 822), (1816, 850), (1590, 850)], "#d4cfbe")
    r.area([(1590, 850), (1816, 850), (1812, 884), (1594, 884)], "#a8a394")
    for i, paint in enumerate(("#58e070", "#ff4a34", "#ff4a34")):
        r.disc(1614 + i * 16, 867, 3.4, paint, shines=True)
    r.box(1700, 862, 96, 9, "#6a675c", 2)
    for x in (1642, 1764):
        r.disc(x, 832, 27, "#1d1e24", flat=0.42)
        r.disc(x, 828, 24, "#34363f", flat=0.42)
    cream = "#e6dcc0"
    for x in (1642, 1764):
        r.area([(x - 20, 806), (x + 20, 806), (x + 23, 828), (x - 23, 828)], cream)
        r.disc(x, 828, 23, mix(cream, "#000000", 0.2), flat=0.3)
    r.area([(1624, 810), (1634, 790), (1660, 780), (1746, 780), (1772, 790), (1782, 810), (1748, 810), (1738, 800), (1668, 800), (1658, 810)], cream)
    r.area([(1634, 790), (1660, 780), (1746, 780), (1772, 790), (1746, 785), (1660, 785)], "#fff8e0")
    green = "#5a7a5a"
    _shadow(r, 1836, 900, 100, 24)
    r.area([(1846, 842), (1920, 842), (1920, 916), (1822, 916)], green)
    r.area([(1846, 842), (1920, 842), (1920, 848), (1844, 848)], mix(green, "#ffffff", 0.35))
    r.area([(1822, 916), (1920, 916), (1920, 926), (1822, 926)], mix(green, "#000000", 0.4))
    r.box(1866, 826, 14, 18, mix(green, "#000000", 0.2), 3)
    r.disc(1906, 882, 27, "#e6dcc0", flat=0.8)
    r.disc(1906, 882, 11, green, flat=0.8)
    coil = [(1782 + i * 0.86, 812 + 60 * math.sin(math.pi * i / 90) + 5 * math.sin(i * 1.45)) for i in range(91)]
    r.line(coil, mix(cream, "#000000", 0.25), 3)
