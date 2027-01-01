"""How dark the lock screen's picture has to be for the light text on it.

Plasma writes on the picture itself, in the colours for dimmed screens, which are light in every theme. Once somebody types,
it blurs the picture and changes its colours (WallpaperFader.qml); until then there is only a thin shadow around the clock.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from default_themes.colour import contrast, rgb

if TYPE_CHECKING:
    from PIL import Image

#: where text can be, in parts of the screen: the clock and the date, the name and the buttons, the keyboard and the battery
CLOCK, NAME, FOOT = (0.3, 0.04, 0.7, 0.28), (0.35, 0.28, 0.65, 0.8), (0.0, 0.93, 1.0, 1.0)
LEAST = 4.5
NEUTRAL = (1.0, 1.0, 1.0)


def typing(colour: tuple[float, ...], veil: str) -> list[float]:
    """A colour of the picture (0 to 1) as it is while somebody types. Where one channel of the background is above the
    middle, as in navy blue, Plasma takes the theme for a light one and makes the picture brighter instead of darker."""
    light = 1.6 if max(rgb(veil)) > 127 else 0.7
    grey = 0.2126 * colour[0] + 0.7152 * colour[1] + 0.0722 * colour[2]
    return [min(max(((grey * -0.5 + v * 1.5) * 0.8 + 0.1) * light, 0.0), 1.0) for v in colour]


def legibility(picture: Image.Image, ink: str, veil: str) -> float:
    """The lowest contrast of the text, idle and while somebody types. A tenth of each place may be worse: a star, a moon."""
    from PIL import Image, ImageFilter

    small = picture.convert("RGB").resize((96, 54), Image.Resampling.BOX)
    blurred, found = small.filter(ImageFilter.GaussianBlur(1)), []
    for box, seen in ((CLOCK, None), (CLOCK, veil), (NAME, veil), (FOOT, veil)):
        part = (small if seen is None else blurred).crop(tuple(round(v * (96, 54)[i % 2]) for i, v in enumerate(box)))
        ratios = []
        for count, colour in part.getcolors(96 * 54):
            c = [v / 255 for v in colour]
            code = "#" + "".join(f"{round(v * 255):02x}" for v in (c if seen is None else typing(c, seen)))
            ratios += [contrast(ink, code)] * count
        found.append(sorted(ratios)[len(ratios) // 10])
    return min(found)


def darkened(picture: Image.Image, ink: str, veil: str, hue: tuple[float, float, float] = NEUTRAL) -> Image.Image:
    """The picture, only as dark as the text needs it. ``hue``: how much of red, green and blue stays, 1 for the most."""
    from PIL import Image

    def shade(im: Image.Image, percent: int) -> Image.Image:
        return Image.merge("RGB", [band.point(lambda v, k=k: round(v * k * percent / 100)) for band, k in zip(im.split(), hue, strict=True)])

    picture = picture.convert("RGB")
    small, low, high = picture.resize((96, 54), Image.Resampling.BOX), 5, 101
    while high - low > 1:
        middle = (low + high) // 2
        low, high = (middle, high) if legibility(shade(small, middle), ink, veil) >= LEAST + 0.1 else (low, middle)
    return shade(picture, low)
