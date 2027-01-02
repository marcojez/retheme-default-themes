"""Sets made of lines: glowing ones, and dark ones on the coloured blocks of a console."""

from __future__ import annotations

import functools
import math
import re
from collections.abc import Callable, Mapping

from default_themes import icons
from default_themes.colour import contrast, mix
from default_themes.icons import Files, names, pixels
from default_themes.icons.shelf import BREEZE, LICENCES, LINES, OURS, Shelf

#: sizes with a drawing of their own: how much space is around 16, 20 or 32 pixels, or None if it is enlarged
_SIZES: dict[int, int | None] = {16: 0, 22: 1, 24: 2, 32: 0, 48: None, 64: None}
#: these have drawings of 20 pixels, on 40 by 40
_MIDDLE = (22, 24)
_REFERENCE = re.compile(r"@\w+")
_DEVICES = set("""desktop trash trash-full network computer laptop display disk removable usb optical floppy card phone
scanner printer keyboard mouse game speaker headphones microphone camera battery wireless""".split())


@functools.cache
def _lines() -> dict[str, str]:
    rows = (line.partition(" ") for line in icons.data("lines.txt").splitlines() if line and line[0] != "#")
    return {name: path for name, _, path in rows}


#: signs whose middle is at 17
_ASIDE = ("@down", "@people", "@globe", "@star", "@clock")


def dots(name: str, size: int, middle: float, *, lines: bool = False) -> str:
    """The sign on a small folder, dot by dot: one drawn with lines for 32 would be a blot. 32 or 40 units for it.
    ``middle``: of the folder's front, in pixels from the top; ``lines``: in a set that has no areas."""
    wide = 20 if size in _MIDDLE else 16
    rows = pixels.signs(lines=lines)[name, 20 if size in _MIDDLE else 14]
    left, top = (wide - len(rows[0])) // 2, math.ceil(middle - len(rows) / 2)
    return "".join(f"M{2 * (x + left)} {2 * (y + top)}h2v2h-2z" for y, row in enumerate(rows) for x, dot in enumerate(row) if dot == "#")


def path(name: str, without: str = "", size: int = 16) -> str:
    """The lines of a picture, perhaps without its folder or page. ``size``: signs are in the middle from 32 on."""
    if size >= 32 and _lines()[name].endswith(_ASIDE):
        kind, sign = _lines()[name].split()
        moved = re.sub(r"M(\d+)", lambda m: f"M{int(m[1]) - 1}", path(f"{sign}"))
        return moved if kind == without else f"{path(kind)} {moved}"

    def whole(text: str) -> str:
        return _REFERENCE.sub(lambda m: "" if m[0] == without else whole(_lines()[m[0]]), text).strip()

    return whole(_lines()[name])


#: signs that are areas where a folder is one, as the small ones are: what is filled, what is a line, and lines left out
_AREAS = {
    "@home": ("M11 19l5-4 5 4h-2v4h-6v-4z", "", "M16 23v-2"),
    "@star": ("M16 14.500l1.500 3.200 3.500.4-2.600 2.300.7 3.400-3.100-1.700-3.100 1.700.7-3.400-2.600-2.300 3.500-.4z", "", ""),
    "@people": ("M14 16a2 2 0 1 0 4 0a2 2 0 1 0-4 0zM12 23a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2z", "", ""),
    "@padlock": ("M11 18h10v5h-10z", "M13 18v-3h6v3", "M16 20v1"),
    "@pad": ("M9 15h14v8h-14z", "", "M11 19h4M13 17v4M19 19h2"),
}


