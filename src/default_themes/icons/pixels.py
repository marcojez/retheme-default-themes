"""Pictures made of characters, and the SVG files made of them.

``data/icons/*.txt`` has a heading for each picture, its name and size, and a line for each row. A look
says what the characters are painted with: a colour, one that follows the colour scheme (``TEXT``,
``BACK``), or two that alternate.
"""

from __future__ import annotations

import functools
import itertools
from collections.abc import Callable, Hashable, Iterable, Mapping, Sequence
from typing import TYPE_CHECKING

from default_themes import icons

if TYPE_CHECKING:
    from PIL import Image

Picture = tuple[str, ...]
#: the dots that a folder's sign has, by their place
Sign = dict[tuple[int, int], str]
#: what the characters are painted with
Look = Mapping[str, "str | tuple[str, str]"]
TEXT, BACK = "text", "back"
#: how KDE's programs find the parts of a picture that take the colours of the text and what is behind it
_CLASSES = {TEXT: ("ColorScheme-Text", "#000000"), BACK: ("ColorScheme-Background", "#ffffff")}

#: the sixteen colours of VGA
VGA = {"#": "#000000", "o": "#ffffff", "-": "#c0c0c0", "=": "#808080", "y": "#ffff00", "Y": "#808000",
       "b": "#0000ff", "B": "#000080", "c": "#00ffff", "C": "#008080", "r": "#ff0000", "R": "#800000",
       "g": "#00ff00", "G": "#008000", "m": "#ff00ff", "M": "#800080"}  # fmt: skip
#: and of EGA, which PCs had before
EGA = VGA | {"-": "#aaaaaa", "=": "#555555", "y": "#ffff55", "Y": "#aa5500", "b": "#5555ff", "B": "#0000aa", "c": "#55ffff", "C": "#00aaaa",
             "r": "#ff5555", "R": "#aa0000", "g": "#55ff55", "G": "#00aa00", "m": "#ff55ff", "M": "#aa00aa"}  # fmt: skip
#: the same in one colour, on whatever is behind: dark ones are drawn, light ones not, others half
INK: Look = {
    **dict.fromkeys("#BRGM=", TEXT), **dict.fromkeys("bCrY", (BACK, TEXT)), **dict.fromkeys("o-ycgm", BACK),
}  # fmt: skip


@functools.cache
def pictures(file: str) -> dict[tuple[str, int], Picture]:
    """Name and size -> the picture."""
    out: dict[tuple[str, int], Picture] = {}
    for block in icons.data(file).split("\n\n")[1:]:
        heading, *rows = block.strip("\n").split("\n")
        name, size = heading.split()
        if len(rows) != int(size) or any(len(row) != int(size) for row in rows):
            raise ValueError(f"{file}: {heading} has another size")
        out[name, int(size)] = tuple(rows)
    return out


@functools.cache
def lines() -> tuple[dict[str, Picture], dict[str, str]]:
    """The line icons made of Breeze's, as actions/16/edit-copy, and which others are the same."""
    drawn, same = {}, {}
    for line in icons.data("breeze.txt").splitlines():
        name, _, rest = line.partition(" ")
        if rest.startswith("= "):
            same[name] = rest[2:]
            continue
        size = int(name.split("/")[1])
        step = (size + 3) // 4
        rows = (int(rest[i : i + step], 16) for i in range(0, len(rest), step))
        drawn[name] = tuple(f"{row:0{size}b}".replace("0", ".").replace("1", "#") for row in rows)
    return drawn, same


def closer(picture: Picture, size: int) -> Picture | None:
    """Without the space around it, if it then fits into this size: in the middle if possible, as Breeze's of 22 pixels do."""
    dots = [(x, y) for y, row in enumerate(picture) for x, character in enumerate(row) if character != "."]
    usual, starts = (len(picture) - size) // 2, []
    for ends in zip(*dots, strict=True):
        if not ends or max(ends) - min(ends) >= size:
            return None
        starts.append(min(max(usual, max(ends) - size + 1), min(ends)))
    if not starts:
        return None
    x, y = starts
    return tuple(row[x : x + size] for row in picture[y : y + size])


