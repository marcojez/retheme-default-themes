"""Skins with a light and a dark side: Windows 95 and 3.1, Motif (CDE), BeOS, Mac OS 9, NeXTSTEP."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

from default_themes.draw.skins import Skin, states, text_colours
from default_themes.colour import BLACK, WHITE, legible, mix, rgb
from default_themes.svg import Box, Canvas, draw_box
from default_themes.theme import Theme, tooltip_colours


# ------------------------------------------------------------------ bevels (Windows 95)

_TICK = ("......#", ".....##", "#...###", "##.###.", "#####..", ".###...", "..#....")
_RADIO = {
    "shadow": ("....####", "..##....##", ".#", ".#", "#", "#", "#", "#", ".#", ".#"),
    "dark": ("", "....####", "..##....##", "..#", ".#", ".#", ".#", ".#", "..#"),
    "light": ("", "", "..........#", "..........#", *("...........#",) * 4, "..........#",
              "..........#", "..##....##", "....####"),
    "soft": ("", "", "", ".........#", *("..........#",) * 4, ".........#", "..##....##",
             "....####"),
    "well": ("", "", "....####", "...######", *("..########",) * 4, "...######", "....####"),
    "dot": ("", "", "", "", ".....##", "....####", "....####", ".....##"),
}  # fmt: skip


def win95(t: Theme, soft: str = "", shadow: str = "", trough: str = "") -> Skin:
    face, text = t.button, t.text
    light, soft = WHITE, soft or mix(face, WHITE, 0.5)
    shadow, dark = shadow or mix(face, BLACK, 1 / 3), BLACK
    grey = len(set(rgb(t.bg))) == 1
    up = ((light, dark), (soft, shadow))
    down = ((shadow, light), (dark, soft))
    window = ((soft, dark), (light, shadow))  # popups and window frames
    raised = Box(face, up, 3)
    pushed = Box(face, ((dark, dark), (shadow, shadow)), 3)
    checked = Box(mix(face, WHITE, 0.5), down, 3)
    thin_up, thin_down = ((light, shadow),), ((shadow, light),)
    flat = Box(t.bg)
    select = Box(t.highlight)
    tip, tip_text = tooltip_colours(t)
    boxes = {
        "button": states(raised, raised, pushed, checked),
        "tool": states(
            Box(face, thin_up, 2), Box(face, thin_up, 2), Box(face, thin_down, 2),
            Box(mix(face, WHITE, 0.5), thin_down, 2),
        ),
        "field": states(Box(t.frame, down, 3)),
        "common": states(Box(t.bg, down, 2)),
        "group": states(Box(t.bg, ((shadow, light), (light, shadow)), 4)),
        "tab": states(Box(face, up, 4)),
        "tabframe": states(Box(t.bg, up, 3)),
        "item": states(Box(t.view, (), 1), Box(t.hover, (), 1), Box(t.highlight, (), 1),
                       Box(shadow if grey else mix(t.bg, t.highlight, 0.35), (), 1)),
        "menu": states(Box(t.popup, window, 3)),
        "menuitem": states(select),
        "menubar": states(flat),
        "menubaritem": states(select),
        "header": states(raised, raised, pushed, raised),
        "tooltip": states(Box(tip, ((dark, dark),), 3)),
        "toolbar": states(Box(t.bg, (), 0)),
        "dock": states(flat),
        "titlebar": states(Box(t.caption), Box(t.title)),
        "thumb": states(Box(face, window, 3)),
        "groove": states(Box(trough or mix(face, WHITE, 0.5))),
        "slider": states(Box(t.bg, down, 2)),
        "progress": states(Box(t.bg, thin_down, 2)),
        "bar": states(Box(t.highlight)),
        "splitter": states(flat),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        well = face if state in ("pressed", "disabled") else t.frame
        ink = shadow if state == "disabled" else BLACK
        c.rect(0, 0, 13, 13, well)
        for i, (tl, br) in enumerate(down):
            c.rect(i, i, 13 - 2 * i, 1, tl)
            c.rect(i, i, 1, 13 - 2 * i, tl)
            c.rect(i, 12 - i, 13 - 2 * i, 1, br)
            c.rect(12 - i, i, 1, 13 - 2 * i, br)
        if mark == "checked":
            c.bitmap(_TICK, 3, 3, ink)
        elif mark == "tristate":
            c.rect(3, 5, 7, 3, shadow)

    def radio(c: Canvas, on: bool, state: str) -> None:
        well = face if state in ("pressed", "disabled") else t.frame
        for part, colour in (("shadow", shadow), ("dark", dark), ("light", light), ("soft", soft),
                             ("well", well)):  # fmt: skip
            c.bitmap(_RADIO[part], 0, 0, colour)
        if on:
            c.bitmap(_RADIO["dot"], 0, 0, shadow if state == "disabled" else BLACK)

    def handle(c: Canvas, state: str) -> None:
        # a raised pointer: 11 along the groove, 21 across it
        c.rect(0, 0, 15, 11, face)
        c.polygon([(15, 0), (15, 11), (21, 5.5)], face)
        c.rect(0, 0, 1, 10, light)
        c.rect(0, 0, 16, 1, light)
        c.rect(0, 10, 16, 1, dark)
        c.rect(1, 9, 15, 1, shadow)
        for i in range(5):
            c.rect(16 + i, 1 + i, 1, 1, light)
            c.rect(16 + i, 9 - i, 1, 1, dark)
            c.rect(16 + i, 8 - i, 1, 1, shadow) if i < 4 else None

    on_select = text_colours(text, t.highlight_text)
    return Skin(
        boxes,
        text={
            "PanelButtonCommand": text_colours(text),
            "ItemView": text_colours(text, text, t.highlight_text, None if grey else text),
            "MenuItem": on_select,
            "MenuBarItem": on_select,
            "ToolTip": text_colours(tip_text),
            "TitleBar": text_colours(t.caption_text, t.title_text),
        },
        general={
            "scroll_arrows": True, "transient_scrollbar": False, "menubar_mouse_tracking": True,
            "button_contents_shift": True, "square_combo_button": True,
            "active_tab_overlap": 2, "tree_branch_line": True, 
            "vertical_spin_indicators": True, "layout_spacing": 5, "layout_margin": 6,
            "menu_separator_height": 6, "submenu_overlap": 3,
        },
        sections={
            # a combo box is a white field with a raised arrow button
            "ComboBox": {"frame.element": "lineedit", "interior.element": "lineedit"},
        },
        check=check,
        radio=radio,
        check_size=13,
        handle=handle,
        handle_size=(11, 21),
        handle_upright=True,
        scroll_width=16,
        scroll_button=Box(face, window, 3),
        arrow={"normal": BLACK, "focused": BLACK, "pressed": BLACK, "disabled": shadow},
        flat_arrow={"normal": BLACK, "focused": BLACK, "pressed": BLACK, "disabled": shadow},
        tab_lift=2,
        progress_block=(8, 2),
        boxed_tree=True,
        bevelled=True,
        panel={
            "panel": Box(t.bg, ((soft, BLACK), (WHITE, shadow)), 2),
            "popup": Box(t.bg, ((soft, BLACK), (WHITE, shadow)), 4),
            "tooltip": Box(tip, ((BLACK, BLACK),), 2),
            "normal": raised, "hover": raised, "focus": checked, "minimized": raised,
            "attention": Box(t.highlight, up, 3),
            "progress": Box(mix(face, t.highlight, 0.35), (), 2),
        },
    )  # fmt: skip



# ------------------------------------------------------------------ GEOS on PCs


def newdeal(t: Theme) -> Skin:
    """NewDeal: Windows 95 in EGA's colours, with one grey less and darker troughs."""
    skin = win95(t, soft=t.button, shadow=t.border, trough=mix(t.button, t.border, 0.5))
    grey = dict.fromkeys(("normal", "focused", "pressed"), "#303030") | {"disabled": mix(t.button, t.border, 0.5)}
    return replace(skin, arrow=grey)


