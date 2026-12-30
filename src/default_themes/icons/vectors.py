"""Sets made of lines: glowing ones, and dark ones on the coloured blocks of a console."""

from __future__ import annotations

import functools
import re
from collections.abc import Callable

from default_themes import icons
from default_themes.icons import Files
from default_themes.icons.shelf import BREEZE, LICENCES, OURS, Shelf

#: sizes with a drawing of their own: how much space is around 16 or 32 pixels, or None if it is enlarged
_SIZES: dict[int, int | None] = {16: 0, 22: 3, 24: 4, 32: 0, 48: None, 64: None}
_REFERENCE = re.compile(r"@\w+")
_DEVICES = set("""desktop trash trash-full network computer laptop display disk removable usb optical floppy card phone
scanner printer keyboard mouse game speaker headphones microphone camera battery wireless""".split())


@functools.cache
def _lines() -> dict[str, str]:
    rows = (line.partition(" ") for line in icons.data("lines.txt").splitlines() if line and line[0] != "#")
    return {name: path for name, _, path in rows}


def path(name: str, without: str = "") -> str:
    """The lines of a picture, perhaps without its folder or page."""

    def whole(text: str) -> str:
        return _REFERENCE.sub(lambda m: "" if m[0] == without else whole(_lines()[m[0]]), text).strip()

    return whole(_lines()[name])


def _file(size: int, body: str) -> bytes:
    """Drawn on 32 by 32. Lines at odd numbers are in the middle of a pixel at 16, and are moved there at 32."""
    pad = _SIZES[size]
    scale = 1 if pad is None or size == 32 else 0.5
    whole = 32 / scale if pad is None else size / scale
    start = 0 if pad is None else -pad / scale
    moved = f'<g transform="translate(-.5 -.5)">{body}</g>' if size == 32 else body
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
            f'viewBox="{start:g} {start:g} {whole:g} {whole:g}">{moved}</svg>\n').encode()  # fmt: skip


def _set(draw: Callable[[str, int], str], title: str, comment: str) -> Files:
    from default_themes import extras

    shelf = Shelf()
    shelf.fill(lambda name, size: _file(size, draw(name, size)), _SIZES)
    for size in _SIZES:
        shelf.link(size, "actions", "folder-open-recent", "places", "folder-recent")
    shelf.exact(extras.breeze())
    shelf.same(64, 96, 128, 256)
    return shelf.finish(title, comment, (OURS, BREEZE), LICENCES, dark=True)


def glowing(colour: str, alarm: str) -> Files:
    def draw(name: str, size: int) -> str:
        width = 2 if size < 32 else 1
        halo = ((5, 0.12), (3, 0.25)) if size >= 32 else ((2, 0.2),)
        lines = "".join(f'<path d="{path(name)}" stroke-width="{width * times:g}"{more}/>' for times, more in
                        (*((t, f' stroke-opacity="{o}"') for t, o in halo), (1, "")))  # fmt: skip
        paint = alarm if name in ("error", "warning") else colour
        return f'<g fill="none" stroke="{paint}" stroke-linecap="round" stroke-linejoin="round">{lines}</g>'

    return _set(draw, "Grid (retheme)", "Glowing lines")


#: a block with a round end, and those for folders and files
_BLOCK = "M12 2h19v28h-19a11 11 0 0 1-11-11v-6a11 11 0 0 1 11-11z"
_FOLDER = "M1 27v-16a8 8 0 0 1 8-8h5a4 4 0 0 1 4 4h13v20z"
_PAGE = "M5 1h14a8 8 0 0 1 8 8v22h-22z"


def console(folder: str, page: str, device: str, program: str, alarm: str, ink: str) -> Files:
    def draw(name: str, size: int) -> str:
        lines = _lines()[name]
        is_folder, is_page = lines.startswith("@folder") or name == "folder-open", lines.startswith("@page")
        paint = (folder if is_folder else page if is_page else device if name in _DEVICES
                 else alarm if name in ("error", "warning") else program)  # fmt: skip
        if size < 32:  # too small for a block
            return f'<path d="{path(name)}" fill="none" stroke="{paint}" stroke-width="2"/>'
        if is_folder or is_page:
            sign = "" if name == "folder-open" else path(name, "@folder" if is_folder else "@page")
            mark = f'<path d="{sign}" fill="none" stroke="{ink}" stroke-width="2"/>' if sign else ""
            if name == "folder-open":
                mark = f'<path d="M5 23h22" stroke="{ink}" stroke-width="2"/>'
            return f'<path d="{_FOLDER if is_folder else _PAGE}" fill="{paint}"/>{mark}'
        return (f'<path d="{_BLOCK}" fill="{paint}"/><path d="{path(name)}" fill="none" stroke="{ink}" '
                'stroke-width="2.6" transform="translate(5.5 5) scale(.7)"/>')  # fmt: skip

    return _set(draw, "Starship console (retheme)", "Dark signs on pastel blocks")
