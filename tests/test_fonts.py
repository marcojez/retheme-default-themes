"""The bundled pixel fonts, and the rules for drawing them."""

import hashlib
import json
import os
import subprocess
import sys
from importlib import resources
from pathlib import Path

import pytest
from PIL import Image, ImageDraw, ImageFont

from default_themes import extras, make
from retheme import paths
from default_themes.draw import fontconfig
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


@pytest.mark.parametrize("file", sorted(FAMILY))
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
    for file, _ in PIXEL:
        has = ttlib.TTFont(str(FONTS / file)).getBestCmap()
        assert not [c for c in text if ord(c) not in has], file


def test_fonts_have_what_dolphin_puts_into_names():
    """KStringHandler::preProcessWrap says with them where a line may end. Taken from another font, they make lines higher."""
    ttlib = pytest.importorskip("fontTools.ttLib")
    files = [*Path(str(FONTS)).parent.glob("*/*.[ot]tf")]
    assert len(files) > 20
    for file in files:
        assert {0x200B, 0x2060} <= set(ttlib.TTFont(file).getBestCmap()), file.name


#: fonts in folders of their own, as they are: none of them reaches anybody who has a file of this name
RELEASED = {
    "Retheme-Sans-2-Bold.ttf": "22d283cef61f",
    "RethemeApple-Regular.ttf": "19da409d4474",
    "RethemeBedstead-Regular.otf": "45160048c648",
    "RethemeBlank-Regular.ttf": "d9b442a0ee93",
    "RethemeCga-Regular.ttf": "cf5f3f86b241",
    "RethemeIosevka2-Bold.ttf": "dd631db4618c",
    "RethemeIosevka2-Light.ttf": "2e51fbd2c39b",
    "RethemeIosevka2-Regular.ttf": "4f1bd23246eb",
    "RethemeMda-Regular.ttf": "22dd7c21b6d5",
    "RethemeMerlin2-Bold.ttf": "f83e7e015e71",
    "RethemeMerlin2-Regular.ttf": "8edd4cac384f",
    "RethemeMsx-Regular.ttf": "fc48d199f4e8",
    "RethemeOperator-Bold.ttf": "9f0fa91bdbd0",
    "RethemeOperator-Regular.ttf": "064dbb7d5955",
    "RethemeOperatorMono-Bold.ttf": "aef95ae0f1b7",
    "RethemeOperatorMono-Regular.ttf": "5999fb0579d9",
    "RethemeScreen2-Bold.ttf": "3fba3a07df04",
    "RethemeScreen2-Regular.ttf": "db2008452ddb",
    "RethemeSwiss3-Bold.ttf": "b960e6c49a58",
    "RethemeSwiss3-Regular.ttf": "a24ef463cdc3",
    "RethemeSwissSlanted2-Bold.ttf": "1509176385e2",
    "RethemeSwissSlanted2-Regular.ttf": "fe6320d3fbf6",
    "RethemeSystem2-Regular.ttf": "a9b59ccb4756",
    "RethemeVdu2-Regular.ttf": "628702fd66ec",
    "RethemeWideSlab3-Regular.ttf": "fa3b852ad7d9",
}


def test_changed_fonts_have_another_name():
    """retheme does not replace a font that is there. A changed one needs a new number: file, family and folder (``extras.py``)."""
    files = [f for f in Path(str(FONTS)).parent.glob("*/*.[ot]tf") if f.parent.name != "fonts"]
    assert {f.name: hashlib.sha256(f.read_bytes()).hexdigest()[:12] for f in files} == RELEASED


def test_capitals_have_room_above_them():
    """Where a button is too low for its frame, as in Kate's status bar, two rows of its text are cut off."""
    ttlib = pytest.importorskip("fontTools.ttLib")
    used, seen = {t.recipe.ui.family for t in themes().values() if t.recipe.ui.pixels}, set()
    for file in Path(str(FONTS)).parent.glob("*/*.[ot]tf"):
        font = ttlib.TTFont(file)
        family = font["name"].getDebugName(16) or font["name"].getDebugName(1)
        if family in used:
            seen.add(family)
            assert font["hhea"].ascent - font["OS/2"].sCapHeight >= font["head"].unitsPerEm / 8, file.name
    assert len(seen) > 12


