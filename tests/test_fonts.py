"""The bundled pixel fonts, and the rules for drawing them."""

import json
import os
import subprocess
import sys
from importlib import resources
from pathlib import Path

import pytest
from PIL import Image, ImageDraw, ImageFont

from default_themes import make
from retheme import paths
from default_themes.draw.fontconfig import PIXEL_FONTS
from default_themes.theme import themes

SOURCES = Path(__file__).parent.parent / "tools/fonts"
FONTS = resources.files("default_themes").joinpath("data/fonts")
#: file name and the size the font was drawn for
FAMILY = {f.name: ImageFont.truetype(str(f), 16).getname()[0] for f in FONTS.iterdir()
          if f.name.endswith((".ttf", ".otf"))}  # fmt: skip
PIXEL = [(f, PIXEL_FONTS[family]) for f, family in FAMILY.items() if family in PIXEL_FONTS]


def draw(file: str, size: int, text: str) -> Image.Image:
    image = Image.new("1", (size * (len(text) + 1), size * 3))
    pen = ImageDraw.Draw(image)
    pen.fontmode = "1"
    pen.text((0, size), text, font=ImageFont.truetype(str(FONTS / file), size), fill=1)
    return image


#: draws overlapping boxes, and must not be changed
AS_IT_IS = "PRNumber3.ttf"
OURS = [p for p in PIXEL if p[0] != AS_IT_IS]


def test_the_font_that_must_not_be_changed_keeps_its_name():
    """A changed copy would have to be renamed."""
    assert FAMILY[AS_IT_IS] == "PR Number 3"
    assert (SOURCES / AS_IT_IS).read_bytes() == (FONTS / AS_IT_IS).read_bytes()


#: what a font's own licence field starts with, and the file with the full text
LICENCES = {
    "This Font Software is licensed under the SIL Open Font License, Version 1.1":
        "LICENSE-OFL-1.1.txt",
    "Creative Commons Attribution-ShareAlike 4.0": "LICENSE-CC-BY-SA-4.0.txt",
    "Public domain (Unlicense)": "LICENSE-Unlicense.txt",
    "Public domain": "LICENSE-ChicagoFLF.txt",
    "Copyright 2015 ntwk": "LICENSE-Atarist.txt",
    "Copyright (c) 2016 Bigelow & Holmes": "LICENSE-Go-fonts.txt",
}


@pytest.mark.parametrize("file", sorted(set(FAMILY) - {AS_IT_IS}))
def test_fonts_say_whose_they_are_and_may_be_passed_on(file):
    ttf = pytest.importorskip("fontTools.ttLib").TTFont(str(FONTS / file))
    says = {n.nameID: n.toUnicode() for n in ttf["name"].names}
    text = next(t for start, t in LICENCES.items() if says[13].startswith(start))
    assert (FONTS / text).is_file() and says[0]
    assert ttf["OS/2"].fsType == 0, "limits embedding"
    listed = (FONTS / "README.md").read_text()
    assert f"`{file}`" in listed
    if text == "LICENSE-OFL-1.1.txt":  # each copyright line has to come with the licence
        assert f"{file}:" in (FONTS / text).read_text()
    reserved = "Selawik"  # only unchanged copies may use this name
    assert not any(reserved in says.get(n, "") for n in (1, 3, 4, 6, 16, 18, 21))


def test_fonts_have_the_characters_of_their_users():
    """In the same style: from elsewhere they would be smoothed, and of another size."""
    ttlib = pytest.importorskip("fontTools.ttLib")
    text = "àèéìòùÀÈÉÌÒÙçñöüßąęłőžşğ€…–—“”„‘’«»•·×°→← Ελλάδα" + "".join(map(chr, range(33, 127)))
    for file, _ in OURS:
        has = ttlib.TTFont(str(FONTS / file)).getBestCmap()
        assert not [c for c in text if ord(c) not in has], file


def test_fonts_have_what_dolphin_puts_into_names():
    """KStringHandler::preProcessWrap says with them where a line may end. Taken from another font, they make lines higher."""
    ttlib = pytest.importorskip("fontTools.ttLib")
    unchanged = {AS_IT_IS, "bedstead.otf"}
    files = [f for f in Path(str(FONTS)).parent.glob("*/*.[ot]tf") if f.name not in unchanged]
    assert len(files) > 20
    for file in files:
        assert {0x200B, 0x2060} <= set(ttlib.TTFont(file).getBestCmap()), file.name


def test_every_font_file_is_there():
    assert {f for t in themes().values() for f in t.recipe.fonts} == set(FAMILY)
    assert set(PIXEL_FONTS) <= set(FAMILY.values())


@pytest.mark.parametrize(("file", "native"), PIXEL)
def test_letters_are_not_torn_at_any_size(file, native):
    for size in range(native, 49):
        image = draw(file, size, "BEHIKLTbdhkl")
        left, top, right, bottom = image.getbbox()
        for y in range(top, bottom):
            assert image.crop((left, y, right, y + 1)).getbbox(), f"blank row at {size} px"


