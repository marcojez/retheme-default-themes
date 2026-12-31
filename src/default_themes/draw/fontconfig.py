"""Fontconfig rules: how the pixel fonts are drawn.

At the sizes that fit their grid they are not smoothed at all. At others (headings, the
panel's clock) an unsmoothed pixel font has uneven strokes, so there it is smoothed in grey.
Letters always start on a whole pixel, so that equal ones look equal: that is what medium
hinting means to Qt. Bold is also fitted to whole pixels by FreeType's own hinter, which
makes headings crisp; regular text it would leave with stray dots.

System Settings writes rules for every font into ``fonts.conf``, which is read after this
folder and would win. So this file includes it first: a file is read only once, which leaves
these rules last without touching it. The name makes it last in the folder, too.
"""

from __future__ import annotations

from collections.abc import Sequence
from xml.sax.saxutils import escape

#: The pixel fonts and the size that fits their grid; matched by name, so one rule serves
#: every theme.
PIXEL_FONTS = {"Retheme Chicago": 14, "PR Number 3": 16} | {
    f"Retheme {name}": 16 for name in (
        "W95FA", "VGA", "Atari", "Topaz", "C64", "C64 Narrow", "Spectrum", "Spectrum Narrow",
        "ZX81", "ZX81 Narrow")
}  # fmt: skip

#: Later ones, with rules only in the themes that have them: one for all would make a new version of each
LATER = {"Retheme Swiss 2": 16, "Retheme Swiss Slanted": 16, "Retheme Operator": 16, "Retheme Operator Mono": 16,
         "Retheme Merlin": 15, "Retheme Screen": 15, "Retheme Vdu 2": 16, "Retheme System": 16,
         "Retheme CGA": 16, "Retheme MDA": 14, "Retheme MSX": 16}  # fmt: skip

#: A font with nothing but the invisible characters that Dolphin puts into names (``tools/build_fonts.py``)
BLANK = "Retheme Blank"
#: Fonts that lack them and stay as their makers published them. These take them from ``BLANK``, which is lower than any
#: of them. From another font, they would make lines up to 7 pixels higher.
LOOSE = frozenset({
    "PR Number 3", "Bedstead", "IBM 3270", "DejaVu Sans Mono", "Go Mono", "Kode Mono", "Archivo Narrow", "IBM Plex Sans",
    "IBM Plex Serif", "IBM Plex Mono", "Atkinson Hyperlegible Next", "Atkinson Hyperlegible Mono",
})  # fmt: skip

FILE = "99-retheme.conf"
MULTIPLES = (1, 2, 3, 4)


def _match(tests: str, **edits: str) -> str:
    lines = "".join(f'    <edit name="{k}" mode="assign">{v}</edit>\n' for k, v in edits.items())
    return f'  <match target="font">\n{tests}{lines}  </match>\n'


def rule(folders: Sequence[str] = (), later: Sequence[str] = (), loose: Sequence[str] = ()) -> str:
    """The file, with the rules for these fonts of ``LATER`` and of ``LOOSE``."""
    out = [
        '<?xml version="1.0"?>\n<!DOCTYPE fontconfig SYSTEM "fonts.dtd">\n<fontconfig>\n',
        "  <!-- written by retheme: how its pixel fonts are drawn. fonts.conf comes first,\n"
        "       so that its rules for every font do not override these -->\n",
        '  <include ignore_missing="yes" prefix="xdg">fontconfig/fonts.conf</include>\n',
        *(f"  <dir>{escape(d)}</dir>\n" for d in folders),
    ]
    for family, pixels in (PIXEL_FONTS | {name: LATER[name] for name in later}).items():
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
            out.append(_match(name + exact, antialias="<bool>false</bool>"))
    out += (
        f'  <match target="pattern">\n    <test name="family" qual="any"><string>{escape(family)}</string></test>\n'
        f'    <edit name="family" mode="append" binding="same"><string>{BLANK}</string></edit>\n  </match>\n'
        for family in loose
    )
    out.append("</fontconfig>\n")
    return "".join(out)