def _marked(name: str, size: int, middle: float, ink: str, ground: str, width: float = 2, ends: str = "round") -> str:
    """The sign on a large folder that is an area of the colour ``ground``."""
    own = _lines()[name].split()[1:]
    area, line, out = _AREAS.get(own[0], ("", path(name, "@folder", size), "")) if own else ("", "", "")
    return "".join(
        f'<path d="{enlarged(d, size, middle)}" fill="{fill}" stroke="{paint}" stroke-width="{width:g}" stroke-linecap="{ends}" '
        f'stroke-linejoin="{"round" if ends == "round" else "miter"}"/>'
        for d, fill, paint in ((area, ink, ink), (line, "none", ink), (out, "none", ground)) if d)  # fmt: skip


def fitted(d: str, size: int, times: float = 1.25, *, lines: bool = True) -> str:
    """A path drawn on 32 by 32 for 16 pixels, or for 20 on 40 by 40, this many times as large around the middle. Its points
    move to the middle of pixels (``lines``), or to where they meet, so that it stays sharp."""
    old, new = 16, 20 if size in _MIDDLE else 16
    times = times if size in _MIDDLE else times / 1.25

    def moved(at: float, _: int) -> float:
        there = new + (at - old) * times
        if at % 2 == (1 if lines else at % 2):
            return 2 * round((there - lines) / 2 + (1e-6 if at < old else -1e-6)) + lines
        return round(there * 2) / 2

    return _redrawn(d, moved, lambda at, _: new + (at - old) * times, times)


def enlarged(d: str, size: int, middle: float) -> str:
    """A sign for a page on a folder, whose front is larger. Its points are on whole pixels. ``middle``: of the front."""
    times, step = (1.25, 32 / size) if size > 32 else (1.2, 1)

    def free(at: float, axis: int) -> float:
        return (16, middle)[axis] + (at - (16, 19)[axis]) * times

    return _redrawn(d, lambda at, axis: round(free(at, axis) / step) * step, free, times) if d else ""


def _redrawn(d: str, moved: Callable[[float, int], float], free: Callable[[float, int], float], times: float) -> str:
    """A path with its points elsewhere. ``moved`` and ``free``: where a point and one that only bends a line go, from a
    number and its axis, 0 for across."""
    out, x, y, begun = [], 0.0, 0.0, (0.0, 0.0)
    for command, text in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
        n = [float(part) for part in re.findall(r"-?(?:\d+\.?\d*|\.\d+)", text)]
        own = command.islower()
        if command in "zZ":
            out.append("z")
            x, y = begun
            continue
        for at in range(0, len(n), step := {"h": 1, "v": 1, "a": 7, "c": 6, "q": 4, "s": 4}.get(command.lower(), 2)):
            part, (left, top) = n[at : at + step], (x, y) if own else (0.0, 0.0)
            kind = command.lower()
            if kind == "h":
                end = (part[0] + left, y)
            elif kind == "v":
                end = (x, part[0] + top)
            else:
                end = (part[-2] + left, part[-1] + top)
            to, here = (moved(end[0], 0), moved(end[1], 1)), (moved(x, 0), moved(y, 1))
            if kind == "m":
                out.append(f"{'M' if not at else 'L'}{to[0]:g} {to[1]:g}")
                begun = begun if at else end
            elif kind == "a":
                long = math.dist((x, y), end)
                radius = part[0] * times if long < 1.99 * part[0] else math.dist(here, to) / 2
                out.append(f"A{radius:g} {radius:g} 0 {part[3]:g} {part[4]:g} {to[0]:g} {to[1]:g}")
            elif kind in "cqs":
                middle = " ".join(f"{free(value + (top if i % 2 else left), i % 2):g}" for i, value in enumerate(part[:-2]))
                out.append(f"{command.upper()}{middle} {to[0]:g} {to[1]:g}")
            else:
                out.append(f"L{to[0]:g} {to[1]:g}")
            x, y = end
    return "".join(out)


