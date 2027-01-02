"""Fontconfig rules: how the pixel fonts are drawn.

At the sizes that fit their grid they are not smoothed at all. At others (headings, the
panel's clock) an unsmoothed pixel font has uneven strokes, so there it is smoothed in grey.
Letters always start on a whole pixel, so that equal ones look equal: that is what medium
hinting means to Qt. Bold headings are also fitted to whole pixels by FreeType's own hinter,
which makes them crisp; regular text it would leave with stray dots, and at the exact size it
would move accents up by a row.

System Settings writes rules for every font into ``fonts.conf``, which is read after this
folder and would win. So this file includes it first: a file is read only once, which leaves
these rules last without touching it. The name makes it last in the folder, too.
"""

from __future__ import annotations

from collections.abc import Sequence
from xml.sax.saxutils import escape

#: The pixel fonts and the size that fits their grid. Matched by name, and all of them in the file of every theme: there is
#: only one place for it, and whichever theme is installed or updated last puts its own there, also while another is in use.
PIXEL_FONTS = {
    f"Retheme {name}": size for size, names in {
        14: ("Chicago", "Gate Mono"), 15: ("Merlin 3", "Screen 3", "Gate Sans"),
        16: ("W95FA", "VGA", "Atari", "Topaz", "C64", "C64 Narrow", "Spectrum", "Spectrum Narrow", "ZX81", "ZX81 Narrow",
             "Swiss 4", "Swiss Slanted 3", "Operator 2", "Operator Mono 2", "Vdu 3", "System 3", "CGA", "MSX 2", "Apple 2",
             "Campus", "Campus Quad", "Campus Slim", "Bay", "Prairie", "VGA Tall", "MDA Tall"),
    }.items() for name in names
}  # fmt: skip

#: A font with nothing but the invisible characters that Dolphin puts into names (``tools/build_fonts.py``)
BLANK = "Retheme Blank"
#: Fonts that lack them and stay as their makers published them. These take them from ``BLANK``, which is lower than any
#: of them. From another font, they would make lines up to 7 pixels higher.
LOOSE = frozenset({
    "DejaVu Sans Mono", "Kode Mono", "Archivo Narrow", "IBM Plex Sans", "IBM Plex Sans Condensed",
    "IBM Plex Serif", "IBM Plex Mono", "Atkinson Hyperlegible Next", "Atkinson Hyperlegible Mono",
})  # fmt: skip

FILE = "99-retheme.conf"
MULTIPLES = (1, 2, 3, 4)


def _match(tests: str, **edits: str) -> str:
    lines = "".join(f'    <edit name="{k}" mode="assign">{v}</edit>\n' for k, v in edits.items())
    return f'  <match target="font">\n{tests}{lines}  </match>\n'


def rule(folders: Sequence[str] = ()) -> str:
    """The file: the same for every theme."""
    out = [
        '<?xml version="1.0"?>\n<!DOCTYPE fontconfig SYSTEM "fonts.dtd">\n<fontconfig>\n',
        "  <!-- written by retheme: how its pixel fonts are drawn. fonts.conf comes first,\n"
        "       so that its rules for every font do not override these -->\n",
        '  <include ignore_missing="yes" prefix="xdg">fontconfig/fonts.conf</include>\n',
        *(f"  <dir>{escape(d)}</dir>\n" for d in folders),
    ]
    for family, pixels in PIXEL_FONTS.items():
        name = f'    <test name="family"><string>{escape(family)}</string></test>\n'
        out.append(_match(
            name, antialias="<bool>true</bool>", rgba="<const>none</const>",
            hinting="<bool>true</bool>", hintstyle="<const>hintmedium</const>",
            autohint="<bool>false</bool>",
        ))  # fmt: skip
        bold = '    <test name="weight" compare="more_eq"><const>bold</const></test>\n'
        out.append(_match(name + bold, autohint="<bool>true</bool>"))
        for size in (pixels * n for n in MULTIPLES):
            exact = f'    <test name="pixelsize" compare="eq"><double>{size}</double></test>\n'
            out.append(_match(name + exact, antialias="<bool>false</bool>", autohint="<bool>false</bool>"))
    out += (
        f'  <match target="pattern">\n    <test name="family" qual="any"><string>{escape(family)}</string></test>\n'
        f'    <edit name="family" mode="append" binding="same"><string>{BLANK}</string></edit>\n  </match>\n'
        for family in sorted(LOOSE)
    )
    out.append("</fontconfig>\n")
    return "".join(out)
