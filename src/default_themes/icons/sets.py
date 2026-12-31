"""The icon sets, by the name a ``Recipe`` has for them."""

from __future__ import annotations

import functools
from collections.abc import Callable, Mapping

from default_themes.icons import Files, cde, chicago95, chunky, data, ensemble, greys, haiku, pixels, platinum, spectrum, tilted, vectors, windows
from default_themes.icons.pixels import Grid, Look, Picture
from default_themes.icons.shelf import LICENCES, LINES, OURS, SIZES, Shelf

FILE_MANAGER = """Small folders, files, drives and some buttons are those of Windows File Manager, Copyright (c) Microsoft
Corporation, also under the MIT licence. https://github.com/microsoft/winfile"""
EMUTOS = """Folders, documents, programs, drives, the printer and the bin at 32 pixels are those of EmuTOS, Copyright (C) The
EmuTOS development team, under the GNU General Public License, version 2 or later (COPYING-EmuTOS); some have signs of
ours on them. https://emutos.sourceforge.io"""

#: the four of Workbench 1.3, and mixtures
WORKBENCH: Look = {
    **dict.fromkeys("#", "#000000"), **dict.fromkeys("o-", "#ffffff"), **dict.fromkeys("yYrRmg", "#ff8800"),
    "=": ("#000000", "#ffffff"), **dict.fromkeys("bB", "#0055aa"), **dict.fromkeys("cC", ("#0055aa", "#ffffff")),
    **dict.fromkeys("GM", ("#ff8800", "#000000")),
}  # fmt: skip

#: the four greys of NeXT's first screens, and mixtures
#: The original had yellow and white in turns, and grey behind. Two yellows of the same average also survive when a screen
#: is scaled by something and a half, where the others made some folders white and some yellow
OS2: Look = pixels.VGA | {"v": "#ffff5c", "V": "#ffffa4", "w": "#e8e84c", "W": "#d8d878"}
#: RISC OS had eight greys, and cream for the cases of computers and disks
SIXTEEN: Look = {
    "#": "#000000", "o": "#f0f0f0", "-": "#e0e0b0", "=": "#707070", "y": "#e0e000", "Y": "#f0b000", "b": "#00b0f0", "B": "#004090",
    "c": "#00b0f0", "C": "#004090", "r": "#d00000", "R": "#d00000", "g": "#00c000", "G": "#508000", "m": "#f0b000", "M": "#508000",
}  # fmt: skip
FOUR_GREYS: Look = {
    **dict.fromkeys("#R", "#000000"), "o": "#ffffff", **dict.fromkeys("-gm", "#aaaaaa"), **dict.fromkeys("=YBCrGM", "#555555"),
    **dict.fromkeys("yc", ("#ffffff", "#aaaaaa")), "b": ("#555555", "#aaaaaa"),
}  # fmt: skip

#: teletext had these and black; lines are blue, which shows both on black and on the other colours
_TELETEXT: Look = {
    **dict.fromkeys("#=BC", "#0000ff"), "o": "#ffffff", **dict.fromkeys("-bc", "#00ffff"), "y": "#ffff00",
    **dict.fromkeys("YrR", "#ff0000"), **dict.fromkeys("gG", "#00ff00"), **dict.fromkeys("mM", "#ff00ff"),
}  # fmt: skip


#: what a CGA card had at once: cyan lines, and magenta for what stands out
_CGA: Look = {
    **dict.fromkeys("#bBcCgG", "#55ffff"), **dict.fromkeys("o-", "#ffffff"), **dict.fromkeys("yYrRmM", "#ff55ff"), "=": ("#55ffff", "#000000"),
}  # fmt: skip


def _teletext(picture: Picture) -> Grid:
    """What is mostly blue would be too dark on black, so its lines are cyan."""
    drawn = "".join(picture).replace(".", "")
    lines = drawn.count("#") + drawn.count("=") + drawn.count("B") > 0.6 * len(drawn)
    return pixels.painted(picture, {**_TELETEXT, "#": "#00ffff"} if lines else _TELETEXT)


def _minitel(picture: Picture) -> Grid:
    """Teletext's colours as greys."""
    greys = {"#0000ff": "#808080", "#ff0000": "#999999", "#ff00ff": "#999999", "#00ff00": "#b3b3b3", "#00ffff": "#cccccc", "#ffff00": "#e6e6e6"}
    return [[c and greys.get(c, c) for c in row] for row in _teletext(picture)]


