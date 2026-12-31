"""Build retheme's fonts (``src/default_themes/data/fonts``) from those in ``tools/fonts``.

Some of these are subsets under their usual names. Installed system-wide those would shadow
the complete versions, so every font here gets a "Retheme" name.

Pixel fonts are read as pixels and built anew. Characters one lacks (accents, arrows, dashes)
come from another with the same grid: left to the system, they would come from an outline
font. That other one has to be in the public domain (Unscii, ZXSpectrum), so that the result
can keep the licence of the font it completes. The 8x8 fonts of home computers are drawn at
twice their size, and once more at half that width: as those computers' own 80-column modes
did, and for the same reason.

The originals draw every row of a letter as rectangles of its own. Hinting moves each to
whole screen pixels, which tears the letters apart at sizes off the grid (a heading, a
clock), so the pixels are joined into outlines here. The outlines are stored as CFF:
FreeType's automatic hinting, which "slight" hinting means for TrueType, would still move
the accents. The files are called .ttf all the same (programs go by the content), so that a
running program finds the font where it was.

Qt thickens thin strokes of CFF fonts, which would blur pixels that fit the screen exactly.
It leaves strokes alone that the font declares to be wide, so these do. A pixel is 64 units,
a power of two, because FreeType rounds others to 1/64 of a pixel off.

    python3 tools/build_fonts.py
"""

from __future__ import annotations

import shutil
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "default_themes" / "data" / "fonts"
SOURCES = ROOT / "tools" / "fonts"
PIXEL = 64  # font units
Cells = set[tuple[int, int]]  # (column, row), rows counted up from the baseline


@dataclass(frozen=True)
class Source:
    """A pixel font: how many units a pixel is, and what to make of each pixel."""

    file: str
    pixel: float = 100
    scale: tuple[int, int] = (1, 1)  # columns, rows
    below: int = 0  # rows below the baseline, for .hex files, which do not say


@dataclass(frozen=True)
class Notice:
    """What the font file says about its origin: the licences ask for it in every copy."""

    copyright: str
    licence: str
    url: str


@dataclass(frozen=True)
class Pixels:
    out: str
    family: str
    notice: Notice
    source: Source
    ascent: int  # rows, after scaling
    descent: int
    fill: tuple[Source, ...] = ()  # in this order
    columns: int = 0  # every character as wide as this (terminals); 0: its own width
    bold: bool = False
    skip: tuple[tuple[int, int], ...] = ()  # ranges not to fill in
    capitals: bool = False  # small letters look like capitals
    room: int = 0  # rows above the characters that do not count for the font's size


@dataclass(frozen=True)
class Outlines:
    out: str
    family: str
    source: str
    weight: int = 400
    fit: tuple[float, float] = (0, 0)  # as high above the line and as low below it as letters may be, see ``fit``


_VGA = Source("PxPlus_IBM_VGA_9x16.ttf")
_FILL = Source("unscii-16.hex", below=3)
_BLOCKS = ((0x2500, 0x259F),)  # drawn to fill their own cell, not another font's


def _wide(name: str, pixel: float = 100, below: int = 0) -> Source:
    return Source(name, pixel, (2, 2), below)


def _narrow(name: str, pixel: float = 100, below: int = 0) -> Source:
    return Source(name, pixel, (1, 2), below)


_FILL_8, _C64 = "unscii-8.hex", "Sixtyfour-Pixel.ttf"
_SPECTRUM, _ZX81 = "ZXSpectrum.ttf", "Zeddy.ttf"

_OFL = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. This "
        "license is available with a FAQ at: https://openfontlicense.org", "https://openfontlicense.org")  # fmt: skip
_BSD = (SOURCES / "LICENSE-Atarist.txt").read_text().strip()  # has to be quoted in full
_UNSCII = " Characters it lacks are from Unscii by viznut (public domain)."
_HOME = "Project Authors (https://github.com/jenskutilek/homecomputer-fonts)."
_W95_NOTICE = Notice("W95FA by Alina Sava (FontsArena.com)." + _UNSCII, *_OFL)
_C64_NOTICE = Notice(f"Copyright 2021 The Sixtyfour {_HOME}{_UNSCII}", *_OFL)
_SPECTRUM_NOTICE = Notice(
    "ZX Spectrum font by Jorge Ferrer (https://github.com/jfsebastian/zx-spectrum-unicode-font), "
    "dedicated to the public domain; three characters corrected.",
    "Public domain (Unlicense)", "https://unlicense.org")  # fmt: skip
_ZX81_NOTICE = Notice(
    "Copyright 2026 Code Surfer LLC (Zeddy, https://github.com/KILOZED/zeddy-font). Glyph shapes "
    "derived from the Sinclair ZX81 character set (1981); no claim is made to the original "
    "designs. Characters it lacks are from Jorge Ferrer's ZX Spectrum font (public domain).", *_OFL)  # fmt: skip

