"""The bundled pixel fonts, and the rules for drawing them."""

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import unicodedata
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
    "Retheme3270-Regular.ttf": "6c36f43d6f87",
    "RethemeApple2-Regular.ttf": "20edcbba6fd4",
    "RethemeBay-Regular.ttf": "f2c9244aa40b",
    "RethemeBedstead-Regular.otf": "45160048c648",
    "RethemeBeam-Regular.ttf": "e423bae3cd34",
    "RethemeBlank-Regular.ttf": "d9b442a0ee93",
    "RethemeCampus-Bold.ttf": "03bf5ec2d0e3",
    "RethemeCampus-Regular.ttf": "46e7851c529b",
    "RethemeCampusQuad-Regular.ttf": "71f56bbb502d",
    "RethemeCampusSlim-Regular.ttf": "f8b1e90f0877",
    "RethemeCga-Regular.ttf": "cf5f3f86b241",
    "RethemeGateMono-Regular.ttf": "3767c5cf4af5",
    "RethemeGateSans-Bold.ttf": "5f03988706ab",
    "RethemeGateSans-Regular.ttf": "74398cd08094",
    "RethemeIosevka2-Bold.ttf": "dd631db4618c",
    "RethemeIosevka2-Light.ttf": "2e51fbd2c39b",
    "RethemeIosevka2-Regular.ttf": "4f1bd23246eb",
    "RethemeMdaTall-Regular.ttf": "fad90e79fdc3",
    "RethemeMerlin3-Bold.ttf": "e18e9e893479",
    "RethemeMerlin3-Regular.ttf": "21ed040072b4",
    "RethemeMsx2-Regular.ttf": "0b535394844c",
    "RethemeOperator2-Bold.ttf": "5107e0236d23",
    "RethemeOperator2-Regular.ttf": "c663614c4b12",
    "RethemeOperatorMono2-Bold.ttf": "40fbd0c23eee",
    "RethemeOperatorMono2-Regular.ttf": "7e36631d9f8e",
    "RethemePrairie-Regular.ttf": "da2ec842866e",
    "RethemeScreen3-Bold.ttf": "c870a46971cd",
    "RethemeScreen3-Regular.ttf": "095a4c764ef2",
    "RethemeSwiss4-Bold.ttf": "fc25847deee3",
    "RethemeSwiss4-Regular.ttf": "f7c8c45e54c3",
    "RethemeSwissSlanted3-Bold.ttf": "32d81c851eb5",
    "RethemeSwissSlanted3-Regular.ttf": "41e8a09f6320",
    "RethemeSystem3-Regular.ttf": "7b8808d6f3e5",
    "RethemeVdu3-Regular.ttf": "03bac50d2570",
    "RethemeVgaTall-Regular.ttf": "3946319147f6",
    "RethemeWideSlab4-Regular.ttf": "477b7b3d1c92",
}


def test_changed_fonts_have_another_name():
    """retheme does not replace a font that is there. A changed one needs a new number: file, family and folder (``extras.py``)."""
    files = [f for f in Path(str(FONTS)).parent.glob("*/*.[ot]tf") if f.parent.name != "fonts"]
    assert {f.name: hashlib.sha256(f.read_bytes()).hexdigest()[:12] for f in files} == RELEASED


def _rows(file: Path, size: int, text: str) -> dict[str, list[tuple[int, ...]]]:
    """Each character's rows of dots, at the size of the font's grid."""
    from PIL import Image, ImageDraw, ImageFont

    font = ImageFont.truetype(str(file), size)
    wide, high, out = round(font.getlength("M")), sum(font.getmetrics()), {}
    for c in text:
        dots = Image.new("1", (wide, high))
        pen = ImageDraw.Draw(dots)
        pen.fontmode = "1"
        pen.text((0, 0), c, 1, font=font)
        out[c] = [tuple(int(bool(dots.getpixel((x, y)))) for x in range(wide)) for y in range(high)]
    return out


def test_text_modes_have_the_shape_of_their_screens():
    """80 by 25 characters filled 4:3, so each was 2.4 times as high as wide. Lines are as thin as before, and letters do not touch."""
    pytest.importorskip("PIL.ImageFont")

    def thick(rows: list[tuple[int, ...]]) -> int:
        return sum(a == b and sum(a) >= 5 for a, b in zip(rows, rows[1:], strict=False))

    text = "".join(map(chr, range(33, 127)))
    for name, old in (("VgaTall", "PxPlus_IBM_VGA_8x16.ttf"), ("MdaTall", "PxPlus_IBM_EGA_8x14.ttf")):
        now = _rows(Path(str(FONTS)).parent / f"tall/Retheme{name}-Regular.ttf", 16, text)
        before = _rows(SOURCES / old, 16, text)
        for c in text:
            assert (len(now[c][0]), len(now[c])) == (8, 19), name
            assert [r for i, r in enumerate(now[c]) if not i or r != now[c][i - 1]] == [
                r for i, r in enumerate(before[c]) if not i or r != before[c][i - 1]], f"{name}: {c} has another shape"  # fmt: skip
            assert c in "*_" or not all(any(r[x] for r in now[c]) for x in (0, 7)), f"{name}: {c} touches its neighbours"
            if c not in "MNQWmw@#%":  # full of dots, however they are drawn
                assert thick(now[c]) == thick(before[c]), f"{name}: a line of {c} is thicker"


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
    for file in ("apple/RethemeApple2-Regular.ttf", "bedstead/RethemeBedstead-Regular.otf"):
        has = ttlib.TTFont(data / file).getBestCmap()
        assert not [chr(c) for c in EUROPE if c not in has], file
    drawn = [line.split(" ") for line in (SOURCES / "apple2.txt").read_text(encoding="utf-8").splitlines()]
    assert {name for name, *_ in drawn} >= set(map(chr, range(33, 127)))


