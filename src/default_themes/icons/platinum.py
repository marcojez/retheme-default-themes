"""Mac OS 9: soft colours with light and dark edges, and a shadow that lets through what is below."""

from __future__ import annotations

from default_themes.colour import BLACK, WHITE, mix
from default_themes.icons.pixels import Grid, Picture, onto, settled, sign

#: v and V are the folders' lavender, in light and shade, w the same without edges and n the signs on it; the
#: others are VGA's, but softer
COLOURS = {"#": "#1e1e2a", "o": "#ffffff", "-": "#d6d6de", "=": "#8c8c98", "y": "#ffd95e", "Y": "#b8862e",
           "b": "#6f8ff0", "B": "#3b3f9e", "c": "#a6dcf5", "C": "#3f8fae", "r": "#ea5b4f", "R": "#a5322e",
           "g": "#7fd06a", "G": "#3f8f45", "m": "#d9a0ea", "M": "#8650a8", "v": "#b4b4f2", "V": "#7d7dcc",
           "w": "#b9b9f0", "n": "#3a3a8c"}  # fmt: skip
_SHADOW = "#000000/0.28"
_FAINT = "#000000/0.12"


def _outside(picture: Picture) -> set[tuple[int, int]]:
    """What is around the thing: nothing, and the hard grey shadows of our pictures."""
    size = len(picture)
    seen: set[tuple[int, int]] = set()
    todo = [(x, y) for x in range(-1, size + 1) for y in (-1, size)] + [(x, y) for y in range(size) for x in (-1, size)]
    while todo:
        x, y = todo.pop()
        for at in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if at not in seen and 0 <= at[0] < size and 0 <= at[1] < size and picture[at[1]][at[0]] in ".=":
                seen.add(at)
                todo.append(at)
    return seen


def painted(picture: Picture) -> Grid:
    size, around = len(picture), _outside(picture)

    def at(x: int, y: int) -> str:
        return "." if not (0 <= x < size and 0 <= y < size) or (x, y) in around else picture[y][x]

    def colour(x: int, y: int) -> str | None:
        own = at(x, y)
        if own == ".":
            near, far = at(x - 1, y - 1) != ".", at(x - 2, y - 2) != "."
            return _SHADOW if near else _FAINT if far and size > 16 else None
        base = COLOURS[own]
        if own == "#":
            return base
        # an edge is where a surface of some size begins or ends at a line
        wide = at(x + 1, y) == own or at(x - 1, y) == own
        high = at(x, y + 1) == own or at(x, y - 1) == own
        if not (wide and high):
            return base
        if at(x, y - 1) == "#" or at(x - 1, y) == "#":
            return mix(base, WHITE, 0.55)
        if at(x, y + 1) == "#" or at(x + 1, y) == "#":
            return mix(base, BLACK, 0.2)
        return mix(mix(base, WHITE, 0.22), mix(base, BLACK, 0.08), round(8 * (x + y) / (2 * size)) / 8)

    return [[colour(x, y) for x in range(size)] for y in range(size)]


#: the front of the folders goes up by a pixel after so many; then how far signs are moved to be in its middle
_SLOPE = {16: (12, -1, 0), 32: (4, -2, 1)}


def signed(folder: Picture, name: str, size: int) -> Picture:
    """The folder with the sign of ``name``, which leans as its front does."""
    slope, right, down = _SLOPE[size]
    left = size // 16  # where the front begins
    leaning = {(x + right, y + down - (x + right - left) // slope): {"#": "n", "o": "o"}.get(character, "w")
               for (x, y), character in sign(name, size).items()}  # fmt: skip
    return onto(folder, settled(folder, leaning), around="w")
