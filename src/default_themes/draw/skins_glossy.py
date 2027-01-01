"""Skins with gradients and rounded corners: Windows XP, Vista and 7."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

from default_themes.draw.skins import Skin, states, text_colours, turned
from default_themes.colour import BLACK, WHITE, legible, mix
from default_themes.svg import Box, Canvas, draw_box
from default_themes.theme import Theme, tooltip_colours

Shade = tuple[tuple[float, str], ...]


def fade(*colours: str) -> Shade:
    """An even gradient through these colours."""
    return tuple((i / (len(colours) - 1), c) for i, c in enumerate(colours))


def glass(colour: str, shine: float = 0.45) -> Shade:
    """Aero's look: a lighter upper half that ends in a hard edge."""
    return ((0, mix(colour, WHITE, shine)), (0.48, mix(colour, WHITE, shine * 0.4)),
            (0.5, colour), (1, mix(colour, WHITE, shine * 0.5)))  # fmt: skip


def _tick(c: Canvas, ink: str) -> None:
    c.bitmap(("......#", ".....##", "#...###", "##.###.", "#####..", ".###...", "..#...."), 3, 3, ink)


def _skin(t: Theme, boxes: dict, panel: dict, **more: object) -> Skin:
    """What the two families have in common."""
    text = t.text
    tip, tip_text = tooltip_colours(t)
    quiet = mix(t.highlight, t.view, 0.45)
    chosen = text_colours(text, t.highlight_text)
    inks = {"normal": mix(text, WHITE, 0.2), "focused": text, "pressed": text,
            "disabled": mix(t.dim, WHITE, 0.4)}  # fmt: skip
    rest: dict = {"arrow": inks, "flat_arrow": inks, **more}
    return Skin(
        boxes,
        text={
            "PanelButtonCommand": text_colours(text),
            "ItemView": text_colours(text, text, t.highlight_text, legible(text, quiet)),
            "MenuItem": chosen, "MenuBarItem": chosen, "ToolTip": text_colours(tip_text),
            "HeaderSection": text_colours(t.heading_text),
            "TitleBar": text_colours(t.caption_text, t.title_text),
        },
        panel={"tooltip": Box(tip, ((t.dim, t.dim),), 3, min(round(t.rounding), 2)), **panel},
        radius=round(t.rounding), boxed_tree=False, **rest,
    )  # fmt: skip


#: on the buttons of Windows XP's scroll bars, upwards
_ANGLE = (".....#.....", "....###....", "...#####...", "..###.###..", ".###...###.", "###.....###", ".#.......#.")