@functools.cache
def sign(name: str, size: int) -> dict[tuple[int, int], str]:
    """Only what is on our usual folder, to put it on others."""
    own, bare = pictures("pixels.txt")[name, size], pictures("pixels.txt")["folder", size]
    inside = range(1, size - 1)
    changed = {(x, y) for y in range(size) for x in range(size) if own[y][x] != bare[y][x]}
    # the folder has white dots, so some of what is white on the sign is the same
    white = {(x, y) for y in inside for x in inside if own[y][x] == "o"
             and {(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)} <= changed}  # fmt: skip
    return {(x, y): own[y][x] for x, y in changed | white}


def onto(picture: Picture, sign: Mapping[tuple[int, int], str], down: int = 0, around: str = "") -> Picture:
    """The picture with a sign on it, this much further down, and with this colour around it."""
    rows = [list(row) for row in picture]
    for x, y in sign if around else ():
        for near in ((x + i, y + j + down) for i in (-1, 0, 1) for j in (-1, 0, 1)):
            rows[near[1]][near[0]] = around
    for (x, y), character in sign.items():
        rows[y + down][x] = character
    return tuple("".join(row) for row in rows)


def front(folder: Sequence[Sequence[Hashable]]) -> set[tuple[int, int]]:
    """Where a folder's front is free: what is joined to its middle in the colours that are there."""
    used = [(x, y) for y, row in enumerate(folder) for x, c in enumerate(row) if c not in (".", None)]
    left, right, top, bottom = (f(at[i] for at in used) for i in (0, 1) for f in (min, max))
    middle = (left + right) // 2, (top + 2 * bottom) // 3
    colours = {folder[middle[1] + j][middle[0] + i] for i in (0, 1) for j in (0, 1)}
    free, todo = {middle}, [middle]
    while todo:
        x, y = todo.pop()
        for at in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if at not in free and 0 <= at[1] < len(folder) and 0 <= at[0] < len(folder) and folder[at[1]][at[0]] in colours:
                free.add(at)
                todo.append(at)
    return free


def settled(folder: Sequence[Sequence[Hashable]], sign: Mapping[tuple[int, int], str], least: int = 1) -> dict[tuple[int, int], str]:
    """The sign where it has so many dots free around it: where it is if that is so, or else where it has most room."""
    free = front(folder)

    def room(dx: int, dy: int) -> tuple[int, int]:
        """How far it is from a line at least, and by how much one side has more than the other."""
        there = {(x + dx, y + dy) for x, y in sign}
        sides = []
        for i, j in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            far = 0
            while far < 6 and all((x + i * (far + 1), y + j * (far + 1)) in free for x, y in there):
                far += 1
            sides.append(far)
        near = min(sides) if there <= free else -1
        return min(near, 2), -abs(sides[0] - sides[1]) - abs(sides[2] - sides[3])

    if room(0, 0)[0] >= least:
        return dict(sign)
    moves = [(dx, dy) for dx in range(-4, 5) for dy in range(-4, 5)]
    dx, dy = max(moves, key=lambda move: (*room(*move), -abs(move[0]) - abs(move[1])))
    return {(x + dx, y + dy): character for (x, y), character in sign.items()}


@functools.cache
def signs(*, lines: bool = False) -> dict[tuple[str, int], Picture]:
    """The small signs for folders: name and for which size -> rows of dots. ``lines``: where nothing is an area."""
    here = str.maketrans("+-", ".#" if lines else "#.")
    blocks = (block.split("\n") for block in icons.data("signs.txt").strip().split("\n\n")[1:])
    return {(name, int(size)): tuple(row.translate(here) for row in rows) for (name, size), rows in ((heading.split(), rows) for heading, *rows in blocks)}