def _file(size: int, body: str, *, thin: bool = False) -> bytes:
    """Drawn on 32 by 32, or 40 by 40 for 20 pixels. Lines at odd numbers are in the middle of a pixel there and at 16.
    ``thin``: at 32, lines of one pixel are moved there."""
    pad = _SIZES[size]
    scale = 1 if pad is None or size == 32 else 0.5
    whole = 32 / scale if pad is None else size / scale
    start = 0 if pad is None else -pad / scale
    moved = f'<g transform="translate(-.5 -.5)">{body}</g>' if thin and size == 32 else body
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
            f'viewBox="{start:g} {start:g} {whole:g} {whole:g}">{moved}</svg>\n').encode()  # fmt: skip


def _set(draw: Callable[[str, int], str], title: str, comment: str, dark: bool = True, *, thin: bool = False,
         places: Mapping[str, str] | None = None) -> Files:  # fmt: skip
    """``places``: for places, this picture in place of that one."""
    from default_themes import extras

    shelf = Shelf()
    for size in _SIZES:
        for picture, other in (places or {}).items():
            first, *more = names.shown()["places"][picture]
            shelf.put(size, "places", first, _file(size, draw(other, size), thin=thin))
            for name in more:
                shelf.link(size, "places", name, "places", first)
    shelf.fill(lambda name, size: _file(size, draw(name, size), thin=thin), _SIZES)
    for size in _SIZES:
        shelf.link(size, "actions", "folder-open-recent", "places", "folder-recent")
    shelf.exact(extras.breeze())
    shelf.same(64, 96, 128, 256)
    return shelf.finish(title, comment, (OURS, BREEZE), LICENCES, dark=dark)


def glowing(colour: str, alarm: str, name: str = "Grid", things: str = "", pages: str = "", devices: str = "") -> Files:
    """``things``: for what is neither a folder nor a page, where that has another colour; ``pages`` and ``devices`` too."""
    title = name

    def draw(name: str, size: int) -> str:
        width = 2 if size < 32 else 1
        halo = ((5, 0.12), (3, 0.25)) if size >= 32 else ((2, 0.2),)
        folder, signed = _lines()[name].startswith("@folder"), _lines()[name].startswith("@folder @")
        if folder and size < 32:
            drawn = _OUTLINE[size]
        elif signed:
            drawn = _lines()["@folder"] + enlarged(path(name, "@folder", size), size, 18)
        else:
            drawn = fitted(path(name), size) if size in _MIDDLE else path(name, size=size)
        lines = "".join(f'<path d="{drawn}" stroke-width="{width * times:g}"{more}/>' for times, more in
                        (*((t, f' stroke-opacity="{o}"') for t, o in halo), (1, "")))  # fmt: skip
        files = not things or name == "folder-open" or _lines()[name].startswith(("@folder", "@page"))
        paint = alarm if name in ("error", "warning") else colour if files else things
        if pages and _lines()[name].startswith("@page"):
            paint = pages
        elif devices and name in _DEVICES:
            paint = devices
        sign = f'<path d="{dots(name, size, _WHOLE[size][1], lines=True)}" fill="{paint}"/>' if signed and size < 32 else ""
        return f'<g fill="none" stroke="{paint}" stroke-linecap="round" stroke-linejoin="round">{lines}</g>{sign}'

    return _set(draw, f"{title} (retheme)", "Glowing lines", thin=True)




def _inside(size: int) -> str:
    """Small signs are always those for 16 pixels. Tiles of 16 have them, too: they are easier to read than lines alone."""
    return ' transform="translate(4 4)"' if size in _MIDDLE else ""


#: a block with a round end, and those for folders and files
_SQUARE = "M5 1h26v30h-26a4 4 0 0 1-4-4v-22a4 4 0 0 1 4-4z"
_BLOCK = "M12 2h19v28h-19a11 11 0 0 1-11-11v-6a11 11 0 0 1 11-11z"
_FOLDER = "M1 29v-17a8 8 0 0 1 8-8h5a4 4 0 0 1 4 4h13v21z"
_FOLDER_SMALL = {16: "M0 30v-18a8 8 0 0 1 8-8h6a4 4 0 0 1 4 4h14v22z",
                 **dict.fromkeys(_MIDDLE, "M0 36v-22a10 10 0 0 1 10-10h7a4 4 0 0 1 4 4h19v28z")}  # fmt: skip
