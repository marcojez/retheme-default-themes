"""The icon sets, by the name a ``Recipe`` has for them."""

from __future__ import annotations

import functools
from collections.abc import Callable

from default_themes.icons import Files, cde, chicago95, pixels
from default_themes.icons.pixels import Look, Picture
from default_themes.icons.shelf import LINES, OURS, SIZES, Shelf

FILE_MANAGER = """Small folders, files, drives and some buttons are those of Windows File Manager, Copyright (c) Microsoft
Corporation, also under the MIT licence. https://github.com/microsoft/winfile"""


def pixel(title: str, comment: str, look: Look, *own: str, credits: tuple[str, ...] = (OURS, LINES)) -> Files:
    """A set made of our pictures, in the colours of ``look``, and of line icons in that of the text.

    ``own``: files with pictures that this set has instead of the usual ones, or of line icons by their names.
    """
    drawn: dict[tuple[str, int], Picture] = dict(pixels.pictures("pixels.txt"))
    for file in own:
        drawn |= pixels.pictures(file)

    def draw(picture: str, size: int) -> bytes:
        base, pad = SIZES[size]
        return pixels.svg(pixels.painted(drawn[picture, base], look), pad)

    shelf = Shelf()
    lines, _ = pixels.lines()
    for name, base in drawn:
        if f"actions/{base}/{name}" in lines:
            for size in (s for s, (b, _) in SIZES.items() if b == base):
                shelf.put(size, "actions", name, draw(name, size))
    shelf.fill(draw)
    shelf.same(32, 64, 96, 128, 256)
    shelf.lines()
    return shelf.finish(title, comment, credits)


SETS: dict[str, Callable[[], Files]] = {
    "Macintosh": lambda: pixel(
        "Macintosh (retheme)", "One-bit icons in the manner of System 7", pixels.INK, "macintosh.txt"),
    "Windows 3.1": lambda: pixel(
        "Windows 3.1 (retheme)", "Sixteen colours, in the manner of Program Manager", pixels.VGA,
        "windows31.txt", credits=(OURS, FILE_MANAGER, LINES)),
    "Windows 95": chicago95.build,
    **{f"CDE {name.capitalize()}": functools.partial(cde.build, f"cde_{name}")
       for name in ("solaris", "broica", "savannah", "desert", "orchid", "grass")},
}  # fmt: skip
