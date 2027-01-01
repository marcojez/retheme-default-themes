"""Sets made of lines: glowing ones, and dark ones on the coloured blocks of a console."""

from __future__ import annotations

import functools
import math
import re
from collections.abc import Callable

from default_themes import icons
from default_themes.colour import contrast, mix
from default_themes.icons import Files, pixels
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


def dots(name: str, size: int) -> str:
    """The sign on a small folder as an area, dot by dot: lines would run into each other. 32 or 40 units for it."""
    sign = pixels.sign(name, 16)
    rows = [y for _, y in sign]
    room, more = (6, 12) if size == 16 else (8, 16), 0 if size == 16 else 2  # the front's rows
    down = (sum(room) + 1 - min(rows) - max(rows)) // 2
    dark = {(x + more, y + down) for (x, y), colour in sign.items() if colour == "#"}
    return "".join(f"M{2 * x} {2 * y}h2v2h-2z" for x, y in sorted(dark))


def path(name: str, without: str = "", size: int = 16) -> str:
    """The lines of a picture, perhaps without its folder or page. ``size``: signs are in the middle from 32 on."""
    if size >= 32 and _lines()[name].endswith(_ASIDE):
        kind, sign = _lines()[name].split()
        moved = re.sub(r"M(\d+)", lambda m: f"M{int(m[1]) - 1}", path(f"{sign}"))
        return moved if kind == without else f"{path(kind)} {moved}"

    def whole(text: str) -> str:
        return _REFERENCE.sub(lambda m: "" if m[0] == without else whole(_lines()[m[0]]), text).strip()

    return whole(_lines()[name])


def fitted(d: str, size: int, times: float = 1.25, *, lines: bool = True) -> str:
    """A path drawn on 32 by 32 for 16 pixels, or for 20 on 40 by 40, this many times as large around the middle. Its points
    move to the middle of pixels (``lines``), or to where they meet, so that it stays sharp."""
    old, new = 16, 20 if size in _MIDDLE else 16
    times = times if size in _MIDDLE else times / 1.25

    def moved(at: float) -> float:
        there = new + (at - old) * times
        if at % 2 == (1 if lines else at % 2):
            return 2 * round((there - lines) / 2 + (1e-6 if at < old else -1e-6)) + lines
        return round(there * 2) / 2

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
            to, here = f"{moved(end[0]):g} {moved(end[1]):g}", (moved(x), moved(y))
            if kind == "m":
                out.append(f"{'M' if not at else 'L'}{to}")
                begun = begun if at else end
            elif kind == "a":
                long = math.dist((x, y), end)
                radius = part[0] * times if long < 1.99 * part[0] else math.dist(here, (moved(end[0]), moved(end[1]))) / 2
                out.append(f"A{radius:g} {radius:g} 0 {part[3]:g} {part[4]:g} {to}")
            elif kind in "cqs":
                middle = " ".join(f"{new + (value + (top if i % 2 else left) - old) * times:g}" for i, value in enumerate(part[:-2]))
                out.append(f"{command.upper()}{middle} {to}")
            else:
                out.append(f"L{to}")
            x, y = end
    return "".join(out)


def _file(size: int, body: str) -> bytes:
    """Drawn on 32 by 32, or 40 by 40 for 20 pixels. Lines at odd numbers are in the middle of a pixel there and at 16, and
    are moved there at 32."""
    pad = _SIZES[size]
    scale = 1 if pad is None or size == 32 else 0.5
    whole = 32 / scale if pad is None else size / scale
    start = 0 if pad is None else -pad / scale
    moved = f'<g transform="translate(-.5 -.5)">{body}</g>' if size == 32 else body
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
            f'viewBox="{start:g} {start:g} {whole:g} {whole:g}">{moved}</svg>\n').encode()  # fmt: skip


def _set(draw: Callable[[str, int], str], title: str, comment: str, dark: bool = True) -> Files:
    from default_themes import extras

    shelf = Shelf()
    shelf.fill(lambda name, size: _file(size, draw(name, size)), _SIZES)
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
        small = size < 32 and _lines()[name].startswith("@folder @")
        whole = _lines()["@folder"] if small else path(name, size=size)
        drawn = fitted(whole, size) if size in _MIDDLE else whole
        lines = "".join(f'<path d="{drawn}" stroke-width="{width * times:g}"{more}/>' for times, more in
                        (*((t, f' stroke-opacity="{o}"') for t, o in halo), (1, "")))  # fmt: skip
        files = not things or name == "folder-open" or _lines()[name].startswith(("@folder", "@page"))
        paint = alarm if name in ("error", "warning") else colour if files else things
        if pages and _lines()[name].startswith("@page"):
            paint = pages
        elif devices and name in _DEVICES:
            paint = devices
        sign = f'<path d="{dots(name, size)}" fill="{paint}"/>' if small else ""
        return f'<g fill="none" stroke="{paint}" stroke-linecap="round" stroke-linejoin="round">{lines}</g>{sign}'

    return _set(draw, f"{title} (retheme)", "Glowing lines")