def _lit(look: Look, dark: str, lines: str) -> Callable[[Picture], Grid]:
    """For coloured grounds: things have ``dark`` lines, so that what is on them can be seen. What is nothing but lines has ``lines``."""

    def paint(picture: Picture) -> Grid:
        drawn = "".join(picture).replace(".", "")
        thin = drawn.count("#") + drawn.count("=") > 0.75 * len(drawn)
        solid = any(row[x:x + 4] == "####" and below[x:x + 4] == "####" for row, below in zip(picture, picture[2:]) for x in range(len(row) - 3))
        return pixels.painted(picture, {**look, "#": lines if thin and not solid else dark})

    return paint


#: the video chip of the MSX, on its dark blue
_MSX: Look = {
    **dict.fromkeys("o-", "#ffffff"), "=": "#cccccc", "y": "#e6ce80", "Y": "#d4c154", **dict.fromkeys("rR", "#ff7978"), **dict.fromkeys("bBcC", "#42ebf5"),
    "g": "#5edc78", "G": "#21c842", **dict.fromkeys("mM", "#e08ad4"),
}  # fmt: skip
#: some of the Amstrad's 27 colours
_CPC: Look = {
    **dict.fromkeys("o-", "#ffffff"), "=": "#7f7fff", "y": "#ff7f00", "Y": "#ff7f00", **dict.fromkeys("rR", "#ff0000"),
    **dict.fromkeys("bBcC", "#00ffff"), **dict.fromkeys("gG", "#00ff00"), **dict.fromkeys("mM", "#ff00ff"),
}  # fmt: skip
INDIGO: Look = FOUR_GREYS | {"y": "#ffff00", "b": "#5680ab", "c": "#729c9c", "g": "#5f9f5f", "m": "#8c398c", "r": "#c67373"}


def _white_signs(picture: Picture) -> Grid:
    """For windows with white text: things keep their black line around, but signs that are nothing else are white."""
    drawn = "".join(picture).replace(".", "")
    lines = drawn.count("#") + drawn.count("=") > 0.75 * len(drawn)
    return pixels.painted(picture, INDIGO | {"#": "#ffffff", "=": "#d0d0d0"} if lines else INDIGO)


def _gruvbox(*, dark: bool) -> Files:
    names = ("red", "orange", "yellow", "green", "aqua", "purple", "blue", "grey")
    neutral = ("#cc241d", "#d65d0e", "#d79921", "#98971a", "#689d6a", "#b16286", "#458588", "#7c6f64")
    bright = ("#fb4934", "#fe8019", "#fabd2f", "#b8bb26", "#8ec07c", "#d3869b", "#83a598", "#a89984")
    faded = ("#9d0006", "#af3a03", "#b57614", "#79740e", "#427b58", "#8f3f71", "#076678", "#7c6f64")
    return vectors.tiles(
        f"Gruvbox {'dark' if dark else 'light'} (retheme)", "Plain colours of the Gruvbox palette",
        dict(zip(names, neutral, strict=True)), dict(zip(names, bright if dark else faded, strict=True)),
        folder=("#b57614", "#d79921"), page=("#ebdbb2", "#a89984") if dark else ("#d5c4a1", "#a89984"),
        ink="#3c3836", light="#fbf1c7", dark=dark)  # fmt: skip


_NAMES = ("red", "orange", "yellow", "green", "aqua", "purple", "blue", "grey")


def _palette(name: str, colours: str, *, folder: tuple[str, str], page: tuple[str, str], ink: str, light: str, dark: bool) -> Files:
    """``colours`` for the tiles, in the order of ``_NAMES``. Where they are pale, ``light``, for the signs on them, is dark."""
    tile = dict(zip(_NAMES, colours.split(), strict=True))
    return vectors.tiles(f"{name} (retheme)", f"Plain colours of the {name.split()[0]} palette", tile, tile,
                         folder=folder, page=page, ink=ink, light=light, dark=dark)  # fmt: skip


_SOLAR = "#dc322f #cb4b16 #b58900 #859900 #2aa198 #6c71c4 #268bd2 #586e75"


def _clear(*, dark: bool) -> Files:
    """Light tiles with black signs, or dark ones with white signs, and black lines around everything."""
    names = ("red", "orange", "yellow", "green", "aqua", "purple", "blue", "grey")
    light = ("#ff8a80", "#ffb060", "#ffd700", "#5ff58a", "#5ce6d6", "#e3a6ff", "#8ac6ff", "#ffffff")
    deep = ("#a00000", "#8a3d00", "#6b4e00", "#005a1e", "#00525c", "#5f1a8c", "#0033a0", "#333333")
    tile = dict(zip(names, light if dark else deep, strict=True))
    # yellow is where one is, so folders have another colour where that is the accent
    return vectors.tiles(
        f"High contrast{'' if dark else ' light'} (retheme)", "Plain shapes with black lines around them", tile, tile,
        folder=("#4aa8e0", "#8ad4ff") if dark else ("#e0a800", "#ffd700"), page=("#ffffff", "#c8c8c8"), ink="#000000",
        light="#000000" if dark else "#ffffff", dark=dark, edge="#000000")  # fmt: skip