def luna(t: Theme) -> Skin:
    """Windows XP: cream buttons with a dark blue line and an orange glow under the mouse."""
    r = round(t.rounding)
    navy = mix(t.title, BLACK, 0.55)
    line, frame = (navy, navy), (t.border, t.border)
    orange, gold = "#e5972d", "#fbc761"  # XP's own, on every colour scheme
    face, shade = t.button, mix(t.bg, BLACK, 0.12)
    grey = mix(t.bg, BLACK, 0.25)
    blue = mix(t.highlight, WHITE, 0.68)
    button = Box(face, (line,), 4, r, shade=fade(WHITE, mix(face, t.bg, 0.4), shade))
    lit = Box(face, (line, (gold, orange), (gold, orange)), 4, r, shade=button.shade)
    held = Box(shade, (line,), 4, r, shade=fade(mix(t.bg, BLACK, 0.16), t.bg))
    tool = Box(t.bg, (), 4, r)
    soft = Box(WHITE, ((grey, grey),), 4, r, shade=fade(WHITE, t.bg))
    # on scroll bars the light comes from the left: a shade below and at the right, then white all round
    trough = mix(t.bg, WHITE, 0.3)
    thumb = Box(blue, ((trough, mix(blue, mix(grey, t.highlight, 0.5), 0.5)), (WHITE, WHITE), (mix(blue, t.highlight, 0.08),) * 2), 3, 3,
                shade=fade(mix(blue, WHITE, 0.3), blue), across=True)  # fmt: skip
    hot_thumb = Box(mix(blue, WHITE, 0.3), thumb.rings, 3, 3, shade=fade(mix(blue, WHITE, 0.6), mix(blue, WHITE, 0.25)), across=True)
    select = Box(t.highlight)
    leaf = "#3fc83c"
    boxes = {
        "button": states(button, lit, held, held),
        "tool": states(tool, soft, Box(shade, ((grey, grey),), 4, r),
                       Box(mix(WHITE, t.bg, 0.4), ((grey, grey),), 4, r)),
        "field": states(Box(t.frame, (frame,), 3)),
        "common": states(Box(t.bg, (frame,), 2)),
        "group": states(Box(t.bg, ((mix(t.bg, BLACK, 0.16),) * 2,), 5, 4)),
        "tab": states(
            Box(face, ((t.border, t.border),), 5, r, shade=fade(WHITE, mix(t.bg, WHITE, 0.3))),
            Box(face, ((orange, t.border), (gold, face)), 5, r), None,
            Box(mix(t.bg, WHITE, 0.75), ((orange, t.border), (gold, mix(t.bg, WHITE, 0.75))), 5, r),
        ),
        "tabframe": states(Box(mix(t.bg, WHITE, 0.75), (frame,), 3)),
        "item": states(Box(t.view, (), 1), Box(mix(t.view, t.hover, 0.5), (), 1), select,
                       Box(mix(t.highlight, t.view, 0.45), (), 1)),
        "menu": states(Box(t.popup, ((grey, grey),), 3)),
        "menuitem": states(select),
        "menubar": states(Box(t.bar)),
        "menubaritem": states(select),
        "header": states(
            Box(t.heading, ((t.heading, grey),), 3,
                shade=fade(t.heading, t.heading, mix(t.heading, BLACK, 0.1))),
            Box(mix(t.heading, WHITE, 0.5), ((WHITE, orange), (WHITE, gold)), 3),
            Box(shade, ((shade, orange),), 3),
        ),
        "tooltip": states(Box(tooltip_colours(t)[0], ((BLACK, BLACK),), 3)),
        "toolbar": states(Box(t.bar, (), 0)),
        "dock": states(Box(t.bg)),
        "titlebar": states(Box(t.caption), Box(t.title)),
        "thumb": states(thumb, hot_thumb, replace(thumb, fill=mix(blue, t.highlight, 0.25), shade=())),
        "groove": states(Box(trough, ((trough, trough),), 1, shade=fade(mix(trough, WHITE, 0.3), mix(trough, WHITE, 0.9)), across=True, beside=True)),
        "slider": states(Box(mix(WHITE, t.bg, 0.4), ((grey, WHITE),), 2, 2)),
        "progress": states(Box(WHITE, ((mix(t.dim, WHITE, 0.2),) * 2,), 3, r)),
        "bar": states(Box(leaf, (), 0, shade=fade(mix(leaf, WHITE, 0.75), leaf, leaf,
                                                 mix(leaf, WHITE, 0.55)))),
        "splitter": states(Box(t.bg)),
    }  # fmt: skip
    green = "#21a121"

    def edge(state: str) -> str:
        return grey if state == "disabled" else navy

    def check(c: Canvas, mark: str, state: str) -> None:
        inner = ((gold, orange),) * 2 if state == "focused" else ()
        back = fade(mix(t.bg, BLACK, 0.1), WHITE) if state != "disabled" else ()
        draw_box(c, 0, 0, 16, 16, Box(WHITE, ((edge(state),) * 2, *inner), 3, shade=back))
        ink = grey if state == "disabled" else green
        if mark == "checked":
            c.bitmap(("........#", ".......##", "#.....###", "##...###.", "###.###..", ".#####...", "..###....", "...#....."), 3, 4, ink)
        elif mark == "tristate":
            c.rect(4, 4, 8, 8, mix(ink, WHITE, 0.25))

    def radio(c: Canvas, on: bool, state: str) -> None:
        c.circle(8, 8, 8, edge(state))
        if state == "focused":
            c.circle(8, 8, 7, gold)
        c.circle(8, 8, 5.5 if state == "focused" else 7,
                 c.linear(0, 0, 0, 16, [(0, mix(t.bg, BLACK, 0.1), 1), (1, WHITE, 1)]))  # fmt: skip
        if on:
            c.circle(8, 8, 3.4, grey if state == "disabled" else green)

    def handle(c: Canvas, state: str) -> None:
        tip_colour = grey if state == "disabled" else orange if state == "focused" else green
        draw_box(c, 0, 0, 13, 25, Box(face, ((mix(t.dim, WHITE, 0.2),) * 2,), 3, 2,
                                     shade=fade(WHITE, shade)))  # fmt: skip
        c.rect(1, 1, 11, 2, tip_colour)
        c.rect(1, 22, 11, 2, tip_colour)

    def ridges(c: Canvas, state: str) -> None:
        """Four fine grooves across the scroll bar's slider."""
        for y in range(0, 8, 2):
            c.rect(0, y, 7, 1, mix(blue, WHITE, 0.7))
            c.rect(1, y + 1, 7, 1, mix(blue, t.highlight, 0.4))

    def scroll(c: Canvas, way: str, state: str) -> None:
        box = {"focused": hot_thumb, "disabled": Box(t.bg, thumb.rings, 3, 3)}.get(state, thumb)
        c.rect(0, 0, 20, 20, trough)
        draw_box(c, 0, 0, 20, 20, box)
        rows = turned(_ANGLE, way)
        c.bitmap(rows, (20 - len(rows[0])) // 2, (20 - len(rows)) // 2,
                 grey if state == "disabled" else mix(navy, blue, 0.2))  # fmt: skip

    bar = t.desktop  # the task bar's blue
    ring = mix(bar, BLACK, 0.3)

    def task(colour: str, down: bool = False) -> Box:
        ends = (mix(colour, BLACK, 0.15), colour) if down else (mix(colour, WHITE, 0.3), colour)
        return Box(colour, ((ring, ring),), 3, 3, shade=fade(*ends))

    return _skin(
        t, boxes,
        panel={
            "panel": Box(bar, ((mix(bar, WHITE, 0.45), ring),), 3, shade=(
                (0, mix(bar, WHITE, 0.25)), (0.12, bar), (0.85, bar), (1, mix(bar, BLACK, 0.2)))),
            "popup": Box(bar, ((ring, ring), (mix(bar, WHITE, 0.35),) * 2), 6, 5),
            "normal": task(mix(bar, WHITE, 0.16)), "hover": task(mix(bar, WHITE, 0.3)),
            "focus": task(mix(bar, BLACK, 0.3), True), "minimized": task(mix(bar, WHITE, 0.08)),
            "attention": task(orange), "progress": Box(leaf, (), 3, 3),
        },
        general={"scroll_arrows": True, "layout_spacing": 6,
                 "menu_separator_height": 6, "tree_branch_line": True},
        check=check, radio=radio, check_size=16, handle=handle, handle_size=(13, 25),
        scroll_width=20, scroll_draw=scroll, grip=ridges, grip_size=(8, 8), tab_lift=2, progress_block=(8, 2),
        header_line=mix(t.bg, BLACK, 0.16), disabled=t.dim,
    )  # fmt: skip