_PAGE = "M5 1h14a8 8 0 0 1 8 8v22h-22z"


def console(folder: str, page: str, device: str, program: str, alarm: str, ink: str) -> Files:
    def draw(name: str, size: int) -> str:
        lines = _lines()[name]
        is_folder, is_page = lines.startswith("@folder") or name == "folder-open", lines.startswith("@page")
        paint = (folder if is_folder else page if is_page else device if name in _DEVICES
                 else alarm if name in ("error", "warning") else program)  # fmt: skip
        if size < 32:
            if lines.startswith("@folder"):
                sign = f'<path d="{dots(name, size, _WHOLE[size][1])}" fill="{ink}"/>' if "@folder @" in lines else ""
                return f'<path d="{_FOLDER_SMALL[size]}" fill="{paint}"/>{sign}'
            if is_folder or is_page:
                sign = "M5 23h22" if name == "folder-open" else path(name, "@page")
                return (f'<path d="{_FOLDER_SMALL[size] if is_folder else fitted(_PAGE, size, lines=False)}" fill="{paint}"/>'
                        f'<path d="{fitted(sign, size)}" fill="none" stroke="{ink}" stroke-width="2"/>')  # fmt: skip
            return (f'<path d="{fitted(_BLOCK if size in _MIDDLE else _SQUARE, size, 4 / 3, lines=False)}" fill="{paint}"/>'
                    f'<path d="{path(name)}" fill="none" stroke="{ink}" stroke-width="2"{_inside(size)}/>')  # fmt: skip
        if is_folder or is_page:
            sign = "M5 23h22" if name == "folder-open" else path(name, "@page", size)
            mark = (_marked(name, size, 18, ink, paint, ends="butt") if lines.startswith("@folder")
                    else f'<path d="{sign}" fill="none" stroke="{ink}" stroke-width="2"/>' if sign else "")  # fmt: skip
            return f'<path d="{_FOLDER if is_folder else _PAGE}" fill="{paint}"/>{mark}'
        return (f'<path d="{_BLOCK}" fill="{paint}"/><path d="{path(name)}" fill="none" stroke="{ink}" '
                'stroke-width="2.6" transform="translate(5.5 5) scale(.7)"/>')  # fmt: skip

    return _set(draw, "Starship console (retheme)", "Dark signs on pastel blocks")


