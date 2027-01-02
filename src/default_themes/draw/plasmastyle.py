"""Plasma style: the panel, its popups and tooltips, and the task buttons.

Everything not drawn here falls back to Breeze's shapes in the theme's colours.
"""

from __future__ import annotations

import json
from collections.abc import Container
from dataclasses import replace

from default_themes import LICENCE
from default_themes.draw import colorscheme, panels
from default_themes.draw.skins import Skin, skin_for
from default_themes.colour import BLACK, WHITE, contrast, is_dark, mix, rgb
from default_themes.svg import EDGE, Box, Canvas, Sheet, card
from default_themes.theme import Theme, shell_theme

TASKS = ("normal", "hover", "focus", "minimized", "attention", "progress")
#: Frames that Plasma lays around a field or button, as far outside as their margins say: right on its edge, as in Breeze
AROUND = {"hover", "focus", "focusframe", "shadow", "toolbutton-focus"}
NOTHING = 0.001  # without any it takes the frame's own width


def _hints(sheet: Sheet, margin: float, prefix: str = "") -> None:
    p = f"{prefix}-" if prefix else ""
    for side, w, h in (("top", EDGE, margin), ("bottom", EDGE, margin), ("left", margin, EDGE),
                       ("right", margin, EDGE)):  # fmt: skip
        sheet.add(f"{p}hint-{side}-margin", w, h, lambda c: None)


#: shadows by relief, and how dark they are: (panels, popups). Fainter below a panel on a light picture, where it is seen most
SHADOWS = {"flat": (0.35, 0.35), "housing": (0.15, 0.35)}


def _surface(box: Box, margin: int, *, masked: bool = True, thick: int | None = None, shadow: bool = False,
             east: Box | None = None, south: tuple[str, str, bool] | None = None, cast: float = 0) -> str:  # fmt: skip
    """A window-like background: frame, blur mask and margins; no shadow unless it is to ``cast`` one this dark.

    ``shadow``: say that it is empty, for places where the frame would be drawn once more instead.
    ``east``: another box for a panel at the right side. ``south``: a card at the lower edge, see ``Skin.card``.
    """
    sheet = Sheet()
    sheet.frame("", box, centre="center")
    if masked:
        solid = Box(BLACK, (), box.thickness, box.radius)
        sheet.frame("mask", solid, centre="mask-center")
    _hints(sheet, margin)
    if east:
        sheet.frame("east", east, centre="east-center")
        _hints(sheet, margin, "east")
    if south:
        _card(sheet, margin, *south)
    if thick is not None:
        _hints(sheet, thick, "thick")
        sheet.add("thick-center", EDGE, EDGE, lambda c: None)
    if shadow or cast:
        sheet.add("shadow-center", EDGE, EDGE, lambda c: None)
    if cast:
        _cast(sheet, cast, box.radius)
    return sheet.text()


#: how far the shadow of a card reaches, and how many steps its corners have
DEEP, CUT = 2, 4


def _card(sheet: Sheet, margin: int, fill: str, line: str, shadow: bool) -> None:
    """A panel with cut corners, and behind it every other dot of its shadow. What is in it stays in the middle of the card."""

    def draw(c: Canvas, w: int, h: int) -> None:
        wide, high = w - DEEP, h - DEEP
        for x in range(2, w) if shadow else ():
            for y in range(2, h):
                if (x >= wide or y >= high) and (x + y) % 2:
                    c.rect(x, y, 1, 1, line)
        card(c, 0, 0, wide, high, line, CUT)
        card(c, 1, 1, wide - 2, high - 2, fill, CUT - 1)

    def solid(c: Canvas, w: int, h: int) -> None:
        card(c, 0, 0, w - DEEP, h - DEEP, BLACK, CUT)

    size = CUT + 2
    sides = (size, size, size + DEEP, size + DEEP)
    sheet.pieces("south", sides, draw)
    sheet.pieces("mask-south", sides, solid)
    sheet.pieces("south-mask", sides, solid)
    for side, more in (("top", 0), ("left", 0), ("bottom", DEEP), ("right", DEEP)):
        w, h = (EDGE, margin + more) if side in ("top", "bottom") else (margin + more, EDGE)
        sheet.add(f"south-hint-{side}-margin", w, h, lambda c: None)