def pixel(
    title: str, comment: str, look: Look | Callable[[Picture], Grid], *own: str, credits: tuple[str, ...] = (OURS, LINES),
    folders: str = "", down: Mapping[int, int] | None = None, signed: Callable[[Picture, str, int], Picture] | None = None,
    dark: bool = False, others: Mapping[str, bytes] | None = None, large: Callable[[str, Look, int], Grid | None] | None = None,
) -> Files:  # fmt: skip
    """A set made of our pictures, in the colours of ``look``, and of line icons in that of the text.

    ``own``: files with pictures that this set has instead of the usual ones, or of line icons by their names. If
    there is a folder among them, our signs are put on it (on ``folder-plain`` if there is one), this much
    further ``down`` for each size, or by ``signed``. ``folders``: the one colour of the usual folders.
    ``large``: gives pictures of 48 by 48, where those of 32 would have space around them, and perhaps of 32.
    """
    drawn: dict[tuple[str, int], Picture] = dict(pixels.pictures("pixels.txt"))
    signs = [name for name, size in drawn if name.startswith("folder-") and name != "folder-open" and size == 32]
    for size in (16, 32) if folders else ():
        whole = drawn["folder", size]
        drawn["folder", size] = plain = _in_one(whole, folders)
        drawn["folder-open", size] = _in_one(drawn["folder-open", size], folders)
        drawn |= {(name, size): pixels.onto(plain, pixels.sign(name, size)) for name in signs}
    theirs: dict[tuple[str, int], Picture] = {}
    for file in own:
        theirs |= pixels.pictures(file)
    for size in (16, 32):
        if plain := theirs.pop(("folder-plain", size), theirs.get(("folder", size))):
            by = (down or {}).get(size, 0)
            drawn |= {(name, size): signed(plain, name, size) if signed else
                      pixels.onto(plain, pixels.sign(name, size), by, around="o") for name in signs}  # fmt: skip
    drawn |= theirs

    def draw(picture: str, size: int) -> bytes:
        if size in (32, 48) and large and (grid := large(picture, look, size)):
            return pixels.svg(grid)
        base, pad = SIZES[size]
        picked = drawn[picture, base]
        return pixels.svg(look(picked) if callable(look) else pixels.painted(picked, look), pad)

    shelf = Shelf()
    lines, _ = pixels.lines()
    for name, base in drawn:
        if f"actions/{base}/{name}" in lines:
            for size in (s for s, (b, _) in SIZES.items() if b == base):
                shelf.put(size, "actions", name, draw(name, size))
    shelf.fill(draw)
    shelf.same(32, 64, *(() if large else (96,)), 128, 256)
    if large:
        shelf.same(48, 96)
    shelf.lines()
    return shelf.finish(title, comment, credits, LICENCES, others, dark)


def _in_one(folder: Picture, colour: str) -> Picture:
    return tuple(row.replace("o", colour).replace("y", colour) for row in folder)


def _ensemble(name: str, file: str) -> Files:
    return pixel(f"{name} (retheme)", f"The sixteen colours of EGA: icons of GEOS for PCs, as {name} had them", pixels.EGA, file,
                 credits=(OURS, ensemble.CREDITS, LINES), others={"LICENSE-PC-GEOS": data("LICENSE-PC-GEOS").encode()},
                 large=ensemble.large(file))  # fmt: skip


def _gem() -> Files:
    return pixel("GEM (retheme)", "One-bit icons of the Atari ST's desktop", pixels.INK, "gem.txt",
                 credits=(EMUTOS, OURS, LINES), down={32: 3}, others={"COPYING-EmuTOS": data("COPYING-EmuTOS").encode()})  # fmt: skip


def _dos(*, dark: bool) -> Files:
    return pixel("DOS (retheme)", "The sixteen colours of VGA", pixels.VGA, "floppies.txt", folders="y", dark=dark)