def _inside(size: int) -> str:
    """Small signs are always those for 16 pixels. Tiles of 16 have them, too: they are easier to read than lines alone."""
    return ' transform="translate(4 4)"' if size in _MIDDLE else ""


#: a block with a round end, and those for folders and files
_SQUARE = "M5 1h26v30h-26a4 4 0 0 1-4-4v-22a4 4 0 0 1 4-4z"
_BLOCK = "M12 2h19v28h-19a11 11 0 0 1-11-11v-6a11 11 0 0 1 11-11z"
_FOLDER = "M1 27v-16a8 8 0 0 1 8-8h5a4 4 0 0 1 4 4h13v20z"
_PAGE = "M5 1h14a8 8 0 0 1 8 8v22h-22z"


def console(folder: str, page: str, device: str, program: str, alarm: str, ink: str) -> Files:
    def draw(name: str, size: int) -> str:
        lines = _lines()[name]
        is_folder, is_page = lines.startswith("@folder") or name == "folder-open", lines.startswith("@page")
        paint = (folder if is_folder else page if is_page else device if name in _DEVICES
                 else alarm if name in ("error", "warning") else program)  # fmt: skip
        if size < 32:
            if lines.startswith("@folder @"):
                return (f'<path d="{fitted(_FOLDER, size, lines=False)}" fill="{paint}"/>'
                        f'<path d="{dots(name, size)}" fill="{ink}"/>')  # fmt: skip
            if is_folder or is_page:
                sign = "M5 23h22" if name == "folder-open" else path(name, "@folder" if is_folder else "@page")
                return (f'<path d="{fitted(_FOLDER if is_folder else _PAGE, size, lines=False)}" fill="{paint}"/>'
                        f'<path d="{fitted(sign, size)}" fill="none" stroke="{ink}" stroke-width="2"/>')  # fmt: skip
            return (f'<path d="{fitted(_BLOCK if size in _MIDDLE else _SQUARE, size, 4 / 3, lines=False)}" fill="{paint}"/>'
                    f'<path d="{path(name)}" fill="none" stroke="{ink}" stroke-width="2"{_inside(size)}/>')  # fmt: skip
        if is_folder or is_page:
            sign = "" if name == "folder-open" else path(name, "@folder" if is_folder else "@page", size)
            mark = f'<path d="{sign}" fill="none" stroke="{ink}" stroke-width="2"/>' if sign else ""
            if name == "folder-open":
                mark = f'<path d="M5 23h22" stroke="{ink}" stroke-width="2"/>'
            return f'<path d="{_FOLDER if is_folder else _PAGE}" fill="{paint}"/>{mark}'
        return (f'<path d="{_BLOCK}" fill="{paint}"/><path d="{path(name)}" fill="none" stroke="{ink}" '
                'stroke-width="2.6" transform="translate(5.5 5) scale(.7)"/>')  # fmt: skip

    return _set(draw, "Starship console (retheme)", "Dark signs on pastel blocks")


#: a folder's back and front, a page and its corner, and the tile that other things are on
_BACK = "M3 8a3 3 0 0 1 3-3h6l3 3h11a3 3 0 0 1 3 3v8h-26z"
_FRONT = "M3 12h26v12a3 3 0 0 1-3 3h-20a3 3 0 0 1-3-3z"
_OPEN = "M8 14h23l-4 11a3 3 0 0 1-3 2h-20a1 1 0 0 1-1-1z"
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
            return f'<path d="{at(_BACK + "v8h-23z")}" fill="{folder[0]}" {line}/><path d="{at(_OPEN)}" fill="{folder[1]}" {line}/>'
        for kind, shapes in (("@folder", ((_BACK, folder[0]), (_FRONT, folder[1]))), ("@page", ((_SHEET, page[0]), (_CORNER, page[1])))):
            if text.startswith(kind):
                ground = "".join(f'<path d="{at(d)}" fill="{fill}" {line}/>' for d, fill in shapes)
                if size < 32 and text.startswith("@folder @"):
                    return f'{ground}<path d="{dots(name, size)}" fill="{ink}"/>'
                return ground + sign(at(path(name, kind, size)), ink)
        if middle:
            return (f'<path d="{at(_TILE, 19 / 15)}" fill="{tile[_COLOUR_OF.get(name, "grey")]}" {line}/>'
                    + sign(path(name), light, _inside(size)).replace('"2.6"', '"2"'))  # fmt: skip
        if size == 16:  # no line around it: there would be nothing between that and the sign
            return (f'<path d="{fitted(_TILE, size, 4 / 3, lines=False)}" fill="{tile[_COLOUR_OF.get(name, "grey")]}"/>'
                    + sign(path(name), light))  # fmt: skip
        return (f'<path d="{_TILE}" fill="{tile[_COLOUR_OF.get(name, "grey")]}" {line}/>'
                + sign(path(name), light, ' transform="translate(5.5 5) scale(.7)"'))  # fmt: skip

    if edge:
        return _set(bold, title, comment, dark)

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
            return f'<path d="{at(_BACK + "v8h-23z")}" fill="{folder[0]}"/><path d="{at(_OPEN)}" fill="{folder[1]}"/>'
        if text.startswith("@folder"):
            ground = f'<path d="{at(_BACK)}" fill="{folder[0]}"/><path d="{at(_FRONT)}" fill="{folder[1]}"/>'
            if size < 32 and name != "folder":
                return f'{ground}<path d="{dots(name, size)}" fill="{ink}"/>'
            return ground + sign(on("@folder"), ink)
        if text.startswith("@page"):
            return (f'<path d="{at(_SHEET, 1.25)}" fill="{page[0]}"/><path d="{at(_CORNER, 1.25)}" fill="{page[1]}"/>'
                    + sign(on("@page"), _seen((tile if dark else line)[colour], page[0], ink)))  # fmt: skip
        ground, lit = (ink, line["green"] if dark else light) if name == "terminal" else (tile[colour], light)
        if size < 32:
            return f'<path d="{fitted(_TILE, size, 4 / 3, lines=False)}" fill="{ground}"/>' + sign(path(name), lit, 2, _inside(size))
        return (f'<path d="{_TILE}" fill="{ground}"/>'
                + sign(path(name), lit, 2.6, ' transform="translate(5.5 5) scale(.7)"'))  # fmt: skip

    return _set(draw, title, comment, dark)


