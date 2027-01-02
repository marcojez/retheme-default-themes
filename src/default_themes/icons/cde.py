"""CDE: its own icons, in the colours of each palette, and those that NsCDE adds for today's programs."""

from __future__ import annotations

import functools
import re
from pathlib import Path

from PIL import Image

from default_themes.colour import BLACK, mix
from default_themes.icons import Files, names, pixels
from default_themes.icons.pixels import Grid
from default_themes.icons.shelf import LICENCES, LINES, OURS, SIZES, Shelf

CREDITS = """Most of the pictures are the original ones of the Common Desktop Environment, in the colours of this palette:
Copyright (c) The Open Group, under the Creative Commons licence Attribution-ShareAlike 3.0
(https://creativecommons.org/licenses/by-sa/3.0/), and so are these versions of them.
https://sourceforge.net/projects/cdesktopenv/

Others are those of NsCDE by Hegel3DReloaded and others, under the GNU General Public License, version 3 (COPYING).
https://github.com/NsCDE/NsCDE"""

#: the letters for sizes in the names of CDE's files
_LETTERS = {16: "t", 32: "m", 48: "l"}
#: what a picture of ours shows -> CDE's own, the first that has the size
_SAME = {
    "folder": "DtdirB", "folder-home": "Dthome", "folder-locked": "Dtdirlk", "trash": "Fptrsh Dttrsh",
    "trash-full": "Fptrsh5 Dttrsh", "computer": "Fpterm Dtterm", "printer": "Fpprnt Dtprint", "document": "Dtablnk",
    "text": "Dtdata", "letter": "Dtmime", "image": "Dtimage", "sound": "Dtaudio", "video": "Dtmpeg", "code": "DtdotC",
    "script": "Dtshell", "web": "SDthtml", "book": "Dtinfbk", "archive": "Dtcmprs", "package": "Dtmagtp",
    "sheet": "Dtsprds", "font": "DtbigM", "program": "Dtexec", "key": "Dtkey", "unknown": "Dtdeflt", "mail": "DtMmsg",
    "calendar": "DtCM", "files": "Dthome", "settings": "Fpstyle Dtstyle", "terminal": "Fpterm Dtterm",
    "editor": "Fppenpd Dtpenpd", "calculator": "Dtcalc", "viewer": "Dtimage", "reader": "Dtmanvw", "browser": "SDtwebbr",
    "software": "Dtapps", "monitor": "Dtload", "help": "Fphelp Dthelp", "clock": "Dtclock", "music": "Dtaudio",
    "player": "Dtmpeg", "find": "Dtsrchnext", "paint": "Dtpaint", "lock": "Dtkey", "studio": "DtBldr",
    "browser-pointer": "SDturlweb", "office": "DtOffice",
}  # fmt: skip
#: names that have their own
_NAMED = {
    "internet-mail": "DtMail", "kmail": "DtMail", "org.kde.kmail2": "DtMail", "mail-client": "DtMail",
    "applications-accessories": "Dtadskt", "applications-utilities": "Dtautil", "applications-development": "DtBldr",
    "applications-education": "DtEducation", "applications-science": "DtEducation", "applications-games": "DtGamesCards",
    "applications-graphics": "DtGraphics", "applications-internet": "SDtwebbr", "applications-network": "SDtwebbr",
    "applications-multimedia": "Dtapplications-multimedia", "applications-office": "DtOffice",
    "applications-system": "DtSystem", "applications-engineering": "DtSystem", "applications-other": "Dtapps",
    "text-x-c++src": "DtC++", "text-x-c++hdr": "DtC++", "text-x-csrc": "DtdotC", "text-x-chdr": "DtdotH",
    "text-x-readme": "DtRdMe", "text-x-troff": "Dtmanpg", "application-x-troff-man": "Dtmanpg",
    "application-postscript": "Dtps", "application-x-core": "Dtcore", "application-x-sharedlib": "Dtbin",
    "application-x-object": "Dtbin", "application-octet-stream": "Dtbin", "image-gif": "Dtgif", "image-jpeg": "Dtjpegi",
    "image-tiff": "Dttif", "message-partial": "DtMdl", "application-x-tar": "Dtshar",
}  # fmt: skip
#: messages look better in one hand, and what NsCDE has for the others are logos
_OURS = {"error", "warning", "information", "question", "slides", "database", "drawing", "equation", "browser-window"}