PIXEL_FONTS = (
    Pixels("Retheme-W95FA.ttf", "Retheme W95FA", _W95_NOTICE, Source("W95FA-Pixel.ttf"), 13, 3,
           (_FILL,)),
    Pixels("Retheme-W95FA-Bold.ttf", "Retheme W95FA", _W95_NOTICE, Source("W95FA-Bold-Pixel.ttf"),
           13, 3, (_FILL,), bold=True),
    Pixels("Retheme-VGA.ttf", "Retheme VGA", Notice(
        "PxPlus IBM VGA 9x16 by VileR, from The Ultimate Oldschool PC Font Pack "
        "(https://int10h.org/oldschool-pc-fonts/). Changed for retheme: fewer characters, "
        "outlines drawn anew, another name.",
        "Creative Commons Attribution-ShareAlike 4.0 International",
        "https://creativecommons.org/licenses/by-sa/4.0/"), _VGA, 12, 4, columns=9),
    Pixels("Retheme-Chicago.ttf", "Retheme Chicago", Notice(
        "ChicagoFLF by Robin Casady, in the public domain." + _UNSCII, "Public domain",
        "https://fontlibrary.org/en/font/chicagoflf"), Source("ChicagoFLF-Pixel.ttf"), 12, 2,
        (_FILL,), skip=_BLOCKS),
    Pixels("Retheme-Atari.ttf", "Retheme Atari", Notice(
        "Copyright 2015 ntwk (Atarist)." + _UNSCII, _BSD, "https://github.com/ntwk/atarist-font"),
        Source("Atarist-Pixel.ttf"), 14, 2, (_FILL,), columns=8, skip=_BLOCKS),
    Pixels("Retheme-Topaz.ttf", "Retheme Topaz", Notice(
        f"Copyright 2021 The Workbench {_HOME}{_UNSCII}", *_OFL), Source("Workbench-Pixel.ttf"),
        14, 2, (_narrow(_FILL_8, below=1),), columns=8, skip=_BLOCKS, room=2),
    Pixels("Retheme-C64.ttf", "Retheme C64", _C64_NOTICE, _wide(_C64), 14, 2,
           (_wide(_FILL_8, below=1),), columns=16, room=2),
    Pixels("Retheme-C64-Narrow.ttf", "Retheme C64 Narrow", _C64_NOTICE, _narrow(_C64), 14, 2,
           (_narrow(_FILL_8, below=1),), columns=8, room=2),
    Pixels("Retheme-Spectrum.ttf", "Retheme Spectrum", _SPECTRUM_NOTICE, _wide(_SPECTRUM), 14, 2,
           columns=16),
    Pixels("Retheme-Spectrum-Narrow.ttf", "Retheme Spectrum Narrow", _SPECTRUM_NOTICE,
           _narrow(_SPECTRUM), 14, 2, columns=8),
    Pixels("Retheme-ZX81.ttf", "Retheme ZX81", _ZX81_NOTICE, _wide(_ZX81, 128), 14, 2,
           (_wide(_SPECTRUM),), columns=16, capitals=True),
    Pixels("Retheme-ZX81-Narrow.ttf", "Retheme ZX81 Narrow", _ZX81_NOTICE, _narrow(_ZX81, 128),
           14, 2, (_narrow(_SPECTRUM),), columns=8, capitals=True),
)  # fmt: skip

_ADOBE = (SOURCES / "LICENSE-Adobe-screen-fonts.txt").read_text().strip()  # wants to be in every copy, too
_SWISS_NOTICE = Notice(
    "Copyright 1984-1989, 1994 Adobe Systems Incorporated. Copyright 1988, 1994 Digital Equipment Corporation. "
    "Changed for retheme: outlines instead of bitmaps, another name." + _UNSCII, _ADOBE,
    "https://gitlab.freedesktop.org/xorg/font/adobe-75dpi")  # fmt: skip
#: In a folder of their own, for the same reason as Iosevka below
SWISS = tuple(
    Pixels(f"RethemeSwiss3-{style}.ttf", "Retheme Swiss 3", _SWISS_NOTICE, Source(file), 13, 3, (_FILL,), bold=style == "Bold",
           skip=_BLOCKS)
    for style, file in (("Regular", "helvR12.bdf"), ("Bold", "helvB12.bdf")))  # fmt: skip

#: The slanted ones have a name of their own: retheme leaves a folder of fonts alone that is there already
SLANTED = tuple(
    Pixels(f"RethemeSwissSlanted2-{style}.ttf", "Retheme Swiss Slanted 2", _SWISS_NOTICE, Source(file), 13, 3, (_FILL,),
           bold=style == "Bold", skip=_BLOCKS)
    for style, file in (("Regular", "helvO12.bdf"), ("Bold", "helvBO12.bdf")))  # fmt: skip

_OPERATOR_NOTICE = Notice(
    "Pixel Operator by Jayvee Enaguas (HarvettFox96), dedicated to the public domain. Changed for retheme: more "
    "characters, outlines drawn anew, another name." + _UNSCII, "CC0 1.0 Universal (public domain)",
    "https://creativecommons.org/publicdomain/zero/1.0/")  # fmt: skip
OPERATOR = tuple(
    Pixels(f"RethemeOperator{mono}-{style}.ttf", f"Retheme Operator{' Mono' if mono else ''}", _OPERATOR_NOTICE,
           Source(f"PixelOperator{mono}{'-Bold' if style == 'Bold' else ''}.ttf"), 13, 3, (_FILL,), columns=8 if mono else 0,
           bold=style == "Bold", skip=() if mono else _BLOCKS)
    for mono in ("", "Mono") for style in ("Regular", "Bold"))  # fmt: skip

_SCREEN_NOTICE = Notice(
    "Copyright (c) 1999 Silicon Graphics Inc. The bitmap fonts Screen 15 and Screen Bold 14 of SGI's ProPack for Linux. Changed for "
    "retheme: outlines instead of bitmaps, another name." + _UNSCII, "MIT License, see LICENSE.txt",
    "https://opensource.org/license/mit")  # fmt: skip
#: The bold one of 15 pixels is a column wider; this one has the same cells
SCREEN = tuple(
    Pixels(f"RethemeScreen2-{style}.ttf", "Retheme Screen 2", _SCREEN_NOTICE, Source(file), 11, 4, (_FILL,), columns=8,
           bold=style == "Bold")
    for style, file in (("Regular", "Scr15.bdf"), ("Bold", "ScrB14.bdf")))  # fmt: skip

ACORN = "VduFontL1.txt"
#: Every row twice, as on RISC OS's screens of 640 by 480
VDU = (
    Pixels("RethemeVdu2-Regular.ttf", "Retheme Vdu 2", Notice(
        "Copyright 1996 Acorn Computers Ltd. The system font of RISC OS (Kernel, s/vdu/vdufontl1). Changed for retheme: outlines "
        "instead of bitmaps, every row twice, another name." + _UNSCII, "Apache License, Version 2.0, see LICENSE.txt",
        "http://www.apache.org/licenses/LICENSE-2.0"),
        Source(ACORN, scale=(1, 2)), 14, 2, (_narrow(_FILL_8, below=1),), columns=8, skip=_BLOCKS, room=2),
)  # fmt: skip

WINE = "WineSystem.ttf"
#: Windows 3.1's titles and menus. It has one weight, which is bold; as "Regular", nothing makes it bolder still
_INT10H = (
    "from The Ultimate Oldschool PC Font Pack (https://int10h.org/oldschool-pc-fonts/). Changed for retheme: fewer characters, "
    "outlines drawn anew, another name." + _UNSCII)  # fmt: skip