#: a folder's back and front, a page and its corner, and the tile that other things are on. **KDE puts previews of what is in
#: a folder on its picture**, from 1/13 to 12/13 of the width and 30 to 83 % of the height, turned by up to 8 degrees: with all
#: corners, 1.6 to 30.4 and 8 to 28.3 of 32. That has to be the front: they are not to cover the tab
_BACK = "M1 4.500a2.500 2.500 0 0 1 2.500-2.500h7.500l3 3h14.500a2.500 2.500 0 0 1 2.500 2.500v8.500h-30z"
_FRONT = "M1 8h30v18.500a2.500 2.500 0 0 1-2.500 2.500h-25a2.500 2.500 0 0 1-2.500-2.500z"
_OPEN_BACK = "M1 4.500a2.500 2.500 0 0 1 2.500-2.500h7.500l3 3h11.500a2.500 2.500 0 0 1 2.500 2.500v21.500h-24.500a2.500 2.500 0 0 1-2.500-2.500z"
_OPEN = "M8 11h22a1 1 0 0 1 1 1.300l-4 15a2.400 2.400 0 0 1-2.300 1.700h-21.700a2 2 0 0 1-2-2.500l4-14a2.300 2.300 0 0 1 3-1.500z"
#: the same for 16 and 20 pixels, as large as the tiles: back, front and where its middle is, in pixels from the top
_SMALL: dict[int, tuple[str, str, float]] = {
    16: ("M0 7a3 3 0 0 1 3-3h8l4 4h14a3 3 0 0 1 3 3v9h-32z", "M0 10h32v17a3 3 0 0 1-3 3h-26a3 3 0 0 1-3-3z", 10),
    **dict.fromkeys(_MIDDLE, ("M0 7a3 3 0 0 1 3-3h11l4 4h19a3 3 0 0 1 3 3v9h-40z",
                              "M0 12h40v21a3 3 0 0 1-3 3h-34a3 3 0 0 1-3-3z", 12)),
}  # fmt: skip
#: one with a line around it, which leaves no room for a front of its own
_WHOLE: dict[int, tuple[str, float]] = {
    16: ("M1 7a2 2 0 0 1 2-2h7l4 4h15a2 2 0 0 1 2 2v18a2 2 0 0 1-2 2h-26a2 2 0 0 1-2-2z", 10),
    **dict.fromkeys(_MIDDLE, ("M1 7a2 2 0 0 1 2-2h10l4 4h20a2 2 0 0 1 2 2v22a2 2 0 0 1-2 2h-34a2 2 0 0 1-2-2z", 11)),
}
_OUTLINE = {16: "M1 31v-26h9l4 4h17v22z", **dict.fromkeys(_MIDDLE, "M1 35v-30h12l4 4h22v26z")}
_SHEET = "M7 2h12l7 7v19a2 2 0 0 1-2 2h-17a2 2 0 0 1-2-2v-24a2 2 0 0 1 2-2z"
_CORNER = "M19 2l7 7h-6a1 1 0 0 1-1-1z"
_TILE = "M7 1h18a6 6 0 0 1 6 6v18a6 6 0 0 1-6 6h-18a6 6 0 0 1-6-6v-18a6 6 0 0 1 6-6z"
#: colour -> what has it; everything else is grey
_KINDS = {
    "red": "slides video error calendar player pad game trash-full",
    "orange": "archive package book reader software key browser-pointer equation",
    "yellow": "lock find warning contact user files", "green": "sheet calculator monitor battery usage browser-window",
    "aqua": "code script settings disk removable usb optical floppy card database office",
    "purple": "sound music image viewer paint drawing",
    "blue": "desktop network computer laptop display browser web mail help information question chat wireless editor studio",
}  # fmt: skip
_COLOUR_OF = {name: colour for colour, names in _KINDS.items() for name in names.split()}


def _seen(paint: str, page: str, ink: str) -> str:
    """The colour, or as much of ``ink`` in it as it needs to be seen on the page: 3 to 1."""
    mixed = (mix(paint, ink, step / 20) for step in range(21))
    return next((colour for colour in mixed if contrast(colour, page) >= 3), ink)