def test_every_font_in_use_has_them_or_gets_them():
    """A font that is new to the themes has to be in one of these groups: measure a line with and without them."""
    ttlib = pytest.importorskip("fontTools.ttLib")
    has_them = {"DejaVu Sans", "DejaVu Sans Condensed"}
    for file in Path(str(FONTS)).parent.glob("*/*.[ot]tf"):
        font = ttlib.TTFont(file)
        if {0x200B, 0x2060} <= set(font.getBestCmap()):
            has_them.add(font["name"].getDebugName(16) or font["name"].getDebugName(1))
    assert not has_them & fontconfig.LOOSE
    used = {family for t in themes().values() for family in t.families}
    assert used <= has_them | fontconfig.LOOSE, used - has_them - fontconfig.LOOSE
    assert fontconfig.LOOSE <= used
    for t in themes().values():
        loose = fontconfig.LOOSE & set(t.families)
        assert (fontconfig.BLANK in extras.names(t)) == bool(loose), t.id


def test_apple_and_teletext_have_all_letters_of_europe():
    """From another font they would be smoothed, and higher than a line. The two are drawn or completed here."""
    ttlib = pytest.importorskip("fontTools.ttLib")
    data = Path(str(FONTS)).parent
    for file in ("apple/RethemeApple-Regular.ttf", "bedstead/RethemeBedstead-Regular.otf"):
        has = ttlib.TTFont(data / file).getBestCmap()
        assert not [chr(c) for c in EUROPE if c not in has], file
    drawn = [line.split(" ") for line in (SOURCES / "apple2.txt").read_text(encoding="utf-8").splitlines()]
    assert {name for name, *_ in drawn} >= set(map(chr, range(33, 127)))


def test_cedillas_and_commas_are_below_the_letter():
    ttlib = pytest.importorskip("fontTools.ttLib")
    bounds = pytest.importorskip("fontTools.pens.boundsPen").BoundsPen
    for file in Path(str(FONTS)).parent.glob("*/*.[ot]tf"):
        font = ttlib.TTFont(file)
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
        for letter in "ÇçŞşŢţȘșȚțĄąĘęĶķĻļŅņŖŗ":
            if ord(letter) in cmap:
                pen = bounds(glyphs)
                glyphs[cmap[ord(letter)]].draw(pen)
                assert pen.bounds[1] < 0, f"{file.name}: {letter}"


LINES = """
from PyQt6.QtGui import QFont, QFontInfo, QTextLayout
from PyQt6.QtWidgets import QApplication

app = QApplication([])
for family in ("Bedstead",):
    font, heights = QFont(family), []
    font.setPixelSize(16)
    assert QFontInfo(font).family() == family
    for name in ("notes about.txt", "notes\\u200b about\\u2060.\\u200btxt"):
        layout = QTextLayout(name, font)
        layout.beginLayout()
        line = layout.createLine()
        line.setLineWidth(9999)
        layout.endLayout()
        heights.append(line.height())
    assert heights == [16, 16], (family, heights)
"""


def test_lines_of_names_are_as_high_as_others(home, monkeypatch):
    """In Qt, for fonts that lack Dolphin's invisible characters."""
    pytest.importorskip("PyQt6")
    folder = paths.data() / "fonts"
    folder.mkdir(parents=True, exist_ok=True)
    data = Path(str(FONTS)).parent
    monkeypatch.setattr(fontconfig, "LOOSE", {"Bedstead"})  # as its author published it, which no theme uses
    for file in (SOURCES / "bedstead.otf", data / "blank/RethemeBlank-Regular.ttf"):
        (folder / Path(str(file)).name).write_bytes(Path(str(file)).read_bytes())
    conf = home / ".config/fontconfig/conf.d" / fontconfig.FILE
    conf.parent.mkdir(parents=True, exist_ok=True)
    conf.write_text(fontconfig.rule())
    run = subprocess.run([sys.executable, "-c", LINES], capture_output=True, text=True, timeout=60,
                         env={**os.environ, "QT_QPA_PLATFORM": "offscreen"})  # fmt: skip
    assert run.returncode == 0, run.stderr