_BY_SA = ("Creative Commons Attribution-ShareAlike 4.0 International", "https://creativecommons.org/licenses/by-sa/4.0/")
#: dots of a screen with 640 by 200, which were twice as high as wide
CGA = (
    Pixels("RethemeCga-Regular.ttf", "Retheme CGA", Notice(
        "PxPlus IBM CGA by VileR, " + _INT10H.replace("outlines", "every row twice, outlines"), *_BY_SA),
        _narrow("PxPlus_IBM_CGA.ttf"), 14, 2, (_narrow(_FILL_8, below=1),), columns=8, skip=_BLOCKS, room=2),
)  # fmt: skip
MDA = (
    Pixels("RethemeMda-Regular.ttf", "Retheme MDA", Notice("PxPlus IBM MDA by VileR, " + _INT10H, *_BY_SA),
           Source("PxPlus_IBM_MDA.ttf"), 11, 3, columns=9, skip=_BLOCKS),
)  # fmt: skip
APPLE = "apple2.txt"
APPLE_II = (
    Pixels("RethemeApple-Regular.ttf", "Retheme Apple", Notice(
        "The characters of the Apple IIe, drawn as text for retheme-default-themes, every row twice." + _UNSCII,
        "MIT License, see LICENSE.txt", "https://opensource.org/license/mit"),
        Source(APPLE, scale=(1, 2)), 14, 2, (_narrow(_FILL_8, below=1),), columns=7, skip=_BLOCKS, room=2),
)  # fmt: skip
MSX = (
    Pixels("RethemeMsx-Regular.ttf", "Retheme MSX", Notice(
        "The characters of C-BIOS. Changed for retheme: outlines instead of bitmaps, every row twice, another name." + _UNSCII
        + "\n\n" + (SOURCES / "LICENSE-C-BIOS.txt").read_text().partition("\n\n")[2].partition("Redistribution")[0].strip(),
        "Redistribution" + (SOURCES / "LICENSE-C-BIOS.txt").read_text().partition("Redistribution")[2].strip(),
        "http://cbios.sourceforge.net/"),
        _narrow("cbios-8.hex", below=1), 14, 2, (_narrow(_FILL_8, below=1),), columns=7, skip=_BLOCKS, room=2),
)  # fmt: skip
SYSTEM = (
    Pixels("RethemeSystem2-Regular.ttf", "Retheme System 2", Notice(
        "Copyright (C) 2004 Huw D M Davies, Dmitry Timoshkov. The font System of Wine (fonts/system.sfd). Changed for retheme: "
        "outlines instead of bitmaps, fewer characters, another name." + _UNSCII,
        "GNU Lesser General Public License, version 2.1 or later, see LICENSE.txt",
        "https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html"),
        Source(WINE), 13, 3, (_FILL,), skip=_BLOCKS),
)  # fmt: skip

#: Its author reserves the names "Kelly" and "Kelly Slab"
WIDE_SLAB = Outlines("RethemeWideSlab3-Regular.ttf", "Retheme Wide Slab 3", "KellySlab-Regular.ttf", 400, (0.88, 0.25))

#: Its author reserves the name "Workplace Sans" for unchanged copies
_MERLIN_NOTICE = Notice(
    "Copyright (c) 2003-2019, Alexander Taylor (http://www.altsan.org), with Reserved Font Name Workplace Sans. Changed for "
    "retheme: outlines made of its bitmaps for 15 pixels, another name." + _UNSCII, *_OFL)  # fmt: skip
MERLIN = tuple(
    Pixels(f"RethemeMerlin2-{style}.ttf", "Retheme Merlin 2", _MERLIN_NOTICE, Source(file), 12, 3, (_FILL,), bold=style == "Bold",
           skip=_BLOCKS)
    for style, file in (("Regular", "wpsu-15.bdf"), ("Bold", "wpsub-15.bdf")))  # fmt: skip

#: Dolphin puts these into names, to say where a line may end and where not. They are invisible, but where a font lacks
#: one, all lines of the name become as high as those of the font it is taken from.
INVISIBLE = (0x200B, 0x2060)
BLANK = "Retheme Blank"

#: Characters drawn a pixel off the computer's own, by font: eight rows, the last one below the
#: baseline. Others of the same shape (the Greek Η) are corrected with them.
CORRECTED = {
    _SPECTRUM: {
        "H": ("........", ".#....#.", ".#....#.", ".######.", ".#....#.", ".#....#.", ".#....#.",
              "........"),
        "$": ("........", "....#...", "..#####.", "..#.#...", "..#####.", "....#.#.", "..#####.",
              "....#..."),
        "@": ("........", "..####..", ".#..#.#.", ".#.#.##.", ".#.####.", ".#......", "..####..",
              "........"),
    }
}  # fmt: skip