def _running(boxes: dict[str, Box], margin: int, ink: str, faint: str) -> str:
    """Task buttons without a line: a dot at the foot of those that run, 4 pixels wide. Plasma makes a button as wide as the
    panel is high, and adds its margins. One pixel of the dot is in each corner, so that something is left of it in a lower panel."""
    high = next(bar.size for bar in panels.LAYOUTS["veranda"] if bar.afloat)
    sheet, side = Sheet(), high // 2 + margin - 1
    for state, box in boxes.items():

        def draw(c: Canvas, w: int, h: int, state=state, box=box) -> None:
            if box.opacity:
                card(c, 3, 3, w - 6, h - 6 - DEEP, box.fill, 2)
            if state in ("normal", "focus", "minimized", "attention"):
                c.rect(side - 1, h - DEEP - 6, w - 2 * side + 2, 3, faint if state == "minimized" else ink)

        sheet.pieces(state, (side, 6, side, 7 + DEEP), draw)
        for edge, more in (("top", 0), ("left", 0), ("bottom", DEEP), ("right", 0)):
            w, h = (EDGE, margin + more) if edge in ("top", "bottom") else (margin + more, EDGE)
            sheet.add(f"{state}-hint-{edge}-margin", w, h, lambda c: None)
    return sheet.text()


#: how far the shadow of a panel reaches
REACH = 14


def _cast(sheet: Sheet, dark: float, r: float) -> None:
    """A soft shadow around it, which Plasma draws only at the sides that are not at the edge of the screen. It goes on for
    the radius of the corners behind them, and fades in quarters of a circle around the same middle."""
    n, far = REACH, REACH + r
    fading = [(i / 6, BLACK, dark * (1 - i / 6) ** 2.2) for i in range(7)]
    around = [(0, BLACK, dark), *(((r + n * at) / far, colour, much) for at, colour, much in fading)] if r else fading
    for side, w, h, ends in (("top", EDGE, far, (0, n, 0, 0)), ("bottom", EDGE, far, (0, r, 0, far)),
                             ("left", far, EDGE, (n, 0, 0, 0)), ("right", far, EDGE, (r, 0, far, 0))):  # fmt: skip
        sheet.add(f"shadow-{side}", w, h, lambda c, w=w, h=h, ends=ends: c.rect(0, 0, w, h, c.linear(*ends, fading)))
    for corner, x, y in (("topleft", far, far), ("topright", 0, far), ("bottomleft", far, 0), ("bottomright", 0, 0)):
        sheet.add(f"shadow-{corner}", far, far, lambda c, x=x, y=y: c.rect(0, 0, far, far, c.radial(x, y, far, around)))
    _hints(sheet, n, "shadow")


def _states(boxes: dict[str, Box], margin: int, around: Container[str] = ()) -> str:
    sheet = Sheet()
    for state, box in boxes.items():
        sheet.frame(state, box, centre=f"{state}-center")
        _hints(sheet, NOTHING if state in around else margin, state)
    return sheet.text()


def _clear(box: Box) -> Box:
    """The box's lines alone, for states Plasma draws over the normal one."""
    return replace(box, opacity=0.0)


def _controls(t: Theme, skin: Skin) -> dict[str, dict[str, Box]]:
    """Search fields, buttons and selected items in the panel's popups."""
    r = skin.radius
    # text on these stays in the normal colour, so the selection is a tint, not solid
    depth = 0.45
    while depth > 0.05 and contrast(t.text, mix(t.bg, t.highlight, depth)) < 5:
        depth -= 0.05
    tint, edge = t.highlight, t.highlight
    seen = sum(abs(a - b) for a, b in zip(rgb(t.bg), rgb(mix(t.bg, tint, depth)), strict=True))
    if depth < 0.25 or seen < 40:  # too faint: go the other way, where the text gains
        tint, depth = WHITE if is_dark(t.text) else BLACK, 0.35
    chosen, light = mix(t.bg, tint, depth), mix(t.bg, tint, depth / 2)
    line = ((edge, edge),)
    none = Box(t.bg, (), 3, r, 0.0)
    b = skin.boxes
    field, tool = b["field"], b["tool"]
    lit = Box(t.bg, ((t.accent, t.accent),), 3, r, 0.0)
    return {
        "viewitem": {
            "normal": none, "hover": Box(light, (), 3, r),
            "selected": Box(chosen, line, 3, r), "selected+hover": Box(chosen, line, 3, r),
        },
        "lineedit": {
            "base": field["normal"], "hover": _clear(field["focused"]),
            "focus": _clear(field["focused"]), "focusframe": none,
        },
        "button": {
            "normal": b["button"]["normal"], "hover": _clear(b["button"]["focused"]),
            "focus": lit, "pressed": b["button"]["pressed"], "shadow": none,
            "toolbutton-hover": Box(light, tool["focused"].rings, 3, r),
            "toolbutton-focus": lit,
            "toolbutton-pressed": Box(chosen, tool["pressed"].rings, 3, r),
        },
    }  # fmt: skip