def aero(t: Theme) -> Skin:
    """Windows Vista and 7: glass buttons that turn blue under the mouse."""
    r = round(t.rounding)
    grey = mix(t.dim, WHITE, 0.05)
    line = ((grey, grey), (mix(t.bg, WHITE, 0.8),) * 2)
    cool = mix(t.accent, WHITE, 0.72)
    blue = ((mix(t.accent, BLACK, 0.35),) * 2, (mix(cool, WHITE, 0.7),) * 2)
    face = t.button
    button = Box(face, line, 4, r, shade=glass(face))
    lit = Box(cool, blue, 4, r, shade=glass(cool))
    held = Box(mix(t.accent, WHITE, 0.55), ((mix(t.accent, BLACK, 0.55),) * 2,
               (mix(t.accent, WHITE, 0.3),) * 2), 4, r, shade=glass(mix(t.accent, WHITE, 0.52), 0.3))  # fmt: skip
    edge = mix(t.highlight, t.accent, 0.5)
    hint = mix(t.view, t.hover, 0.8)

    def row(colour: str, ring: str) -> Box:
        return Box(colour, ((ring, ring),), 3, r, shade=fade(mix(colour, WHITE, 0.45), colour))

    select = row(t.highlight, edge)
    on_menu = Box(mix(t.popup, t.highlight, 0.7), ((edge, edge),), 3, r)
    field = Box(t.frame, ((t.border, mix(t.border, WHITE, 0.4)),), 3)
    pale = mix(t.bg, BLACK, 0.14)
    leaf = "#22c43c"
    flat = Box(t.bg, (), 4, r)
    boxes = {
        "button": states(button, lit, held, held),
        "tool": states(flat, lit, held, Box(cool, blue, 4, r, shade=glass(cool, 0.25))),
        "field": states(field, Box(t.frame, ((mix(t.accent, WHITE, 0.2),) * 2,), 3)),
        "common": states(Box(t.bg, ((t.border, t.border),), 2)),
        "group": states(Box(t.bg, ((pale, pale),), 5, 4)),
        "tab": states(
            Box(face, ((grey, grey),), 5, 2, shade=fade(mix(face, WHITE, 0.6), face)),
            Box(cool, ((mix(t.accent, BLACK, 0.2),) * 2,), 5, 2, shade=glass(cool)), None,
            Box(WHITE, ((grey, grey),), 5, 2),
        ),
        "tabframe": states(Box(WHITE, ((grey, grey),), 3)),
        "item": states(Box(t.view, (), 3, r), row(hint, mix(hint, t.accent, 0.3)), select,
                       row(mix(t.view, BLACK, 0.1), mix(t.view, BLACK, 0.2))),
        "menu": states(Box(t.popup, ((mix(t.dim, WHITE, 0.3),) * 2, (WHITE, WHITE)), 3)),
        "menuitem": states(on_menu),
        "menubar": states(Box(t.bar, (), 0, shade=fade(mix(t.bar, WHITE, 0.8),
                                                      mix(t.bar, t.section, 0.6)))),
        "menubaritem": states(on_menu),
        "header": states(
            Box(t.heading, ((t.heading, pale),), 3, shade=fade(WHITE, t.heading)),
            Box(cool, ((mix(cool, t.accent, 0.3),) * 2,), 3, shade=glass(cool)), None,
        ),
        "tooltip": states(Box(tooltip_colours(t)[0], ((t.dim, t.dim),), 3, 2)),
        "toolbar": states(Box(t.bar, (), 0, shade=fade(mix(t.section, WHITE, 0.55), t.section))),
        "dock": states(Box(t.bg)),
        "titlebar": states(Box(t.caption), Box(t.title)),
        # shaded from left to right, with a hard edge in the middle, and a little room around it
        "thumb": states(Box(face, ((mix(grey, WHITE, 0.15),) * 2, (mix(WHITE, BLACK, 0.03), mix(WHITE, BLACK, 0.18))), 3, 2, inset=1, across=True, shade=(
                            (0, mix(WHITE, BLACK, 0.04)), (0.48, mix(WHITE, BLACK, 0.08)), (0.5, mix(WHITE, BLACK, 0.14)), (1, mix(WHITE, BLACK, 0.24)))),
                        Box(cool, blue, 3, 2, inset=1, across=True, shade=glass(cool)),
                        Box(held.fill, held.rings, 3, 2, inset=1, across=True, shade=held.shade)),
        "groove": states(Box(mix(t.bg, WHITE, 0.2))),
        "slider": states(Box(mix(t.bg, BLACK, 0.06), ((grey, WHITE),), 2, 2)),
        "progress": states(Box(pale, ((grey, grey),), 3, r,
                               shade=fade(WHITE, mix(pale, WHITE, 0.4), pale))),
        "bar": states(Box(leaf, (), 0, shade=((0, mix(leaf, WHITE, 0.75)), (0.45, mix(
            leaf, WHITE, 0.35)), (0.5, leaf), (1, mix(leaf, WHITE, 0.35))))),
        "splitter": states(Box(t.bg)),
    }  # fmt: skip
    ink = mix(t.title if t.id == "winvista" else t.accent, BLACK, 0.45)

    def ring(state: str) -> str:
        if state == "disabled":
            return mix(grey, WHITE, 0.4)
        return mix(t.accent, BLACK, 0.3) if state in ("focused", "pressed") else grey

    def back(state: str) -> str:
        return cool if state in ("focused", "pressed") else t.frame

    def check(c: Canvas, mark: str, state: str) -> None:
        shade = fade(mix(back(state), BLACK, 0.12), WHITE)
        draw_box(c, 0, 0, 13, 13, Box(t.frame, ((ring(state),) * 2, (t.frame, t.frame)), 3,
                                     shade=shade))  # fmt: skip
        colour = mix(grey, WHITE, 0.3) if state == "disabled" else ink
        if mark == "checked":
            _tick(c, colour)
        elif mark == "tristate":
            c.rect(3, 3, 7, 7, mix(colour, WHITE, 0.2))

    def radio(c: Canvas, on: bool, state: str) -> None:
        c.circle(6.5, 6.5, 6.5, ring(state))
        c.circle(6.5, 6.5, 5.5, c.linear(0, 0, 0, 13, [(0, mix(back(state), BLACK, 0.12), 1),
                                                      (1, WHITE, 1)]))  # fmt: skip
        if on:
            c.circle(6.5, 6.5, 3, mix(grey, WHITE, 0.3) if state == "disabled" else ink)

    def handle(c: Canvas, state: str) -> None:
        box = {"focused": lit, "pressed": held}.get(state, button)
        draw_box(c, 0, 0, 11, 19, Box(box.fill, box.rings, 3, 2, shade=box.shade))

    def grip(c: Canvas, state: str) -> None:
        for y in (1, 4, 7):
            for lower, ends in ((0, (0.77, 0.3)), (1, (0.55, 0.2))):
                c.rect(1, y + lower, 7, 1, c.linear(1, 0, 8, 0, [(0, mix(WHITE, BLACK, ends[0]), 1), (0.3, mix(WHITE, BLACK, ends[0] * 0.68), 1),
                                                                 (1, mix(WHITE, BLACK, ends[1]), 1)]))  # fmt: skip

    def scroll(c: Canvas, way: str, state: str) -> None:
        from default_themes.draw.kvantum import ARROWS

        c.rect(0, 0, 17, 17, mix(t.bg, WHITE, 0.2))
        if state in ("focused", "pressed"):
            box = lit if state == "focused" else held
            draw_box(c, 1, 1, 15, 15, Box(box.fill, box.rings, 3, 2, shade=box.shade, across=way in ("up", "down")))
        rows = ARROWS[way]
        c.bitmap(rows, (17 - max(map(len, rows))) // 2, (17 - len(rows)) // 2,
                 mix(grey, WHITE, 0.4) if state == "disabled" else mix(t.text, WHITE, 0.25))  # fmt: skip

    bar = t.title
    dark = t.caption_text == WHITE
    rim = mix(bar, BLACK, 0.45)

    def task(tint: float, edge_tint: float) -> Box:
        colour = mix(bar, WHITE, tint)
        return Box(colour, ((rim, rim), (mix(bar, WHITE, edge_tint),) * 2), 4, r,
                   shade=glass(colour, 0.12 if dark else 0.3))  # fmt: skip

    glow = (0.08, 0.2, 0.3) if dark else (0.3, 0.5, 0.7)
    return _skin(
        t, boxes,
        panel={
            "panel": Box(bar, ((rim, rim), (mix(bar, WHITE, 0.4),) * 2), 3,
                         shade=glass(bar, 0.14 if dark else 0.4)),
            "popup": Box(bar, ((rim, rim), (mix(bar, WHITE, 0.4),) * 2), 6, 6),
            "normal": task(glow[0], 0.4), "hover": task(glow[1], 0.7), "focus": task(glow[2], 0.6),
            "minimized": Box(bar, ((mix(bar, BLACK, 0.2),) * 2,), 4, r),
            "attention": Box("#e8a33d", ((rim, rim),), 4, r, shade=glass("#e8a33d")),
            "progress": Box(leaf, ((rim, rim),), 4, r, shade=glass(leaf)),
        },
        general={"scroll_arrows": True, "layout_spacing": 6,
                 "menu_separator_height": 6},
        check=check, radio=radio, check_size=13, handle=handle, handle_size=(11, 19),
        scroll_width=17, scroll_draw=scroll, grip=grip, tab_lift=2, header_line=pale,
    )  # fmt: skip


FAMILIES: dict[str, Callable[[Theme], Skin]] = {"luna": luna, "aero": aero}