#: Selawik's licence reserves its name for unchanged copies, so no part of ours may contain it
OUTLINE_FONTS = (
    Outlines("Retheme-Antonio.ttf", "Retheme Antonio", "Antonio-Medium.ttf", 500, (1.12, 0.17)),
    Outlines("Retheme-Go.ttf", "Retheme Go", "Go-Regular.ttf", 400, (0.89, 0.2)),
    Outlines("Retheme-Sans.ttf", "Retheme Sans 2", "Selawik.ttf", 400, (0.95, 0.235)),
    Outlines("Retheme-VT323.ttf", "Retheme VT323", "VT323-Regular.ttf", 400, (0.75, 0.2)),
)
#: Its bold came later, and has a folder of its own for the reason below
SANS_BOLD = Outlines("Retheme-Sans-2-Bold.ttf", "Retheme Sans 2", "Selawik-Bold.ttf", 700, (0.95, 0.235))
TELETEXT = Outlines("RethemeBedstead-Regular.otf", "Retheme Bedstead", "bedstead.otf")
#: Letters that Bedstead lacks. With this few dots, a breve looks like the caron of another letter
SAME = dict(zip("ĂăĔĕĬĭŎŏŬŭĺ", "ǍǎĚěǏǐǑǒǓǔí"))
#: The others are made of parts of its letters: outlines by their number, the last ones moved to the right by so much
PARTS = {
    "Ğ": ("Ġ1", "Ǔ0"), "ğ": ("ġ1", "ġ2", "Ǔ0"), "Ő": ("Ö2", "Ö3", "í0-100", "í0+100"), "ő": ("ö2", "ö3", "í0-100", "í0+100"),
    "Ű": ("Ü2", "í0-100", "í0+100"), "ű": ("ü2", "í0-100", "í0+100"), "Ĥ": ("#...#/#####/#...#/#...#", "Û0"), "ĥ": ("ḧ0", "Û0+100"),
    "Ũ": ("Ü2", "õ0"), "ũ": ("ü2", "õ0"), "Ŝ": (".####/#..../.###./....#/####.", "Û0"), "ŝ": (".####/##.../...##/####.", "Û0"),
    "Ĺ": ("#..../#..../#..../#..../#####", "í0"),
}  # fmt: skip
#: In a folder of its own: every theme has the licences of the fonts above, so a new one
#: there would make new versions of them all.
IOSEVKA = tuple(Outlines(f"RethemeIosevka2-{style}.ttf", "Retheme Iosevka 2", f"IosevkaTerm-{style}.ttf", weight, (0.93, 0.25))
                for style, weight in (("Light", 300), ("Regular", 400), ("Bold", 700)))  # fmt: skip


def names(family: str, bold: bool = False, weight: int = 400) -> dict[int, str]:
    style = "Bold" if bold else {300: "Light", 500: "Medium"}.get(weight, "Regular")
    post = f"{family.replace(' ', '')}-{style}"
    return {1: f"{family} Light" if weight == 300 else family, 2: "Bold" if bold else "Regular", 3: f"retheme:{post}",
            4: f"{family} {style}", 6: post, 16: family, 17: style}  # fmt: skip


def rename(font: TTFont, b: Outlines) -> None:
    table = font["name"]
    for number in (1, 2, 3, 4, 6, 16, 17, 18, 21, 22, 25):
        table.removeNames(nameID=number)
    for key, value in names(b.family, b.weight == 700, b.weight).items():
        table.setName(value, key, 3, 1, 0x409)
    os2 = font["OS/2"]
    os2.usWeightClass = b.weight
    os2.fsSelection = (os2.fsSelection & ~0b1100001) | (0b100000 if b.weight == 700 else 0b1000000)
    font["head"].macStyle = int(b.weight == 700)


def complete(font: TTFont) -> None:
    """Give Bedstead the letters it lacks, and the invisible characters."""
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    cff = font["CFF "].cff
    top = cff.topDictIndex[0]
    order, wide = font.getGlyphOrder(), font["hmtx"][cmap[ord("o")]][0]

    def add(code: int, pieces: list[list[tuple[int, int]]], width: int) -> None:
        name, pen = f"uni{code:04X}", T2CharStringPen(width, None)
        for points in pieces:
            pen.moveTo(points[0])
            for point in points[1:]:
                pen.lineTo(point)
            pen.closePath()
        top.CharStrings.charStringsIndex.append(pen.getCharString(top.Private, cff.GlobalSubrs))
        top.CharStrings.charStrings[name] = len(top.CharStrings.charStringsIndex) - 1
        order.append(name)  # which is also the font's own list, ``top.charset``
        if top.charset is not order:
            top.charset.append(name)
        font["hmtx"][name] = width, min((x for points in pieces for x, _ in points), default=0)
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[code] = name

    for ch, parts in PARTS.items():
        pieces = []
        for part in parts:
            if "/" in part:  # dots, as in our own drawings
                rows = part.split("/")
                cells = {(x + 1, len(rows) - 1 - y) for y, row in enumerate(rows) for x, dot in enumerate(row) if dot == "#"}
                pieces += [[(x * 100, y * 100) for x, y in points] for points in outlines(cells)]
            else:
                shape = contours(glyphs, cmap[ord(part[0])], TELETEXT.source)[int(part[1])]
                pieces.append([(round(x) + int(part[2:] or 0), round(y)) for x, y in shape])
        add(ord(ch), pieces, wide)
    for code in INVISIBLE:
        if code not in cmap:
            add(code, [], 0)
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap |= {ord(ch): cmap[ord(like)] for ch, like in SAME.items()}
    font.setGlyphOrder(order)
    cff.fontNames[0] = top.FullName = top.FamilyName = TELETEXT.family.replace(" ", "")


def stretch(font: TTFont, times: float) -> None:
    """Letters and the space between them get wider, and their height stays."""
    for name in font.getGlyphOrder():
        glyph = font["glyf"][name]
        if glyph.isComposite():
            for part in glyph.components:
                part.x = round(part.x * times)
        elif glyph.numberOfContours > 0:
            glyph.coordinates.scale((times, 1))
            glyph.coordinates.toInt()
            glyph.program.fromBytecode(b"")
        glyph.recalcBounds(font["glyf"])
        font["hmtx"][name] = round(font["hmtx"][name][0] * times), getattr(glyph, "xMin", 0) or 0
    for table in font["kern"].kernTables:
        # Kelly Slab has a pair that is 32767 units apart, by mistake
        table.kernTable = {pair: round(v * times) for pair, v in table.kernTable.items() if abs(v) < 1000}
    font["OS/2"].xAvgCharWidth = round(font["OS/2"].xAvgCharWidth * times)
    del font["FFTM"]


def romanian(font: TTFont) -> None:
    """Ţ and ţ, put together from the font's own T and cedilla. With a comma, Ș and Ț have codes of their own."""
    cmap = font.getBestCmap()
    glyphs, mark = font.getGlyphSet(), cmap[0xB8]
    middle = {}
    for name in (cmap[ord("T")], cmap[ord("t")], mark):
        pen = BoundsPen(glyphs)
        glyphs[name].draw(pen)
        middle[name] = (pen.bounds[0] + pen.bounds[2]) // 2
    new = {}
    for code, name in ((0x162, cmap[ord("T")]), (0x163, cmap[ord("t")])):
        pen = TTGlyphPen(font["glyf"])
        pen.addComponent(name, (1, 0, 0, 1, 0, 0))
        pen.addComponent(mark, (1, 0, 0, 1, round(middle[name] - middle[mark]), 80))  # so that they touch
        new[code] = f"uni{code:04X}"
        font.setGlyphOrder([*font.getGlyphOrder(), new[code]])
        font["glyf"][new[code]] = pen.glyph()
        font["glyf"][new[code]].recalcBounds(font["glyf"])
        font["hmtx"][new[code]] = font["hmtx"][name]
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap |= new | {0x218: cmap[0x15E], 0x219: cmap[0x15F], 0x21A: new[0x162], 0x21B: new[0x163]}