@pytest.mark.parametrize(("file", "native"), OURS)
def test_double_size_is_the_same_picture(file, native):
    """Nothing is moved: neither letters nor accents."""
    for text in ("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", "0123456789",
                 "àèéìòùÀÈÉÌÒÙçñüöäß€"):  # fmt: skip
        small, large = draw(file, native, text), draw(file, 2 * native, text)
        assert small.resize(large.size, Image.Resampling.NEAREST).tobytes() == large.tobytes()


LOOK = """
import json
import sys
from collections import Counter
from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QColor, QFont, QFontMetricsF, QImage, QPainter
from PyQt6.QtWidgets import QApplication

app = QApplication([])


fonts = json.loads(sys.argv[1])
TEXT = "Perché più città ÀÈÌÒÙ (Apri cartella) 0123 &%€@"


def sized(family, bold, size):
    font = QFont(family)
    font.setPixelSize(size)
    font.setBold(bold)
    return font


def shades(family, bold, size, x):
    image = QImage(size * 60, size * 3, QImage.Format.Format_RGB32)
    image.fill(QColor("white"))
    font = sized(family, bold, size)
    painter = QPainter(image)
    painter.setFont(font)
    painter.drawText(QPointF(4 + x, size * 2), TEXT)
    painter.end()
    data = image.constBits().asstring(image.sizeInBytes())
    return Counter({p & 0xFFFFFF: n for p, n in Counter(memoryview(data).cast("I")).items()})


for family, native in fonts.items():
    for bold in (False, True):
        for x in (0, 0.25, 0.5, 0.75):
            for size in (native, 2 * native):
                if shades(family, bold, size, x) .keys() != {0, 0xFFFFFF}:
                    sys.exit(f"{family} is blurred at {size} px, {x} px off")
        heading = shades(family, bold, 20, 0)
        if len(heading) < 3:
            sys.exit(f"{family} has uneven strokes at 20 px")
        if any(len({c >> 16, c >> 8 & 255, c & 255}) > 1 for c in heading):
            sys.exit(f"{family} has coloured edges")
        width = QFontMetricsF(sized(family, bold, 20)).horizontalAdvance("n")
        if width != round(width):
            sys.exit(f"{family} starts letters between pixels at 20 px")

signs = "".join(map(chr, range(33, 127))) + "àèéìòùÀÈÉÌÒÙçñöüß€…–—“”‘’«»•·×°→"
for description in json.loads(sys.argv[2]):
    font = QFont()
    font.fromString(description)
    for sign in signs:
        image = QImage(80, 60, QImage.Format.Format_RGB32)
        image.fill(QColor("white"))
        painter = QPainter(image)
        painter.setFont(font)
        painter.drawText(20, 40, sign)
        painter.end()
        if set(image.constBits().asstring(image.sizeInBytes())) == {255}:
            sys.exit(f"{font.family()} shows nothing for {sign}")

for size in (18, 20, 22, 24, 26):
    heading = shades("Retheme W95FA", True, size, 0)
    grey = sum(n for c, n in heading.items() if c not in (0, 0xFFFFFF))
    if grey > heading[0]:
        sys.exit(f"bold headings are soft at {size} px")
"""

SYSTEM_SETTINGS = "".join(
    f'<match target="font"><edit mode="assign" name="{name}">{value}</edit></match>'
    for name, value in (
        ("rgba", "<const>rgb</const>"), ("hinting", "<bool>true</bool>"),
        ("hintstyle", "<const>hintslight</const>"), ("antialias", "<bool>true</bool>"),
    )
)  # fmt: skip


@pytest.mark.parametrize("theirs", [SYSTEM_SETTINGS, None])
def test_text_is_exact_and_headings_are_smooth(home, theirs):
    """In Qt, whatever System Settings turned on for every font."""
    pytest.importorskip("PyQt6")
    wanted = {f: c for t in themes().values() for f, c in make.fonts(t).items()}
    for name, content in wanted.items():
        path = paths.place(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    if theirs:
        fonts_conf = home / ".config/fontconfig/fonts.conf"
        fonts_conf.write_text(f"<fontconfig>{theirs}</fontconfig>")
    used = {f.kde() for t in themes().values()
            for f in (t.recipe.ui, t.recipe.title, t.recipe.mono)}  # fmt: skip
    descriptions = json.dumps(sorted(used))
    run = subprocess.run(
        [sys.executable, "-c", LOOK, json.dumps(PIXEL_FONTS), descriptions], capture_output=True, text=True, timeout=60,
        env={**os.environ, "QT_QPA_PLATFORM": "offscreen"},
    )  # fmt: skip
    assert run.returncode == 0, run.stderr