def _menus(t: Theme, line: int) -> str:
    """The menus of the menu bar, each with a dotted line at its right. They get the bar's whole height, and leave out the
    line at its foot."""
    sheet = Sheet()
    for state, fill in (("normal", t.bar), ("hover", t.highlight), ("pressed", t.highlight)):
        for side, wide, high in (("top", EDGE, 4), ("center", EDGE, EDGE), ("bottom", EDGE, 4), ("topleft", 4, 4), ("left", 4, EDGE),
                                 ("bottomleft", 4, 4), ("topright", 4, 4), ("right", 4, EDGE), ("bottomright", 4, 4)):  # fmt: skip

            def draw(c: Canvas, fill=fill, wide=wide, high=high, side=side) -> None:
                c.rect(0, 0, wide, high - line * ("bottom" in side), fill)
                for y in range(0, high, 4) if "right" in side else ():
                    c.rect(2, y, 2, 2, t.border)

            sheet.add(f"{state}-{side}", wide, high, draw)
        _hints(sheet, 6, state)
    return sheet.text()


def _low_menus(t: Theme, line: int) -> str:
    """Menus in a bar hardly higher than their letters, without the line at its foot. Plasma leaves out a text that does not fit
    between the margins, and its own are 4 pixels or more."""
    sheet = Sheet()
    for state in ("normal", "hover", "pressed"):
        seen = state != "normal"
        sheet.add(f"{state}-center", EDGE, EDGE, lambda c, seen=seen: c.rect(0, 0, EDGE, EDGE, t.highlight) if seen else None)
        sheet.add(f"{state}-bottom", EDGE, line, lambda c: None)
        for side, wide, high in (("top", EDGE, NOTHING), ("bottom", EDGE, line), ("left", 8, EDGE), ("right", 8, EDGE)):
            sheet.add(f"{state}-hint-{side}-margin", wide, high, lambda c: None)
    return sheet.text()


def build(t: Theme) -> dict[str, str]:
    shell = shell_theme(t)
    looks = skin_for(t).panel
    # Plasma gives task buttons the panel's whole height: they must stay off its border
    inset = len(looks["panel"].rings) + 1
    tasks = {k: replace(looks[k], inset=inset) for k in TASKS}
    low = [b.size for b in panels.bars(t) if b.edge in ("top", "bottom") and {"tasks", "icons"} & set(b.widgets.split())]
    beside = panels.beside_icons(min(low), inset + 2) if low else inset + 2
    about = {"Id": t.asset, "Name": t.name, "Description": f"{t.name}, by retheme", "Category": "",
             "Authors": [{"Name": "retheme"}], "License": LICENCE, "Version": "1.0",
             "EnabledByDefault": True}  # fmt: skip
    bare = looks.get("east")
    panel = _surface(looks["panel"], panels.MARGIN, thick=6, east=bare, south=skin_for(t).card, cast=SHADOWS.get(t.recipe.relief, (0, 0))[0])
    return {
        "metadata.json": json.dumps({"KPlugin": about, "X-Plasma-API": "5.0"}, indent=4) + "\n",
        "plasmarc": "[AdaptiveTransparency]\nenabled=false\n\n[ContrastEffect]\nenabled=false\n"
                    + ("\n[BlurBehindEffect]\nenabled=false\n" if bare else ""),
        "colors": colorscheme.text(shell),
        "widgets/panel-background.svg": panel,
        "dialogs/background.svg": _surface(looks["popup"], 6, cast=SHADOWS.get(t.recipe.relief, (0, 0))[1]),
        # Plasma has two kinds of tooltips. Those of the panel have the text colour of windows, whatever is behind it ...
        "widgets/tooltip.svg": _surface(looks["tooltip" if contrast(shell.text, looks["tooltip"].fill) >= 4.5 else "popup"], 5),
        # ... and those inside of popups that of tooltips. They would be Breeze's shape in the colour of windows
        "solid/widgets/tooltip.svg": _surface(looks["tooltip"], 5, shadow=True),
        "solid/widgets/panel-background.svg": panel,
        "widgets/background.svg": _surface(looks["popup"], 8),
        "widgets/tasks.svg": _running(tasks, beside, shell.text, shell.dim) if skin_for(t).running else _states(tasks, beside),
        **({"widgets/menubaritem.svg": _menus(shell, len(looks["panel"].rings))} if skin_for(t).dots else {}),
        **({"widgets/menubaritem.svg": _low_menus(shell, len(looks["panel"].rings))} if t.recipe.relief in panels.EXACT else {}),
        **{f"widgets/{name}.svg": _states(boxes, 6, AROUND if name != "viewitem" else ())
           for name, boxes in _controls(shell, skin_for(shell)).items()},
    }
