"""What can only be seen in a picture of the running desktop, measured in the previews (``tools/previews.sh``)."""

import io
from importlib import resources

import pytest
from PIL import Image, ImageFont

from default_themes.draw.titlebars import FAMILIES
from default_themes.theme import themes
from test_themes import bundled

LEFT, TOP, RIGHT = 556, 222, 1330  # where the window in front begins, a little before it, and ends
WINDOW = 8  # its first row in there
#: letters made of pixels, which look the same wherever they are
DOTS = [t for t in themes().values() if t.recipe.title.pixels and (t.recipe.title.family, False) in bundled()]


def _rgb(colour: str) -> tuple[int, ...]:
    return tuple(int(colour[i : i + 2], 16) for i in (1, 3, 5))


def _letter(data: bytes, size: int, letter: str) -> list[str]:
    """Its rows, "1" where it is black."""
    mask = ImageFont.truetype(io.BytesIO(data), size).getmask(letter, mode="1")
    wide, _ = mask.size
    dots = ["1" if mask[i] else "0" for i in range(len(mask))]
    rows = ["".join(dots[i : i + wide]) for i in range(0, len(dots), wide)]
    return [row[:-3] for row in rows if "1" in row]  # where the next letter begins, if they are slanted


@pytest.mark.parametrize("t", DOTS, ids=lambda t: t.id)
def test_titles_are_in_the_middle_of_the_bar(t):
    """As much room above the capitals as below them, or a pixel more or less."""
    font, frame = t.recipe.title, FAMILIES[t.recipe.relief](t)[0]
    file = resources.files("default_themes").joinpath(f"data/previews/{t.id}.png")
    image = Image.open(io.BytesIO(file.read_bytes())).convert("RGB").crop((LEFT, TOP, RIGHT, TOP + frame.top + 16))
    data = bundled().get((font.family, font.weight >= 600)) or bundled()[font.family, False]
    letter, ink = _letter(data, int(font.pixels), "D"), _rgb(t.title_text)
    rows = ["".join("1" if image.getpixel((x, y)) == ink else "0" for x in range(image.width)) for y in range(image.height)]
    found = [(x, y) for y in range(len(rows) - len(letter)) for x in range(1, image.width - len(letter[0]))
             if rows[y].startswith(letter[0], x) and all(rows[y + i].startswith(row, x) for i, row in enumerate(letter))]  # fmt: skip
    assert found, "no title with a D in it"
    x, y = found[0]
    # the bar's colours beside the letter, evened out: some bars are marbled
    column = [tuple(sum(image.getpixel((x - i, j))[part] for i in range(2, 6)) / 4 for part in range(3)) for j in range(image.height)]

    edge = 200 if t.id == "veranda" else 60  # its dots get denser from row to row, and only the line below is an edge

    def room(step: int, at: int) -> int:
        free = 0
        while WINDOW <= at + step < len(column) and sum(abs(a - b) for a, b in zip(column[at], column[at + step], strict=True)) < edge:
            at, free = at + step, free + 1
        return free

    above, below = room(-1, y), room(1, y + len(letter) - 1)
    above, below = above + frame.raised, below - frame.raised  # where the original has them higher, in a low bar
    assert abs(above - below) <= 1, f"{above} pixels above the capitals, {below} below"
