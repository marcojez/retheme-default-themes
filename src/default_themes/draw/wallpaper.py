"""Wallpapers, drawn at 3840x2160 and scaled down for smaller screens."""

from __future__ import annotations

import io
import json
import itertools
import math
import random
from collections.abc import Callable
from importlib import resources
from typing import TYPE_CHECKING

from default_themes import LICENCE
from default_themes.colour import BLACK, WHITE, mix, rgb
from default_themes.draw import colorscheme, lock, machine, sunroom, warroom
from default_themes.theme import MDA_TALL, VGA_TALL, Theme, themes

if TYPE_CHECKING:
    from PIL import Image

W, H = 3840, 2160


def _plain(t: Theme) -> Image.Image:
    from PIL import Image

    return Image.new("RGB", (W, H), rgb(t.desktop))


def _grid(t: Theme) -> Image.Image:
    """A lit floor running to the horizon."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    horizon = round(H * 0.56)
    lines = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(lines)
    glow = rgb(mix(t.accent, BLACK, 0.25))
    cx, below = W / 2, H - horizon
    for i in range(-60, 61):  # towards the viewer
        d.line([(cx + i * 26, horizon), (cx + i * 420, H)], fill=glow, width=4)
    z = 1.0
    while z < 60:  # across
        y = horizon + below / z
        d.line([(0, y), (W, y)], fill=glow, width=max(2, round(7 / z)))
        z *= 1.16
    # lines fade towards the horizon
    fade = Image.linear_gradient("L").resize((W, below))
    mask = Image.new("L", (W, H), 0)
    mask.paste(fade.point([round(255 * (v / 255) ** 0.7) for v in range(256)]), (0, horizon))
    floor = Image.composite(lines, Image.new("RGB", (W, H), BLACK), mask)
    # the horizon's glow, row by row (a blurred line would show its few grey levels as bands)
    accent = rgb(t.accent)
    column = Image.new("RGB", (1, H))
    for y in range(H):
        d = abs(y - horizon)
        near = 1.0 if d <= 3 else 0.0
        v = near + 0.55 * math.exp(-d / 16) + 0.3 * math.exp(-d / 90) + 0.16 * math.exp(-d / 330)
        column.putpixel((0, y), tuple(min(255, round(c * min(v, 1.0))) for c in accent))
    sky = column.resize((W, H))
    lit = ImageChops.screen(floor, floor.filter(ImageFilter.GaussianBlur(9)))
    return ImageChops.screen(sky, lit)


def _lcars(t: Theme) -> Image.Image:
    """The console's frame: two elbows and their bars, the middle left empty."""
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(im)
    lilac, orange, violet, peach, red = (
        rgb(c) for c in (t.caption, t.title, t.highlight, t.heading, t.border)
    )
    rail, bar, gap, x0 = 300, 60, 12, 80
    mid = 700

    def elbow(y_bar: int, y_end: int, colour, down: bool) -> None:
        """A bar at ``y_bar`` turning into the rail, which runs to ``y_end``."""
        r, q = 200, 100
        if down:
            d.rounded_rectangle([x0, y_bar, x0 + rail + 400, y_bar + 2 * r], r, fill=colour)
            d.rectangle([x0 + r, y_bar, x0 + rail + 700, y_bar + bar], fill=colour)
            d.rectangle([x0, y_bar + r, x0 + rail, y_end], fill=colour)
            d.rectangle([x0 + rail, y_bar + bar, x0 + rail + 700, y_end], fill=BLACK)
            d.rectangle([x0 + rail, y_bar + bar, x0 + rail + q, y_bar + bar + q], fill=colour)
            d.ellipse([x0 + rail, y_bar + bar, x0 + rail + 2 * q, y_bar + bar + 2 * q], fill=BLACK)
        else:
            top = y_bar + bar
            d.rounded_rectangle([x0, top - 2 * r, x0 + rail + 400, top], r, fill=colour)
            d.rectangle([x0 + r, y_bar, x0 + rail + 700, top], fill=colour)
            d.rectangle([x0, y_end, x0 + rail, top - r], fill=colour)
            d.rectangle([x0 + rail, top - 2 * r, x0 + rail + 700, y_bar], fill=BLACK)
            d.rectangle([x0, top - 2 * r, x0 + rail, y_end], fill=BLACK)
            d.rectangle([x0 + rail, y_bar - q, x0 + rail + q, y_bar], fill=colour)
            d.ellipse([x0 + rail, y_bar - 2 * q, x0 + rail + 2 * q, y_bar], fill=BLACK)

    elbow(mid - gap - bar, 330, lilac, down=False)
    elbow(mid + gap, mid + 420, orange, down=True)
    for y in (mid - gap - bar, mid + gap):
        x = x0 + rail + 700 + gap
        for width, colour in ((900, violet), (160, peach), (1100, lilac), (90, red), (500, orange)):
            end = min(x + width, W - 80)
            if x < end:
                d.rectangle([x, y, end, y + bar], fill=colour)
            x = end + gap
    d.rectangle([x0, 80, x0 + rail, 330 - gap], fill=peach)
    y = mid + 420 + gap
    for height, colour in ((260, violet), (150, red), (330, peach), (H, lilac)):
        end = min(y + height, H - 80)
        d.rectangle([x0, y, x0 + rail, end], fill=colour)
        y = end + gap
        if y > H - 100:
            break
    return im


def _font(name: str, size: int):
    from importlib import resources

    from PIL import ImageFont

    data = resources.files("default_themes").joinpath(f"data/fonts/{name}").read_bytes()
    return ImageFont.truetype(io.BytesIO(data), size)


def _glow(colours: tuple[str, str], centre: tuple[float, float], reach: float) -> Image.Image:
    """Light around a point. Drawn small and scaled up: it has no detail to lose."""
    from PIL import Image

    w, h = 480, 270
    im = Image.new("RGB", (w, h))
    (r0, g0, b0), (r1, g1, b1) = (rgb(c) for c in colours)
    cx, cy = centre[0] * w, centre[1] * h
    for y in range(h):
        for x in range(w):
            v = math.exp(-(((x - cx) / w) ** 2 + ((y - cy) / w) ** 2) / reach**2)
            im.putpixel((x, y), (round(r1 + (r0 - r1) * v), round(g1 + (g0 - g1) * v),
                                 round(b1 + (b0 - b1) * v)))  # fmt: skip
    return im.resize((W, H), Image.Resampling.BICUBIC)


def _tube(t: Theme) -> Image.Image:
    """An empty screen's faint glow."""
    return _glow((mix(t.bg, t.accent, 0.2), BLACK), (0.5, 0.5), 0.36)


def _rain(t: Theme) -> Image.Image:
    """Columns of falling characters, brightest at their heads."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    rand = random.Random(1999)
    im = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(im)
    size = 48
    font = _font("Retheme-VGA.ttf", size)
    signs = "0123456789:.=*+-<>|\u00a6\u2524\u2561\u2562\u2556\u03a6\u0398\u03a9\u03b4\u03c6\u2229\u2261\u00b1\u2265\u2264\u2320\u2321Z\u00e7\u00ec"
    for x in range(8, W, 30):
        y = -rand.randrange(0, H)
        while y < H:
            length = rand.randrange(8, 34)
            strength = rand.choice((0.25, 0.4, 0.6, 0.9))
            for i in range(length):
                at = y + i * size
                if -size < at < H:
                    v = strength * ((i + 1) / length) ** 1.6
                    head = i == length - 1 and strength > 0.5
                    colour = mix(t.text, "#ffffff", 0.6) if head else mix(BLACK, t.accent, v)
                    d.text((x, at), rand.choice(signs), font=font, fill=rgb(colour))
            y += (length + rand.randrange(6, 30)) * size
    return ImageChops.screen(im, im.filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * 0.8))


def _dotted_tube(t: Theme) -> Image.Image:
    """Every other dot of the screen lit, twice as high as wide, and brighter in the middle, as on the Apple II's monitor."""
    from PIL import Image

    cell = Image.new("1", (8, 16))
    for x, y in ((0, 0), (4, 8)):
        cell.paste(1, (x, y, x + 4, y + 8))
    mask = Image.new("1", (W, H))
    for x in range(0, W, 8):
        for y in range(0, H, 16):
            mask.paste(cell, (x, y))
    # the original look had windows as bright as these dots, the inverted one has letters that are
    light, strong, weak = (t.accent, 0.8, 0.36) if t.dark else (t.bg, 1.0, 0.8)
    lit = _glow((mix(BLACK, light, strong), mix(BLACK, light, weak)), (0.5, 0.5), 0.5)
    im = Image.new("RGB", (W, H), rgb(BLACK))
    im.paste(lit, (0, 0), mask)
    return im


def _tiles(rows: tuple[str, ...], amount: float, towards: str = BLACK, cell: int = 8):
    """A small pattern in two shades of the desktop's colour."""

    def draw(t: Theme) -> Image.Image:
        from PIL import Image

        tile = Image.new("RGB", (len(rows[0]), len(rows)), rgb(t.desktop))
        ink = rgb(mix(t.desktop, towards, amount))
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch == "#":
                    tile.putpixel((x, y), ink)
        tile = tile.resize((tile.width * cell, tile.height * cell), Image.Resampling.NEAREST)
        im = Image.new("RGB", (W, H))
        for x in range(0, W, tile.width):
            for y in range(0, H, tile.height):
                im.paste(tile, (x, y))
        return im

    return draw


def _ready(t: Theme) -> Image.Image:
    """The screen of a home computer that was just switched on, border included."""
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (W, H), rgb(t.desktop))
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    x, y, cell = 320, 240, 64
    d.rectangle([x, y, W - x - 1, H - y - 1], fill=rgb(t.bg))
    d.text((x + cell, y + cell), "READY.", font=_font("Retheme-C64.ttf", cell), fill=rgb(t.text))
    d.rectangle([x + cell, y + 2 * cell + 8, x + 2 * cell - 1, y + 3 * cell + 7], fill=rgb(t.text))
    return im