def _nextstep() -> Files:
    from default_themes import extras

    return pixel(
        "NeXTSTEP (retheme)", "Four greys, in the manner of NeXTSTEP", FOUR_GREYS, "nextstep.txt",
        signed=lambda folder, name, size: pixels.onto(folder, pixels.sign(name, size), size // 16, around="-"),
        large=greys.painted, credits=(OURS, greys.CREDITS, LINES),
        others={"COPYING-Oxygen": (extras.oxygen_icons() / "COPYING").read_bytes()},
    )  # fmt: skip


SETS: dict[str, Callable[[], Files]] = {
    "Macintosh": lambda: pixel(
        "Macintosh (retheme)", "One-bit icons in the manner of System 7", pixels.INK, "macintosh.txt"),
    "Smalltalk": lambda: pixel(
        "Smalltalk (retheme)", "One-bit icons for a system that had none", pixels.INK, "smalltalk.txt"),
    "Mac OS 9": lambda: pixel(
        "Mac OS 9 (retheme)", "Soft colours and edges, in the manner of Mac OS 9", platinum.painted, "macos9.txt",
        signed=platinum.signed),
    "NeXTSTEP": _nextstep,
    "RISC OS": lambda: pixel(
        "RISC OS (retheme)", "The sixteen colours of RISC OS", SIXTEEN, "riscos.txt"),
    "IRIX": lambda: pixel(
        "IRIX (retheme)", "Seen from the side, with shadows, in the manner of IRIX", INDIGO, folders="o", large=tilted.painted),
    "IRIX dark": lambda: pixel(
        "IRIX, white signs (retheme)", "Seen from the side, with shadows, in the manner of IRIX", _white_signs,
        folders="o", large=tilted.painted, dark=True),
    "Plan 9": lambda: vectors.pale(
        "Plan 9 (retheme)", "Pale colours with a line around, for a system that had no icons", folder=("#ffffaa", "#99994c"),
        page=("#ffffff", "#8888cc"), other=("#eaffff", "#55aaaa")),
    "Xerox Star": lambda: vectors.star("Xerox Star (retheme)", "Thick lines around white, in the manner of the Xerox Star"),
    "Windows 3.1": lambda: pixel(
        "Windows 3.1 (retheme)", "Sixteen colours, in the manner of Program Manager", pixels.VGA,
        "windows31.txt", credits=(OURS, FILE_MANAGER, LINES)),
    "Windows 95": chicago95.build,
    "OS2 Warp": lambda: pixel(
        "OS/2 (retheme)", "Few colours and folders at an angle, in the manner of OS/2 Warp", OS2, "os2.txt"),
    **{f"CDE {name.capitalize()}": functools.partial(cde.build, f"cde_{name}")
       for name in ("solaris", "broica", "savannah", "desert", "orchid", "grass")},
    "BeOS": haiku.build,
    "GEM": _gem,
    "Workbench": lambda: pixel(
        "Workbench (retheme)", "Four colours, in the manner of Workbench 1.3", WORKBENCH, "amiga.txt", dark=True),
    "DOS": lambda: _dos(dark=True),
    "DOS Shell": lambda: _dos(dark=False),
    "Commodore 64": lambda: pixel(
        "Commodore 64 (retheme)", "Two colours, in the manner of GEOS", pixels.INK, "floppies.txt", "cassette.txt",
        "c64.txt", dark=True),
    "Apple II": lambda: pixel(
        "Apple II (retheme)", "One colour on black", pixels.INK, "floppies.txt", "apple2.txt", dark=True),
    "Terminal": lambda: pixel("Terminal (retheme)", "One colour on black", pixels.INK, "floppies.txt", dark=True),
    "Gruvbox dark": lambda: _gruvbox(dark=True),
    "Gruvbox light": lambda: _gruvbox(dark=False),
    "Synthwave": lambda: vectors.glowing("#ff5fb8", "#ffd319", "Synthwave", things="#2de2e6"),
    "Synthwave Sunset": lambda: vectors.glowing("#ff8a4a", "#ff5a7a", "Synthwave Sunset", things="#ffd166"),
    "Synthwave Night": lambda: vectors.glowing("#35c8ff", "#ffd319", "Synthwave Night", things="#ff6fdf"),
    "CGA": lambda: pixel("CGA (retheme)", "Cyan, magenta and white on black", _CGA, "floppies.txt", folders="m", dark=True),
    "MouseDesk": lambda: pixel(
        "MouseDesk (retheme)", "One colour, in the manner of MouseDesk", pixels.INK, "mousedesk.txt", dark=True),
    "GEOS": lambda: pixel("GEOS (retheme)", "One colour and large dots, in the manner of GEOS", pixels.INK, "geos.txt", large=chunky.painted),
    "GeoWorks": lambda: _ensemble("GeoWorks", "geoworks.txt"),
    "NewDeal": lambda: _ensemble("NewDeal", "newdeal.txt"),
    "Mother": lambda: vectors.glowing("#5fe39c", "#ffb84a", "Mother", things="#7cc4e8"),
    "Magi": lambda: vectors.tiles(
        "Magi (retheme)", "Black and red cells with orange lines around them", dict.fromkeys(_NAMES, "#26100a"),
        dict.fromkeys(_NAMES, "#ffa24a"), folder=("#8c2616", "#e04430"), page=("#ffb468", "#ffdcb4"), ink="#120200", light="#ffa24a",
        dark=True, edge="#ffa24a", width=1.3),
    "Electronic paper": lambda: vectors.tiles(
        "Electronic paper (retheme)", "Greys with thin dark lines around them", dict.fromkeys(_NAMES, "#f8f7f2"),
        dict.fromkeys(_NAMES, "#2c2c2a"), folder=("#c4c3bb", "#e0dfd8"), page=("#f8f7f2", "#c4c3bb"), ink="#2c2c2a", light="#2c2c2a",
        dark=False, edge="#2c2c2a", width=1.3),
    "Nord": lambda: _palette(
        "Nord", "#bf616a #d08770 #ebcb8b #a3be8c #8fbcbb #b48ead #81a1c1 #d8dee9", folder=("#5e81ac", "#81a1c1"),
        page=("#eceff4", "#b3bccb"), ink="#2e3440", light="#2e3440", dark=True),
    "Nord light": lambda: _palette(
        "Nord light", "#bf616a #c0674e #b98a2c #6f8f57 #4f8b88 #94638c #5e81ac #5b6577", folder=("#5e81ac", "#81a1c1"),
        page=("#ffffff", "#9aa6b9"), ink="#2e3440", light="#ffffff", dark=False),
    "Solarized dark": lambda: _palette(
        "Solarized dark", _SOLAR, folder=("#1c6ea8", "#268bd2"), page=("#eee8d5", "#93a1a1"), ink="#002b36", light="#fdf6e3", dark=True),
    "Solarized light": lambda: _palette(
        "Solarized light", _SOLAR, folder=("#1c6ea8", "#268bd2"), page=("#eee8d5", "#93a1a1"), ink="#002b36", light="#fdf6e3", dark=False),
    "Catppuccin Mocha": lambda: _palette(
        "Catppuccin Mocha", "#f38ba8 #fab387 #f9e2af #a6e3a1 #94e2d5 #cba6f7 #89b4fa #a6adc8", folder=("#9a7fc0", "#cba6f7"),
        page=("#cdd6f4", "#9399b2"), ink="#11111b", light="#11111b", dark=True),
    "Catppuccin Latte": lambda: _palette(
        "Catppuccin Latte", "#d20f39 #fe640b #df8e1d #40a02b #179299 #8839ef #1e66f5 #6c6f85", folder=("#8839ef", "#7287fd"),
        page=("#ccd0da", "#9ca0b0"), ink="#262835", light="#eff1f5", dark=False),
    "High contrast": lambda: _clear(dark=True),
    "High contrast light": lambda: _clear(dark=False),
    "Teletext": lambda: pixel(
        "Teletext (retheme)", "The eight colours of teletext", _teletext, folders="y", dark=True),
    "Minitel": lambda: pixel("Minitel (retheme)", "The eight greys of a Minitel", _minitel, folders="y", dark=True),
    "MSX": lambda: pixel(
        "MSX (retheme)", "The colours of its video chip on blue", _lit(_MSX, "#000000", "#ffffff"), "floppies.txt", "cassette.txt", folders="y", dark=True),
    "Amstrad CPC": lambda: pixel(
        "Amstrad CPC (retheme)", "Bright colours on blue", _lit(_CPC, "#00007f", "#ffff00"), "floppies.txt", "cassette.txt", folders="c", dark=True),
    "Grid": lambda: vectors.glowing("#00d8ff", "#ff8a1c"),
    "Starship": lambda: vectors.console(
        folder="#ff9900", page="#ffcc99", device="#9999ff", program="#cc99cc", alarm="#dd6666", ink="#000000"),
    "Windows XP": lambda: windows.build("xp", "Windows XP (retheme)"),
    "Windows 7": lambda: windows.build("aero", "Windows 7 (retheme)"),
    "ZX81": lambda: pixel("ZX81 (retheme)", "Black on white", pixels.INK, "cassette.txt", "zx.txt"),
    "ZX Spectrum": lambda: pixel(
        "ZX Spectrum (retheme)", "Two colours in each block of 8 by 8", spectrum.painted, "cassette.txt", "zx.txt",
        folders="y"),
}  # fmt: skip
