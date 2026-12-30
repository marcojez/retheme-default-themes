"""NeXTSTEP's large icons: 48 by 48 in four greys, as on its first screens, which had no others.

KDE's Oxygen icons, with their shading made of every other pixel. Folders and the bin are ours, in
``data/icons/nextstep.txt``, with small Oxygen icons in front of the special ones.
"""

from __future__ import annotations

import functools
from pathlib import Path

from default_themes.icons import pixels
from default_themes.icons.pixels import Grid, Look, Picture
from default_themes.icons.windows import OXYGEN

SIZE, _SMALL = 48, 22
GREYS = ("#000000", "#555555", "#aaaaaa", "#ffffff")
_CHARACTERS = "#=-o"
#: what is behind
_BACK = 170
CREDITS = """The pictures of 48 by 48 pixels are KDE's Oxygen icons, made into four greys for retheme: Copyright (C) 2007
Nuno Pinheiro, David Vignoni, David Miller, Johann Ollivier Lapeyre, Kenneth Wimer, Riccardo Iaconelli and others, under
the GNU Lesser General Public License, version 3 or later (COPYING-Oxygen, COPYING.LIB).
https://github.com/KDE/oxygen-icons"""
_ALSO = {
    "computer": "devices/computer", "disk": "devices/drive-harddisk", "removable": "devices/drive-removable-media",
    "usb": "devices/drive-removable-media-usb-pendrive", "desktop": "devices/video-display", "document": "mimetypes/x-office-document", "studio": "categories/applications-development",
    "contact": "apps/office-address-book", "question": "apps/help-browser",
}  # fmt: skip
#: what is in front of special folders
_SIGNS = {
    "home": "actions/go-home", "music": "mimetypes/audio-x-generic", "pictures": "mimetypes/image-x-generic",
    "videos": "mimetypes/video-x-generic", "downloads": "actions/go-down", "documents": "mimetypes/text-plain",
    "public": "apps/system-users", "templates": "actions/document-new-from-template", "remote": "places/network-workgroup",
    "favorites": "actions/favorite", "locked": "status/object-locked", "recent": "apps/clock",
    "development": "categories/applications-development", "games": "devices/input-gaming", "mail": "mimetypes/message",
    "search": "actions/edit-find", "desktop": "devices/video-display",
}  # fmt: skip


def reduced(file: Path, size: int) -> Picture:
    """The picture in the characters of our own ones. In whole numbers, so that it is the same everywhere."""
    from PIL import Image

    drawn, image = Image.open(file).convert("RGBA"), Image.new("RGBA", (size, size))
    image.paste(drawn, ((size - drawn.width) // 2, (size - drawn.height) // 2))  # a few are not square
    seen, light = [], []
    for y in range(size):
        for x in range(size):
            red, green, blue, opaque = image.getpixel((x, y))
            value = (red * 299 + green * 587 + blue * 114) // 1000
            light.append((value * opaque + _BACK * (255 - opaque)) // 255)
            seen.append(opaque >= 110)
    inside = sorted(value for value, there in zip(light, seen, strict=True) if there)
    low, high = inside[len(inside) // 50], inside[-1 - len(inside) // 50]
    rows = []
    for y in range(size):
        row = ""
        for x in range(size):
            at = y * size + x
            # from the darkest to the lightest, a little steeper, in 1/256 of a grey
            value = (light[at] - low) * 768 // max(high - low, 64)
            value = 384 + (value - 384) * 5 // 4 + (64 if (x + y) % 2 else -64)
            row += _CHARACTERS[max(0, min(3, (value + 128) // 256))] if seen[at] else "."
        rows.append(row)
    return _edged(tuple(rows))


def _edged(picture: Picture) -> Picture:
    """With a shadow of one pixel, or white pages would have no edge on white."""
    size = len(picture)
    return tuple("".join(
        c if c != "." or not (x and y) or picture[y - 1][x - 1] == "." else "=" for x, c in enumerate(row)
    ) for y, row in enumerate(picture)) if size == SIZE else picture  # fmt: skip


@functools.cache
def _oxygen(name: str, size: int) -> Picture | None:
    from default_themes import extras

    file = extras.oxygen_icons() / f"{size}x{size}" / f"{name}.png"
    return reduced(file, size) if file.is_file() else None


_POINTER = """#..........
##.........
#o#........
#oo#.......
#ooo#......
#oooo#.....
#ooooo#....
#oooooo#...
#ooooooo#..
#oooooooo#.
#ooooooooo#
#oooooo####
#ooo#oo#...
#oo#.#oo#..
#o#..#oo#..
##....#oo#.
......#oo#.
.......##..""".split("\n")


def picture(name: str) -> Picture | None:
    own = pixels.pictures("nextstep.txt")
    if (name, SIZE) in own:
        return own[name, SIZE]
    if name == "browser-pointer" and (globe := _oxygen(OXYGEN["browser"], SIZE)):
        return pixels.onto(globe, {(x + 29, y + 27): c for y, row in enumerate(_POINTER) for x, c in enumerate(row) if c != "."})
    kind, _, special = name.partition("-")
    if kind == "folder" and (sign := _oxygen(_SIGNS[special], _SMALL)):
        start = SIZE - _SMALL - 1  # with a line around it
        there = {(x + start, y + start): c for y, row in enumerate(sign) for x, c in enumerate(row) if c != "."}
        return pixels.onto(own["folder", SIZE], there, around="#")
    listed = _ALSO.get(name) or OXYGEN.get(name, "")
    return next((p for end in listed.split() if (p := _oxygen(end, SIZE))), None)


def painted(name: str, look: Look, size: int) -> Grid | None:
    found = picture(name) if size == SIZE else None
    return pixels.painted(found, look) if found else None