def tiles(title: str, comment: str, tile: dict[str, str], line: dict[str, str], *, folder: tuple[str, str], page: tuple[str, str],
          ink: str, light: str, dark: bool, edge: str = "", width: float = 2) -> Files:  # fmt: skip
    """Folders and pages in plain colours, and light signs on coloured tiles. ``tile`` and ``line`` have the same names:
    ``line`` is for signs on paper. ``folder``: back and front; ``page``: paper and corner.

    ``edge``: for high contrast. A line around all shapes, so that they are seen on any row. ``width``: of that line."""

    def bold(name: str, size: int) -> str:
        text, line = _lines()[name], f'stroke="{edge}" stroke-width="{width:g}" stroke-linejoin="round"'

        def sign(what: str, paint: str, more: str = "") -> str:
            return (f'<path d="{what}" fill="none" stroke="{paint}" stroke-width="{2.6 if more else 2:g}" stroke-linecap="round" '
                    f'stroke-linejoin="round"{more}/>') if what else ""  # fmt: skip

        middle = size in _MIDDLE

        def at(d: str, times: float = 1.25) -> str:
            return fitted(d, size, times) if middle and d else d

        if middle:
            line = f'stroke="{edge}" stroke-width="2" stroke-linejoin="round"'
        if name == "folder-open":
            return f'<path d="{at(_OPEN_BACK)}" fill="{folder[0]}" {line}/><path d="{at(_OPEN)}" fill="{folder[1]}" {line}/>'
        if text.startswith("@folder"):
            if size < 32:
                shape, half = _WHOLE[size]
                drawn = f'<path d="{shape}" fill="{folder[1]}" {line}/>'
                return drawn + (f'<path d="{dots(name, size, half)}" fill="{ink}"/>' if name != "folder" else "")
            return (f'<path d="{_BACK}" fill="{folder[0]}" {line}/><path d="{_FRONT}" fill="{folder[1]}" {line}/>'
                    + _marked(name, size, 18.5, ink, folder[1]))  # fmt: skip
        if text.startswith("@page"):
            ground = "".join(f'<path d="{at(d)}" fill="{fill}" {line}/>' for d, fill in ((_SHEET, page[0]), (_CORNER, page[1])))
            return ground + sign(at(path(name, "@page", size)), ink)
        if middle:
            return (f'<path d="{at(_TILE, 19 / 15)}" fill="{tile[_COLOUR_OF.get(name, "grey")]}" {line}/>'
                    + sign(path(name), light, _inside(size)).replace('"2.6"', '"2"'))  # fmt: skip
        if size == 16:  # no line around it: there would be nothing between that and the sign
            return (f'<path d="{fitted(_TILE, size, 4 / 3, lines=False)}" fill="{tile[_COLOUR_OF.get(name, "grey")]}"/>'
                    + sign(path(name), light))  # fmt: skip
        return (f'<path d="{_TILE}" fill="{tile[_COLOUR_OF.get(name, "grey")]}" {line}/>'
                + sign(path(name), light, ' transform="translate(5.5 5) scale(.7)"'))  # fmt: skip

    # places that are folders look like folders: a tile's sign is light, a folder's dark
    places = {"desktop": "folder-desktop", "network": "folder-network"}
    if edge:
        return _set(bold, title, comment, dark, places=places)

    def draw(name: str, size: int) -> str:
        text, colour = _lines()[name], _COLOUR_OF.get(name, "grey")

        def sign(what: str, paint: str, width: float = 2, more: str = "") -> str:
            return (f'<path d="{what}" fill="none" stroke="{paint}" stroke-width="{width:g}" stroke-linecap="round" '
                    f'stroke-linejoin="round"{more}/>') if what else ""  # fmt: skip

        middle = size in _MIDDLE

        def at(d: str, times: float = 1.375) -> str:
            return fitted(d, size, times, lines=False) if middle else d

        def on(what: str) -> str:
            return fitted(path(name, what, size), size) if middle else path(name, what, size)

        if name == "folder-open":
            return f'<path d="{at(_OPEN_BACK, 4 / 3)}" fill="{folder[0]}"/><path d="{at(_OPEN, 4 / 3)}" fill="{folder[1]}"/>'
        if text.startswith("@folder"):
            back, front, half = _SMALL.get(size, (_BACK, _FRONT, 18.5))
            ground = f'<path d="{back}" fill="{folder[0]}"/><path d="{front}" fill="{folder[1]}"/>'
            if size < 32 and name != "folder":
                return f'{ground}<path d="{dots(name, size, half)}" fill="{ink}"/>'
            return ground + _marked(name, size, half, ink, folder[1], 2 if size == 32 else 2.4)
        if text.startswith("@page"):
            return (f'<path d="{at(_SHEET, 1.25)}" fill="{page[0]}"/><path d="{at(_CORNER, 1.25)}" fill="{page[1]}"/>'
                    + sign(on("@page"), _seen((tile if dark else line)[colour], page[0], ink)))  # fmt: skip
        ground, lit = (ink, line["green"] if dark else light) if name == "terminal" else (tile[colour], light)
        if size < 32:
            return f'<path d="{fitted(_TILE, size, 4 / 3, lines=False)}" fill="{ground}"/>' + sign(path(name), lit, 2, _inside(size))
        return (f'<path d="{_TILE}" fill="{ground}"/>'
                + sign(path(name), lit, 2.6, ' transform="translate(5.5 5) scale(.7)"'))  # fmt: skip

    return _set(draw, title, comment, dark, places=places)