def ensemble(t: Theme) -> Skin:
    """GeoWorks Ensemble: Motif with white light, and with black lines around what is white."""
    face, line = t.button, t.border
    lit, well = mix(face, WHITE, 0.3), mix(face, line, 0.5)

    def up(fill: str, lines: int = 2, size: int = 3) -> Box:
        return Box(fill, ((WHITE, line),) * lines, max(size, lines))

    def down(fill: str, lines: int = 2, size: int = 3) -> Box:
        return Box(fill, ((line, WHITE),) * lines, max(size, lines))

    select, held = Box(t.highlight), mix(face, BLACK, 0.1)
    skin = motif(t)
    boxes = skin.boxes | {
        "button": states(up(face), up(lit), down(held)), "tool": states(up(face, 1), up(lit, 1), down(held, 1)),
        "field": states(Box(t.frame, ((BLACK, BLACK),), 3), Box(t.frame, ((BLACK, BLACK),) * 2, 3)),
        "common": states(down(t.bg, 1, 2)), "group": states(Box(t.bg, ((line, WHITE), (WHITE, line)), 4)),
        "tab": states(up(mix(t.bg, BLACK, 0.08), 1, 4), up(t.bg, 1, 4), None, up(t.bg, 1, 4)), "tabframe": states(up(t.bg, 1)),
        "item": states(Box(t.view, (), 2), Box(mix(t.view, face, 0.4), (), 2), Box(t.highlight, (), 2), Box(line, (), 2)),
        "menu": states(up(t.popup)), "menuitem": states(select), "menubar": states(up(t.bar, 1, 2)), "menubaritem": states(select),
        "header": states(up(t.heading, 1), up(lit, 1), down(held, 1)), "toolbar": states(Box(t.bar, (), 0)),
        "titlebar": states(up(t.caption, 1), up(t.title, 1)), "thumb": states(up(face, 1), up(lit, 1), up(lit, 1)),
        "groove": states(down(well, 1, 1)), "slider": states(down(well, 1)), "progress": states(down(well, 1)), "bar": states(up(t.accent, 1)),
    }  # fmt: skip

    def arrow(c: Canvas, way: str, state: str) -> None:
        """A raised triangle in the trough."""
        c.rect(0, 0, 16, 16, well)
        turn = {
            "up": lambda x, y: (x, y), "down": lambda x, y: (x, 16 - y), "left": lambda x, y: (y, x), "right": lambda x, y: (16 - y, x),
        }[way]  # fmt: skip
        tip, left, right = (turn(*at) for at in ((8, 2), (2, 14), (14, 14)))
        c.polygon([tip, left, right], well if state == "disabled" else lit if state == "focused" else face)
        for a, b in ((tip, left), (left, right), (right, tip)):
            x, y = (a[0] + b[0]) / 2 - 8, (a[1] + b[1]) / 2 - 8
            inner = [(px + (8 - px) * 0.22, py + (8 - py) * 0.22) for px, py in (b, a)]
            c.polygon([a, b, *inner], WHITE if (x + y < 0) != (state == "pressed") else line)

    def handle(c: Canvas, state: str) -> None:
        draw_box(c, 0, 0, 16, 24, up(lit if state == "focused" else face))

    white = text_colours(t.text, t.highlight_text)
    return replace(
        skin, boxes=boxes, scroll_draw=arrow, handle=handle,
        text={**skin.text, "ItemView": text_colours(t.text, t.text, t.highlight_text, WHITE), "MenuItem": white, "MenuBarItem": white},
        panel=skin.panel | {
            "panel": up(t.bar), "popup": up(t.popup, 2, 4), "normal": up(t.bar), "hover": up(lit), "focus": down(held),
            "minimized": up(t.bar, 1), "attention": up(t.title), "progress": up(t.accent, 1),
        },
    )  # fmt: skip


# ------------------------------------------------------------------ OS/2


