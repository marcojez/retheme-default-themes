"""How high widgets were in the original systems, next to letters as large as ours.

Measured in screenshots (docs/themes.md says how), and up to 3 pixels more where our letters have higher lines or a frame
needs them. Windows XP's letters are smaller than ours, so its numbers are 1.24 times the original's, like its title bar.
Smalltalk, the Star and Plan 9 had no such widgets; theirs are like the Macintosh's. Themes that are not listed keep what
the drawings of their widgets need.

Entries of menus are missing: Kvantum never makes them lower than a line of text and 8 pixels, which is what these
themes have. Most of the originals had 2 to 4.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from math import ceil

from default_themes.svg import Box

States = dict[str, Box]
Sections = dict[str, dict[str, object]]


@dataclass(frozen=True)
class Heights:
    """In pixels. ``line`` is the height of a line of the theme's letters, which Kvantum starts from."""

    line: float
    button: int
    drop: int  # drop-down lists
    field: int  # what can be typed into
    tab: int
    menus: int  # the menu bar
    head: int  # of a column


#: by relief, see ``theme.Recipe``
HEIGHTS = {
    "win95": Heights(16, button=23, drop=21, field=21, tab=21, menus=20, head=20),
    "win31": Heights(16, button=24, drop=21, field=21, tab=22, menus=20, head=20),
    "luna": Heights(15.125, button=26, drop=26, field=26, tab=26, menus=27, head=26),
    "aero": Heights(15.9375, button=22, drop=22, field=22, tab=22, menus=22, head=24),
    "presenter": Heights(15, button=26, drop=22, field=22, tab=24, menus=20, head=20),
    "mac": Heights(14, button=22, drop=22, field=20, tab=22, menus=20, head=18),
    "platinum": Heights(14, button=20, drop=20, field=22, tab=23, menus=20, head=18),
    "workbench": Heights(18, button=28, drop=28, field=28, tab=26, menus=22, head=24),
    "gem": Heights(16, button=21, drop=21, field=21, tab=22, menus=20, head=20),
    "beos": Heights(15.125, button=23, drop=22, field=20, tab=22, menus=22, head=20),
    "next": Heights(16, button=23, drop=22, field=22, tab=23, menus=22, head=20),
    "slab": Heights(18, button=26, drop=24, field=22, tab=26, menus=22, head=23),
    "indigo": Heights(16, button=26, drop=24, field=22, tab=24, menus=24, head=22),
    "motif": Heights(17.328125, button=23, drop=23, field=23, tab=25, menus=27, head=23),
    "ensemble": Heights(16, button=20, drop=20, field=20, tab=21, menus=20, head=20),
    "geos": Heights(22, button=32, drop=28, field=28, tab=30, menus=28, head=28),
    "mousedesk": Heights(18, button=24, drop=24, field=26, tab=25, menus=24, head=24),
    "tab": Heights(16, button=22, drop=22, field=22, tab=22, menus=20, head=20),
    "star": Heights(16, button=22, drop=22, field=21, tab=22, menus=20, head=20),
    "acme": Heights(17.328125, button=23, drop=23, field=23, tab=23, menus=22, head=22),
}

#: Kvantum takes a pixel off each margin of these
_LESS = {"PanelButtonCommand", "ComboBox", "LineEdit", "ToolbarLineEdit", "IndicatorSpinBox"}


def even(line: float) -> int:
    """Kvantum's height of a line of text."""
    return ceil(line) + ceil(line) % 2


def _spread(n: int, rest: int, side: int, less: bool = False) -> dict[str, object]:
    """A frame of ``n`` pixels, and margins: ``rest`` above and below together, ``side`` at each side."""
    return {
        "frame.top": n, "frame.bottom": n, "frame.left": n, "frame.right": n, "min_height": 0,
        "text.margin.top": rest // 2 + less, "text.margin.bottom": rest - rest // 2 + less,
        "text.margin.left": side, "text.margin.right": side,
    }  # fmt: skip


def _thickest(states: States) -> int:
    return max(box.thickness for box in states.values())


def fit(relief: str, boxes: dict[str, States], sections: Sections, lift: int) -> tuple[dict[str, States], Sections]:
    """The boxes, and Kvantum's sections, that make widgets as high as they were. ``lift``: how much lower the tabs
    behind are."""
    if relief not in HEIGHTS:
        return boxes, sections
    h, line = HEIGHTS[relief], even(HEIGHTS[relief].line)
    boxes, sections = dict(boxes), {name: dict(more) for name, more in sections.items()}

    def put(box: str, height: int, side: int, *names: str) -> int:
        """The frame gets half of the space at most, but what its lines and corners need; the margins get the rest."""
        was, room = _thickest(boxes[box]), max(height - line, 0)
        n = _thickest({state: replace(b, size=min(b.size, room // 2)) for state, b in boxes[box].items()})
        boxes[box] = {state: replace(b, size=n) for state, b in boxes[box].items()}
        for name in names:
            sections.setdefault(name, {}).update(_spread(n, max(room - 2 * n, 0), side + was - n, name in _LESS))
        return n

    button = put("button", h.button, 3, "PanelButtonCommand")
    field = put("field", h.field, 2, "LineEdit", "ToolbarLineEdit", "IndicatorSpinBox")
    put("menuitem", 0, 5, "MenuItem")
    put("menubaritem", h.menus - 2 * boxes["menubar"]["normal"].thickness, 5, "MenuBarItem")
    put("header", h.head, 3, "HeaderSection")

    drop = sections.setdefault("ComboBox", {})
    n = field if drop.get("frame.element") == "lineedit" else button
    drop.update(_spread(n, max(h.drop - line - 2 * n, 0), 3, True))

    # a tab is open below, so the lines at its top have no counterpart there; inside them, the dotted frame around a
    # focused tab's text needs two pixels
    was, tabs = _thickest(boxes["tab"]), boxes["tab"].values()
    n = max(max(len(b.rings) * (1 + b.high) + max(lift, 2), b.radius + lift) for b in tabs)
    boxes["tab"] = {state: replace(b, size=n) for state, b in boxes["tab"].items()}
    rest = max(h.tab - max(line, 16) - n, 1)  # a tab has room for an icon
    below = min(rest, n)
    sections.setdefault("Tab", {}).update(
        _spread(n, 0, 6 + was - n) | {"frame.bottom": below, "text.margin.top": (rest - below) // 2,
                                      "text.margin.bottom": rest - below - (rest - below) // 2})  # fmt: skip
    return boxes, sections