def breakable(font: TTFont) -> None:
    """Give a TrueType font the invisible characters."""
    for code in INVISIBLE:
        if code in font.getBestCmap():
            continue
        name = f"uni{code:04X}"
        font.setGlyphOrder([*font.getGlyphOrder(), name])
        font["glyf"][name] = Glyph()
        font["hmtx"][name] = (0, 0)
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[code] = name


def blank() -> TTFont:
    """Only the invisible characters, for fonts that lack them and may not or need not be changed (``fontconfig.LOOSE``)."""
    names = {code: f"uni{code:04X}" for code in INVISIBLE}
    order = [".notdef", *names.values()]
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(names)
    fb.setupGlyf({name: Glyph() for name in order})
    fb.setupHorizontalMetrics({name: (0, 0) for name in order})
    fb.setupHorizontalHeader(ascent=500, descent=-100)
    whose = "Made for retheme-default-themes. MIT License."
    fb.setupNameTable({"familyName": BLANK, "styleName": "Regular", "fullName": BLANK, "psName": "RethemeBlank-Regular",
                       "uniqueFontIdentifier": BLANK, "version": "Version 1.0", "copyright": whose, "licenseDescription": whose})
    fb.setupOS2(sTypoAscender=500, sTypoDescender=-100, usWinAscent=500, usWinDescent=100, fsType=0)
    fb.setupPost()
    return fb.font


def wanted(code: int) -> bool:
    """Latin, Greek, Cyrillic, punctuation, arrows, maths, boxes and dingbats."""
    return 0x20 <= code < 0x530 or 0x1E00 <= code < 0x2800 or code == 0xFFFD


def read(s: Source) -> dict[int, tuple[Cells, int]]:
    """Every character's pixels and width: a pixel is set where its middle is inside the
    outlines."""
    sx, sy = s.scale

    def scaled(pixels: Cells) -> Cells:
        return {(x * sx + i, y * sy + j) for x, y in pixels for i in range(sx) for j in range(sy)}

    if s.file.endswith(".hex"):
        return {c: (scaled(p), w * sx) for c, (p, w) in read_hex(SOURCES / s.file, s.below).items()}
    if s.file == APPLE:
        return {c: (scaled(p), w * sx) for c, (p, w) in read_dots(SOURCES / s.file).items()}
    if s.file.endswith(".bdf"):
        return {c: (scaled(p), w * sx) for c, (p, w) in read_bdf(SOURCES / s.file).items()}
    if s.file == ACORN:
        return {c: (scaled(p), w * sx) for c, (p, w) in read_acorn(SOURCES / s.file).items()}
    if s.file == WINE:
        return {c: (scaled(p), w * sx) for c, (p, w) in read_strike(SOURCES / s.file, 16).items()}
    font = TTFont(SOURCES / s.file)
    glyphs, out, done = font.getGlyphSet(), {}, {}
    better = {}
    for ch, rows in CORRECTED.get(s.file, {}).items():
        wrong = sample(contours(glyphs, font.getBestCmap()[ord(ch)], s.file), s.pixel)
        better[frozenset(wrong)] = {(x, 6 - y) for y, row in enumerate(rows)
                                    for x, dot in enumerate(row) if dot == "#"}  # fmt: skip
    for code, name in font.getBestCmap().items():
        if not wanted(code):
            continue
        if name not in done:
            pixels = sample(contours(glyphs, name, s.file), s.pixel)
            pixels = better.get(frozenset(pixels), pixels)
            done[name] = scaled(pixels), round(font["hmtx"][name][0] / s.pixel) * sx
        if done[name][0] or chr(code).isspace() or code == 0xA0:
            out[code] = done[name]
    return out


def contours(glyphs, name: str, file: str) -> list[list[tuple[float, float]]]:
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    out: list[list[tuple[float, float]]] = []
    for op, args in pen.value:
        if op == "moveTo":
            out.append([args[0]])
        elif op == "lineTo":
            out[-1].append(args[0])
        elif op not in ("closePath", "endPath"):
            raise SystemExit(f"{file}: {name} is not drawn in pixels")
    return out


def read_hex(file: Path, below: int) -> dict[int, tuple[Cells, int]]:
    """Unscii's format: a character code and its rows from the top, two digits each."""
    out = {}
    for line in file.read_text().split():
        code, digits = line.split(":")
        height = len(digits) // 2
        if wanted(int(code, 16)) and height <= 16:  # longer ones are two cells wide
            rows = bytes.fromhex(digits)
            out[int(code, 16)] = ({(x, height - 1 - y - below) for y, row in enumerate(rows)
                                   for x in range(8) if row >> (7 - x) & 1}, 8)  # fmt: skip
    return out


def read_bdf(file: Path) -> dict[int, tuple[Cells, int]]:
    """X's format for bitmaps: for each character its code, width, box (BBX) and rows from the top."""
    out = {}
    for block in file.read_text("latin-1").split("STARTCHAR ")[1:]:
        head, _, body = block.partition("BITMAP\n")
        says = {k: v.split() for k, _, v in (line.partition(" ") for line in head.splitlines())}
        code, width = int(says["ENCODING"][0]), int(says["DWIDTH"][0])
        wide, high, left, below = map(int, says["BBX"])
        rows = body.split("ENDCHAR")[0].split()
        if wanted(code):
            out[code] = ({(left + x, below + high - 1 - y) for y, row in enumerate(rows) for x in range(wide)
                          if int(row, 16) >> (4 * len(row) - 1 - x) & 1}, width)  # fmt: skip
    return out


