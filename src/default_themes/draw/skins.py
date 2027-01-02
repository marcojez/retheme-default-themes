"""Widget skins: what each relief family looks like, as data for the Kvantum builder.

A skin maps widgets to a :class:`~retheme.svg.Box` per state. Kvantum's states: "normal",
"focused" (under the mouse), "pressed" (also: selected rows), "toggled" (checked buttons,
the current tab, selected rows of an inactive window).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field, replace

from default_themes.colour import BLACK, WHITE, contrast, mix
from default_themes.draw.heights import fit
from default_themes.svg import Box, Canvas
from default_themes.theme import Theme

States = dict[str, Box]
Text = dict[str, str]


@dataclass
class Skin:
    boxes: dict[str, States]
    text: dict[str, Text]  # by kvconfig section: normal, focus, press, toggle
    general: dict[str, object] = field(default_factory=dict)
    sections: dict[str, dict[str, object]] = field(default_factory=dict)
    check: Callable[[Canvas, str, str], None] | None = None  # (canvas, mark, state)
    radio: Callable[[Canvas, bool, str], None] | None = None
    check_size: int = 14
    handle: Callable[[Canvas, str], None] | None = None  # slider handle
    handle_size: tuple[int, int] = (11, 19)  # length along the groove, width across it
    handle_upright: bool = False  # drawn as on an upright slider: Kvantum turns it for one that lies
    scroll_width: int = 14
    scroll_button: Box | None = None  # scroll bar arrow buttons
    scroll_marks: dict[str, tuple[str, ...]] = field(default_factory=dict)  # other arrows on them, by way
    arrow: dict[str, str] = field(default_factory=dict)  # by state
    flat_arrow: dict[str, str] = field(default_factory=dict)  # on the window itself
    grip: Callable[[Canvas, str], None] | None = None  # ridges on the scroll bar's thumb
    grip_size: tuple[int, int] = (9, 9)  # a square keeps its shape; anything else is made as wide as the thumb inside
    tab_lift: int = 0  # how much lower the tabs behind sit
    tab_strip: str | None = None  # behind a row of tabs; None: the window shows
    progress_block: tuple[int, int] | None = None  # block and gap, for segmented bars
    header_line: str | None = None  # between columns; None: the header's own frame does it
    boxed_tree: bool = False  # [+] and [-] boxes in trees
    disabled: str | None = None  # text of disabled widgets; None: the palette's dim colour
    bevelled: bool = False  # separators and grips with a light and a dark side
    radius: int = 0  # of selections in the panel's popups
    scroll_draw: Callable[[Canvas, str, str], None] | None = None  # (canvas, way, state)
    drop_draw: Callable[[Canvas, str], None] | None = None  # a drop-down list's arrow, 16 by 16, if the scroll bar's shows its slot
    #: Plasma's own surfaces: panel, popup, tooltip, and task buttons by state (normal, hover,
    #: focus, minimized, attention, progress); ``east``: the panel at the right side, if it is another
    dots: bool = False  # dotted lines between the menus of a menu bar, and in menus
    panel: dict[str, Box] = field(default_factory=dict)
    card: tuple[str, str, bool] | None = None  # (fill, line, whether it has a shadow of dots) of a panel at the lower edge that lies there like a card
    running: bool = False  # a dot under what runs, instead of a box around it


def slot(c: Canvas, way: str, size: int, box: Box, ends: bool = True) -> None:
    """The trough behind a scroll bar's arrow: the lines at its sides go on, and round its end."""
    c.rect(0, 0, size, size, box.fill)
    for i, (tl, br) in enumerate(box.rings):
        k, n = size - 1 - i, size - 2 * i
        if way in ("up", "down"):
            c.rect(i, 0, 1, size, tl)
            c.rect(k, 0, 1, size, br)
            if ends:
                c.rect(i, i if way == "up" else k, n, 1, tl if way == "up" else br)
        else:
            c.rect(0, i, size, 1, tl)
            c.rect(0, k, size, 1, br)
            if ends:
                c.rect(i if way == "left" else k, i, 1, n, tl if way == "left" else br)


def turned(rows: tuple[str, ...], way: str) -> tuple[str, ...]:
    """An arrow drawn upwards, in another direction."""
    rows = rows if way in ("up", "left") else rows[::-1]
    return rows if way in ("up", "down") else tuple("".join(column) for column in zip(*rows))


def states(normal: Box, focused: Box | None = None, pressed: Box | None = None,
           toggled: Box | None = None) -> States:  # fmt: skip
    return {
        "normal": normal,
        "focused": focused or normal,
        "pressed": pressed or focused or normal,
        "toggled": toggled or pressed or normal,
    }


def text_colours(normal: str, focus: str | None = None, press: str | None = None,
          toggle: str | None = None) -> Text:  # fmt: skip
    focus = focus or normal
    press = press or focus
    return {"normal": normal, "focus": focus, "press": press, "toggle": toggle or press}


def skin_for(t: Theme) -> Skin:
    from default_themes.draw import skins_bevel, skins_flat, skins_glossy

    families = skins_bevel.FAMILIES | skins_flat.FAMILIES | skins_glossy.FAMILIES
    skin = families[t.recipe.relief](t)
    boxes, sections = fit(t.recipe.relief, skin.boxes, skin.sections, skin.tab_lift)
    return replace(skin, boxes=boxes, sections=sections)


def for_dolphin(t: Theme, skin: Skin) -> Skin:
    """The skin with selected rows that suit Dolphin, which writes selected names in the usual
    text colour. Breeze's folders, in the highlight colour, must not vanish there either."""
    folders = t.highlight if t.recipe.icons.startswith("breeze") else None
    # OS/2's and RISC OS's grey would be just light enough for names, but not for the paler sizes and dates next to them
    least = 7.5 if t.recipe.relief in ("presenter", "slab") else 4.5

    def suits(back: str) -> bool:
        return contrast(t.text, back) >= least and (not folders or contrast(folders, back) >= 1.5)

    item = skin.boxes["item"]
    if suits(item["pressed"].fill) and suits(item["toggled"].fill):
        return skin
    # as close to the highlight as possible, else a lighter or darker view
    tints = [mix(t.view, t.highlight, step / 20) for step in range(19, 1, -1)]
    tints += [mix(t.view, c, step / 20) for step in range(3, 15) for c in (BLACK, WHITE)]
    tint = next(c for c in tints if suits(c) and contrast(c, t.view) >= 1.25)
    row = replace(item["pressed"], fill=tint, shade=(), rings=())
    changed = {
        "pressed": replace(row, rings=((t.highlight, t.highlight),)),
        "toggled": item["toggled"] if suits(item["toggled"].fill) else row,
    }
    text = {**skin.text.get("ItemView", text_colours(t.text)), "press": t.text, "toggle": t.text}
    return replace(skin, boxes={**skin.boxes, "item": {**item, **changed}},
                   text={**skin.text, "ItemView": text})  # fmt: skip