def build(theme: str) -> Files:
    from default_themes import extras
    from default_themes.draw.skins_bevel import edges
    from default_themes.theme import themes

    t = themes()[theme]
    originals, added = extras.cde(), extras.nscde()
    light, dark = edges(t.bg)
    panel = {"background": t.bg, "topshadowcolor": light, "bottomshadowcolor": dark, "foreground": t.text,
             "selectcolor": mix(t.bg, BLACK, 0.17)}  # fmt: skip

    @functools.cache
    def original(name: str, size: int) -> Grid | None:
        file = originals / f"{name}.{_LETTERS.get(size)}.pm"
        return _xpm(file, panel) if file.is_file() else None

    def named(names_: str, size: int) -> bytes | None:
        """Of this size, or the next smaller one made larger, or with space around it."""
        base, pad = SIZES[size]
        for name in names_.split():
            if grid := original(name, size):
                return pixels.svg(grid)
        for name in names_.split():
            if grid := original(name, 16 if base == pixels.MIDDLE else base):
                return pixels.svg(pixels.larger_grid(grid) if base == pixels.MIDDLE else grid, pad)
        return None

    shelf = Shelf()
    for size in SIZES:
        for kind, shown in names.shown().items():
            for name in (n for group in shown.values() for n in group if n in _NAMED):
                if content := named(_NAMED[name], size):
                    shelf.put(size, kind, name, content)
    _add(shelf, added, own=set(_SAME) | _OURS)
    for size in SIZES:  # the menu's button
        for name in ("start-here", "start-here-kde", "start-here-kde-plasma"):
            for end in ("", "-symbolic"):
                if content := named("Dtapps", size):
                    shelf.put(size, "places", name + end, content)

    ours = pixels.pictures("pixels.txt")

    def draw(name: str, size: int) -> bytes | None:
        if content := named(_SAME.get(name, ""), size):
            return content
        base, pad = SIZES[size]
        if middle := base == pixels.MIDDLE:
            base = 16

        def file(grid: Grid) -> bytes:
            return pixels.svg(pixels.larger_grid(grid) if middle else grid, pad)

        opened = added / f"{base}x{base}/status/folder-open.png"
        if name == "folder-open" and opened.is_file():
            return file(pixels.of_image(Image.open(opened)))
        grid = pixels.painted(ours[name, base], pixels.VGA)
        plain = original("DtdirB", base)
        if (name.startswith("folder-") or name == "desktop") and plain:  # a sign of ours on their folder
            grid = pixels.larger_grid(plain) if middle else [list(row) for row in plain]
            sign = "folder-desktop" if name == "desktop" else name
            there = (pixels.best(grid, sign) if base == 16
                     else pixels.settled(grid, {(x, y + 1): c for (x, y), c in pixels.sign(sign, base).items()}))  # fmt: skip
            for (x, y), character in there.items():
                grid[y][x] = pixels.VGA[character]
            return pixels.svg(grid, pad)
        return file(grid)

    shelf.fill(draw)
    shelf.enlarge(32, 64)
    shelf.same(64, 96, 128, 256)
    shelf.lines()
    title = f"{t.name.removesuffix('-inspired')} (retheme)"
    return shelf.finish(title, "The icons of the Common Desktop Environment", (CREDITS, OURS, LINES), (*LICENCES, "COPYING"))


def _add(shelf: Shelf, top: Path, own: set[str]) -> None:
    """NsCDE's, except where CDE has the thing itself (``own``, by our pictures), or for what we do not know."""
    wanted: dict[str, set[str]] = {}
    for kind, shown in names.shown().items():
        wanted[kind] = {n for picture, group in shown.items() if picture not in own or picture in ("code", "script")
                        for n in group}  # fmt: skip
    kinds = {"actions": None, "status": None, "emblems": None, "places": "places", "devices": "devices",
             "mimetypes": "mimetypes", "apps": "apps", "categories": "categories"}  # fmt: skip
    ours = {n for table in names.shown().values() for picture in own if picture in table for n in table[picture]}
    for size in SIZES:
        documents = (top / f"{size}x{size}/mimetypes").glob("*office*.png"), (top / f"{size}x{size}/mimetypes").glob("*oasis*.png")
        logos = {file.read_bytes() for files in documents for file in files if file.is_file() and not file.name.startswith("x-")}
        for kind, table in kinds.items():
            first: dict[bytes, str] = {}
            for file in sorted((top / f"{size}x{size}" / kind).glob("*.png")):
                name = file.stem
                if name in ours if table is None else name not in wanted[table]:
                    continue
                if not file.is_file() or name.startswith(("gnome-", "gtk-", "stock_")):
                    continue
                if name.startswith("folder") and name != "folder-open":  # ours go with CDE's own folder
                    continue
                content = file.read_bytes()
                if content in logos:  # OpenOffice's gulls are on them
                    continue
                if content in first:
                    shelf.link(size, kind, name, kind, first[content])
                elif Image.open(file).size == (size, size):
                    first[content] = name
                    shelf.put(size, kind, name, content, ".png")


_ROWS = re.compile(r'^"(.*?)"', re.M)
_PLACE = re.compile(r"\bs\s+(\w+)")
_COLOUR = re.compile(r"\bc\s+(#\w+|\w+)")


def _xpm(file: Path, panel: dict[str, str]) -> Grid:
    """A picture of CDE's. Some of its colours are those of the panels around it."""
    rows = _ROWS.findall(file.read_text(encoding="latin-1"))
    width, height, colours, letters = map(int, rows[0].split()[:4])
    paint: dict[str, str | None] = {}
    for row in rows[1 : colours + 1]:
        rest = row[letters:]
        place, named = _PLACE.search(rest), _COLOUR.findall(rest)
        value = named[-1].lower() if named else "none"  # one file has a stray "c" before
        if place and place[1].lower() in panel:
            value = panel[place[1].lower()]
        elif value.startswith("#"):
            part = (len(value) - 1) // 3
            value = "#" + "".join(value[1 + part * i :][:2] for i in range(3))
        paint[row[:letters]] = None if value == "none" else _named(value)
    size = max(width, height)
    lines = [[paint[row[x * letters : (x + 1) * letters]] for x in range(width)] for row in rows[colours + 1 :][:height]]
    left, above = (size - width) // 2, (size - height) // 2
    empty: list[str | None] = [None] * size
    middle = [[None] * left + line + [None] * (size - width - left) for line in lines]
    return [empty] * above + middle + [empty] * (size - height - above)


def _named(colour: str) -> str:
    from PIL import ImageColor

    return colour if colour.startswith("#") else "#%02x%02x%02x" % ImageColor.getrgb(colour)[:3]