#: the Star's folder and page, 64 pixels large with lines of three; and the square that programs are on
_STAR_FOLDER, _STAR_FRONT = "M1 30.500v-20.500q0-2 2-2h3l3-4h7.500l3 4h9.500q2 0 2 2v20.500z", "M1.500 13.500q0-1.500 1.500-1.500h26q1.500 0 1.500 1.500"
_STAR_PAGE, _STAR_FOLD = "M4 1h16.500l7.500 7.500v22h-24z", "M20.500 1.500v7h7"
_STAR_SQUARE = "M1 1h30v30h-30z"
_STAR_TILE = "M3 1h26q2 0 2 2v26q0 2-2 2h-26q-2 0-2-2v-26q0-2 2-2z"


def _outlined(name: str, folder: tuple[str, str] = ("#fff", "#000"), page: tuple[str, str] = ("#fff", "#000"),
              other: tuple[str, str] = ("#fff", "#000"), ink: str = "#000", width: float = 1.5, size: int = 32) -> str:  # fmt: skip
    """Thick lines around plain areas, and thin ones in them. ``folder``, ``page``, ``other``: area and line."""
    if size < 32:
        return _small(name, folder, page, other, ink, size)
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


def _small(name: str, folder: tuple[str, str], page: tuple[str, str], other: tuple[str, str], ink: str, size: int) -> str:
    """The same for 16 and 20 pixels, with all lines one pixel wide."""
    text = _lines()[name]

    def line(d: str, paint: tuple[str, str] | None = None, more: str = "") -> str:
        fill, edge = paint or ("none", ink)
        return (f'<path d="{d}" fill="{fill}" stroke="{edge}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"{more}/>'
                if d else "")  # fmt: skip

    for kind, paint in (("@folder", folder), ("@page", page)):
        if text.startswith(kind):
            if text.startswith("@folder @"):
                return f'{line(fitted(_lines()[kind], size), paint)}<path d="{dots(name, size)}" fill="{ink}"/>'
            return line(fitted(_lines()[kind], size), paint) + line(fitted(path(name, kind), size))
    if name == "folder-open" or name in _DEVICES:
        return line(fitted(path(name), size), folder if name == "folder-open" else other)
    if size == 16:
        return f'<path d="M0 0h32v32h-32z" fill="{mix(*other, 0.35)}"/>' + line(path(name))
    return line(fitted(_STAR_SQUARE, size, 19 / 15), other) + line(path(name), more=_inside(size))


def star(title: str, comment: str) -> Files:
    """Small ones are made of pixels: on a button, a tile would be one frame in another. The large ones are drawn for 64."""
    small = pixels.pictures("pixels.txt")

    def draw(name: str, size: int) -> bytes:
        if size < 32:
            drawn = small[name, 16]
            if size in _MIDDLE:
                signed = _lines().get(name, "").startswith("@folder @")
                drawn = (small.get((name, pixels.MIDDLE)) or (pixels.signed_middle(small["folder", 16], pixels.sign(name, 16)) if signed
                                                              else pixels.larger(drawn)))  # fmt: skip
            return pixels.svg(pixels.painted(drawn, pixels.INK), _SIZES[size] or 0)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 32 32">'
                f'{_outlined(name)}</svg>\n').encode()  # fmt: skip

    shelf = Shelf()
    shelf.fill(draw, _SIZES)
    shelf.lines()
    shelf.same(64, 96, 128, 256)
    return shelf.finish(title, comment, (OURS, LINES), LICENCES)


def pale(title: str, comment: str, **paint: tuple[str, str]) -> Files:
    """Areas in pale colours with a line in a darker shade."""

    def draw(name: str, size: int) -> str:
        return _outlined(name, width=2, size=size, **paint)

    return _set(draw, title, comment, dark=False)