DEPTH = """
import json
import sys
from PyQt6.QtGui import QFont, QFontInfo, QFontMetrics, QImage, QPainter
from PyQt6.QtWidgets import QApplication

app = QApplication([])
for description, letters in json.loads(sys.argv[1]).items():
    font = QFont()
    font.fromString(description)
    assert QFontInfo(font).family() == font.family(), font.family()
    metrics = QFontMetrics(font)
    for letter in letters:
        image = QImage(80, 120, QImage.Format.Format_Grayscale8)
        image.fill(255)
        painter = QPainter(image)
        painter.setFont(font)
        painter.drawText(20, 60, letter)
        painter.end()
        rows, width = image.constBits().asstring(image.sizeInBytes()), image.bytesPerLine()
        outside = [y for y in range(120) if not 60 - metrics.ascent() <= y < 60 + metrics.descent()]
        if any(min(rows[y * width : y * width + 80]) < 128 for y in outside):
            sys.exit(f"{font.family()}: {letter} is higher or lower than a line")
"""


#: of all languages that are written with Latin letters in Europe
EUROPE = [c for c in (*range(33, 127), *range(0xA1, 0x180), *range(0x218, 0x21C)) if c != 0xAD]


def test_letters_fit_into_a_line(home):
    """What reaches out of it is cut off in labels, which are exactly one line high: accents above, cedillas below."""
    ttlib = pytest.importorskip("fontTools.ttLib")
    pytest.importorskip("PyQt6")
    folder, ours = paths.data() / "fonts", {}
    folder.mkdir(parents=True, exist_ok=True)
    for file in Path(str(FONTS)).parent.glob("*/*.[ot]tf"):
        (folder / file.name).write_bytes(file.read_bytes())
        font = ttlib.TTFont(file)
        family = font["name"].getDebugName(16) or font["name"].getDebugName(1)
        ours[family] = "".join(chr(c) for c in EUROPE if c in font.getBestCmap())
    conf = home / ".config/fontconfig/conf.d" / fontconfig.FILE
    conf.parent.mkdir(parents=True, exist_ok=True)
    conf.write_text(fontconfig.rule())
    used = {t.recipe.ui.kde(): ours[t.recipe.ui.family] for t in themes().values() if t.recipe.ui.family in ours}
    run = subprocess.run([sys.executable, "-c", DEPTH, json.dumps(used)], capture_output=True, text=True, timeout=60,
                         env={**os.environ, "QT_QPA_PLATFORM": "offscreen"})  # fmt: skip
    assert run.returncode == 0, run.stderr


def test_all_themes_have_the_same_rule():
    """There is one place for it. Whichever theme is installed or updated last puts its own there, while another is in use."""
    name = f"config/fontconfig/conf.d/{fontconfig.FILE}"
    found = {t.id: make.fonts(t) for t in themes().values()}
    assert {files[name] for files in found.values() if files} == {fontconfig.rule().encode()}
    for t in themes().values():
        needs = set(t.families) & (fontconfig.PIXEL_FONTS.keys() | fontconfig.LOOSE)
        assert name in found[t.id] or not (needs or t.recipe.fonts), t.id
        assert {f"data/fonts/retheme/{f}" for f in t.recipe.fonts} <= set(found[t.id]), t.id


def test_every_font_file_is_there():
    assert {f for t in themes().values() for f in t.recipe.fonts} == set(FAMILY)
    beside = {f.name.partition("-")[0].removeprefix("Retheme").lower() for f in Path(str(FONTS)).parent.glob("*/*.[ot]tf")}
    for family in set(PIXEL_FONTS) - set(FAMILY.values()):
        assert family.removeprefix("Retheme").replace(" ", "").lower() in beside, family


@pytest.mark.parametrize(("file", "native"), PIXEL)
def test_letters_are_not_torn_at_any_size(file, native):
    for size in range(native, 49):
        image = draw(file, size, "BEHIKLTbdhkl")
        left, top, right, bottom = image.getbbox()
        for y in range(top, bottom):
            assert image.crop((left, y, right, y + 1)).getbbox(), f"blank row at {size} px"


@pytest.mark.parametrize(("file", "native"), PIXEL)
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
    wanted |= {f"data/fonts/{f.parent.name}/{f.name}": f.read_bytes() for f in Path(str(FONTS)).parent.glob("*/*.[ot]tf")}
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