def test_fonts_have_greek_and_cyrillic():
    """All that are drawn in pixels: from another font, letters are smoothed, and may be higher or lower than a line."""
    ttlib = pytest.importorskip("fontTools.ttLib")
    seen = set()
    for file in Path(str(FONTS)).parent.glob("*/*.[ot]tf"):
        font = ttlib.TTFont(file)
        family = font["name"].getDebugName(16) or font["name"].getDebugName(1)
        if family in PIXEL_FONTS or family in ("Retheme VT323", "Retheme 3270", "Retheme Go", "Retheme Bedstead", "Retheme Iosevka 2"):
            seen.add(family)
            assert not [chr(c) for c in EUROPE + OTHERS if c not in font.getBestCmap() and chr(c) not in "ŉſ"], file.name
    assert len(seen) == len(PIXEL_FONTS) + 5


def test_greek_words_are_in_one_font():
    """MSX, the Atari and others only had a few letters, for maths. These give way to a whole alphabet."""
    ttlib = pytest.importorskip("fontTools.ttLib")
    pen = pytest.importorskip("fontTools.pens.recordingPen").DecomposingRecordingPen
    greek = [c for c in OTHERS if c < 0x400]
    data = Path(str(FONTS)).parent
    for file in data.glob("*/*.[ot]tf"):
        has = [c for c in greek if c in ttlib.TTFont(file).getBestCmap()]
        assert len(has) in (0, len(greek)), file.name
    spec = importlib.util.spec_from_file_location("build_fonts", SOURCES.parent / "build_fonts.py")
    tool = importlib.util.module_from_spec(spec)
    sys.modules["build_fonts"] = tool  # for its dataclasses
    spec.loader.exec_module(tool)

    def moved(points) -> set:
        left, low = min(x for x, _ in points), min(y for _, y in points)
        return {(x - left, y - low) for x, y in points}

    some = 0
    for font in (f for group in vars(tool).values() if isinstance(group, tuple) for f in group if isinstance(f, tool.Pixels)):
        own = tool.read(font.source)
        few = [ord(c) for c in "αδεσ" if ord(c) in own]
        if not few or sum(c in own for c in greek) > 60:
            continue
        some += 1
        built = ttlib.TTFont(next(data.glob(f"*/{font.out}")))
        glyphs, cmap = built.getGlyphSet(), built.getBestCmap()
        for code in few:
            lines = pen(glyphs)
            glyphs[cmap[code]].draw(lines)
            now = moved([at for _, args in lines.value for at in args])
            assert now != moved([(x * tool.PIXEL, y * tool.PIXEL) for line in tool.outlines(own[code][0]) for x, y in line]), (
                f"{font.out}: {chr(code)}")
    assert some >= 2


#: Letters that may look alike: because languages draw them alike, or because eight rows are too few for a difference
ALIKE = ("ÐðĐđ", "ŞşȘș", "ŢţȚț", "Il", "ĔĕĚě", "ÍíĹĺĿŀ")


def test_no_letter_looks_like_another():
    """IBM 3270's ŋ was an n, Chicago's Ä an A, and W95FA's ý a y. Nobody saw it, as all tests were in Italian and English."""
    ttlib = pytest.importorskip("fontTools.ttLib")
    pen = pytest.importorskip("fontTools.pens.recordingPen").DecomposingRecordingPen
    letters = [chr(c) for c in EUROPE + OTHERS if chr(c).isalpha()]
    for file in Path(str(FONTS)).parent.glob("*/*.[ot]tf"):
        font = ttlib.TTFont(file)
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()

        def drawn(letter: str) -> str:
            lines = pen(glyphs)
            glyphs[cmap[ord(letter)]].draw(lines)
            return str(lines.value)

        look = {letter: drawn(letter) for letter in letters if ord(letter) in cmap}
        for letter, lines in look.items():  # an accent is there
            base = unicodedata.normalize("NFD", letter)[0]
            assert base == letter or base not in look or look[base] != lines, f"{file.name}: {letter} is {base}"
        same = {}
        for letter in look:
            if letter <= "\u024f":
                same.setdefault(look[letter], []).append(letter)
        for group in same.values():
            alike = {next((k for k in ALIKE if x in k), x).lower() for x in group}
            if "Cga" not in file.name and "ZX81" not in file.name:  # IBM drew ã like ā, and the ZX81 has no small letters
                assert len(alike) == 1, f"{file.name}: {''.join(group)}"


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
#: Greek and Cyrillic, as far as today's languages of Europe have them
OTHERS = [c for c in (*range(0x386, 0x3CF), *range(0x400, 0x460), 0x490, 0x491) if chr(c).isalpha()]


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
        ours[family] = "".join(chr(c) for c in EUROPE + OTHERS if c in font.getBestCmap())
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