def best(folder: Sequence[Sequence[Hashable]], name: str, shaped: Callable[[Sign], Sign] = dict) -> Sign:
    """The largest sign that has two dots free around it on this folder of 16 or 20 pixels. If there is none, the smallest
    with one, or else that of ``pixels.txt``, where it has most room. Never one that has room only at a side, as in the tab.
    ``shaped``: how it looks there."""
    size, free = len(folder), front(folder)
    sizes = (20, 16, 14) if size == MIDDLE else (16, 14)

    def middle(dots: Iterable[tuple[int, int]]) -> float:
        across = [x for x, _ in dots]
        return (min(across) + max(across)) / 2

    for least, of in (*((2, of) for of in sizes), *((1, of) for of in reversed(sizes))):
        rows = signs()[name, of]
        left, top = (size - len(rows[0])) // 2, (size - len(rows)) // 2
        drawn = {(x + left, y + top): "#" for y, row in enumerate(rows) for x, dot in enumerate(row) if dot == "#"}
        there = settled(folder, shaped(drawn), 2)
        beside = [(i * far, j * far) for far in range(least + 1) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if all((x + i, y + j) in free for x, y in there for i, j in beside) and abs(middle(there) - middle(free)) <= 1.5:
            return there
    by = (size - 16) // 2
    return settled(folder, shaped({(x + by, y + by): character for (x, y), character in sign(name, 16).items()}))


def added(folder: Picture, signed: Picture) -> dict[tuple[int, int], str]:
    """What is on the folder that it does not have without."""
    return {(x, y): character for y, row in enumerate(signed) for x, character in enumerate(row) if character != folder[y][x]}


#: rows of colours, with how opaque they are after a slash if not fully; None: nothing there
Grid = list[list["str | None"]]


#: the size between 16 and 22 that pictures in panels have: 22 is what Plasma asks for, with a pixel free around them
MIDDLE = 20


def _extent(rows: Sequence[Sequence[Hashable]], blank: Hashable) -> tuple[int, int]:
    used = [y for y, row in enumerate(rows) if any(dot != blank for dot in row)]
    return (used[0], used[-1] + 1) if used else (0, 0)  # where they begin and end


def _repeated(rows: tuple[tuple[Hashable, ...], ...], start: int, end: int, more: int, blank: Hashable) -> tuple[int, ...]:
    """Which rows to have twice: where lines and gaps grow least for their width, evenly spread, and alike in both halves
    if the picture is."""
    wide, length = len(rows[0]), end - start
    grown = dict.fromkeys(range(start, end), 0.0)
    for x in range(wide):
        y = start
        for dot, run in itertools.groupby(rows[y][x] for y in range(start, end)):
            size = len(list(run))
            outside = dot == blank and (y == start or y + size == end)
            for at in range(y, y + size):
                grown[at] += 0 if outside else (0.5 if dot == blank else 1) / size
            y += size
    halves = zip(rows[start:end], reversed(rows[start:end]), strict=True)
    alike = sum(a != b for one, other in halves for a, b in zip(one, other, strict=True)) <= 0.12 * length * wide
    ideal = [start + (n + 0.5) * length / more - 0.5 for n in range(more)]

    def worth(n: int, y: int) -> float:
        return grown[y] + 0.3 * abs(y - ideal[n])

    def least(options: range, count: int, cost: Callable[[int, int], float], twice: int = 1) -> dict[int, tuple[float, tuple[int, ...]]]:
        """The best choice of so many rows for each that can be the last; two next to each other count as worse."""
        best: dict[int, tuple[float, tuple[int, ...]]] = {start - 2: (0.0, ())}
        for n in range(count):
            best = {y: min((round(so_far + cost(n, y) + 0.5 * twice * (y - last == 1), 9), (*chosen, y))
                           for last, (so_far, chosen) in best.items() if last < y)
                    for y in options if any(last < y for last in best)}  # fmt: skip
        return best

    found = [(cost + 2.5 * alike, chosen) for cost, chosen in least(range(start, end), more, worth).values()]
    if alike and (length % 2 or more % 2 == 0):  # the same in both halves, and the row in the middle if one is left over
        last, middle = start + end - 1, [(start + end - 1) // 2] * (more % 2)
        for cost, chosen in least(range(start, start + length // 2), more // 2,
                                  lambda n, y: worth(n, y) + worth(more - 1 - n, last - y), 2).values():  # fmt: skip
            whole = (*chosen, *middle, *(last - y for y in reversed(chosen)))
            beside = sum(b - a == 1 for a, b in itertools.pairwise(whole[more // 2 - 1 : (more + 1) // 2 + 1])) if chosen else 0
            found.append((round(cost + sum(worth(more // 2, y) for y in middle) + 0.5 * beside, 9), whole))
    return min(found)[1]


@functools.cache
def _taller(rows: tuple[tuple[Hashable, ...], ...], size: int, blank: Hashable) -> tuple[tuple[Hashable, ...], ...]:
    start, end = _extent(rows, blank)
    more = int((end - start) * (size / len(rows) - 1) + 0.5)
    twice = _repeated(rows, start, end, more, blank) if more else ()
    out = [row for y, row in enumerate(rows) for _ in range(1 + (y in twice))]
    spare, around = size - len(out), start + len(rows) - end
    above = round(spare * start / around) if around else spare // 2
    empty = (blank,) * len(rows[0])
    return (*[empty] * above, *out, *[empty] * (spare - above))


def _surfaces(rows: tuple[tuple[Hashable, ...], ...], blank: Hashable) -> tuple[tuple[Hashable, ...], ...]:
    """With dots of two colours in turn as one surface: both of them, as a pair."""
    size = len(rows)
    dots = {(x, y): rows[y][x] for y in range(size) for x in range(size) if rows[y][x] != blank}
    pairs: dict[tuple[int, int], tuple[Hashable, Hashable]] = {}
    for (x, y), dot in dots.items():
        beside = {dots.get(at) for at in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))}
        corners = {dots.get((x + i, y + j)) for i in (-1, 1) for j in (-1, 1)}
        if len(beside) == 1 and corners == {dot} and (other := beside.pop()) not in (dot, None):
            pairs[x, y] = (dot, other) if (x + y) % 2 == 0 else (other, dot)
    todo = list(pairs)
    while todo:  # up to the edges
        x, y = todo.pop()
        for at in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if at not in pairs and dots.get(at) == pairs[x, y][sum(at) % 2]:
                pairs[at] = pairs[x, y]
                todo.append(at)
    return tuple(tuple(pairs.get((x, y), dot) for x, dot in enumerate(row)) for y, row in enumerate(rows))


def _enlarged(rows: Iterable[Iterable[Hashable]], size: int, blank: Hashable) -> list[list[Hashable]]:
    def turned(rows: Iterable[Iterable[Hashable]]) -> tuple[tuple[Hashable, ...], ...]:
        return tuple(zip(*rows, strict=True))

    out = turned(_taller(turned(_taller(_surfaces(tuple(map(tuple, rows)), blank), size, blank)), size, blank))
    return [[dot[(x + y) % 2] if isinstance(dot, tuple) else dot for x, dot in enumerate(row)] for y, row in enumerate(out)]


def larger(picture: Picture, size: int = MIDDLE) -> Picture:
    """A picture of 16 by 16, a little larger: some rows and columns are there twice, but lines stay as thin as they are."""
    return tuple("".join(map(str, row)) for row in _enlarged(picture, size, "."))


def larger_grid(grid: Grid, size: int = MIDDLE) -> Grid:
    return [[dot if isinstance(dot, str) else None for dot in row] for row in _enlarged(grid, size, None)]


def painted(picture: Picture, look: Look) -> Grid:
    return [[_paint(look, character, x, y) for x, character in enumerate(row)] for y, row in enumerate(picture)]


def _paint(look: Look, character: str, x: int, y: int) -> str | None:
    if character == ".":
        return None
    paint = look[character]
    return paint if isinstance(paint, str) else paint[(x + y) % 2]


def of_image(image: Image.Image) -> Grid:
    pixels = image.convert("RGBA")
    return [[_colour(pixels.getpixel((x, y))) for x in range(image.width)] for y in range(image.height)]


def _colour(pixel: tuple[int, int, int, int]) -> str | None:
    red, green, blue, opaque = pixel
    if opaque < 8:
        return None
    return f"#{red:02x}{green:02x}{blue:02x}" + (f"/{opaque / 255:.2f}" if opaque < 250 else "")


def svg(grid: Grid, pad: int = 0) -> bytes:
    """The picture as a file, with this much space around it."""
    runs: dict[str, list[str]] = {}
    for y, row in enumerate(grid):
        x = 0
        while x < len(row):
            end = x + 1
            while end < len(row) and row[end] == row[x]:
                end += 1
            if paint := row[x]:
                runs.setdefault(paint, []).append(f"M{x} {y}h{end - x}v1h{x - end}z")
            x = end
    whole = len(grid) + 2 * pad
    used = [c for c in _CLASSES if c in runs]
    style = "".join(f".{_CLASSES[c][0]}{{color:{_CLASSES[c][1]}}}" for c in used)
    parts = [f'<style type="text/css" id="current-color-scheme">{style}</style>'] if used else []
    for paint, run in runs.items():
        colour, _, opaque = paint.partition("/")
        fill = f'class="{_CLASSES[paint][0]}" fill="currentColor"' if paint in _CLASSES else f'fill="{colour}"'
        parts.append(f'<path {fill}{f' fill-opacity="{opaque}"' if opaque else ""} d="{"".join(run)}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{whole}" height="{whole}" '
            f'viewBox="{-pad} {-pad} {whole} {whole}" shape-rendering="crispEdges">'
            f'{"".join(parts)}</svg>\n').encode()  # fmt: skip