def _typed(lines: tuple[str, ...], *, wide: int, high: int, left: int = 0, top: int = 0, faint: float = 0.0, cursor: str = "block", last: str = "",
           rows: int = 0) -> Callable[[Theme], Image.Image]:
    """What was on a screen after switching on, each dot ``wide`` by ``high`` pixels large. ``left``: at
    least 240 pixels, since screens of another shape do not show the edges. ``last``: a line at the bottom of ``rows``, where
    some computers had what their function keys do."""

    def draw(t: Theme) -> Image.Image:
        from PIL import Image, ImageDraw

        from default_themes.draw.start import _file

        size = t.recipe.mono.pixels
        ink = mix(t.text, t.bg, faint)
        small = Image.new("RGB", (W // wide + 1, H // high + 1), rgb(t.desktop))
        d, face = ImageDraw.Draw(small), _font(_file(t.recipe.mono), size)
        d.fontmode = "1"
        cell = round(face.getlength("M"))
        line_height = sum(face.getmetrics()) if t.recipe.mono.family in (VGA_TALL, MDA_TALL) else size
        for i, line in enumerate(lines):
            d.text((left, top + i * line_height), line, font=face, fill=rgb(ink))
        x, y = left + cell * len(lines[-1]), top + (len(lines) - 1) * line_height
        d.rectangle((x, y if cursor == "block" else y + line_height - 4, x + cell - 1, y + line_height - (1 if cursor == "block" else 3)), fill=rgb(ink))
        if last:
            d.text((left, top + (rows - 1) * line_height), last, font=face, fill=rgb(ink))
        return small.resize((small.width * wide, small.height * high), Image.Resampling.NEAREST).crop((0, 0, W, H))

    return draw


_DIRECTORY = (
    "C:\\>dir themes", "", " Volume in drive C is RETHEME", " Directory of C:\\THEMES", "",
    *(f"{name:<8} <DIR>     {date}  {time}" for name, date, time in (
        (".", "12-31-93", "11:58p"), ("..", "12-31-93", "11:58p"), ("AMIGA", "07-23-85", "10:00a"), ("ATARIST", "06-01-85", " 9:30a"),
        ("C64", "08-01-82", " 8:00a"), ("MAC", "01-24-84", "10:00a"), ("NEXT", "10-12-88", " 9:41a"), ("STAR", "04-27-81", " 9:00a"),
        ("WIN31", "04-06-92", " 3:10a"), ("ZX81", "03-05-81", " 1:00p"))),
    "       10 file(s)          0 bytes", "                    31457280 bytes free", "", "C:\\>",
)  # fmt: skip


def _phosphor(t: Theme) -> Image.Image:
    """A green screen after a start without a clock: it asks what day it is. The letters glow a little."""
    from PIL import Image, ImageChops, ImageFilter

    lines = ("Current date is Tue  1-01-1980", "Enter new date:", "Current time is  0:00:12.47", "Enter new time:", "", "A>")
    im = _typed(lines, wide=4, high=4, left=60, top=32, cursor="line")(t)
    light = _glow((mix(t.bg, t.accent, 0.1), BLACK), (0.5, 0.45), 0.6).convert("RGB")
    letters = ImageChops.subtract(im, Image.new("RGB", im.size, rgb(t.desktop)))
    haze = letters.filter(ImageFilter.GaussianBlur(9)).point(lambda v: round(v * 0.55))
    return ImageChops.add(ImageChops.add(light, haze), letters)


def _service(t: Theme, title: str = "3615 RETHEME") -> Image.Image:
    """The first page of a service on a Minitel, in eight greys: 40 columns and 25 rows. Without a title there is room for
    the lock screen's clock."""
    from PIL import Image, ImageDraw

    from default_themes.draw.start import BEDSTEAD_FILE

    wide, high, columns, rows, scale = 12, 20, 40, 25, 4
    page = Image.new("RGB", (columns * wide, rows * high), BLACK)
    d, face, large = ImageDraw.Draw(page), _font(BEDSTEAD_FILE, 20), _font(BEDSTEAD_FILE, 40)
    d.fontmode = "1"
    blue, red, _, green, cyan, yellow, white = ("#666666", "#808080", "#999999", "#b3b3b3", "#cccccc", "#e6e6e6", "#ffffff")

    def say(row: int, column: int, text: str, colour: str, back: str = "") -> None:
        if back:
            d.rectangle((column * wide, row * high, (column + len(text)) * wide - 1, (row + 1) * high - 1), fill=back)
        for i, letter in enumerate(text):
            d.text(((column + i) * wide, row * high), letter, colour, font=face)

    say(0, 38, "C", BLACK, white)  # connected
    d.rectangle((0, (2 if title else 1) * high, columns * wide - 1, (5 if title else 7) * high - 1), fill=blue)
    name = Image.new("L", (12 * wide * 2, 40))
    pen = ImageDraw.Draw(name)
    pen.fontmode = "1"
    for i, letter in enumerate(title):
        pen.text((i * wide * 2, 0), letter, 255, font=large)
    page.paste(rgb(white), ((columns * wide - name.width) // 2, 2 * high + 10), name)
    for i, (what, colour) in enumerate((("Ordinateurs", cyan), ("Consoles", green), ("Bureaux", yellow), ("Terminaux", white), ("Films", cyan))):
        row = (7 if title else 8) + 2 * i
        say(row, 6, f" {i + 1} ", BLACK, colour)
        say(row, 11, what, white)
        say(row, 12 + len(what), "." * (22 - len(what)), red)
    d.rectangle((0, 18 * high + 8, columns * wide - 1, 18 * high + 11), fill=blue)
    say(20, 3, "Votre choix :", yellow)
    say(20, 17, "...", white)
    say(20, 26, "puis", yellow)
    say(20, 31, " Envoi ", BLACK, white)
    say(22, 3, "Autre page", red)
    say(22, 22, " Suite ", BLACK, cyan)
    say(22, 30, " Retour ", BLACK, cyan)
    page = page.resize((page.width * scale, page.height * scale), Image.Resampling.NEAREST)
    im = Image.new("RGB", (W, H), BLACK)
    im.paste(page, ((W - page.width) // 2, (H - page.height) // 2 - 40))
    return im


def _keyword(t: Theme) -> Image.Image:
    """An empty screen with the inverse K that waits for a command."""
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (W, H), rgb(t.desktop))
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    x, y, cell = 128, H - 420, 96
    d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=rgb(t.text))
    d.text((x, y), "K", font=_font("Retheme-ZX81.ttf", cell), fill=rgb(t.desktop))
    return im


def _stripes(t: Theme) -> Image.Image:
    """The Spectrum's four stripes across a corner."""
    from PIL import Image, ImageDraw

    big = Image.new("RGB", (W, H), rgb(t.desktop))
    d = ImageDraw.Draw(big)
    width, lean = 150, 900
    x = W - 1100
    for i, colour in enumerate(("#d70000", "#d7d700", "#00d700", "#00d7d7")):
        a = x + i * width
        d.polygon([(a + lean, H - 1600), (a + lean + width, H - 1600),
                   (a + width - 700, H), (a - 700, H)], fill=rgb(colour))  # fmt: skip
    return big


def _hills(t: Theme) -> Image.Image:
    """Green hills under a summer sky."""
    from PIL import Image, ImageDraw, ImageFilter

    rand = random.Random(2001)
    sky = Image.new("RGB", (1, H))
    for y in range(H):
        sky.putpixel((0, y), rgb(mix("#2f6fd6", "#cfe4fb", min(1, (y / (H * 0.68)) ** 1.25))))
    im = sky.resize((W, H))
    clouds = Image.new("L", (W // 4, H // 4), 0)
    d = ImageDraw.Draw(clouds)
    for _ in range(9):
        cx, cy, spread = rand.randrange(W // 4), rand.randrange(30, 300), rand.randrange(50, 130)
        for _ in range(26):
            x, y = cx + rand.gauss(0, spread), cy + rand.gauss(0, spread / 7)
            r = rand.uniform(6, spread / 3.2)
            d.ellipse([x - r * 1.6, y - r * 0.5, x + r * 1.6, y + r * 0.5], fill=rand.randrange(120, 215))
    clouds = clouds.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.Resampling.BICUBIC)
    im.paste(Image.new("RGB", (W, H), "#ffffff"), (0, 0), clouds)

    def hill(top: float, height: float, phase: float, length: float, light: str, dark: str) -> None:
        line = [(x, H * top - height * math.sin(x / W * length + phase)
                 - height * 0.25 * math.sin(x / W * length * 2.3 + phase)) for x in range(0, W + 20, 20)]  # fmt: skip
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon([*line, (W, H), (0, H)], fill=255)
        column = Image.new("RGB", (1, H))
        first = min(y for _, y in line)
        for y in range(H):
            column.putpixel((0, y), rgb(mix(light, dark, min(1, max(0, (y - first) / (H - first))))))
        im.paste(column.resize((W, H)), (0, 0), mask.filter(ImageFilter.GaussianBlur(1.5)))

    hill(0.70, 130, 2.4, 4.2, "#7fb04a", "#4f8a2c")
    hill(0.74, 230, 0.3, 3.3, "#96c94b", "#3f7d1f")
    return im


def _aurora(t: Theme) -> Image.Image:
    """Bands of light over a glow, in the desktop's colour."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    im = _glow((mix(t.desktop, "#8fe0ff", 0.55), mix(t.desktop, BLACK, 0.45)), (0.5, 0.55), 0.42)
    bands = Image.new("L", (W // 4, H // 4), 0)
    d = ImageDraw.Draw(bands)
    w, h = bands.size
    for i, (lift, bend, width, light) in enumerate(
        ((0.72, 0.42, 26, 70), (0.80, 0.55, 12, 110), (0.62, 0.30, 44, 40), (0.88, 0.62, 8, 90))
    ):
        line = [(x, h * (lift - bend * max(x / w, 0) ** (1.4 + 0.25 * i))) for x in range(-20, w + 21, 8)]
        d.line(line, fill=light, width=width, joint="curve")
    bands = bands.filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.Resampling.BICUBIC)
    tint = Image.merge("RGB", [bands.point(lambda v, k=k: v * k // 255) for k in rgb(
        mix(t.accent, "#ffffff", 0.6))])  # fmt: skip
    return ImageChops.screen(im, tint)


#: northern lights in the colours of Windows Vista's own picture: from dark teal above to green, yellow and a bright cyan below
_SKY = (("#14633a", "#0b5f4e", "#056468", "#04606a", "#045058", "#0c5a66"), ("#236e3a", "#14725a", "#07807c", "#067c84", "#06686e", "#13768a"),
        ("#4c8638", "#2a8a5c", "#118a86", "#0c8288", "#117a8c", "#2690b4"), ("#a2b436", "#74ac50", "#3c9c78", "#1f8c8e", "#2490aa", "#38a6d4"),
        ("#e4d22e", "#d2d840", "#a6d878", "#78d2a4", "#52cadc", "#46d2f6"))  # fmt: skip


def _northern_lights(t: Theme) -> Image.Image:
    """Curtains of light that hang in waves across the sky, and below them the last of the sun along a wide horizon."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    small = Image.new("RGB", (len(_SKY[0]), len(_SKY)))
    small.putdata([rgb(c) for row in _SKY for c in row])
    im = small.resize((W // 8, H // 8), Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(24)).resize((W, H), Image.Resampling.BICUBIC)

    def lit(mask: Image.Image, colour: str) -> None:
        nonlocal im
        mask = mask if mask.size == (W, H) else mask.resize((W, H), Image.Resampling.BICUBIC)
        im = ImageChops.screen(im, Image.merge("RGB", [mask.point(lambda v, k=k: v * k // 255) for k in rgb(colour)]))

    w, h = W // 4, H // 4
    fade = Image.new("L", (1, 256))  # a curtain is brightest at its lower edge, and ends softly there as well
    fade.putdata([round(255 * (v / 236) ** 1.9) if v < 236 else round(255 * (256 - v) / 20) for v in range(256)])
    for colour, light, foot, wave, turn, high in (
        ("#3cc4f0", 80, 0.40, 0.055, 4.4, 0.50), ("#2fd6b4", 130, 0.53, 0.095, 0.4, 0.62), ("#62e27c", 105, 0.66, 0.060, 2.3, 0.52),
    ):  # fmt: skip
        curtain = Image.new("L", (w, h), 0)
        for x in range(w):
            u = x / w
            y = h * (foot - 0.10 * u + wave * math.sin(5.2 * u + turn) + wave * 0.35 * math.sin(13 * u + 2 * turn))
            folds = 0.62 + 0.16 * math.sin(23 * u + 3 * math.sin(6 * u + turn)) + 0.13 * math.sin(71 * u + 5 * math.sin(9 * u + turn))
            folds += 0.09 * math.sin(190 * u + 9 * math.sin(7 * u))
            long = round(h * high * (0.78 + 0.16 * math.sin(11 * u + turn) + 0.06 * math.sin(67 * u)))
            strip = fade.resize((1, long), Image.Resampling.BILINEAR).point(lambda v, k=light * max(folds, 0) / 255: round(v * k))
            curtain.paste(strip, (x, round(y) - long))
        lit(curtain.filter(ImageFilter.GaussianBlur(3)), colour)

    def horizon(u: float, k: float) -> float:
        """Of a bundle of lines, from 0 to 1: wide at the left, close together at two thirds, and turned over to the right of that."""
        return 0.90 - 0.07 * math.sin(3.4 * u + 0.3) + 0.34 * (k - 0.4) * (u - 0.66) * (1.25 - 0.55 * u) - 0.16 * max(u - 0.5, 0) ** 1.6

    for colour, wide, blur, light, lines in (
        ("#d8ff8c", 150, 60, 120, (0.15,)), ("#aaffe0", 44, 20, 130, (0.0, 0.62)), ("#f4ffc8", 7, 3, 150, (0.0, 0.3, 0.62, 1.0)),
        ("#e8ffd0", 2, 1, 70, tuple(i / 22 for i in range(23))),
    ):  # fmt: skip
        glow = Image.new("L", (2 * W, 2 * H), 0)  # lines are drawn without half tones, which shows in those that are nearly level
        for k in lines:
            ImageDraw.Draw(glow).line([(2 * x, 2 * H * horizon(x / W, k)) for x in range(-40, W + 41, 10)], fill=light, width=2 * wide, joint="curve")
        scale = 4 if blur > 10 else 1
        lit(glow.resize((W // scale, H // scale), Image.Resampling.BOX).filter(ImageFilter.GaussianBlur(blur / scale)), colour)
    return im


def _embossed(t: Theme) -> Image.Image:
    """Rows of small computers, pressed into the desktop's colour."""
    from PIL import Image

    from default_themes.draw.start import _COMPUTER

    cell, wide, high = 4, 40, 40
    tile = Image.new("RGB", (wide, high), rgb(t.desktop))
    light, dark = rgb(mix(t.desktop, "#ffffff", 0.13)), rgb(mix(t.desktop, BLACK, 0.13))
    for shift, colour in ((1, light), (0, dark)):
        for left, top in ((3, 2), (3 + wide // 2, 2 + high // 2)):
            for y, row in enumerate(_COMPUTER):
                for x, pixel in enumerate(row):
                    if pixel == "#":
                        tile.putpixel(((left + x + shift) % wide, (top + y + shift) % high), colour)
    tile = tile.resize((wide * cell, high * cell), Image.Resampling.NEAREST)
    im = Image.new("RGB", (W, H))
    for y in range(0, H, tile.height):
        for x in range(0, W, tile.width):
            im.paste(tile, (x, y))
    return im


def _groove(t: Theme) -> Image.Image:
    """Stripes that come from the left and turn upwards, as on many a wall about 1970."""
    from PIL import Image, ImageDraw

    colours = ("#cc241d", "#d65d0e", "#d79921", "#98971a", "#689d6a", "#458588")
    im = Image.new("RGB", (2 * W, 2 * H), rgb(t.desktop))
    d, x, y, wide = ImageDraw.Draw(im), round(1.16 * W), round(0.36 * H), 150
    for i, colour in enumerate((*colours, t.desktop)):  # each covers the inside of the one before
        r = round(1.22 * H) - i * wide
        fill = rgb(mix(colour, t.desktop, 0.08))
        d.rectangle((0, 0, x, y + r), fill=fill)
        d.rectangle((x, 0, x + r, y), fill=fill)
        d.pieslice((x - r, y - r, x + r, y + r), 0, 90, fill=fill)
    return im.resize((W, H), Image.Resampling.BOX)


def _ridges(t: Theme) -> Image.Image:
    """Mountains in the dark, each row nearer and darker, below a pale moon: Nord's cold blues."""
    layers = (("#5e81ac", 0.35), ("#5e81ac", 0.62), ("#4c566a", 0.3), ("#434c5e", 0.2), ("#3b4252", 0.1), ("#2e3440", 0.0))
    return _mountains(t, mix(t.bg, t.accent, 0.3), "#d8dee9", layers)


def _mountains(t: Theme, sky: str, moon: str, layers: tuple[tuple[str, float], ...]) -> Image.Image:
    """Rows of mountains from the farthest on: each one's colour, and how much of the background is in it."""
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (2 * W, 2 * H), rgb(sky))
    d, rand = ImageDraw.Draw(im), random.Random(5)
    d.ellipse((round(1.42 * W), round(0.26 * H), round(1.42 * W) + 330, round(0.26 * H) + 330), fill=rgb(moon))
    for i, (colour, share) in enumerate(layers):
        base, high = (0.95 + 0.17 * i) * H, (0.36 - 0.035 * i) * H
        points = [(x * 2 * W / 256, 0.0) for x in range(257)]
        heights = [0.0] * 257
        heights[0], heights[256] = rand.uniform(-0.4, 0.4), rand.uniform(-0.4, 0.4)
        step, rough = 256, 1.0
        while step > 1:  # each middle is moved a little, and less with every halving
            for x in range(step // 2, 256, step):
                heights[x] = (heights[x - step // 2] + heights[x + step // 2]) / 2 + rand.uniform(-rough, rough) * 0.62
            step, rough = step // 2, rough * 0.52
        line = [(x, base - h * high) for (x, _), h in zip(points, heights, strict=True)]
        d.polygon([*line, (2 * W, 2 * H), (0, 2 * H)], fill=rgb(mix(colour, t.bg, share)))
    return im.resize((W, H), Image.Resampling.BOX)


def _snow(t: Theme) -> Image.Image:
    """The same mountains by day, the farthest ones the palest."""
    return _mountains(t, "#e5e9f0", "#ffffff", (("#d8dee9", 0.35), ("#b9c7da", 0.3), ("#a3b5cf", 0.2), ("#81a1c1", 0.1), ("#6f90b7", 0.0), ("#5e81ac", 0.0)))


def _sun(t: Theme) -> Image.Image:
    """A sun in rings, in Solarized's own order of colours."""
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (2 * W, 2 * H), rgb(t.desktop))
    d, x, y = ImageDraw.Draw(im), round(1.5 * W), round(1.18 * H)
    rings = ("#6c71c4", "#268bd2", "#2aa198", "#859900", "#b58900", "#cb4b16", "#dc322f")
    for i, colour in enumerate(rings):
        r = round((1.02 - 0.125 * i) * H)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rgb(mix(colour, t.desktop, 0.12)))
        r -= round(0.075 * H)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rgb(t.desktop))
    return im.resize((W, H), Image.Resampling.BOX)


def _waves(t: Theme) -> Image.Image:
    """Soft waves in Catppuccin's colours, like milk in coffee."""
    from PIL import Image, ImageDraw

    colours = ("#b4befe", "#cba6f7", "#f5c2e7", "#eba0ac", "#fab387", "#f9e2af")
    if t.id == "catppuccin_latte":
        colours = ("#7287fd", "#8839ef", "#ea76cb", "#e64553", "#fe640b", "#df8e1d")
    im = Image.new("RGB", (2 * W, 2 * H), rgb(t.desktop))
    d = ImageDraw.Draw(im)
    for i, colour in enumerate((*colours, t.bg)):
        line = []
        for x in range(0, 2 * W + 16, 16):
            v = x / (2 * W)
            line.append((x, (1.02 + 0.13 * i + 0.17 * math.sin(4.4 * v + 0.33 * i + 0.4) + 0.05 * math.sin(9.7 * v + 0.8 * i) - 0.32 * v) * H))
        d.polygon([*line, (2 * W, 2 * H), (0, 2 * H)], fill=rgb(mix(colour, t.desktop, 0.2 if i < len(colours) else 0)))
    return im.resize((W, H), Image.Resampling.BOX)


def _sunset(t: Theme) -> Image.Image:
    """A striped sun that sets behind mountains, over a lit floor."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    horizon, cx = round(H * 0.6), W // 2
    column = Image.new("RGB", (1, H))
    for y in range(H):
        v = min(1.0, y / horizon) ** 2.2 if y < horizon else 0.0
        column.putpixel((0, y), rgb(mix(t.desktop, mix("#7a1f8a", t.accent, max(0.0, v * 2 - 1)), v * 0.75)))
    im = column.resize((W, H))
    r = round(H * 0.3)
    disc, cy = Image.new("RGB", (1, 2 * r)), horizon - round(r * 0.72)
    for y in range(2 * r):
        disc.putpixel((0, y), rgb(mix(t.states["warn"], t.accent, min(1.0, y / (1.55 * r)))))
    mask = Image.new("L", (4 * r, 4 * r), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((0, 0, 4 * r - 1, 4 * r - 1), fill=255)
    y, gap = round(1.7 * r), 14
    while y < 4 * r:  # gaps that get wider downwards
        d.rectangle((0, y, 4 * r, y + gap), fill=0)
        y, gap = y + round(0.2 * r) + gap, round(gap * 1.45)
    mask = mask.resize((2 * r, 2 * r), Image.Resampling.BOX)
    halo = Image.new("L", (W // 8, H // 8), 0)
    ImageDraw.Draw(halo).ellipse([v / 8 for v in (cx - r * 1.12, cy - r * 1.12, cx + r * 1.12, cy + r * 1.12)], fill=120)
    halo = halo.filter(ImageFilter.GaussianBlur(28)).resize((W, H), Image.Resampling.BICUBIC)
    im = Image.composite(Image.new("RGB", (W, H), rgb(t.accent)), im, halo)
    im.paste(disc.resize((2 * r, 2 * r)), (cx - r, cy - r), mask)
    d, rand = ImageDraw.Draw(im), random.Random(9)
    d.rectangle((0, horizon, W, H), fill=rgb(t.desktop))  # the sun is behind the floor
    for share, high, colour in ((0.55, 0.15, "#3b1560"), (0.0, 0.095, "#1f0d3b")):  # lower in the middle, before the sun
        line = [(0, horizon)]
        for i in range(49):
            x = W * i / 48
            far = min(1.0, abs(x - cx) / (0.42 * W))
            line.append((x, horizon - H * high * (0.12 + 0.88 * far ** 1.4) * (rand.uniform(0.35, 1.0) if i % 2 else rand.uniform(0.0, 0.45))))
        d.polygon([*line, (W, horizon)], fill=rgb(colour))
        d.line(line[1:], fill=rgb(mix(t.accent2, colour, share)), width=3)
    floor, below = Image.new("RGB", (W, H), BLACK), H - horizon
    d, glow = ImageDraw.Draw(floor), rgb(mix(t.accent, BLACK, 0.2))
    for i in range(-60, 61):
        d.line([(cx + i * 30, horizon), (cx + i * 420, H)], fill=glow, width=4)
    z = 1.0
    while z < 26:
        d.line([(0, horizon + below / z), (W, horizon + below / z)], fill=glow, width=max(2, round(7 / z)))
        z *= 1.2
    # the lines get dimmer towards the horizon, where they would run into each other
    dim = Image.new("L", (1, H), 0)
    for y in range(horizon, H):
        dim.putpixel((0, y), round(255 * (0.12 + 0.88 * ((y - horizon) / below) ** 0.6)))
    floor = Image.composite(floor, Image.new("RGB", (W, H), BLACK), dim.resize((W, H)))
    ImageDraw.Draw(floor).rectangle((0, horizon - 2, W, horizon + 2), fill=rgb(t.accent))
    lit = ImageChops.screen(floor, floor.filter(ImageFilter.GaussianBlur(10)))
    return ImageChops.screen(im, lit)


BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def _four_colours(t: Theme) -> Image.Image:
    """The same sun as a graphics card of 1981 would show it: 320 by 180 dots in four colours, and the shades between them
    made of dots in turns."""
    from PIL import Image, ImageDraw

    w, h, horizon, r, rand = 320, 180, 112, 50, random.Random(4)
    cx, cy = w // 2, horizon - 34
    black, cyan, magenta, white = (rgb(c) for c in (t.bg, t.accent2, t.accent, t.text))
    im = Image.new("RGB", (w, h), black)
    px, d = im.load(), ImageDraw.Draw(im)

    def dot(x: int, y: int, amount: float) -> bool:
        return amount * 16 > BAYER[y % 4][x % 4] + 0.5

    for _ in range(90):
        px[rand.randrange(w), rand.randrange(horizon - 30)] = rand.choice((white, white, cyan, magenta))
    for y in range(40, horizon):  # the sky gets lit towards the horizon
        for x in range(w):
            if dot(x, y, ((y - 40) / (horizon - 40)) ** 2 * 0.55):
                px[x, y] = magenta
    for y in range(cy - r - 2, horizon):
        for x in range(cx - r - 3, cx + r + 4):
            far, band = math.hypot(x + 0.5 - cx, y + 0.5 - cy), y - cy + 4
            if far <= r + 2.5:
                gap = band > 0 and band % 9 < 1 + band // 9
                lit = 1 - (y - cy + r) / (2 * r) * 1.9
                px[x, y] = black if far > r or gap else white if dot(x, y, lit) else magenta
    tops = []
    for i in range(w // 8 + 2):  # mountains, lower in the middle
        high = 4 + 34 * min(1.0, abs(i * 8 - cx) / 130) ** 1.3
        tops.append(horizon - high * (rand.uniform(0.45, 1.0) if i % 2 else rand.uniform(0.1, 0.5)))
    for x in range(w):
        i, part = x // 8, x % 8 / 8
        top = round(tops[i] * (1 - part) + tops[i + 1] * part)
        for y in range(top, horizon):
            px[x, y] = cyan if y < top + 2 or dot(x, y, (y - top) / 60) else black
    below = h - horizon
    d.rectangle((0, horizon, w, h), fill=black)
    for i in range(-40, 41):
        d.line((cx + i * 5.2, horizon + 4, cx + i * 30, h), fill=magenta)
    z, last = 1.0, h + 9
    while below / z > 3:
        y = horizon + round(below / z)
        if last - y > 1:
            d.line((0, y, w, y), fill=cyan)
            last = y
        z *= 1.24
    d.rectangle((0, horizon + 1, w, horizon + 3), fill=black)  # where the lines run into each other
    d.line((0, horizon, w, horizon), fill=white)
    return im.resize((W, H), Image.Resampling.NEAREST)


def _sky(stops: list[tuple[float, str]], high: int) -> Image.Image:
    """From top to bottom, as wide as the screen."""
    from PIL import Image

    column = Image.new("RGB", (1, high))
    for y in range(high):
        v = y / (high - 1)
        for (a, one), (b, two) in itertools.pairwise(stops):
            if a <= v <= b:
                column.putpixel((0, y), rgb(mix(one, two, (v - a) / (b - a))))
                break
    return column.resize((W, high))


def _disc(r: int, stops: list[tuple[float, str]], gaps: tuple[float, float, int] | None = None) -> tuple[Image.Image, Image.Image]:
    """A sun and its outline; with ``gaps`` (where they begin, how far apart, the first one's height) it has stripes."""
    from PIL import Image, ImageDraw

    mask = Image.new("L", (4 * r, 4 * r), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((0, 0, 4 * r - 1, 4 * r - 1), fill=255)
    if gaps:
        y, gap = round(gaps[0] * r), gaps[2]
        while y < 4 * r:
            d.rectangle((0, y, 4 * r, y + gap), fill=0)
            y, gap = y + round(gaps[1] * r) + gap, round(gap * 1.4)
    return _sky(stops, 2 * r).crop((0, 0, 2 * r, 2 * r)), mask.resize((2 * r, 2 * r), Image.Resampling.BOX)


def _palm(d: ImageDraw.ImageDraw, x: float, y: float, high: float, lean: float, rand: random.Random) -> None:
    """The outline of a palm: a bent stem, and leaves that hang."""
    left, right = [], []
    for i in range(31):
        v = i / 30
        at, wide = x + lean * v ** 1.8, high * (0.032 - 0.018 * v)
        left.append((at - wide, y - high * v))
        right.append((at + wide, y - high * v))
    d.polygon(left + right[::-1], fill=255)
    for angle in (-168, -140, -112, -78, -46, -14, 12, 168):
        a, long = math.radians(angle + rand.uniform(-7, 7)), high * rand.uniform(0.40, 0.5)
        way = 1 if math.cos(a) >= 0 else -1
        spine = [(x + lean + math.cos(a) * long * v, y - high + math.sin(a) * long * v * 0.75 + long * 0.62 * v**2.1)
                 for v in (i / 24 for i in range(25))]  # fmt: skip
        for i, (one, two) in enumerate(itertools.pairwise(spine), 1):
            v = i / 24
            leaf = long * 0.30 * math.sin(math.pi * min(1, v * 0.93 + 0.07)) ** 0.7
            d.line([one, two], fill=255, width=max(3, round(high * 0.016 * (1 - v) + 3)))
            for down in (0.35, 1.0):
                d.polygon([one, two, (two[0] + way * leaf * (0.2 - 0.25 * down), two[1] + leaf * down)], fill=255)
            d.polygon([one, two, (two[0] + way * leaf * 0.35, two[1] - leaf * 0.28)], fill=255)


def _coast(t: Theme) -> Image.Image:
    """The sun sets into the sea, between palms."""
    from PIL import Image, ImageDraw, ImageFilter

    horizon, cx, r, rand = round(H * 0.66), W // 2, round(H * 0.27), random.Random(11)
    cy = horizon - round(r * 0.55)
    im = Image.new("RGB", (W, H), rgb(t.desktop))
    im.paste(_sky([(0, t.desktop), (0.45, "#5a1a52"), (0.72, "#c0375f"), (0.9, t.accent), (1, "#ffc066")], horizon), (0, 0))
    halo = Image.new("L", (W // 8, H // 8), 0)
    ImageDraw.Draw(halo).ellipse([v / 8 for v in (cx - r * 1.25, cy - r * 1.25, cx + r * 1.25, cy + r * 1.25)], fill=130)
    halo = halo.filter(ImageFilter.GaussianBlur(30)).resize((W, H), Image.Resampling.BICUBIC)
    im = Image.composite(Image.new("RGB", (W, H), "#ffb050"), im, halo)
    disc, mask = _disc(r, [(0, "#fff0a0"), (0.45, "#ffc24a"), (1, "#ff5a6a")])
    im.paste(disc, (cx - r, cy - r), mask)
    im.paste(_sky([(0, "#8a2a5c"), (0.25, "#4a1850"), (1, mix(t.desktop, BLACK, 0.25))], H - horizon), (0, horizon))
    d, y = ImageDraw.Draw(im), horizon + 4.0
    while y < H:  # its light on the waves, in pieces that get larger
        v = (y - horizon) / (H - horizon)
        high = 3 + 13 * v
        ink = rgb(mix(mix("#ffc66a", "#ff5a6a", min(1, v * 1.5)), "#4a1850", 0.1 + 0.62 * v))
        for _ in range(5):
            half, at = r * (0.5 + 0.75 * v) * rand.uniform(0.15, 0.62), cx + rand.gauss(0, r * (0.18 + 0.32 * v))
            d.rounded_rectangle((at - half, y, at + half, y + high * 0.62), high / 3, fill=ink)
        y += high * 1.35
    d.rectangle((0, horizon - 2, W, horizon + 2), fill=rgb("#ffd58a"))
    land = Image.new("L", (W * 2, H * 2), 0)  # twice as large, for smooth edges
    d = ImageDraw.Draw(land)
    for x0, x1, high in ((0, 0.56, 0.14), (1, 0.60, 0.11)):
        shore = [(2 * W * (x0 + (x1 - x0) * i / 30), 2 * H * (1 - high * (1 - (i / 30) ** 1.7)) + rand.uniform(-6, 6)) for i in range(31)]
        d.polygon([(2 * W * x0, 2 * H), *shore, (2 * W * x1, 2 * H)], fill=255)
    for x, y, high, lean in ((0.10, 0.90, 0.62, 0.05), (0.195, 0.92, 0.47, -0.03), (0.90, 0.95, 0.55, -0.055)):
        _palm(d, x * 2 * W, y * 2 * H, high * 2 * H, lean * 2 * W, rand)
    im.paste(rgb("#14060f"), (0, 0), land.resize((W, H), Image.Resampling.BOX))
    return im


def _city(t: Theme) -> Image.Image:
    """A city at night at the end of a road, its houses drawn with tubes of light."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    horizon, cx, rand = round(H * 0.62), W // 2, random.Random(21)
    im = Image.new("RGB", (W, H), rgb(t.desktop))
    im.paste(_sky([(0, mix(t.desktop, BLACK, 0.35)), (0.5, t.desktop), (0.82, "#1c2a6a"), (1, "#5a3fc0")], horizon), (0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(230):
        x, y, k = rand.randrange(W), rand.randrange(round(horizon * 0.75)), rand.choice((3, 3, 5, 7))
        d.ellipse((x, y, x + k, y + k), fill=rgb(mix(t.desktop, WHITE, rand.uniform(0.35, 0.95))))
    light = Image.new("RGB", (W, H), BLACK)  # what shines, on its own, to be blurred
    g, r = ImageDraw.Draw(light), round(H * 0.085)
    disc, mask = _disc(r, [(0, "#f2f8ff"), (1, "#8fb4ee")])
    im.paste(disc, (round(W * 0.76) - r, round(H * 0.17) - r), mask)
    light.paste(rgb("#1c3466"), (round(W * 0.76) - r, round(H * 0.17) - r), mask)
    rows = (("#141a45", 0.12, 0.30, 0.10), ("#0b0f2c", 0.06, 0.38, 0.22))
    for row, (body, low, high, lit) in enumerate(rows):  # those behind first
        x = -60
        while x < W:
            wide = rand.randrange(170, 430)
            middle = 1 - min(1, abs(x + wide / 2 - cx) / (W * 0.55))
            tall = H * rand.uniform(low, low + (high - low) * (0.35 + 0.65 * middle))
            top, end = horizon - tall, x + wide
            d.rectangle((x, top, end, horizon), fill=rgb(body))
            line = rgb(rand.choice((t.accent, t.accent2)) if row else "#3a4bb0")
            edges = [(x, top, end, top + 5), (x, top, x + 5, horizon), (end - 5, top, end, horizon)]
            if row and rand.random() < 0.5:
                edges.append((x + wide / 2 - 4, top - tall * 0.22, x + wide / 2 + 4, top))
            for edge in edges:
                g.rectangle(edge, fill=line)
            lamp = rand.choice(("#ffd98a", "#9fe8ff", "#ff9fe0"))
            for wy in range(round(top) + 40, horizon - 34, 54):
                for wx in range(x + 34, x + wide - 44, 50):
                    if rand.random() < lit:
                        d.rectangle((wx, wy, wx + 22, wy + 28), fill=rgb(mix(body, lamp, rand.uniform(0.45, 1))))
            x += wide + rand.randrange(-30, 70)
        if not row:  # the lights of the houses behind end where those in front begin
            im = ImageChops.screen(im, light.filter(ImageFilter.GaussianBlur(3)))
            d, light = ImageDraw.Draw(im), Image.new("RGB", (W, H), BLACK)
            g = ImageDraw.Draw(light)
    below = H - horizon

    def at(side: float, z: float) -> tuple[float, float]:
        """A point on the ground: ``z`` is 0 at the horizon and 1 at the lower edge."""
        return cx + side * W * (0.004 + 0.62 * z), horizon + below * z

    d.rectangle((0, horizon, W, H), fill=rgb(mix(t.desktop, BLACK, 0.4)))
    d.polygon([at(-1, 0), at(1, 0), at(1, 1), at(-1, 1)], fill=rgb("#0a0c1e"))
    z = 1.0
    while z < 30:
        v, y = 1 / z, horizon + below / z
        ink, high = rgb(mix(BLACK, "#4a5cf0", 0.25 + 0.5 * v)), max(3, 9 * v)
        if at(-1, v)[0] > 0:
            g.rectangle((0, y, at(-1, v)[0], y + high), fill=ink)
            g.rectangle((at(1, v)[0], y, W, y + high), fill=ink)
        z *= 1.25
    for side, colour in ((-1, t.accent), (1, t.accent2)):
        x, y = at(side, 1)
        g.polygon([at(side, 0), (x - 22, y), (x + 22, y)], fill=rgb(colour))
    z = 0.02
    while z < 1:
        (x0, y0), (x1, y1) = at(0, z), at(0, min(1, z * 1.15))
        g.polygon([(x0 - 26 * z, y0), (x0 + 26 * z, y0), (x1 + 30 * z, y1), (x1 - 30 * z, y1)], fill=rgb("#e8f4ff"))
        z *= 1.32
    g.rectangle((0, horizon - 2, W, horizon + 1), fill=rgb(t.accent))
    return ImageChops.screen(im, ImageChops.screen(light, light.filter(ImageFilter.GaussianBlur(12))))


def _pastel(t: Theme) -> Image.Image:
    """A pale sun over a chequered floor, clouds, and what is left of a column."""
    from PIL import Image, ImageDraw, ImageFilter

    horizon, cx, cy, r, rand = round(H * 0.64), round(W * 0.62), round(H * 0.36), round(H * 0.25), random.Random(5)
    im = Image.new("RGB", (W, H), rgb("#ffe3d0"))
    im.paste(_sky([(0, "#8fd8ea"), (0.45, "#cdbff0"), (0.8, "#f9c2e2"), (1, "#ffe3d0")], horizon), (0, 0))
    disc, mask = _disc(r, [(0, "#fff3b8"), (0.5, "#ffb7c9"), (1, "#ff86c0")], (2.0, 0.24, 12))
    im.paste(disc, (cx - r, cy - r), mask)
    cloud = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(cloud)
    for x, y, k in ((0.30, 0.50, 1.0), (0.83, 0.54, 1.2), (0.60, 0.585, 0.8), (0.05, 0.58, 0.9)):
        for _ in range(12):
            q, bx, by = rand.uniform(50, 145) * k, x * W + rand.gauss(0, 240 * k), y * H - rand.uniform(0, 68 * k)
            d.ellipse((bx - q * 1.6, by - q, bx + q * 1.6, by + q), fill=255)
        d.rectangle((x * W - 900 * k, y * H + 30, x * W + 900 * k, y * H + 240 * k), fill=0)  # flat below
    im.paste(rgb("#fffafd"), (0, 0), cloud.filter(ImageFilter.GaussianBlur(13)).point(lambda v: round(v * 0.86)))
    below = H - horizon
    floor, z, row = Image.new("RGB", (W * 2, below * 2), WHITE), 1.0, 0
    d = ImageDraw.Draw(floor)
    while z < 40:
        near, far, v = 2 * below / z, 2 * below / (z * 1.16), 1 / z
        d.rectangle((0, far, W * 2, near), fill=rgb(mix("#fbe6f5", "#fff6fb", v)))
        for i in range(-70 + row % 2, 70, 2):
            corners = [(2 * cx + k * 430 / q, y) for k, q, y in ((i, z * 1.16, far), (i + 1, z * 1.16, far), (i + 1, z, near), (i, z, near))]
            d.polygon(corners, fill=rgb(mix("#e3a9dc", "#b58be6", v)))
        z, row = z * 1.16, row + 1
    fade = Image.new("L", (1, below))
    for y in range(below):
        fade.putpixel((0, y), round(255 * min(1, 0.1 + 1.6 * y / below)))
    im.paste(floor.resize((W, below), Image.Resampling.BOX), (0, horizon), fade.resize((W, below)))
    column = Image.new("RGBA", (900, 1800), (0, 0, 0, 0))
    d = ImageDraw.Draw(column)
    for y0, y1, wider in ((1540, 1610, 40), (1610, 1720, 90)):
        for x in range(200 - wider, 700 + wider):
            v = (x - 200 + wider) / (500 + 2 * wider)
            d.line((x, y0, x, y1), fill=(*rgb(mix(WHITE, "#b79ad3", v**1.2)), 255))
    for x in range(200, 700):  # fluted, lit from the left, broken off at the top
        v = (x - 200) / 500
        shade = mix(mix(WHITE, "#c9a9dd", v**1.3), "#a98cc8", 0.32 * (1 - abs(math.sin(v * math.pi * 7))))
        d.line((x, 330 + 60 * math.sin(v * 9) * (0.4 + v) - 90 * v, x, 1560), fill=(*rgb(shade), 255))
    column = column.resize((round(H * 0.346), round(H * 0.692)), Image.Resampling.LANCZOS)
    im.paste(column, (round(W * 0.14), round(H * 0.28)), column)
    return im


def _terrain(t: Theme) -> Image.Image:
    """Land as an instrument of 1979 would show it: rows of lines, each hiding what is behind it, and a blue scale."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    im = Image.new("RGB", (W, H), rgb(t.desktop))
    d, rand = ImageDraw.Draw(im), random.Random(1979)
    bumps = [(rand.uniform(-1.1, 1.1), rand.uniform(0.05, 1), rand.uniform(0.05, 0.2), rand.uniform(0.3, 1)) for _ in range(46)]
    rows, columns, horizon = 40, 96, 0.44 * H

    def land(x: float, z: float) -> float:
        return sum(high * math.exp(-((x - bx) ** 2 + ((z - bz) * 1.6) ** 2) / wide ** 2) for bx, bz, wide, high in bumps)

    before: list[tuple[float, float]] = []
    for i in range(rows):
        z = 1 - i / (rows - 1)  # 1 is far away
        near = 1 / (0.42 + 1.9 * z)
        line = [(W / 2 + x / columns * 2.6 * W * near * 0.62, horizon + 0.31 * H * (near - 0.43) - 0.105 * H * near * land(x / columns * 2.2, z))
                for x in range(-columns // 2, columns // 2 + 1)]  # fmt: skip
        d.polygon([*line, (line[-1][0], H), (line[0][0], H)], fill=rgb(t.desktop))
        ink = rgb(mix(t.desktop, t.highlight, 0.22 + 0.7 * (1 - z)))
        for a, b in zip(before[::4], line[::4]):  # the first has none before it
            d.line([a, b], fill=ink, width=3)
        d.line(line, fill=ink, width=3)
        before = line
    blue = rgb(t.border)
    top, left, right = round(0.09 * H), round(0.06 * W), round(0.94 * W)
    d.line([(left, top), (right, top)], fill=blue, width=4)
    for i in range(81):
        x = left + (right - left) * i // 80
        d.line([(x, top), (x, top + (44 if i % 10 == 0 else 22))], fill=blue, width=4)
    return ImageChops.screen(im, im.filter(ImageFilter.GaussianBlur(12)).point(lambda v: v * 0.9))


def _honeycomb(t: Theme) -> Image.Image:
    """Hexagons, dark where nothing happens, and three of them lit."""
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (W, H), rgb(t.desktop))
    d, rand, r = ImageDraw.Draw(im), random.Random(3), 150
    wide, lit = r * math.sqrt(3), {(10, 5): t.title, (11, 5): t.title, (11, 4): t.text}

    def cell(x: float, y: float, size: float) -> list[tuple[float, float]]:
        return [(x + size * math.sin(math.pi / 3 * k), y + size * math.cos(math.pi / 3 * k)) for k in range(6)]

    for row in range(-1, round(H / r / 1.5) + 2):
        for column in range(-1, round(W / wide) + 2):
            x, y = (column + row % 2 / 2) * wide, row * 1.5 * r
            colour = lit.get((column, row))
            line = colour or mix(t.desktop, "#7a2412", rand.choice((0.35, 0.35, 0.5, 0.8)))
            d.polygon(cell(x, y, r - 7), fill=rgb(line))
            d.polygon(cell(x, y, r - (17 if colour else 12)), fill=rgb(t.desktop))
            if colour or rand.random() < 0.16:
                d.polygon(cell(x, y, r - 34), fill=rgb(colour or mix(t.desktop, "#7a2412", 0.3)))
    return im


def _etching(t: Theme) -> Image.Image:
    """Hills in the mist, of dots in four greys, as electronic paper shows pictures."""
    from PIL import Image, ImageDraw

    wide, high = W // 2, H // 2
    im = Image.new("L", (wide, high), 238)
    d, rand = ImageDraw.Draw(im), random.Random(21)
    d.ellipse((round(0.7 * wide), round(0.2 * high), round(0.7 * wide) + 130, round(0.2 * high) + 130), fill=255)
    for i, shade in enumerate((214, 188, 156, 118, 76)):
        base, tall, phase = (0.5 + 0.1 * i) * high, (0.09 + 0.012 * i) * high, rand.uniform(0, 6.3)
        line = [(x, base - tall * (math.sin(x / wide * (5 + i) + phase) + 0.45 * math.sin(x / wide * (13 + 2 * i) + 2 * phase)
                                   + 0.12 * math.sin(x / wide * 47 + phase))) for x in range(0, wide + 4, 4)]  # fmt: skip
        hill = Image.new("L", (1, high), shade)
        for y in range(high):  # paler below, where the mist is
            hill.putpixel((0, y), min(238, shade + round(max(0.0, y - base + tall) / high * 330)) if i < 4 else shade)
        mask = Image.new("L", (wide, high), 0)
        ImageDraw.Draw(mask).polygon([*line, (wide, high), (0, high)], fill=255)
        im.paste(hill.resize((wide, high)), (0, 0), mask)
    greys = [rgb(mix(t.text, t.frame, v)) for v in (0.42, 0.62, 0.81, 1.0)]
    few = Image.new("P", (1, 1))
    few.putpalette([v for g in (85, 140, 197, 255) for v in (g, g, g)] + [255] * 756)
    out = im.convert("RGB").quantize(palette=few, dither=Image.Dither.FLOYDSTEINBERG)
    out.putpalette([v for g in greys for v in g] + list(greys[-1]) * 252)
    return out.convert("RGB").resize((W, H), Image.Resampling.NEAREST)


def _half(t: Theme) -> Image.Image:
    """The sign for contrast, away from the icons."""
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (2 * W, 2 * H), rgb(t.desktop))
    d, x, y, r, line = ImageDraw.Draw(im), round(1.42 * W), H, round(0.5 * H), round(0.045 * H)
    ring = rgb("#383838" if t.dark else WHITE)  # much white is hard to look at beside black
    d.ellipse((x - r, y - r, x + r, y + r), fill=ring)
    d.ellipse((x - r + line, y - r + line, x + r - line, y + r - line), fill=rgb(t.desktop))
    d.pieslice((x - r + line, y - r + line, x + r - line, y + r - line), -90, 90, fill=ring if t.dark else rgb("#ffd700"))
    return im.resize((W, H), Image.Resampling.BOX)


#: letters as teletext pages built them, of cells that hold two by three blocks each
_BLOCKS = {
    "R": ("####.", "#...#", "#...#", "####.", "#..#.", "#...#"), "E": ("#####", "#....", "####.", "#....", "#....", "#####"),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#.."), "H": ("#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "M": ("#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#"),
}  # fmt: skip


def _index(t: Theme, title: str = "RETHEME") -> Image.Image:
    """The first page of a teletext service: 40 columns, 25 rows of 12 by 20 dots. Without a title there is room for
    the lock screen's clock."""
    from PIL import Image, ImageDraw

    from default_themes.draw.start import BEDSTEAD_FILE

    wide, high, columns, rows, scale = 12, 20, 40, 25, 4
    page = Image.new("RGB", (columns * wide, rows * high), rgb(t.desktop))
    d, face = ImageDraw.Draw(page), _font(BEDSTEAD_FILE, 20)
    d.fontmode = "1"
    red, green, yellow, blue, cyan, white = ("#ff0000", "#00ff00", "#ffff00", "#0000ff", "#00ffff", "#ffffff")

    def say(row: int, column: int, text: str, colour: str) -> None:
        for i, letter in enumerate(text):  # each in its cell
            d.text(((column + i) * wide, row * high), letter, colour, font=face)

    say(0, 0, "P100", white)
    say(0, 8, "RETHEME 100", white)
    say(0, 27, "Wed", yellow)
    say(0, 32, "12:00/00", yellow)
    d.rectangle((0, 1 * high, columns * wide - 1, (6 if title else 7) * high + (-1 if title else 7)), fill=blue)
    left = (columns * wide - 7 * 6 * wide + wide) // 2 // 6 * 6
    for i, letter in enumerate(title):
        for y, line in enumerate(_BLOCKS[letter]):
            for x, block in enumerate(line):
                if block == "#":
                    at = left + (i * 6 + x) * wide, high * 3 // 2 + y * 13
                    d.rectangle((*at, at[0] + wide - 1, at[1] + 12), fill=yellow if y < 3 else white)
    left_side = (("Workstations", 120), ("Computers at home", 140), ("Desktops", 160), ("Terminals", 180))
    right_side = (("Films", 200), ("Programs", 220), ("Letters", 300), ("Icons", 320))
    for column, colour, entries in ((1, cyan, left_side), (25, green, right_side)):
        for i, (what, number) in enumerate(entries):
            say(8 + 2 * i, column, what, colour)
            say(8 + 2 * i, column + (18 if column == 1 else 10), str(number), white)
    d.rectangle((0, 17 * high, columns * wide - 1, 17 * high + 5), fill=blue)
    say(18, 1, "A page a second, twelve words a line,", white)
    say(19, 1, "and nobody minded the wait.", white)
    d.rectangle((0, 21 * high + 14, columns * wide - 1, 21 * high + 19), fill=blue)
    for i, (word, colour) in enumerate((("Colours", red), ("Letters", green), ("Icons", yellow), ("Index", cyan))):
        say(23, 1 + 10 * i, word, colour)
    page = page.resize((page.width * scale, page.height * scale), Image.Resampling.NEAREST)
    im = Image.new("RGB", (W, H), rgb(t.desktop))
    im.paste(page, ((W - page.width) // 2, (H - page.height) // 2 - 40))
    return im


# backdrops: weave, bricks, diamonds, dunes, petals, blades, shading of text screens
_WEAVE = ("####....", "#..#....", "#..#....", "####....", "....####", "....#..#", "....#..#",
          "....####")  # fmt: skip
_BRICKS = ("################", "........#.......", "........#.......", "........#.......",
           "################", "#...............", "#...............", "#...............")  # fmt: skip
_DIAMONDS = ("...##...", "..#..#..", ".#....#.", "#..##..#", "#..##..#", ".#....#.", "..#..#..",
             "...##...")  # fmt: skip
_DUNES = ("................", "....####........", "..##....##......", "##........######",
          "................", "................")  # fmt: skip
_PETALS = ("...##.......", "..####......", "##.##.##....", "####.###....", "##.##.##....",
           "..####......", "...##.......", "............", ".........#..", "........###.",
           ".........#..", "............")  # fmt: skip
_BLADES = ("#.......", "#...#...", ".#..#..#", ".#...#.#", "..#..#..", "..#...#.", "...#..#.",
           "...#....")  # fmt: skip
_SHADE = ("#...", "..#.")
_CHECK = ("##..", "##..", "..##", "..##")


def _denim(t: Theme) -> Image.Image:
    """Dark blue cloth, darker towards the lower right: made of four blues, as with few colours."""
    from PIL import Image

    rand, side, cell = random.Random(4), 64, 4
    rough = [[(0.55 * rand.random() + 0.45 * ((x * 3 + y * 5) % 8) / 7) for x in range(side)] for y in range(side)]
    shades = [mix(t.desktop, BLACK, v) for v in (0.62, 0.4, 0.2, 0)] + [mix(t.desktop, "#0000ff", 0.25)]
    im = Image.new("P", (W // cell, H // cell))
    im.putpalette([v for shade in shades for v in rgb(shade)])
    pixels = im.load()
    for y in range(im.height):
        for x in range(im.width):
            level = 3.6 - 2.6 * (0.55 * x / im.width + 0.45 * y / im.height) - 0.4
            pixels[x, y] = min(4, max(0, int(level + rough[y % side][x % side])))
    return im.resize((W, H), Image.Resampling.NEAREST).convert("RGB")


def _repeated(tile: Image.Image, cell: int) -> Image.Image:
    from PIL import Image

    tile = tile.resize((tile.width * cell, tile.height * cell), Image.Resampling.NEAREST).convert("RGB")
    im = Image.new("RGB", (W, H))
    for x in range(0, W, tile.width):
        for y in range(0, H, tile.height):
            im.paste(tile, (x, y))
    return im


def _speckled(other: str):
    """Grains of two colours, as many of each."""

    def draw(t: Theme) -> Image.Image:
        from PIL import Image

        rand, side = random.Random(65), 128
        grains = [i % 2 for i in range(side * side)]
        rand.shuffle(grains)
        tile = Image.new("RGB", (side, side))
        tile.putdata([rgb(other if g else t.desktop) for g in grains])
        return _repeated(tile, 2)

    return draw


def _clouds(side: int, seed: int, steps: tuple[int, ...]) -> list[list[float]]:
    """Smooth hills and valleys that go on at the opposite edge, from -1 to 1."""
    rand = random.Random(seed)
    out = [[0.0] * side for _ in range(side)]
    for step in steps:  # knots at this distance, and curves between them
        n, weight = side // step, step / sum(steps)
        knots = [[rand.uniform(-1, 1) for _ in range(n)] for _ in range(n)]
        ease = [(1 - math.cos(math.pi * i / step)) / 2 for i in range(step)]
        for y in range(side):
            j, v = y // step, ease[y % step]
            for x in range(side):
                i, u = x // step, ease[x % step]
                top = knots[j][i] * (1 - u) + knots[j][(i + 1) % n] * u
                low = knots[(j + 1) % n][i] * (1 - u) + knots[(j + 1) % n][(i + 1) % n] * u
                out[y][x] += weight * 2 * (top * (1 - v) + low * v)
    return out


#: from the valleys to the hills: up to this share of the ground, a colour ("" for the desktop's)
_AGATE = ((0.05, "#4e4e86"), (0.08, BLACK), (0.3, ""), (0.33, BLACK), (0.45, ""), (0.53, BLACK), (0.57, "#4e4e86"), (0.59, BLACK),
          (0.75, "#4e4e86"), (0.9, "#6e7b8b"), (0.93, BLACK), (1.01, "#4e4e86"))  # fmt: skip


def _marbled(t: Theme) -> Image.Image:
    """Stains in bands, as in an agate: grey, violet, black, blue."""
    from PIL import Image

    side, rand = 480, random.Random(7)
    ground = _clouds(side, 5, (60, 30, 12, 6))
    ranks = sorted(v for row in ground for v in row)
    limits = [(ranks[min(len(ranks) - 1, int(share * len(ranks)))], rgb(colour or t.desktop)) for share, colour in _AGATE]

    def shade(x: int, y: int) -> tuple[int, int, int]:
        v = ground[y][x] + (0.035 if (x + y) % 2 else -0.035) + rand.uniform(-0.02, 0.02)  # so that bands mix at their edges
        return next((colour for limit, colour in limits if v < limit), limits[-1][1])

    tile = Image.new("RGB", (side, side))
    tile.putdata([shade(x, y) for y in range(side) for x in range(side)])
    return _repeated(tile, 2)


def _wall(t: Theme) -> Image.Image:
    """Rough grey stones in rows."""
    from PIL import Image, ImageDraw

    side, rand = 240, random.Random(9)
    rough, fine = _clouds(side, 7, (24, 10, 5)), random.Random(10)
    level = [[rough[y][x] - rough[(y - 2) % side][(x - 2) % side] for x in range(side)] for y in range(side)]
    stones = Image.new("L", (side, side))  # 1: a lit edge, 2: a gap
    pen, y = ImageDraw.Draw(stones), 0
    for high in (56, 40, 64, 36, 44):
        x = start = rand.randrange(20, 60)
        while x < start + side:
            wide = min(rand.randrange(48, 104), start + side - x)
            wide = start + side - x if start + side - x - wide < 36 else wide
            for left in (x, x - side):
                pen.rectangle((left, y, left + wide - 1, y + high - 1), outline=2)
                pen.line((left + 1, y + high - 2, left + 1, y + 1, left + wide - 2, y + 1), fill=1)
            x += wide
        y += high
    greys = [mix(t.desktop, *v) for v in ((BLACK, 0.55), (BLACK, 0.18), (BLACK, 0.0), ("#ffffff", 0.4))]

    def shade(x: int, y: int) -> str:
        kind, v = stones.getpixel((x, y)), level[y][x] + fine.uniform(-0.12, 0.12)
        if kind:
            return greys[3] if kind == 1 else greys[0]
        return greys[0 if v < -0.42 else 1 if v < -0.16 else 2 if v < 0.2 else 3]

    tile = Image.new("RGB", (side, side))
    tile.putdata([rgb(shade(x, y)) for y in range(side) for x in range(side)])
    return _repeated(tile, 4)


def _stone(t: Theme) -> Image.Image:
    """Rough grey stone, lit from the top left, in the five greys of RISC OS."""
    from PIL import Image

    side, rand = 256, random.Random(12)
    rough = _clouds(side, 11, (32, 16, 8, 4))
    greys = [rgb(c) for c in ("#505050", "#707070", t.desktop, "#b0b0b0", "#d0d0d0")]

    def shade(x: int, y: int) -> tuple[int, int, int]:
        v = rough[y][x] - rough[(y - 2) % side][(x - 2) % side] + rand.uniform(-0.16, 0.16)
        return greys[sum(v > limit for limit in (-0.42, -0.24, 0.18, 0.36))]

    tile = Image.new("RGB", (side, side))
    tile.putdata([shade(x, y) for y in range(side) for x in range(side)])
    return _repeated(tile, 2)


_BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def _dusk(t: Theme) -> Image.Image:
    """Black that turns into blue, made of dots of these two, as behind the desks of GeoWorks Ensemble's first screen."""
    from PIL import Image

    cell = 4
    strip, ink = Image.new("RGB", (4, H // cell)), rgb(t.desktop)
    for y in range(strip.height):
        for x in range(4):
            if (y / strip.height) ** 1.4 * 17 > _BAYER[y % 4][x] + 1:
                strip.putpixel((x, y), ink)
    strip = strip.resize((4 * cell, H), Image.Resampling.NEAREST)
    im = Image.new("RGB", (W, H))
    for x in range(0, W, strip.width):
        im.paste(strip, (x, 0))
    return im


_DASHES = ("#...", "#...", "..#.", "..#.")  # the Star's desktop
_HALF = ("#.", ".#")  # every other pixel, as greys were made of black and white

DRAWN = {
    "grid": _grid, "lcars": _lcars, "digital_rain": _rain, "amber": _tube, "ibm3270": _tube,
    "apple2": _tube, "apple2_amber": _tube, **dict.fromkeys(("apple2_mousedesk", "apple2_mousedesk_amber", "apple2_mousedesk_inv", "apple2_mousedesk_amber_inv"), _dotted_tube), "c64": _ready, "zx81": _keyword,
    "zx_spectrum": _stripes, "winxp": _hills, "winvista": _northern_lights, "win7": _aurora,
    "macos9": _embossed, "macintosh": _tiles(_CHECK, 0.07, cell=4), "cde_solaris": _tiles(_WEAVE, 0.1),
    "cde_broica": _tiles(_BRICKS, 0.09), "cde_savannah": _tiles(_DIAMONDS, 0.08),
    "cde_desert": _tiles(_DUNES, 0.09), "cde_orchid": _tiles(_PETALS, 0.08, "#ffffff"),
    "cde_grass": _tiles(_BLADES, 0.1), "norton": _plain, "turbo_pascal": _tiles(_SHADE, 0.22,
    "#ffffff"), "symantec": _tiles(_SHADE, 0.12, "#ffffff"), "dosshell": _tiles(_SHADE, 0.12),
    "smalltalk": _tiles(_HALF, 0.42), "riscos": _stone, "irix": _plain, "irix_lavender": _speckled("#516286"), "irix_teal": _marbled,
    "irix_green": _speckled("#36866c"), "irix_plum": _wall, "os2_warp": _denim, "xerox_star": _tiles(_DASHES, 0.4, cell=4), "teletext": _index, "gruvbox": _groove, "gruvbox_light": _groove,
    "mother": _terrain, "magi": _honeycomb, "wopr_light": machine.machine, "synthwave": _sunset, "synthwave_sunset": _coast, "synthwave_night": _city, "synthwave_cga": _four_colours, "vaporwave": _pastel,
    "c64_geos": _tiles(("#.", ".#"), 0.56), "apple2_geos": _tiles(("#.", "#.", ".#", ".#"), 0.62, cell=4), "pc_geos": _dusk, "epaper": _etching,
    "nord": _ridges, "nord_light": _snow, "msdos": _typed(_DIRECTORY, wide=4, high=4, left=60, top=14, faint=0.3, cursor="line"),
    "ibm5151": _phosphor, "minitel": _service,
    "msx": _typed(("", "28815 Bytes free", "Ok", ""), wide=8, high=4, left=30, top=20, last="color  auto   goto   list   run", rows=30),
    "amstrad_cpc": _typed((" BASIC 1.0", "", "Ready", ""), wide=8, high=4, left=30, top=20), "solarized": _sun, "solarized_light": _sun, "catppuccin": _waves, "catppuccin_latte": _waves,
    "high_contrast": _half, "high_contrast_light": _half,
}  # fmt: skip
#: pictures with dots of two by two pixels, which are single ones in the smaller picture
DOTS = (_etching, *(draw for _, draw in sunroom.ALL))
#: pictures without hard edges, much smaller as JPEG
SOFT = (_tube, _rain, _hills, _aurora, _northern_lights, _sunset, _terrain, warroom.bedroom, machine.machine)


def _dimmed(t: Theme) -> Image.Image:
    """For the lock screen: the wallpaper, as dark as the text on it needs."""
    return lock.darkened(DRAWN.get(t.id, _plain)(t), *reversed(colorscheme.veiled(t)))


def _evening(t: Theme) -> Image.Image:
    """The same with less light of other colours than the theme's own, as after sunset."""
    veil, ink = colorscheme.veiled(t)
    most = max(rgb(veil))
    return lock.darkened(DRAWN[t.id](t), ink, veil, tuple(0.5 + v / most / 2 for v in rgb(veil)))


def _night(t: Theme) -> Image.Image:
    """For a light theme that has a dark sibling: what that one draws of the same."""
    sibling = themes()[{"catppuccin_latte": "catppuccin"}.get(t.id) or t.id.removesuffix("_light")]
    return lock.darkened(DRAWN[sibling.id](sibling), *reversed(colorscheme.veiled(t)))


#: themes whose lock screen has another picture, as text would be hard to read on the wallpaper
LOCKED = {
    "wopr": warroom.screen, "wopr_light": machine.night, "veranda": sunroom.moon, "veranda_dark": sunroom.moon, "teletext": lambda t: _index(t, ""), "minitel": lambda t: _service(t, ""),
    "msdos": _typed(("C:\\>",), wide=4, high=4, left=60, top=14, faint=0.3, cursor="line"),
    **dict.fromkeys(("winxp", "vaporwave", "synthwave", "synthwave_sunset"), _evening),
    **dict.fromkeys(("gruvbox_light", "nord_light", "solarized_light", "catppuccin_latte"), _night),
    **dict.fromkeys(("macintosh", "smalltalk", "xerox_star", "atari_st", "riscos", "win31", "win95", "winvista", "win7", "nextstep",
                     "cde_broica", "cde_savannah", "cde_desert", "cde_orchid", "cde_grass", "irix_plum", "c64", "c64_geos", "apple2_geos",
                     "zx81", "zx_spectrum", "dosshell", "solarized", "catppuccin", "epaper", "synthwave_cga"), _dimmed),
}
#: themes with a finished picture, in data/wallpapers, and what its description says
FINISHED = {
    "wopr": ("warroom.jpg", "Made with AI: Google Gemini, enlarged with Real-ESRGAN"),
    "wopr_light": ("controlroom.jpg", "Made with AI: Google Gemini, enlarged with Real-ESRGAN"),
}
#: what else there is to choose from in Plasma's settings: a word for the name of each, and the drawing
MORE = {"wopr": (("bedroom", warroom.bedroom),), "wopr_light": (("machine", machine.machine),), "veranda": sunroom.ALL, "veranda_dark": sunroom.ALL}
#: whose pictures ours were drawn after
AFTER = dict.fromkeys((sunroom.moon, *(draw for _, draw in sunroom.ALL)), sunroom.ABOUT)


def lock_file(t: Theme) -> str:
    """Where the lock screen's picture is in the wallpaper's folder; nothing if it is the wallpaper itself."""
    if t.id not in LOCKED:
        return ""
    soft = DRAWN.get(t.id) in SOFT or LOCKED[t.id] is warroom.screen
    return f"contents/lock/{W}x{H}.{'jpg' if soft else 'png'}"


def others(t: Theme) -> dict[str, dict[str, bytes]]:
    """Name of another wallpaper's folder -> its files."""
    return {f"{t.asset}-{word}": _files(draw, draw(t), f"{t.asset}-{word}", f"{t.name}: {word.replace('-', ' ')}", AFTER.get(draw, ""))
            for word, draw in MORE.get(t.id, ())}  # fmt: skip


def build(t: Theme) -> dict[str, bytes]:
    from PIL import Image

    if t.id in FINISHED:
        file, about = FINISHED[t.id]
        content = resources.files("default_themes").joinpath("data/wallpapers", file).read_bytes()
        files = _files(None, Image.open(io.BytesIO(content)).convert("RGB"), t.asset, t.name, about)
        files["contents/images/3840x2160.jpg"] = content  # as it is, not packed once more
    else:
        draw = DRAWN.get(t.id, _plain)
        files = _files(draw, draw(t), t.asset, t.name, AFTER.get(LOCKED.get(t.id), ""))  # a lock screen's picture is in the same folder
    if t.id in LOCKED:
        out = io.BytesIO()
        file = lock_file(t)
        LOCKED[t.id](t).save(out, **({"format": "JPEG", "quality": 90} if file.endswith("jpg") else {"format": "PNG"}))
        files[file] = out.getvalue()
    return files


def _files(draw: Callable[[Theme], Image.Image] | None, big: Image.Image, folder: str, name: str, text: str = "") -> dict[str, bytes]:
    """A wallpaper's folder. ``draw``: what it was drawn with, if it was."""
    from PIL import Image

    kind, ending = ({"format": "JPEG", "quality": 92}, "jpg") if draw in (None, *SOFT) else (
        {"format": "PNG", "optimize": False}, "png")  # fmt: skip
    small = big.resize((1920, 1080), Image.Resampling.BOX if draw in DOTS else Image.Resampling.LANCZOS)
    files = {}
    for im in (big, small):
        out = io.BytesIO()
        im.save(out, **kind)
        files[f"contents/images/{im.width}x{im.height}.{ending}"] = out.getvalue()
    shot = io.BytesIO()
    big.resize((500, 281), Image.Resampling.LANCZOS).save(shot, "PNG")
    files["contents/screenshot.png"] = shot.getvalue()
    about = {"Id": folder, "Name": name, "Authors": [{"Name": "retheme"}], "License": LICENCE,
             **({"Description": text} if text else {})}  # fmt: skip
    files["metadata.json"] = (json.dumps({"KPlugin": about}, indent=4) + "\n").encode()
    return files