def read_strike(file: Path, size: int) -> dict[int, tuple[Cells, int]]:
    """The bitmaps for this size in a TrueType font that has them instead of outlines."""
    font, out = TTFont(file), {}
    sizes = [strike.bitmapSizeTable.ppemY for strike in font["EBLC"].strikes]
    pictures = font["EBDT"].strikeData[sizes.index(size)]
    for code, name in font.getBestCmap().items():
        if not wanted(code) or name not in pictures or 0x7F <= code < 0xA0:  # (control characters)
            continue
        picture = pictures[name]
        m = picture.metrics
        pixels = {(m.BearingX + x, m.BearingY - 1 - y) for y in range(m.height)
                  for row in [picture.getRow(y, bitDepth=1, metrics=m)] for x in range(m.width)
                  if row[x // 8] >> (7 - x % 8) & 1}  # fmt: skip
        if pixels or chr(code).isspace():
            out[code] = pixels, m.Advance
    return out


def read_acorn(file: Path) -> dict[int, tuple[Cells, int]]:
    """RISC OS's own source: eight bytes for each character from 32 to 255, and its name, from which those between 127
    and 160 get their codes. The last row is below the baseline."""
    out = {}
    lines = [line for line in file.read_text("latin-1").splitlines() if line.strip().startswith("= &")]
    for code, line in enumerate(lines, 32):
        digits, _, about = line.partition(";")
        rows = [int(v, 16) for v in digits.replace("=", "").replace("&", "").split(",")]
        if 126 < code < 160:
            try:
                code = ord(unicodedata.lookup(about.partition('"')[2].rstrip('" ').upper()))
            except KeyError:
                continue
        if wanted(code):
            out[code] = ({(x, 6 - y) for y, row in enumerate(rows) for x in range(8) if row >> (7 - x) & 1}, 8)
    return out


def read_dots(file: Path) -> dict[int, tuple[Cells, int]]:
    """Our own drawings: see the head of the file. Letters with accents are put together from both."""
    drawn = {}
    for line in file.read_text(encoding="utf-8").splitlines():
        name, *rows = line.split(" ")
        if rows and all(set(row) <= {"#", "."} for row in rows):
            drawn[chr(int(name[2:], 16)) if name.startswith("U+") else name] = {
                (x + (len(row) == 5), 6 - y) for y, row in enumerate(rows) for x, dot in enumerate(row) if dot == "#"}
    marks = {ch: drawn.pop(ch) for ch in list(drawn) if unicodedata.combining(ch)}
    out = {ord(ch): (cells, 7) for ch, cells in drawn.items()}
    for code in range(0xC0, 0x250):
        base, *accents = unicodedata.normalize("NFD", chr(code))
        letter = drawn.get({"i": "ı"}.get(base, base))
        if code in out or not accents or not letter or not set(accents) <= set(marks) or base == "j":
            continue
        for mark in accents:
            if unicodedata.combining(mark) <= 220:  # below it
                letter = letter | {(x, -1) for x, _ in marks[mark]}
            else:
                letter = shorter(letter, max(y for _, y in letter) - 5)
                up = max(y for _, y in letter) + 1 - 5
                letter = letter | {(x, y + up) for x, y in marks[mark]}
        out[code] = letter, 7
    return out


def shorter(cells: Cells, rows: int) -> Cells:
    """A letter without this many of its rows, those that are like the one below them first. Screen fonts have always made
    room for accents in this way."""
    for _ in range(rows):
        row = {y: frozenset(x for x, at in cells if at == y) for y in range(max(y for _, y in cells) + 1)}
        same = [y for y in row if y and row[y] == row[y - 1]]
        run = {y: sum(all(row[k] == row[y] for k in range(min(y, z), max(y, z) + 1)) for z in row) for y in same}
        y = max(same, key=lambda y: (run[y], y), default=max((y for y in row if not row[y]), default=1))
        cells = {(x, at - (at > y)) for x, at in cells if at != y}
    return cells


def fitted(cells: Cells, above: int, below: int) -> Cells:
    """A letter that is not higher or lower than a line. Labels are exactly that high, and cut off the rest."""
    if cells and (more := max(y for _, y in cells) + 1 - above) > 0:
        cells = {c for c in cells if c[1] < 0} | shorter({c for c in cells if c[1] >= 0}, more)
    if cells and (more := -min(y for _, y in cells) - below) > 0:  # the rows right below the line go
        cells = {(x, y + (more if y < 0 else 0)) for x, y in cells if not -more <= y < 0}
    return cells


def fit(font: TTFont, above: float, below: float) -> None:
    """The same for outlines: letters that reach further than this, in parts of the font's size, get as much lower or shorter."""
    glyphs, em = font.getGlyphSet(), font["head"].unitsPerEm
    done = {}
    for code, name in font.getBestCmap().items():
        if not is_letter(code) or code < 128 or name in done:
            continue
        pen = DecomposingRecordingPen(glyphs)
        glyphs[name].draw(pen)
        points = [pt for _, args in pen.value for pt in args if pt]
        top, foot = max((y for _, y in points), default=0) / em, min((y for _, y in points), default=0) / em
        up, down = min(1, above / top) if top > 0 else 1, min(1, -below / foot) if foot < 0 else 1
        if (up, down) == (1, 1):
            continue
        out = TTGlyphPen(None)
        for step, args in pen.value:
            getattr(out, step)(*((round(x), round(y * (up if y > 0 else down))) if pt else None
                                 for pt in args for x, y in [pt or (0, 0)]))
        done[name] = out.glyph()
    for name, glyph in done.items():
        font["glyf"][name] = glyph
        glyph.recalcBounds(font["glyf"])
        font["hmtx"][name] = font["hmtx"][name][0], getattr(glyph, "xMin", 0)


def is_letter(code: int) -> bool:
    """Of Europe's alphabets, and accents of their own."""
    return (unicodedata.category(chr(code))[0] == "L" or code in (0xA8, 0xAF, 0xB4, 0xB8)) and (code < 0x530 or 0x1E00 <= code < 0x2000)


def sample(contours: list[list[tuple[float, float]]], px: float) -> Cells:
    out: Cells = set()
    walls = []  # vertical edges: column, rows covered, direction
    for points in contours:
        for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
            if round(y0 / px) != round(y1 / px):
                low, high = sorted((round(y0 / px), round(y1 / px)))
                walls.append((round(x0 / px), low, high, 1 if y1 > y0 else -1))
    if not walls:
        return out
    left, right = min(w[0] for w in walls), max(w[0] for w in walls)
    for y in range(min(w[1] for w in walls), max(w[2] for w in walls)):
        row = [(x, way) for x, low, high, way in walls if low <= y < high]
        for x in range(left, right):
            if sum(way for at, way in row if at <= x):
                out.add((x, y))
    return out


def outlines(filled: Cells) -> list[list[tuple[int, int]]]:
    """The outlines around grid squares, clockwise (holes the other way round). Squares that
    only touch at a corner stay apart."""
    edges: dict[tuple[int, int], list[tuple[int, int]]] = {}  # from a corner, the directions
    for x, y in filled:
        for near, start, step in (
            ((x - 1, y), (x, y), (0, 1)), ((x, y + 1), (x, y + 1), (1, 0)),
            ((x + 1, y), (x + 1, y + 1), (0, -1)), ((x, y - 1), (x + 1, y), (-1, 0)),
        ):  # fmt: skip
            if near not in filled:
                edges.setdefault(start, []).append(step)
    out = []
    while edges:
        first = at = min(edges)
        step = edges[at][0]
        start_step, points = step, []
        while True:
            edges[at].remove(step)
            if not edges[at]:
                del edges[at]
            at = (at[0] + step[0], at[1] + step[1])
            if at == first and start_step not in edges.get(at, []):
                if step != start_step:
                    points.append(at)
                break
            right = (step[1], -step[0])
            turn = next(d for d in (right, step, (-right[0], -right[1])) if d in edges[at])
            if turn != step:
                points.append(at)
            step = turn
        out.append(points)
    return out


def build(b: Pixels) -> TTFont:
    chars = read(b.source)
    for code, like in ((0x218, 0x15E), (0x219, 0x15F), (0x21A, 0x162), (0x21B, 0x163)):  # Romanian's, with a comma
        if code not in chars and like in chars:
            chars[code] = chars[like]
    own = len(chars)
    for other in b.fill:
        for code, char in read(other).items():
            if code not in chars and not any(lo <= code <= hi for lo, hi in b.skip):
                chars[code] = char
    for low, high in ((0x201A, 0x2019), (0x201E, 0x201D)):  # quotes at the foot of a letter
        if low not in chars and high in chars:
            cells, width = chars[high]
            drop = min(y for _, y in cells) - min(y for _, y in chars[ord(",")][0])
            chars[low] = {(x, y - drop) for x, y in cells}, width
    if b.capitals:
        for code in chars:
            capital = chr(code).upper()
            if len(capital) == 1 and ord(capital) in chars and code != 0xB5:  # but µ is no Μ
                chars[code] = chars[ord(capital)]
    for code, (cells, width) in chars.items():
        if is_letter(code):
            chars[code] = fitted(cells, b.ascent + b.room, b.descent), width
    for code in INVISIBLE:
        chars.setdefault(code, (set(), 0))
    order, cmap, strings, widths, bounds = [".notdef"], {}, {}, {}, {}
    box = {(x, y) for x in range(1, 6) for y in range(9)}
    shapes = {".notdef": (box - {(x, y) for x in range(2, 5) for y in range(1, 8)}, 7)}
    for code, (cells, width) in sorted(chars.items()):
        name = f"u{code:04X}"
        order.append(name)
        cmap[code] = name
        shapes[name] = (cells, width)
    for name, (cells, width) in shapes.items():
        if b.columns and width != b.columns:  # centred in the terminal's cell
            shift = max(0, b.columns - width) // 2
            cells, width = {(x + shift, y) for x, y in cells}, b.columns
        pen = T2CharStringPen(width * PIXEL, None)
        for points in outlines(cells) if cells else ():
            pen.moveTo((points[0][0] * PIXEL, points[0][1] * PIXEL))
            for x, y in points[1:]:
                pen.lineTo((x * PIXEL, y * PIXEL))
            pen.closePath()
        strings[name] = pen.getCharString()
        widths[name] = width * PIXEL
        bounds[name] = min((x for x, _ in cells), default=0) * PIXEL
    fb = FontBuilder((b.ascent + b.descent) * PIXEL, isTTF=False)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    label = names(b.family, b.bold)
    wide = 4 * PIXEL
    fb.setupCFF(label[6], {"FullName": label[4], "FamilyName": label[1]}, strings,
                {"StdVW": wide, "StdHW": wide})  # fmt: skip
    fb.setupHorizontalMetrics({n: (widths[n], bounds[n]) for n in order})
    up, down = (b.ascent + b.room) * PIXEL, b.descent * PIXEL
    fb.setupHorizontalHeader(ascent=up, descent=-down)
    fb.setupNameTable({})
    notice = {0: b.notice.copyright, 13: b.notice.licence, 14: b.notice.url}
    for key, value in (label | notice).items():
        fb.font["name"].setName(value, key, 3, 1, 0x409)
    letters = [max(y for _, y in chars[ord(c)][0]) + 1 for c in "xH"]
    fb.setupOS2(
        sTypoAscender=up, sTypoDescender=-down, sTypoLineGap=0, usWinAscent=up, usWinDescent=down,
        usWeightClass=700 if b.bold else 400, fsSelection=0b100000 if b.bold else 0b1000000,
        sxHeight=letters[0] * PIXEL, sCapHeight=letters[1] * PIXEL, version=4,
        fsType=0,  # no limits on embedding
    )  # fmt: skip
    fb.font["OS/2"].recalcAvgCharWidth(fb.font)
    if b.columns:
        fb.font["OS/2"].panose.bFamilyType, fb.font["OS/2"].panose.bProportion = 2, 9
    fb.font["head"].macStyle = int(b.bold)
    fb.setupPost(keepGlyphNames=False, isFixedPitch=int(bool(b.columns)),
                 underlinePosition=-PIXEL, underlineThickness=PIXEL)  # fmt: skip
    print(f"{b.out}: {len(chars)} characters, {len(chars) - own} filled in")
    return fb.font


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fonts = {b.out: build(b) for b in PIXEL_FONTS}
    for o in OUTLINE_FONTS:
        fonts[o.out] = font = TTFont(SOURCES / o.source)
        rename(font, o)
        if o.family == "Retheme Antonio":
            romanian(font)
        fit(font, *o.fit)
        if o.family == "Retheme Antonio":  # says that it goes down by 0.14, and letters with a cedilla went down by 0.3
            font["hhea"].descent = font["OS/2"].sTypoDescender = round(-0.2 * font["head"].unitsPerEm)
            font["OS/2"].usWinDescent = -font["hhea"].descent
        breakable(font)
    beside = OUT.parent / "iosevka"
    beside.mkdir(exist_ok=True)
    for o in IOSEVKA:
        fonts[f"../iosevka/{o.out}"] = font = TTFont(SOURCES / o.source)
        rename(font, o)
        fit(font, *o.fit)
        breakable(font)
        # as in OS/2, so that lines are equally high however a program looks it up
        font["hhea"].ascent, font["hhea"].descent, font["hhea"].lineGap = 965, -285, 0
    shutil.copyfile(SOURCES / "LICENSE-Iosevka.txt", beside / "LICENSE.txt")
    beside = OUT.parent / "sans"
    beside.mkdir(exist_ok=True)
    fonts["../sans/" + SANS_BOLD.out] = font = TTFont(SOURCES / SANS_BOLD.source)
    rename(font, SANS_BOLD)
    fit(font, *SANS_BOLD.fit)
    breakable(font)
    _, _, licence = (SOURCES / "LICENSE-OFL-1.1.txt").read_text().partition("This Font Software is licensed")
    whose = "Copyright 2015, Microsoft Corporation (www.microsoft.com), with Reserved Font Name Selawik."
    (beside / "LICENSE.txt").write_text(f"{whose}\n\nThis Font Software is licensed{licence}")
    beside = OUT.parent / "slab"
    beside.mkdir(exist_ok=True)
    fonts["../slab/" + WIDE_SLAB.out] = font = TTFont(SOURCES / WIDE_SLAB.source)
    rename(font, WIDE_SLAB)
    stretch(font, 1.4)
    fit(font, *WIDE_SLAB.fit)
    # Its p goes down as far as the font says it does. At 13 pixels that is rounded to one row less
    font["hhea"].descent = font["OS/2"].sTypoDescender = -290
    font["OS/2"].usWinDescent = 290
    breakable(font)
    whose = 'Copyright (c) 2011, Denis Masharov, with Reserved Font Names "Kelly", "Kelly Slab".'
    (beside / "LICENSE.txt").write_text(f"{whose}\n\nThis Font Software is licensed{licence}")
    beside = OUT.parent / "swiss"
    beside.mkdir(exist_ok=True)
    fonts |= {f"../swiss/{b.out}": build(b) for b in SWISS}
    shutil.copyfile(SOURCES / "LICENSE-Adobe-screen-fonts.txt", beside / "LICENSE.txt")
    beside = OUT.parent / "slanted"
    beside.mkdir(exist_ok=True)
    fonts |= {f"../slanted/{b.out}": build(b) for b in SLANTED}
    shutil.copyfile(SOURCES / "LICENSE-Adobe-screen-fonts.txt", beside / "LICENSE.txt")
    beside = OUT.parent / "operator"
    beside.mkdir(exist_ok=True)
    fonts |= {f"../operator/{b.out}": build(b) for b in OPERATOR}
    shutil.copyfile(SOURCES / "LICENSE-CC0-PixelOperator.txt", beside / "LICENSE.txt")
    beside = OUT.parent / "screen"
    beside.mkdir(exist_ok=True)
    fonts |= {f"../screen/{b.out}": build(b) for b in SCREEN}
    shutil.copyfile(SOURCES / "LICENSE-SGI-screen-fonts.txt", beside / "LICENSE.txt")
    beside = OUT.parent / "vdu"
    beside.mkdir(exist_ok=True)
    fonts |= {f"../vdu/{b.out}": build(b) for b in VDU}
    shutil.copyfile(SOURCES / "LICENSE-Apache-2.0.txt", beside / "LICENSE.txt")
    beside = OUT.parent / "system"
    beside.mkdir(exist_ok=True)
    fonts |= {f"../system/{b.out}": build(b) for b in SYSTEM}
    shutil.copyfile(SOURCES / "LICENSE-LGPL-2.1.txt", beside / "LICENSE.txt")
    for kind, made, file in (("cga", CGA, "LICENSE-CC-BY-SA-4.0.txt"), ("mda", MDA, "LICENSE-CC-BY-SA-4.0.txt"), ("msx", MSX, "LICENSE-C-BIOS.txt"),
                             ("apple", APPLE_II, "../../LICENSE")):  # fmt: skip
        beside = OUT.parent / kind
        beside.mkdir(exist_ok=True)
        fonts |= {f"../{kind}/{b.out}": build(b) for b in made}
        shutil.copyfile(SOURCES / file, beside / "LICENSE.txt")
    fonts["../bedstead/" + TELETEXT.out] = font = TTFont(SOURCES / TELETEXT.source)
    complete(font)
    rename(font, TELETEXT)
    beside = OUT.parent / "blank"
    beside.mkdir(exist_ok=True)
    fonts["../blank/RethemeBlank-Regular.ttf"] = blank()
    shutil.copyfile(OUT.parents[3] / "LICENSE", beside / "LICENSE.txt")
    beside = OUT.parent / "merlin"
    beside.mkdir(exist_ok=True)
    fonts |= {f"../merlin/{b.out}": build(b) for b in MERLIN}
    _, _, licence = (SOURCES / "LICENSE-OFL-1.1.txt").read_text().partition("This Font Software is licensed")
    whose = "Copyright (c) 2003-2019, Alexander Taylor (http://www.altsan.org), with Reserved Font Name Workplace Sans."
    (beside / "LICENSE.txt").write_text(f"{whose}\n\nThis Font Software is licensed{licence}")
    for name, font in fonts.items():
        font["head"].created = font["head"].modified = 3_800_000_000  # the same file every time
        font.recalcTimestamp = False
        font.save(OUT / name)


if __name__ == "__main__":
    main()