#: the Star's folder and page, 64 pixels large with lines of three; and the square that programs are on
_STAR_FOLDER, _STAR_FRONT = "M1 30.500v-20.500q0-2 2-2h3l3-4h7.500l3 4h9.500q2 0 2 2v20.500z", "M1.500 13.500q0-1.500 1.500-1.500h26q1.500 0 1.500 1.500"
_STAR_PAGE, _STAR_FOLD = "M4 1h16.500l7.500 7.500v22h-24z", "M20.500 1.500v7h7"
_STAR_SQUARE = "M1 1h30v30h-30z"
_STAR_TILE = "M3 1h26q2 0 2 2v26q0 2-2 2h-26q-2 0-2-2v-26q0-2 2-2z"


def _outlined(name: str, folder: tuple[str, str] = ("#fff", "#000"), page: tuple[str, str] = ("#fff", "#000"),
              other: tuple[str, str] = ("#fff", "#000"), ink: str = "#000", width: float = 1.5) -> str:  # fmt: skip
    """Thick lines around plain areas, and thin ones in them. ``folder``, ``page``, ``other``: area and line."""
    text = _lines()[name]
    fill, edge = folder if "folder" in name else page if text.startswith("@page") else other

    def line(what: str, width: float, fill: str = "none", more: str = "", edge: str = edge) -> str:
        return (f'<path d="{what}" fill="{fill}" stroke="{edge}" stroke-width="{width:g}" stroke-linejoin="round" '
                f'stroke-linecap="round"{more}/>') if what else ""  # fmt: skip

    if name == "folder-open":
        return line(_STAR_FOLDER, width, fill) + line("M1 30.500l4-14h26l-3 14z", width, fill)
    if text.startswith("@folder"):
        return line(_STAR_FOLDER, width, fill) + line(_STAR_FRONT, 1) + line(
            path(name, "@folder", 32), 1, more=' transform="translate(0 2)"', edge=ink)  # fmt: skip
    if text.startswith("@page"):
        return line(_STAR_PAGE, width, fill) + line(_STAR_FOLD, 1) + line(
            path(name, "@page", 32), 1, more=' transform="translate(0 1)"', edge=ink)  # fmt: skip
    if name in _DEVICES:
        return line(path(name), width, fill)
    return line(_STAR_TILE, width, fill) + line(path(name), 1.4, more=' transform="translate(4.500 4.500) scale(.72)"', edge=ink)


def star(title: str, comment: str) -> Files:
    """Small ones are made of pixels: on a button, a tile would be one frame in another. The large ones are drawn for 64."""
    small = pixels.pictures("pixels.txt")

    def draw(name: str, size: int) -> bytes:
        if size < 32:
            drawn = small["folder" if (signed := _lines().get(name, "").startswith("@folder @")) else name, 16]
            if size in _MIDDLE:
                drawn = small.get((name, pixels.MIDDLE)) or pixels.larger(drawn)
            if signed:
                drawn = pixels.onto(drawn, pixels.best(drawn, name))
            return pixels.svg(pixels.painted(drawn, pixels.INK), _SIZES[size] or 0)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 32 32">'
                f'{_outlined(name)}</svg>\n').encode()  # fmt: skip

    shelf = Shelf()
    shelf.fill(draw, _SIZES)
    shelf.lines()
    shelf.same(64, 96, 128, 256)
    return shelf.finish(title, comment, (OURS, LINES), LICENCES)
