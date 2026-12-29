import re

from default_themes.svg import Box, Sheet

LIGHT, DARK, FACE = "#ffffff", "#000000", "#c0c0c0"


def pixels(svg: str, name: str) -> dict[tuple[int, int], str]:
    """Rasterise an element made of whole-pixel rectangles; the first one fixes its bounds."""
    body = re.search(rf'<g id="{name}">(.*?)</g>', svg)[1]
    rects = re.findall(
        r'<rect x="(\d+)" y="(\d+)" width="(\d+)" height="(\d+)" fill="(#\w+)"( fill-opacity)?',
        body,
    )
    ox, oy, w, h = (int(v) for v in rects[0][:4])
    out = {}
    for x, y, rw, rh, fill, _ in rects[1:]:
        for i in range(int(rw)):
            for j in range(int(rh)):
                px = (int(x) - ox + i, int(y) - oy + j)
                assert 0 <= px[0] < w and 0 <= px[1] < h, f"{name} draws outside its bounds"
                out[px] = fill
    assert len(out) == w * h, f"{name} has holes"
    return out


def test_bevel_corners():
    sheet = Sheet()
    sheet.frame("b", Box(FACE, ((LIGHT, DARK),), 2))
    svg = sheet.text()
    assert pixels(svg, "b-topleft") == {(0, 0): LIGHT, (1, 0): LIGHT, (0, 1): LIGHT, (1, 1): FACE}
    # the dark side takes the corners where the two meet
    assert pixels(svg, "b-topright") == {(0, 0): LIGHT, (1, 0): DARK, (0, 1): FACE, (1, 1): DARK}
    assert pixels(svg, "b-bottomleft") == {(0, 0): LIGHT, (1, 0): FACE, (0, 1): DARK, (1, 1): DARK}
    assert pixels(svg, "b-bottomright") == {(0, 0): FACE, (1, 0): DARK, (0, 1): DARK, (1, 1): DARK}


def test_edges():
    sheet = Sheet()
    sheet.frame("b", Box(FACE, ((LIGHT, DARK),), 3))
    svg = sheet.text()
    assert [pixels(svg, "b-top")[0, y] for y in range(3)] == [LIGHT, FACE, FACE]
    assert [pixels(svg, "b-bottom")[0, y] for y in range(3)] == [FACE, FACE, DARK]
    assert [pixels(svg, "b-left")[x, 0] for x in range(3)] == [LIGHT, FACE, FACE]
    assert [pixels(svg, "b-right")[x, 0] for x in range(3)] == [FACE, FACE, DARK]


def test_elements_do_not_overlap():
    sheet = Sheet()
    for i in range(40):
        sheet.add(f"e{i}", 30 + i, 10 + i % 7, lambda c: None)
    cells = [
        tuple(int(v) for v in m)
        for m in re.findall(
            r'<g id="e\d+"><rect x="(\d+)" y="(\d+)" width="(\d+)" height="(\d+)"', sheet.text()
        )
    ]
    assert len(cells) == 40
    for i, (x, y, w, h) in enumerate(cells):
        for x2, y2, w2, h2 in cells[i + 1 :]:
            assert x + w <= x2 or x2 + w2 <= x or y + h <= y2 or y2 + h2 <= y