def presenter(t: Theme) -> Skin:
    """OS/2 Warp 4: thick bevels in a groove, coloured tabs, dark blue in menus and grey where something is chosen."""
    skin, face, grey = win95(t), t.button, t.border
    groove, bevel, sunk = (grey, WHITE), (WHITE, grey), (grey, WHITE)
    up, lit = Box(face, (groove, bevel, bevel), 4), Box(t.hover, (groove, bevel, bevel), 4)
    held = Box(mix(face, BLACK, 0.08), (groove, sunk, sunk), 4)
    line = (BLACK, BLACK)
    key, pressed = Box(face, (line, bevel), 3), Box(mix(face, BLACK, 0.08), (line, sunk), 3)
    slab = Box(face, (bevel, bevel), 3)
    blue, cloth = Box(t.accent), mix(face, WHITE, 0.12)
    boxes = {
        **skin.boxes, "button": states(up, lit, held, held), "tool": states(key, Box(t.hover, (line, bevel), 3), pressed, pressed),
        "field": states(Box(t.frame, (sunk, (grey, face)), 3)), "common": states(Box(t.bg, (sunk,), 2)),
        "group": states(Box(t.bg, ((grey, grey),), 4)),
        "tab": states(Box("#86deae", (bevel,), 4, 5), Box("#a4e8c2", (bevel,), 4, 5), None, Box("#55deff", (bevel,), 4, 5)),
        "tabframe": states(Box(t.bg, (bevel,), 3)),
        "item": states(Box(t.view, (), 1), Box(mix(t.view, grey, 0.15), (), 1), Box(t.highlight, (), 1), Box(t.highlight, (), 1)),
        "menu": states(Box(t.popup, ((WHITE, BLACK),), 2)), "menuitem": states(blue), "menubaritem": states(blue),
        "header": states(Box(face, (bevel,), 2), Box(t.hover, (bevel,), 2), Box(face, (sunk,), 2)),
        "thumb": states(slab), "groove": states(Box(cloth, ((grey, WHITE),), 1)), "slider": states(Box(cloth, (sunk,), 2)),
        "progress": states(Box(face, (sunk,), 2)), "bar": states(blue), "toolbar": states(Box(t.bg)),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        # a small button in a groove; it stays down
        on = mark == "checked"
        draw_box(c, 0, 0, 13, 13, Box(face, (groove, sunk if on or state == "pressed" else bevel), 2))
        ink = grey if state == "disabled" else BLACK
        if on:
            c.bitmap(_TICK, 3, 3, ink)
        elif mark == "tristate":
            c.rect(4, 6, 5, 2, ink)

    def ridges(c: Canvas, state: str) -> None:
        for y in range(0, 10, 2):
            c.rect(1, y, 5, 1, BLACK)
            c.rect(1, y + 1, 5, 1, WHITE)

    on_blue = text_colours(t.text, WHITE)
    down = Box(mix(face, BLACK, 0.1), ((grey, WHITE),), 3)
    panel = {
        "panel": Box(t.bar, ((WHITE, BLACK),), 2), "popup": Box(t.popup, ((WHITE, BLACK), bevel), 4), "tooltip": skin.panel["tooltip"],
        "normal": Box(t.bar, ((WHITE, BLACK),), 3), "hover": Box(t.hover, ((WHITE, BLACK),), 3), "focus": down,
        "minimized": Box(t.bar, ((mix(t.bar, BLACK, 0.2),) * 2,), 3), "attention": Box("#ffff80", ((WHITE, BLACK),), 3),
        "progress": Box(mix(face, t.accent, 0.3), ((WHITE, BLACK),), 3),
    }  # fmt: skip
    return replace(
        skin, boxes=boxes, text={**skin.text, "MenuItem": on_blue, "MenuBarItem": on_blue}, check=check, grip=ridges,
        scroll_button=slab, panel=panel, progress_block=None)  # fmt: skip


# ------------------------------------------------------------------ RISC OS

_SLAB_RADIO = ("....####....", "..########..", ".##########.", ".##########.", *("############",) * 4, ".##########.", ".##########.",
               "..########..", "....####....")  # fmt: skip


def riscos(t: Theme) -> Skin:
    """RISC OS 3.5: slabs with a light and a dark side, two pixels each, fields and menus with a black line."""
    skin, face, dark, light = win95(t), t.button, t.border, "#f0f0f0"
    line, edge, sunk = ((BLACK, BLACK),), ((light, dark),) * 2, ((dark, light),) * 2
    up, lit, held = Box(face, edge, 3), Box(t.hover, edge, 3), Box(mix(t.hover, BLACK, 0.12), sunk, 3)
    grey = "#b0b0b0"
    slab = Box(grey, ((mix(grey, WHITE, 0.6), dark),), 3)
    chosen, field = Box(t.highlight), Box(t.frame, line, 2)
    boxes = {
        **skin.boxes, "button": states(up, lit, held, held), "tool": states(Box(t.bar, (), 3), lit, held, held),
        "field": states(field), "common": states(Box(t.bg, ((dark, light),), 2)),
        "group": states(Box(t.bg, ((grey, light), (grey, light), (light, grey), (light, grey)), 5)),
        "tab": states(Box(mix(face, BLACK, 0.12), edge, 4), lit, None, up), "tabframe": states(Box(t.bg, edge, 3)),
        "item": states(Box(t.view, (), 1), Box(t.hover, (), 1), Box(t.highlight, (), 1), Box("#303030", (), 1)),
        "menu": states(Box(t.popup, line, 2)), "menuitem": states(chosen), "menubaritem": states(chosen),
        "header": states(up, lit, held), "toolbar": states(Box(t.bar)), "tooltip": states(Box(t.recipe.tooltip[0], line, 2)),
        "thumb": states(slab, Box(t.hover, ((WHITE, dark),), 3), Box(t.hover, ((WHITE, dark),), 3)),
        "groove": states(Box(dark, line, 1)), "slider": states(Box(dark, line, 1)),
        "progress": states(field), "bar": states(Box("#d00000", line, 1)),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        down = mark == "checked" or state == "pressed"
        draw_box(c, 0, 0, 13, 13, Box(face, sunk if down else edge, 2))
        ink = dark if state == "disabled" else BLACK
        if mark == "checked":
            c.bitmap(_TICK, 3, 3, ink)
        elif mark == "tristate":
            c.rect(4, 5, 5, 3, ink)

    def radio(c: Canvas, on: bool, state: str) -> None:
        low, high = (dark, light) if on or state == "pressed" else (light, dark)
        for y, row in enumerate(_SLAB_RADIO):
            for x, dot in enumerate(row):
                if dot == "#":
                    c.rect(x, y, 1, 1, low if x + y < 9 else high if x + y > 13 else face)
        for y, row in enumerate(_SLAB_RADIO[2:-2]):
            c.rect(2 + (len(row) - len(row.strip("."))) // 2, 2 + y, 8 - (len(row) - len(row.strip("."))), 1, face)
        if on:
            c.rect(4, 4, 4, 4, dark if state == "disabled" else BLACK)

    def arrow(c: Canvas, way: str, state: str) -> None:
        """A triangle engraved in a slab."""
        down = state == "pressed"
        draw_box(c, 0, 0, 16, 16, Box(t.hover if state in ("focused", "pressed") else grey, ((dark, WHITE) if down else (WHITE, dark),), 2))
        turn = {
            "up": lambda x, y: (x, y), "down": lambda x, y: (x, 16 - y),
            "left": lambda x, y: (y, x), "right": lambda x, y: (16 - y, x),
        }[way]  # fmt: skip
        c.polygon([turn(*p) for p in ((8, 3), (13, 13), (3, 13))], mix(grey, BLACK, 0.2 if state == "disabled" else 0.55))
        c.polygon([turn(*p) for p in ((8, 6), (11.5, 12), (4.5, 12))], mix(grey, WHITE, 0.25))

    black = text_colours(t.text, t.highlight_text)
    panel = {
        "panel": Box(t.bar, line, 1), "popup": Box(t.popup, line, 2), "tooltip": skin.panel["tooltip"], "normal": Box(t.bar, (), 3),
        "hover": Box(t.hover, edge, 3), "focus": Box(t.hover, sunk, 3), "minimized": Box(t.bar, (), 3), "attention": Box("#f0b000", edge, 3),
        "progress": Box("#00b0f0", edge, 3),
    }  # fmt: skip
    return replace(
        skin, boxes=boxes, text={**skin.text, "MenuItem": black, "MenuBarItem": black}, check=check, radio=radio,
        scroll_draw=arrow, panel=panel, progress_block=None)  # fmt: skip


# ------------------------------------------------------------------ Windows 3.1

_CROSS = ("#.......#", ".#.....#.", "..#...#..", "...#.#...", "....#....", "...#.#...", "..#...#..",
          ".#.....#.", "#.......#")  # fmt: skip


def win31(t: Theme) -> Skin:
    """White windows with black lines; only buttons and scroll bars stand out."""
    face, text = t.button, t.text
    shadow = mix(face, BLACK, 1 / 3)
    line = (t.border, t.border)
    up, down = (line, (WHITE, shadow), (face, shadow)), (line, (shadow, face))
    raised, pushed = Box(face, up, 4), Box(face, down, 4)
    held = Box(mix(face, WHITE, 0.5), down, 4)
    thin = Box(face, (line, (WHITE, shadow)), 3)
    boxed, select = Box(t.frame, (line,), 2), Box(t.highlight)
    tip, tip_text = tooltip_colours(t)
    boxes = {
        "button": states(raised, raised, pushed, held),
        "tool": states(thin, thin, Box(face, down, 3), Box(mix(face, WHITE, 0.5), down, 3)),
        "field": states(boxed),
        "common": states(Box(t.bg, (line,), 1)),
        "group": states(Box(t.bg, (line,), 4)),
        "tab": states(Box(face, (line, (WHITE, shadow)), 4), None, None,
                      Box(t.bg, (line,), 4)),
        "tabframe": states(Box(t.bg, (line,), 3)),
        "item": states(Box(t.view, (), 1), Box(t.hover, (), 1), Box(t.highlight, (), 1),
                       Box(shadow, (), 1)),
        "menu": states(Box(t.popup, (line,), 2)),
        "menuitem": states(select),
        "menubar": states(Box(t.bar, (), 0)),
        "menubaritem": states(select),
        "header": states(thin, thin, Box(face, down, 3)),
        "tooltip": states(Box(tip, (line,), 3)),
        "toolbar": states(Box(face, (), 0)),
        "dock": states(Box(t.bg)),
        "titlebar": states(Box(t.caption), Box(t.title)),
        "thumb": states(Box(face, (line, (WHITE, shadow)), 3)),
        "groove": states(Box(mix(face, WHITE, 0.35))),
        "slider": states(Box(mix(face, WHITE, 0.35), (line,), 2)),
        "progress": states(Box(t.frame, (line,), 1)),
        "bar": states(select),
        "splitter": states(Box(t.bg)),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        ink = t.dim if state == "disabled" else BLACK
        c.rect(0, 0, 13, 13, ink)
        k = 2 if state == "pressed" else 1
        c.rect(k, k, 13 - 2 * k, 13 - 2 * k, t.frame)
        if mark == "checked":
            c.bitmap(_CROSS, 2, 2, ink)
        elif mark == "tristate":
            c.rect(3, 3, 7, 7, mix(ink, WHITE, 0.45))

    def radio(c: Canvas, on: bool, state: str) -> None:
        ink = t.dim if state == "disabled" else BLACK
        c.circle(6.5, 6.5, 6.5, ink)
        c.circle(6.5, 6.5, 4.5 if state == "pressed" else 5.5, t.frame)
        if on:
            c.circle(6.5, 6.5, 3, ink)

    def handle(c: Canvas, state: str) -> None:
        draw_box(c, 0, 0, 13, 19, raised)

    inks = {"normal": BLACK, "focused": BLACK, "pressed": BLACK, "disabled": shadow}
    on_select = text_colours(text, t.highlight_text)
    return Skin(
        boxes,
        text={
            "PanelButtonCommand": text_colours(text),
            "ItemView": text_colours(text, text, t.highlight_text),
            "MenuItem": on_select, "MenuBarItem": on_select, "ToolTip": text_colours(tip_text),
            "TitleBar": text_colours(t.caption_text, t.title_text),
        },
        general={
            "scroll_arrows": True, "button_contents_shift": True, "square_combo_button": True,
            "tree_branch_line": True, "vertical_spin_indicators": True,
            "layout_spacing": 6, "layout_margin": 8, "menu_separator_height": 6,
        },
        sections={"ComboBox": {"frame.element": "lineedit", "interior.element": "lineedit"}},
        check=check, radio=radio, check_size=13, handle=handle, handle_size=(13, 19),
        scroll_width=17, scroll_button=thin, arrow=inks, flat_arrow=inks, bevelled=False,
        header_line=None,
        panel={
            "panel": Box(face, (line, (WHITE, shadow)), 3), "popup": Box(t.popup, (line,), 4),
            "tooltip": Box(tip, (line,), 2), "normal": thin, "hover": thin, "focus": held,
            "minimized": thin, "attention": Box(t.highlight, (line, (WHITE, shadow)), 3),
            "progress": Box(mix(face, t.highlight, 0.35), (line,), 3),
        },
    )  # fmt: skip


# ------------------------------------------------------------------ Motif (CDE)

_MOTIF_TICK = (".........##", "........##.", ".......##..", "......##...", "##...##....",
               ".##.##.....", "..###......", "...#.......")  # fmt: skip


def edges(colour: str) -> tuple[str, str]:
    """The light and dark sides Motif gives a colour."""
    return mix(colour, WHITE, 0.52), mix(colour, BLACK, 0.45)


def raised(fill: str, n: int = 2, size: int = 3) -> Box:
    return Box(fill, (edges(fill),) * n, size)


def sunken(fill: str, around: str, n: int = 2, size: int = 3) -> Box:
    light, dark = edges(around)
    return Box(fill, ((dark, light),) * n, size)


def motif(t: Theme) -> Skin:
    face, text = t.button, t.text
    well = mix(t.bg, BLACK, 0.17)  # Motif's "select colour": troughs, buttons held down
    held = sunken(mix(face, BLACK, 0.14), face)
    lit = raised(mix(face, t.hover, 0.4))
    light, dark = edges(t.bg)
    select = raised(t.highlight, 2, 2)
    tip, tip_text = tooltip_colours(t)
    boxes = {
        "button": states(raised(face), lit, held, held),
        "tool": states(raised(face), lit, held, held),
        "field": states(sunken(t.frame, t.bg)),
        "common": states(sunken(t.bg, t.bg, 2, 2)),
        "group": states(Box(t.bg, ((dark, light), (light, dark)), 4)),
        "tab": states(raised(mix(t.bg, BLACK, 0.08), 2, 4), raised(t.bg, 2, 4), None,
                      raised(t.bg, 2, 4)),
        "tabframe": states(raised(t.bg)),
        "item": states(Box(t.view, (), 2), Box(mix(t.view, t.hover, 0.45), (), 2), select,
                       Box(mix(t.highlight, t.view, 0.5), (), 2)),
        "menu": states(raised(t.popup)),
        "menuitem": states(select),
        "menubar": states(raised(t.bar, 1, 2)),
        "menubaritem": states(select),
        "header": states(raised(t.heading), raised(mix(t.heading, t.hover, 0.4)),
                         sunken(t.heading, t.heading)),
        "tooltip": states(Box(tip, ((BLACK, BLACK),), 3)),
        "toolbar": states(raised(t.bar, 1, 2)),
        "dock": states(Box(t.bg)),
        "titlebar": states(raised(t.caption), raised(t.title)),
        "thumb": states(raised(face), lit, lit),
        "groove": states(sunken(well, t.bg, 1, 1)),
        "slider": states(sunken(well, t.bg)),
        "progress": states(sunken(well, t.bg)),
        "bar": states(raised(t.highlight)),
        "splitter": states(Box(t.bg)),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        on = mark == "checked"
        draw_box(c, 0, 1, 12, 12, sunken(well, t.bg) if on or state == "pressed" else raised(t.bg))
        ink = t.dim if state == "disabled" else text
        if on:
            c.bitmap(_MOTIF_TICK, 3, 0, t.bg)
            c.bitmap(_MOTIF_TICK, 2, 0, ink)
        elif mark == "tristate":
            c.rect(3, 6, 6, 2, ink)

    def radio(c: Canvas, on: bool, state: str) -> None:
        # a diamond, raised or pushed in
        down = on or state == "pressed"
        high, low = (dark, light) if down else (light, dark)
        fill = (t.dim if state == "disabled" else t.highlight) if on else t.bg
        for i in range(7):
            for y, colour in ((i, high), (12 - i, low)):
                if i < 6 or colour == low:
                    c.rect(6 - i, y, 2 * i + 1, 1, colour)
        for i in range(5):
            for y in (i + 2, 10 - i):
                c.rect(6 - i, y, 2 * i + 1, 1, fill)

    def handle(c: Canvas, state: str) -> None:
        draw_box(c, 0, 0, 16, 24, raised(face))
        c.rect(2, 11, 12, 1, edges(face)[1])
        c.rect(2, 12, 12, 1, edges(face)[0])

    def arrow(c: Canvas, way: str, state: str) -> None:
        """A bevelled triangle lying in the trough."""
        c.rect(0, 0, 16, 16, well)
        fill = face if state != "disabled" else mix(face, well, 0.6)
        hi, lo = edges(face) if state != "pressed" else edges(face)[::-1]
        a, b, m = 2, 14, 8
        up = {"tip": (m, a), "left": (a, b), "right": (b, b)}
        turn = {
            "up": lambda x, y: (x, y), "down": lambda x, y: (x, 16 - y),
            "left": lambda x, y: (y, x), "right": lambda x, y: (16 - y, x),
        }[way]  # fmt: skip
        tip_at, one, two = (turn(*up[k]) for k in ("tip", "left", "right"))
        c.polygon([tip_at, one, two], fill)

        def side(p, q, colour: str) -> None:
            # a strip along p-q, two pixels wide, towards the middle
            mx, my = (tip_at[0] + one[0] + two[0]) / 3, (tip_at[1] + one[1] + two[1]) / 3
            pull = 0.36
            inner = [(x + (mx - x) * pull, y + (my - y) * pull) for x, y in (q, p)]
            c.polygon([p, q, *inner], colour)

        # the side towards the light (top left) is bright
        for p, q in ((tip_at, one), (tip_at, two), (one, two)):
            x, y = (p[0] + q[0]) / 2 - 8, (p[1] + q[1]) / 2 - 8
            side(p, q, hi if x + y < 0 or (x + y == 0 and x < 0) else lo)

    inks = {"normal": text, "focused": text, "pressed": text, "disabled": t.dim}
    chosen = text_colours(text, t.highlight_text)
    return Skin(
        boxes,
        text={
            "PanelButtonCommand": text_colours(text),
            "ItemView": text_colours(text, text, t.highlight_text, legible(
                text, mix(t.highlight, t.view, 0.5))),
            "MenuItem": chosen, "MenuBarItem": chosen, "ToolTip": text_colours(tip_text),
            "HeaderSection": text_colours(t.heading_text),
            "TitleBar": text_colours(t.caption_text, t.title_text),
        },
        general={
            "scroll_arrows": True, "layout_spacing": 7, "layout_margin": 9,
            "menu_separator_height": 6, "vertical_spin_indicators": True, "tree_branch_line": True,
        },
        check=check, radio=radio, check_size=14, handle=handle, handle_size=(24, 16), handle_upright=True,
        scroll_width=16, scroll_draw=arrow, arrow=inks, flat_arrow=inks, tab_lift=2,
        bevelled=True, boxed_tree=True,
        panel={
            "panel": raised(t.bar), "popup": raised(t.popup, 2, 4),
            "tooltip": Box(tip, ((BLACK, BLACK),), 2), "normal": raised(t.bar, 1),
            "hover": raised(mix(t.bar, t.hover, 0.4), 1),
            "focus": sunken(mix(t.bar, BLACK, 0.14), t.bar),
            "minimized": Box(t.bar, ((mix(t.bar, BLACK, 0.2),) * 2,), 3),
            "attention": raised(t.title), "progress": raised(t.highlight, 1),
        },
    )  # fmt: skip


# ------------------------------------------------------------------ IRIX


def bevel(fill: str, down: bool = False) -> tuple[tuple[str, str], ...]:
    """Two pixels, the outer one half as strong: 4Dwm had it of every other pixel there."""
    light, dark = mix(fill, WHITE, 0.68), mix(fill, BLACK, 0.5)
    rings = ((mix(fill, light, 0.75), dark), (mix(fill, light, 0.5), mix(fill, dark, 0.5)))
    return tuple((b, a) for a, b in rings) if down else rings


def indigo(t: Theme) -> Skin:
    """IRIX: Motif in light grey, with deeper troughs, files on teal and what can be typed into on rose."""
    skin, face, ink = motif(t), t.button, t.text
    deep = ((mix(face, BLACK, 0.25), mix(face, WHITE, 0.75)), (mix(face, BLACK, 0.5), face), ("#2f2f2f", mix(face, BLACK, 0.25)))
    # scroll bars: darker than grey windows, in the other schemes like windows
    slab, trough = t.caption if t.id == "irix" else face, mix(face, BLACK, 0.08)

    def up(fill: str, size: int = 3) -> Box:
        return Box(fill, bevel(fill), size)

    def well(fill: str, size: int = 4) -> Box:
        return Box(fill, deep, size)

    lit, held = up(t.hover), well(mix(face, BLACK, 0.12))
    chosen = Box(t.highlight, (), 2)
    boxes = {
        **skin.boxes, "button": states(up(face), lit, held, held), "tool": states(Box(t.bar, (), 3), lit, held, held),
        "field": states(well(t.frame)), "common": states(well(t.bg)),
        "item": states(Box(t.view, (), 2), Box(mix(t.view, WHITE, 0.15), (), 2), chosen, Box(mix(t.highlight, t.view, 0.35), (), 2)),
        "menu": states(up(t.popup)), "menuitem": states(up(t.hover)), "menubaritem": states(up(t.hover)),
        "menubar": states(up(t.bar)), "toolbar": states(Box(t.bar)), "header": states(up(t.heading), lit),
        "tab": states(up(mix(t.bg, BLACK, 0.12), 4), up(t.hover, 4), None, up(t.bg, 4)), "tabframe": states(up(t.bg)),
        "thumb": states(up(slab), up(mix(slab, WHITE, 0.2)), up(mix(slab, WHITE, 0.2))), "groove": states(Box(trough, ((slab, slab),), 1)),
        "progress": states(well(trough)), "bar": states(up(t.accent)), "slider": states(well(trough)),
    }  # fmt: skip
    plain = text_colours(ink)
    text = {**skin.text, "PanelButtonCommand": plain, "PanelButtonTool": plain, "ToolbarButton": plain, "Tab": plain,
            "MenuItem": plain, "MenuBarItem": plain, "ItemView": plain, "HeaderSection": plain}  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        faint = state == "disabled"
        draw_box(c, 0, 1, 12, 12, Box(face, bevel(face, down=state == "pressed"), 2))
        if mark == "checked":  # a red tick, larger than its box
            for dx, colour in ((1, mix(face, BLACK, 0.4)), (0, mix("#c00000", face, 0.6 if faint else 0))):
                c.bitmap(_MOTIF_TICK, 2 + dx, dx, colour)
        elif mark == "tristate":
            c.rect(3, 6, 6, 2, t.dim if faint else "#c00000")

    def ridges(c: Canvas, state: str) -> None:
        for y in (1, 4, 7):
            c.rect(0, y, 9, 1, mix(slab, BLACK, 0.5))
            c.rect(0, y + 1, 9, 1, mix(slab, WHITE, 0.5))

    def arrow(c: Canvas, way: str, state: str) -> None:
        """A dark triangle in a frame."""
        draw_box(c, 0, 0, 16, 16, Box(slab, bevel(slab, down=state == "pressed"), 2))
        turn = {
            "up": lambda x, y: (x, y), "down": lambda x, y: (x, 16 - y),
            "left": lambda x, y: (y, x), "right": lambda x, y: (16 - y, x),
        }[way]  # fmt: skip
        c.polygon([turn(*p) for p in ((8, 4), (12, 12), (4, 12))], mix(slab, BLACK, 0.2 if state == "disabled" else 0.5))

    panel = {
        "panel": up(t.bar), "popup": up(t.popup, 4), "tooltip": skin.panel["tooltip"], "normal": up(t.bar), "hover": up(t.hover),
        "focus": well(mix(t.bar, BLACK, 0.12)), "minimized": Box(t.bar, ((mix(t.bar, BLACK, 0.2),) * 2,), 3),
        "attention": up(t.title), "progress": up(mix(t.bar, t.accent, 0.4)),
    }  # fmt: skip
    return replace(skin, boxes=boxes, text=text, check=check, grip=ridges, scroll_draw=arrow, panel=panel)


# ------------------------------------------------------------------ BeOS


def beos(t: Theme) -> Skin:
    """Soft one-pixel bevels inside a grey line."""
    face, text = t.button, t.text
    line = (t.border, t.border)
    soft = (WHITE, mix(face, BLACK, 0.18))
    dip = (mix(t.bg, BLACK, 0.28), WHITE)
    blue = mix(t.desktop, "#0000ff", 0.35)  # the marks' colour
    r = round(t.rounding)

    def up(fill: str, n: int = 3) -> Box:
        return Box(fill, (line, soft), n, r, shade=((0, mix(fill, WHITE, 0.45)), (1, fill)))

    held = Box(mix(face, BLACK, 0.28), (line, (mix(face, BLACK, 0.45), mix(face, BLACK, 0.2))), 3, r)
    lit = up(mix(face, t.accent, 0.12))
    field = Box(t.frame, (dip, line), 3)
    select = Box(t.highlight)
    tip, tip_text = tooltip_colours(t)
    boxes = {
        "button": states(up(face), lit, held, held),
        "tool": states(up(face), lit, held, held),
        "field": states(field, field, Box(t.frame, (dip, (blue, blue)), 3)),
        "common": states(Box(t.bg, (dip,), 2)),
        "group": states(Box(t.bg, (dip, dip[::-1]), 4)),
        "tab": states(up(mix(face, BLACK, 0.06), 4), up(face, 4), None, up(t.bg, 4)),
        "tabframe": states(Box(t.bg, (line, soft), 3)),
        "item": states(Box(t.view, (), 1), Box(mix(t.view, t.highlight, 0.3), (), 1), select,
                       Box(mix(t.highlight, t.view, 0.45), (), 1)),
        "menu": states(Box(t.popup, (line, soft), 3)),
        "menuitem": states(select),
        "menubar": states(Box(t.bar, (soft,), 1)),
        "menubaritem": states(select),
        "header": states(up(face), lit, held),
        "tooltip": states(Box(tip, (line,), 3)),
        "toolbar": states(Box(t.bg, (soft,), 1)),
        "dock": states(Box(t.bg)),
        "titlebar": states(Box(t.caption), Box(t.title)),
        "thumb": states(up(mix(face, WHITE, 0.1))),
        "groove": states(Box(mix(t.bg, BLACK, 0.2), (((mix(t.bg, BLACK, 0.35)),) * 2,), 1)),
        "slider": states(Box(mix(t.bg, BLACK, 0.2), (dip,), 2)),
        "progress": states(Box(t.frame, (dip, line), 2)),
        "bar": states(Box(mix(t.desktop, WHITE, 0.35), (), 1,
                          shade=((0, mix(t.desktop, WHITE, 0.6)), (1, mix(t.desktop, WHITE, 0.2))))),
        "splitter": states(Box(t.bg)),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        draw_box(c, 0, 0, 13, 13, held if state == "pressed" else field)
        ink = t.dim if state == "disabled" else blue
        if mark == "checked":
            for dx in (0, 1):
                for i in range(7):
                    c.rect(3 + min(i + dx, 6), 3 + i, 1, 1, ink)
                    c.rect(9 - min(i + dx, 6), 3 + i, 1, 1, ink)
        elif mark == "tristate":
            c.rect(3, 6, 7, 2, ink)

    def radio(c: Canvas, on: bool, state: str) -> None:
        c.circle(6.5, 6.5, 6.5, t.border)
        c.circle(6.5, 6.5, 5.5, t.frame if state != "pressed" else mix(t.frame, BLACK, 0.2))
        if on:
            c.circle(6.5, 6.5, 3.2, t.dim if state == "disabled" else blue)

    def handle(c: Canvas, state: str) -> None:
        draw_box(c, 0, 0, 12, 18, lit if state in ("focused", "pressed") else up(face))
        for y in (6, 8, 10):
            c.rect(4, y, 4, 1, t.border)

    inks = {"normal": text, "focused": text, "pressed": text, "disabled": t.border}
    chosen = text_colours(text, t.highlight_text)
    return Skin(
        boxes,
        text={
            "PanelButtonCommand": text_colours(text),
            "ItemView": text_colours(text, text, t.highlight_text), "MenuItem": chosen,
            "MenuBarItem": chosen, "ToolTip": text_colours(tip_text),
            "TitleBar": text_colours(t.caption_text, t.title_text),
        },
        general={"scroll_arrows": True, "tree_branch_line": False,
                 "layout_spacing": 6, "menu_separator_height": 6},
        check=check, radio=radio, check_size=13, handle=handle, handle_size=(12, 18),
        scroll_width=15, scroll_button=Box(face, (line, soft), 3), arrow=inks, flat_arrow=inks,
        bevelled=True, radius=r,
        panel={
            "panel": Box(t.bg, (line, soft), 3), "popup": Box(t.popup, (line, soft), 4),
            "tooltip": Box(tip, (line,), 2), "normal": up(face), "hover": lit,
            "focus": Box(mix(t.title, WHITE, 0.15), (line, (mix(t.title, WHITE, 0.6),
                         mix(t.title, BLACK, 0.2))), 3, r),
            "minimized": Box(mix(face, BLACK, 0.06), (line,), 3, r),
            "attention": Box(t.highlight, (line,), 3, r), "progress": up(t.highlight),
        },
    )  # fmt: skip


# ------------------------------------------------------------------ Mac OS 9


def platinum(t: Theme) -> Skin:
    """Light and dark edges inside a black line. What one can move is lavender."""
    face, text, r = t.button, t.text, round(t.rounding)
    grey, shadow, trough = mix(face, BLACK, 0.45), mix(face, BLACK, 0.28), mix(face, BLACK, 0.22)
    pale, deep = t.highlight, mix(t.highlight, t.accent, 0.5)
    line, bevel = (BLACK, BLACK), (WHITE, shadow)

    def up(fill: str, radius: int = r, around: tuple[str, str] = line) -> Box:
        return Box(fill, (around, (mix(fill, WHITE, 0.9), mix(fill, BLACK, 0.28))), 3, radius)

    held = Box(grey, (line, (mix(grey, BLACK, 0.4), mix(grey, WHITE, 0.25))), 3, r)
    on = Box(mix(face, BLACK, 0.17), (line, (shadow, face)), 3, r)
    thin = up(face, 0, (grey, grey))
    field = Box(t.frame, ((shadow, WHITE), line), 3)
    tip, tip_text = tooltip_colours(t)
    boxes = {
        "button": states(up(face), up(mix(face, WHITE, 0.35)), held, on),
        "tool": states(thin, up(mix(face, WHITE, 0.35), 0, (grey, grey)),
                       replace(held, radius=0), replace(on, radius=0)),
        "field": states(field, field, Box(t.frame, ((deep, deep), line), 3)),
        "common": states(Box(t.bg, ((shadow, WHITE), line), 2)),
        "group": states(Box(t.bg, ((shadow, WHITE), (WHITE, shadow)), 4)),
        "tab": states(Box(mix(face, BLACK, 0.14), (line, (face, shadow)), 4, 4),
                      Box(mix(face, BLACK, 0.07), (line, (face, shadow)), 4, 4), None,
                      Box(t.bg, (line, bevel), 4, 4)),
        "tabframe": states(Box(t.bg, (line, bevel), 3)),
        "item": states(Box(t.view, (), 1), Box(mix(t.view, pale, 0.4), (), 1), Box(pale, (), 1),
                       Box(mix(t.view, BLACK, 0.13), (), 1)),
        "menu": states(Box(t.popup, (line, bevel), 3)),
        "menuitem": states(Box(t.accent)),
        "menubar": states(Box(t.bar, (bevel,), 1)),
        "menubaritem": states(Box(t.accent)),
        "header": states(Box(face, (bevel,), 2), Box(mix(face, WHITE, 0.35), (bevel,), 2),
                         Box(trough, ((grey, face),), 2)),
        "tooltip": states(Box(tip, (line,), 3)),
        "toolbar": states(Box(t.bg, (bevel,), 1)),
        "dock": states(Box(t.bg)),
        "titlebar": states(Box(t.caption), Box(t.title)),
        "thumb": states(up(pale, 0), up(mix(pale, WHITE, 0.3), 0), up(mix(pale, t.accent, 0.3), 0)),
        "groove": states(Box(trough, ((grey, face),), 1)),
        "slider": states(Box(trough, ((shadow, WHITE), line), 2)),
        "progress": states(Box(mix(face, WHITE, 0.4), (line,), 1)),
        "bar": states(Box(deep, (), 1, shade=((0, mix(t.accent, WHITE, 0.3)), (0.35, mix(pale, WHITE, 0.3)),
                                              (0.7, deep), (1, t.accent)))),
        "splitter": states(Box(t.bg)),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        ink = grey if state == "disabled" else BLACK
        draw_box(c, 0, 0, 13, 13, Box(held.fill, ((ink, ink), held.rings[1]), 2) if state == "pressed" else
                 Box(face, ((ink, ink), bevel), 2))  # fmt: skip
        if mark == "checked":
            c.bitmap(_TICK, 4, 4, shadow)
            c.bitmap(_TICK, 3, 3, ink)
        elif mark == "tristate":
            c.rect(3, 5, 7, 2, ink)

    def radio(c: Canvas, chosen: bool, state: str) -> None:
        ink = grey if state == "disabled" else BLACK
        fill = grey if state == "pressed" else face
        c.circle(6.5, 6.5, 6.5, ink)
        c.circle(6.5, 6.5, 5.5, mix(fill, BLACK, 0.28))
        c.circle(6, 6, 5, mix(fill, WHITE, 0.9))
        c.circle(6.5, 6.5, 4.5, fill)
        if chosen:
            c.circle(6.5, 6.5, 2.6, ink)

    def ridges(c: Canvas, x: int, y: int, wide: int, many: int, fill: str) -> None:
        for top in range(y, y + 2 * many, 2):
            c.rect(x, top, wide, 1, mix(fill, WHITE, 0.8))
            c.rect(x, top + 1, wide, 1, mix(fill, t.accent, 0.6))

    def handle(c: Canvas, state: str) -> None:
        # points at the scale
        fill = {"focused": mix(pale, WHITE, 0.3), "pressed": mix(pale, t.accent, 0.3), "disabled": face}.get(state, pale)
        for x in range(17):
            cut = max(x - 9, 0)
            c.rect(x, cut, 1, 15 - 2 * cut, BLACK)
            if 0 < x < 16:
                c.rect(x, cut + 1, 1, 13 - 2 * cut, mix(fill, BLACK, 0.28))
                c.rect(x, cut + 1, 1, 12 - 2 * cut, mix(fill, WHITE, 0.9))
                c.rect(x, cut + 2, 1, 11 - 2 * cut, fill) if x > 1 else None
        ridges(c, 4, 4, 6, 4, fill)

    def grip(c: Canvas, state: str) -> None:
        # Kvantum turns it for bars that lie
        ridges(c, 1, 0, 7, 4, mix(pale, t.accent, 0.3) if state == "pressed" else pale)

    inks = {"normal": BLACK, "focused": BLACK, "pressed": BLACK, "disabled": grey}
    chosen = text_colours(text, WHITE)
    return Skin(
        boxes,
        text={
            "PanelButtonCommand": text_colours(text, text, legible(text, grey), text),
            "ItemView": text_colours(text), "MenuItem": chosen, "MenuBarItem": chosen,
            "ToolTip": text_colours(tip_text), "TitleBar": text_colours(t.caption_text, t.title_text),
        },
        general={"scroll_arrows": True, "layout_spacing": 7, "layout_margin": 9, "menu_separator_height": 6,
                 "vertical_spin_indicators": True},
        check=check, radio=radio, check_size=13, handle=handle, handle_size=(15, 17), handle_upright=True,
        grip=grip,
        scroll_width=16, scroll_button=Box(face, (line, bevel), 3), arrow=inks, flat_arrow=inks,
        bevelled=True, tab_lift=2,
        panel={
            "panel": Box(t.bar, ((WHITE, BLACK), (t.bar, shadow)), 2), "popup": Box(t.popup, (line, bevel), 4),
            "tooltip": Box(tip, (line,), 2), "normal": thin, "hover": up(mix(face, WHITE, 0.35), 0, (grey, grey)),
            "focus": Box(mix(face, BLACK, 0.2), ((grey, grey), (shadow, face)), 3), "minimized": Box(t.bar, ((shadow,) * 2,), 3),
            "attention": up(pale, 0), "progress": up(pale, 0, (grey, grey)),
        },
    )  # fmt: skip


# ------------------------------------------------------------------ NeXTSTEP

#: thin, with a bright edge; the dimple on what one drags: black and grey at the top left, white below
_NEXT_TICK = ("........#", ".......#.", "#.....#..", "#....#...", "#...#....", "#..#.....", "#.#......", "##.......",
              "#........")  # fmt: skip
_DIMPLE = {
    "black": (".........", "..###....", ".##......", ".#.......", ".#......."),
    "dark": (".........", ".....#...", "...##....", "..#......", "..#......", ".#......."),
    "white": (".........", ".........", "......#..", ".....###.", "....####.", "...####..", "..#####..", "...##...."),
}  # fmt: skip


def nextstep(t: Theme) -> Skin:
    """White, two greys and black: what is raised has a white edge, a dark one and a black one outside."""
    face, text, dark = t.button, t.text, t.border
    trough = mix(face, dark, 0.5)  # was every other pixel
    edge = ((WHITE, BLACK), (face, dark))
    up, lit = Box(face, edge, 3), Box(t.hover, ((WHITE, BLACK), (t.hover, dark)), 3)
    white = Box(WHITE, ((WHITE, BLACK), (WHITE, dark)), 3)  # held or on
    thin = Box(face, ((WHITE, dark),), 2)
    well = ((dark, WHITE), (BLACK, face))
    field = Box(t.frame, well, 3)
    tip, tip_text = tooltip_colours(t)
    boxes = {
        "button": states(up, lit, white, white),
        "tool": states(thin, Box(t.hover, ((WHITE, dark),), 2), Box(WHITE, ((dark, WHITE),), 2)),
        "field": states(field),
        "common": states(Box(t.bg, ((dark, WHITE),), 2)),
        "group": states(Box(t.bg, ((dark, WHITE), (WHITE, dark)), 4)),
        "tab": states(Box(mix(face, dark, 0.25), edge, 4), Box(mix(face, dark, 0.1), edge, 4), None, Box(t.bg, edge, 4)),
        "tabframe": states(Box(t.bg, edge, 3)),
        # what is chosen is white on grey: here lists and files are on the grey of windows
        "item": states(Box(t.view, (), 1), Box(mix(t.view, WHITE, 0.3), (), 1), Box(WHITE, (), 1),
                       Box(mix(t.view, WHITE, 0.6), (), 1)),
        "menu": states(Box(t.popup, edge, 3)),
        "menuitem": states(white),
        "menubar": states(thin),
        "menubaritem": states(Box(WHITE)),
        "header": states(Box(dark, ((face, BLACK),), 2), Box(mix(dark, face, 0.2), ((face, BLACK),), 2),
                         Box(BLACK, ((BLACK, face),), 2)),
        "tooltip": states(Box(tip, ((BLACK, BLACK),), 3)),
        "toolbar": states(thin),
        "dock": states(Box(t.bg)),
        "titlebar": states(Box(t.caption), Box(t.title)),
        "thumb": states(up, lit, lit),
        "groove": states(Box(trough, ((dark, dark),), 1)),
        "slider": states(Box(trough, ((dark, WHITE),), 1)),
        "progress": states(Box(trough, ((dark, WHITE),), 1)),
        "bar": states(up),
        "splitter": states(Box(t.bg)),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        draw_box(c, 0, 0, 15, 15, white if state == "pressed" else up)
        ink = dark if state == "disabled" else BLACK
        if mark == "checked":
            c.bitmap(_NEXT_TICK, 4, 2, WHITE)
            c.bitmap(_NEXT_TICK, 3, 2, ink)
        elif mark == "tristate":
            c.rect(3, 6, 8, 2, ink)

    def radio(c: Canvas, on: bool, state: str) -> None:
        # a round hole; the light is on in the chosen one
        c.circle(7, 7, 7, dark if state == "disabled" else BLACK)
        c.circle(8, 8, 7, WHITE)
        c.circle(7.5, 7.5, 6.2, dark)
        c.circle(7.9, 7.9, 5.9, face if not (on or state == "pressed") else WHITE)
        if on:
            c.circle(7.7, 7.7, 2.4, dark if state == "disabled" else BLACK)

    def handle(c: Canvas, state: str) -> None:
        draw_box(c, 0, 0, 14, 19, lit if state in ("focused", "pressed") else up)
        c.rect(1, 8, 11, 1, dark)
        c.rect(1, 9, 11, 1, WHITE)

    def dimple(c: Canvas, state: str) -> None:
        for colour, ink in (("white", WHITE), ("dark", dark), ("black", BLACK)):
            c.bitmap(_DIMPLE[colour], 0, 0, ink)

    inks = {"normal": BLACK, "focused": BLACK, "pressed": BLACK, "disabled": dark}
    chosen = text_colours(text, BLACK)
    return Skin(
        boxes,
        text={
            "PanelButtonCommand": text_colours(text), "ItemView": text_colours(text), "MenuItem": chosen,
            "MenuBarItem": chosen, "ToolTip": text_colours(tip_text), "HeaderSection": text_colours(WHITE),
            "TitleBar": text_colours(t.caption_text, t.title_text),
        },
        general={"scroll_arrows": True, "layout_spacing": 7, "layout_margin": 9, "menu_separator_height": 6,
                 "vertical_spin_indicators": True},
        check=check, radio=radio, check_size=15, handle=handle, handle_size=(19, 14), handle_upright=True,
        grip=dimple, scroll_width=18, scroll_button=up, arrow=inks, flat_arrow=inks, bevelled=True, tab_lift=2,
        panel={
            "panel": Box(t.bar, ((WHITE, BLACK),), 2), "popup": Box(t.popup, edge, 4),
            "tooltip": Box(tip, ((BLACK, BLACK),), 2), "normal": up, "hover": lit, "focus": white,
            "minimized": Box(mix(face, dark, 0.25), ((WHITE, dark),), 3), "attention": Box(mix(face, WHITE, 0.5), edge, 3),
            "progress": lit,
        },
    )  # fmt: skip


FAMILIES: dict[str, Callable[[Theme], Skin]] = {
    "win95": win95, "newdeal": newdeal, "ensemble": ensemble, "presenter": presenter, "slab": riscos, "win31": win31, "motif": motif, "beos": beos, "indigo": indigo, "platinum": platinum,
    "next": nextstep,
}  # fmt: skip
