"""Skins without relief: lines, blocks and pills."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

from default_themes.draw.skins import Skin, states, text_colours, turned
from default_themes.colour import BLACK, WHITE, contrast, legible, mix
from default_themes.svg import Box, Canvas, draw_box
from default_themes.theme import Theme, shell_theme, tooltip_colours


# ------------------------------------------------------------------ outlines (terminals, Grid)


def behind(t: Theme) -> str:
    """Tabs that are not chosen, and the strip they are on: the colour of the bars. The chosen one has the page's, and so
    belongs to it."""
    dark = (mix(t.bg, BLACK, 0.2),) if t.dark else (t.section,)
    light = (mix(t.bg, t.button, 0.6), mix(t.bg, t.hover, 0.5))  # nothing is darker than a black page
    return next(c for c in (t.bar, *dark, *light) if contrast(c, t.bg) >= 1.04)


def outline(t: Theme) -> Skin:
    r = round(t.rounding)
    line = mix(t.border, t.bg, 0.45)
    size = max(r + 1, 3)
    hot = t.accent

    def box(fill: str, edge: str, halo: float = 0.0, n: int = size) -> Box:
        rings = ((edge, edge),)
        if halo:  # a second, faint ring: the line glows inwards
            rings += ((mix(fill, edge, halo),) * 2,)
        return Box(fill, rings, n, r)

    tip, tip_text = tooltip_colours(t)
    lit = mix(t.button, hot, 0.22)
    boxes = {
        "button": states(
            box(t.button, line), box(lit, hot, 0.35), box(hot, hot),
            box(mix(t.button, hot, 0.4), hot, 0.35),
        ),
        "tool": states(
            box(t.button, line), box(lit, hot, 0.35), box(hot, hot),
            box(mix(t.button, hot, 0.4), hot),
        ),
        "field": states(box(t.frame, line), box(t.frame, hot, 0.35)),
        "common": states(box(t.bg, line, n=max(size, 2))),
        "group": states(box(t.bg, line, n=4)),
        "tab": states(
            box(behind(t), line, n=4), box(lit, hot, n=4),
            box(lit, hot, n=4), box(t.bg, hot, 0.35, n=4),
        ),
        "tabframe": states(box(t.bg, line)),
        "item": states(
            Box(t.view, (), max(r, 1), r), box(mix(t.view, hot, 0.12), mix(t.view, hot, 0.45), n=2),
            Box(t.highlight, (), max(r, 1), r),
            Box(mix(t.highlight, t.bg, 0.6), (), max(r, 1), r),
        ),
        "menu": states(box(t.popup, t.border, 0.25, n=4)),
        "menuitem": states(Box(t.highlight, (), max(r, 1), r)),
        "menubar": states(Box(t.bar)),
        "menubaritem": states(Box(t.highlight, (), max(r, 1), r)),
        "header": states(
            Box(t.heading, ((t.heading, line),), 2), Box(lit, ((lit, hot),), 2),
            Box(hot, ((hot, hot),), 2),
        ),
        "tooltip": states(box(tip, t.border, n=4)),
        "toolbar": states(Box(t.bar)),
        "dock": states(Box(t.bg)),
        "titlebar": states(Box(t.caption), Box(t.title)),
        "thumb": states(
            box(mix(t.bg, hot, 0.3), mix(t.bg, hot, 0.6)), box(mix(t.bg, hot, 0.55), hot),
            box(hot, hot),
        ),
        "groove": states(Box(mix(t.bg, t.bar, 0.6))),
        "slider": states(box(t.frame, line, n=2), None, None, box(hot, hot, n=2)),
        "progress": states(box(t.frame, line)),
        "bar": states(Box(mix(hot, t.bg, 0.15), (), max(r, 1), r)),
        "splitter": states(Box(t.bg)),
    }  # fmt: skip
    on_hot = legible(t.highlight_text, hot)
    bright = mix(t.text, WHITE, 0.4) if t.dark else t.text
    marks = {"normal": t.text, "focused": hot, "pressed": on_hot, "disabled": t.dim}

    def check(c: Canvas, mark: str, state: str) -> None:
        edge = {"focused": hot, "disabled": mix(line, t.bg, 0.4)}.get(state, t.border)
        c.rounded(0, 0, 14, 14, r, edge)
        c.rounded(1, 1, 12, 12, max(r - 1, 0), t.frame)
        ink = t.dim if state == "disabled" else hot
        if mark == "checked":
            c.rounded(3, 3, 8, 8, max(r - 1, 0), ink)
        elif mark == "tristate":
            c.rect(3, 6, 8, 2, ink)

    def radio(c: Canvas, on: bool, state: str) -> None:
        edge = {"focused": hot, "disabled": mix(line, t.bg, 0.4)}.get(state, t.border)
        c.circle(7, 7, 7, edge)
        c.circle(7, 7, 6, t.frame)
        if on:
            c.circle(7, 7, 3.5, t.dim if state == "disabled" else hot)

    def handle(c: Canvas, state: str) -> None:
        fill = {"disabled": mix(line, t.bg, 0.4), "normal": mix(hot, t.bg, 0.25)}.get(state, hot)
        c.rounded(2, 0, 8, 18, r, hot if state != "disabled" else fill)
        c.rounded(3, 1, 6, 16, max(r - 1, 0), mix(fill, t.bg, 0.35))

    return Skin(
        boxes, tab_strip=behind(t),
        text={
            "PanelButtonCommand": text_colours(t.text, bright, on_hot, t.text),
            "Tab": text_colours(legible(t.dim if t.mono else t.text, behind(t)), t.text, t.text, bright),
            "ItemView": text_colours(t.text, t.text, t.highlight_text,
                                     legible(t.text, boxes["item"]["toggled"].fill, 3)),
            "MenuItem": text_colours(t.text, t.highlight_text),
            "MenuBarItem": text_colours(t.text, t.highlight_text),
            "HeaderSection": text_colours(t.heading_text, t.heading_text, on_hot),
            "ToolTip": text_colours(tip_text),
            "TitleBar": text_colours(t.caption_text, t.title_text),
        },
        general={"tree_branch_line": True, "layout_spacing": 6,
                 "combo_as_lineedit": True},
        check=check,
        radio=radio,
        handle=handle,
        handle_size=(12, 18),
        scroll_width=12,
        header_line=line,
        arrow=marks,
        flat_arrow=marks | {"pressed": hot},
        radius=r,
        panel=line_panel(t, r),
    )  # fmt: skip


def line_panel(t: Theme, r: int) -> dict[str, Box]:
    """Panel, popups and task buttons drawn with thin lines."""
    line, faint = t.border, mix(t.bg, t.border, 0.4)
    tip, _ = tooltip_colours(t)

    def lit(amount: float, edge: str) -> Box:
        return Box(mix(t.bar, t.accent, amount), ((edge, edge),), max(3, r + 1), r)

    return {
        "panel": Box(t.bar, ((line, line), (mix(t.bar, line, 0.3),) * 2), max(2, r + 1), r),
        "popup": Box(t.popup, ((line, line), (mix(t.popup, line, 0.3),) * 2), 4, r),
        "tooltip": Box(tip, ((line, line),), 3, r),
        "normal": lit(0.06, faint), "hover": lit(0.2, t.accent), "focus": lit(0.28, t.accent),
        "minimized": lit(0.0, mix(t.bar, line, 0.2)), "attention": lit(0.5, t.accent2),
        "progress": lit(0.4, t.accent),
    }  # fmt: skip


# ------------------------------------------------------------------ LCARS


def lcars(t: Theme) -> Skin:
    """Solid pills with black text on black panels; no lines anywhere."""
    pill = 4  # nominal; Kvantum expands these corners to half the widget's height
    lilac, orange, violet, peach = t.caption, t.title, t.highlight, t.heading
    dull = t.button
    ink = t.title_text  # black, on every pill

    def p(fill: str, n: int = pill) -> Box:
        return Box(fill, (), n, n)

    tip, tip_text = tooltip_colours(t)
    boxes = {
        "button": states(p(lilac), p(peach), p(orange), p(violet)),
        "tool": states(p(dull), p(peach), p(orange), p(violet)),
        "field": states(
            Box(t.frame, ((dull, dull),), 6, 6), Box(t.frame, ((orange, orange),) * 2, 6, 6)
        ),
        "common": states(Box(t.bg, ((dull, dull),), 4, 4)),
        "group": states(Box(t.bg, ((dull, dull),) * 2, 8, 8)),
        "tab": states(p(dull, 6), p(peach, 6), p(peach, 6), p(orange, 6)),
        "tabframe": states(Box(t.bg, ((orange, orange),) * 2, 4)),
        "item": states(
            p(t.view, 3), p(mix(t.view, violet, 0.3), 3), p(violet, 3),
            p(mix(violet, t.view, 0.25), 3),
        ),
        "menu": states(Box(t.popup, ((lilac, lilac),) * 2, 6)),
        "menuitem": states(p(violet, 3)),
        "menubar": states(Box(t.bar)),
        "menubaritem": states(p(violet, 3)),
        "header": states(
            Box(peach, ((peach, BLACK),) * 2, 2), Box(orange, ((orange, BLACK),) * 2, 2),
            Box(violet, ((violet, BLACK),) * 2, 2),
        ),
        "tooltip": states(Box(tip, ((orange, orange),) * 2, 6, 6)),
        "toolbar": states(Box(t.bar)),
        "dock": states(Box(t.bg)),
        "titlebar": states(Box(lilac), Box(orange)),
        "thumb": states(p(orange, 6), p(peach, 6), p(violet, 6)),
        "groove": states(Box(t.frame, (), 6, 6)),
        "slider": states(Box(dull, (), 3, 3), None, None, Box(violet, (), 3, 3)),
        "progress": states(Box(t.frame, (), 7, 7)),
        "bar": states(Box(orange, (), 7, 7)),
        "splitter": states(Box(t.bg)),
    }  # fmt: skip
    marks = {"normal": ink, "focused": ink, "pressed": ink, "disabled": mix(ink, dull, 0.4)}
    flat = {"normal": peach, "focused": ink, "pressed": ink, "disabled": dull}

    def check(c: Canvas, mark: str, state: str) -> None:
        edge = {"focused": peach, "disabled": dull}.get(state, lilac)
        c.rounded(0, 0, 14, 14, 5, edge)
        if mark == "checked":
            c.rounded(0, 0, 14, 14, 5, dull if state == "disabled" else orange)
            c.rounded(4, 4, 6, 6, 2, BLACK)
        else:
            c.rounded(2, 2, 10, 10, 3, t.bg)
            if mark == "tristate":
                c.rect(4, 6, 6, 2, orange)

    def radio(c: Canvas, on: bool, state: str) -> None:
        edge = {"focused": peach, "disabled": dull}.get(state, lilac)
        c.circle(7, 7, 7, edge)
        c.circle(7, 7, 5, t.bg)
        if on:
            c.circle(7, 7, 3.5, dull if state == "disabled" else orange)

    def handle(c: Canvas, state: str) -> None:
        fill = {"disabled": dull, "focused": peach, "pressed": violet}.get(state, orange)
        c.rounded(0, 0, 14, 18, 6, fill)

    return Skin(
        boxes,
        text={
            "PanelButtonCommand": text_colours(ink),
            "PanelButtonTool": text_colours(peach, ink),
            "ToolbarButton": text_colours(peach, ink),
            "Tab": text_colours(peach, ink),
            "ItemView": text_colours(t.text, t.text, t.highlight_text, ink),
            "MenuItem": text_colours(t.text, t.highlight_text),
            "MenuBarItem": text_colours(t.text, t.highlight_text),
            "HeaderSection": text_colours(t.heading_text),
            "ToolTip": text_colours(tip_text),
            "TitleBar": text_colours(ink),
            "GroupBox": text_colours(orange),
        },
        general={"layout_spacing": 6, "scroll_min_extent": 40,
                 "menu_separator_height": 8, "combo_as_lineedit": False},
        sections={
            **{
                name: {"frame.expansion": 60}
                for name in ("PanelButtonCommand", "PanelButtonTool", "ToolbarButton", "ItemView",
                             "MenuItem", "MenuBarItem", "Progressbar", "ProgressbarContents",
                             "ScrollbarSlider", "ScrollbarGroove")
            },
        },
        check=check,
        radio=radio,
        handle=handle,
        handle_size=(14, 18),
        scroll_width=12,
        arrow=marks,
        flat_arrow=flat,
        header_line=BLACK,
        disabled=mix(t.dim, t.bg, 0.4),
        radius=8,
        panel={
            "panel": Box(t.bg, ((orange, orange),) * 3, 4),
            "popup": Box(t.bg, ((lilac, lilac),) * 3, 10, 10),
            "tooltip": Box(tip, ((orange, orange),) * 2, 6, 6),
            "normal": Box(dull, (), 8, 8), "hover": Box(peach, (), 8, 8),
            "focus": Box(violet, (), 8, 8), "minimized": Box(mix(dull, BLACK, 0.45), (), 8, 8),
            "attention": Box(t.border, (), 8, 8), "progress": Box(orange, (), 8, 8),
        },
    )  # fmt: skip



# ------------------------------------------------------------------ one-bit screens (Macintosh,
#                                                                    Atari ST, ZX81)

_X = ("#........#", ".#......#.", "..#....#..", "...#..#...", "....##....", "....##....",
      "...#..#...", "..#....#..", ".#......#.", "#........#")  # fmt: skip


def one_bit(t: Theme, *, width: int = 1, radius: int = 0, thick_focus: int = 0, scroll: int = 16,
            mark: tuple[str, ...] = ()) -> Skin:  # fmt: skip
    """Black lines on white, and what is chosen inverted. The only grey is behind scroll bars,
    where these computers alternated black and white pixels."""
    ink, paper = t.text, t.bg
    line = ((ink, ink),) * width
    grey, pale = mix(paper, ink, 0.3), mix(paper, ink, 0.1)
    size = max(width, 2)
    r = radius

    def box(fill: str, n: int = size, q: int = 0) -> Box:
        return Box(fill, line, max(n, q), q)

    button = box(t.button, 3, r)
    lit = Box(t.button, ((ink, ink),) * (width + thick_focus), max(3, r), r)
    inverse, select = box(ink, 3, r), Box(t.highlight)
    tip, tip_text = tooltip_colours(t)
    boxes = {
        "button": states(button, lit, inverse, box(pale if r else grey, 3, r)),
        "tool": states(box(t.button, 3), Box(pale, line, 3), box(ink, 3), box(grey, 3)),
        "field": states(box(t.frame), Box(t.frame, ((ink, ink),) * (width + 1), 3)),
        "common": states(box(t.bg)),
        "group": states(box(t.bg, 4)),
        "tab": states(box(pale, 4), box(t.button, 4), None, box(t.bg, 4)),
        "tabframe": states(box(t.bg, 3)),
        "item": states(Box(t.view, (), 1), Box(pale, (), 1), Box(t.highlight, (), 1),
                       Box(grey, (), 1)),
        "menu": states(box(t.popup, 3)),
        "menuitem": states(select),
        "menubar": states(Box(t.bar, (), 0)),
        "menubaritem": states(select),
        "header": states(Box(t.heading, ((t.heading, ink),), 2), Box(pale, ((pale, ink),), 2),
                         select),
        "tooltip": states(box(tip, 3)),
        "toolbar": states(Box(t.bar, (), 0)),
        "dock": states(Box(t.bg)),
        "titlebar": states(Box(t.caption), Box(t.title)),
        "thumb": states(box(t.button, 3), None, box(grey, 3)),
        "groove": states(Box(grey, line, width)),
        "slider": states(box(t.frame, 2)),
        "progress": states(box(t.frame, 2)),
        "bar": states(Box(ink)),
        "splitter": states(Box(t.bg)),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        colour = t.dim if state == "disabled" else ink
        k = width + (state == "pressed")
        c.rect(0, 0, 14, 14, colour)
        c.rect(k, k, 14 - 2 * k, 14 - 2 * k, t.frame)
        if mark == "checked":
            c.bitmap(_X, 2, 2, colour)
        elif mark == "tristate":
            c.rect(4, 6, 6, 2, colour)

    def radio(c: Canvas, on: bool, state: str) -> None:
        colour = t.dim if state == "disabled" else ink
        c.circle(7, 7, 7, colour)
        c.circle(7, 7, 7 - width - (state == "pressed"), t.frame)
        if on:
            c.circle(7, 7, 3.5, colour)

    def handle(c: Canvas, state: str) -> None:
        draw_box(c, 0, 0, 12, 18, box(grey if state == "pressed" else t.button, 3, min(r, 3)))

    def arrow(c: Canvas, way: str, state: str) -> None:
        """A hollow arrow in a box."""
        c.rect(0, 0, scroll, scroll, ink)
        c.rect(1, 1, scroll - 2, scroll - 2, t.button)
        fill = ink if state == "pressed" else t.button
        colour = t.dim if state == "disabled" else ink
        if mark:
            _hollow(c, turned(mark, way), scroll, colour, state == "pressed")
            return
        shape = [(8, 3), (13, 8), (10, 8), (10, 13), (6, 13), (6, 8), (3, 8)]
        small = [(8, 4.4), (10.6, 7), (9, 7), (9, 12), (7, 12), (7, 7), (5.4, 7)]
        turn = {
            "up": lambda x, y: (x, y), "down": lambda x, y: (x, 16 - y),
            "left": lambda x, y: (y, x), "right": lambda x, y: (16 - y, x),
        }[way]  # fmt: skip
        for points, paint in ((shape, colour), (small, fill)):
            c.polygon([tuple(v * scroll / 16 for v in turn(*q)) for q in points], paint)

    inks = {"normal": ink, "focused": ink, "pressed": paper, "disabled": t.dim}
    chosen = text_colours(ink, t.highlight_text)
    on_ink = text_colours(ink, ink, paper, ink)
    return Skin(
        boxes,
        text={
            "PanelButtonCommand": on_ink, "ItemView": text_colours(ink, ink, t.highlight_text, ink),
            "MenuItem": chosen, "MenuBarItem": chosen, "ToolTip": text_colours(tip_text),
            "HeaderSection": text_colours(t.heading_text, t.heading_text, t.highlight_text),
            "TitleBar": text_colours(t.caption_text, t.title_text),
        },
        general={"scroll_arrows": True, "layout_spacing": 7,
                 "menu_separator_height": 6},
        check=check, radio=radio, handle=handle, handle_size=(12, 18), scroll_width=scroll,
        scroll_draw=arrow, arrow=inks, flat_arrow=inks | {"pressed": ink}, header_line=ink,
        radius=min(r, 3),
        panel={
            "panel": box(t.bar, 3), "popup": box(t.popup, 4), "tooltip": box(tip, 2),
            "normal": Box(t.bar, ((ink, ink),), 3), "hover": Box(pale, ((ink, ink),), 3),
            "focus": Box(grey, ((ink, ink),) * 2, 3),
            "minimized": Box(t.bar, ((grey, grey),), 3),
            "attention": Box(pale, ((ink, ink),) * 3, 3), "progress": Box(grey, (), 3),
        },
    )  # fmt: skip


def mousedesk(t: Theme) -> Skin:
    """MouseDesk: every dot was twice as high as wide, and so are the lines, as those of the Apple II's letters. Buttons
    and check boxes lack their corners."""
    skin, ink, paper = one_bit(t), t.text, t.bg
    grey, pale = mix(paper, ink, 0.3), mix(paper, ink, 0.16)

    def lined(box: Box, snip: bool = False) -> Box:
        return replace(box, high=True, snip=snip, size=max(box.size, 2 * len(box.rings)))

    boxes = {name: {state: lined(box, name in ("button", "tool", "field")) for state, box in found.items()} for name, found in skin.boxes.items()}
    line = ((ink, ink),)
    boxes |= {
        "groove": states(lined(Box(mix(paper, ink, 0.22), line, 2))),
        "thumb": states(lined(Box(t.button, line, 3)), lined(Box(pale, line, 3)), lined(Box(grey, line, 3))),
        "menubaritem": states(Box(t.highlight)), "header": states(lined(Box(t.heading, ((t.heading, ink),), 2)), lined(Box(pale, ((pale, ink),), 2)),
                                                                  Box(t.highlight)),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        colour = t.dim if state == "disabled" else ink
        c.rect(0, 0, 14, 14, t.frame)
        draw_box(c, 0, 0, 14, 14, Box(pale if state in ("focused", "pressed") else t.frame, ((colour, colour),), 2, high=True, snip=True))
        if mark == "checked":
            c.rect(3, 4, 8, 6, colour)
        elif mark == "tristate":
            c.rect(3, 6, 8, 2, colour)

    def radio(c: Canvas, on: bool, state: str) -> None:
        colour = t.dim if state == "disabled" else ink
        c.bitmap(_RING, 0, 0, colour)
        if on:
            c.bitmap(_DOT, 4, 4, colour)

    def handle(c: Canvas, state: str) -> None:
        draw_box(c, 0, 0, 12, 18, Box(grey if state in ("focused", "pressed") else t.button, line, 3, high=True))

    def arrow(c: Canvas, way: str, state: str) -> None:
        colour = t.dim if state == "disabled" else ink
        down = state == "pressed"
        draw_box(c, 0, 0, 22, 22, Box(colour if down else pale if state == "focused" else t.button, line, 3, high=True))
        _hollow(c, turned(_twice(_MOUSEDESK), way), 22, paper if down else colour)

    panel = {name: lined(box) for name, box in skin.panel.items()}
    panel |= {"normal": Box(t.bar, (), 3, opacity=0.0), "minimized": Box(t.bar, (), 3, opacity=0.0), "hover": lined(Box(pale, line, 3)),
              "focus": lined(Box(grey, line, 3)), "east": Box(t.bar, (), 3, opacity=0.0)}  # fmt: skip
    return replace(skin, boxes=boxes, check=check, radio=radio, handle=handle, scroll_draw=arrow, scroll_width=22, panel=panel)


#: the hollow arrows on scroll bars, upwards; GEM's and MouseDesk's lines were two dots wide and high
_MACINTOSH = ("......#......", ".....#.#.....", "....#...#....", "...#.....#...", "..#.......#..", ".#.........#.", "####.....####",
              "...#.....#...", "...#.....#...", "...#.....#...", "...#######...")  # fmt: skip
_GEM = ("...##...", "..####..", ".##..##.", "##....##", "###..###", "..#..#..", "..#..#..", "..####..")
_MOUSEDESK = ("....#....", "...#.#...", "..#...#..", ".#.....#.", "###...###", "..#...#..", "..#...#..", "..#####..")


def _twice(rows: tuple[str, ...]) -> tuple[str, ...]:
    return tuple("".join(dot * 2 for dot in row) for row in rows for _ in (0, 1))


def _hollow(c: Canvas, rows: tuple[str, ...], size: int, ink: str, full: bool = False) -> None:
    """An arrow in the middle of a scroll bar's button; ``full``: inside too."""
    if full:
        rows = tuple("." * row.index("#") + "#" * (row.rindex("#") - row.index("#") + 1) for row in rows)
    c.bitmap(rows, (size - max(map(len, rows))) // 2, (size - len(rows)) // 2, ink)


_RING = ("....######....", "....######....", "..##......##..", "..##......##..", *(".#..........#.",) * 6, "..##......##..", "..##......##..",
         "....######....", "....######....")  # fmt: skip
_DOT = (".####.", ".####.", "######", "######", ".####.", ".####.")


def mac(t: Theme) -> Skin:
    return one_bit(t, radius=4, thick_focus=1, mark=_MACINTOSH)


def gem(t: Theme) -> Skin:
    return one_bit(t, thick_focus=1, scroll=20, mark=_twice(_GEM))


def geos(t: Theme) -> Skin:
    """Lines of two pixels, as wide as all dots were, and dotted ones in menus. The desktop shows behind the pictures at
    the right side."""
    skin = one_bit(t, width=2)
    clear = Box(t.bar, (), 3, opacity=0.0)
    return replace(skin, dots=True, panel={**skin.panel, "normal": clear, "minimized": clear, "east": clear})


def cga(t: Theme) -> Skin:
    """Only cyan, magenta, white and black: a shade between them would be another colour."""
    from dataclasses import replace

    skin = one_bit(t, width=2)
    cyan, hot, white, black, low = t.accent2, t.accent, t.text, t.bg, t.hover
    on_hot = t.highlight_text

    def box(fill: str, line: str = cyan, n: int = 3) -> Box:
        return Box(fill, ((line, line),) * 2, n)

    plain, on = Box(black), Box(hot)
    boxes = skin.boxes | {
        "button": states(box(black), box(black, white), box(white, white), box(hot, hot)),
        "tool": states(box(black), box(black, white), box(white, white), box(hot, hot)),
        "field": states(box(black), box(black, hot)), "common": states(box(black)), "group": states(box(black, low, 4)),
        "tabframe": states(box(black)), "menu": states(box(black)),
        "tab": states(box(black, low, 4), box(black, white, 4), box(hot, hot, 4), box(hot, hot, 4)),
        "item": states(Box(black, (), 1), Box(low, (), 1), Box(hot, (), 1), Box(low, (), 1)),
        "menuitem": states(on), "menubaritem": states(on), "menubar": states(plain), "toolbar": states(plain), "dock": states(plain),
        "header": states(Box(black, ((black, cyan),), 2), Box(low, ((low, cyan),), 2), Box(hot, ((hot, cyan),), 2)),
        "thumb": states(Box(cyan), Box(white), Box(hot)), "groove": states(box(black, low, 2)),
        "slider": states(box(black, cyan, 2)), "progress": states(box(black, cyan, 2)), "bar": states(on),
    }

    def check(c: Canvas, mark: str, state: str) -> None:
        line = t.dim if state == "disabled" else white if state in ("focused", "pressed") else cyan
        c.rect(0, 0, 14, 14, line)
        c.rect(2, 2, 10, 10, black)
        if mark == "checked":
            c.rect(4, 4, 6, 6, t.dim if state == "disabled" else hot)
        elif mark == "tristate":
            c.rect(4, 6, 6, 2, t.dim if state == "disabled" else hot)

    def radio(c: Canvas, on: bool, state: str) -> None:
        line = t.dim if state == "disabled" else white if state in ("focused", "pressed") else cyan
        c.circle(7, 7, 7, line)
        c.circle(7, 7, 5, black)
        if on:
            c.circle(7, 7, 3, t.dim if state == "disabled" else hot)

    def handle(c: Canvas, state: str) -> None:
        c.rect(1, 0, 10, 18, {"disabled": t.dim, "focused": white, "pressed": white}.get(state, hot))

    def arrow(c: Canvas, way: str, state: str) -> None:
        from default_themes.draw.kvantum import ARROWS

        rows = ARROWS[way]
        c.rect(0, 0, 16, 16, white if state == "pressed" else black)
        c.bitmap(rows, (16 - max(map(len, rows))) // 2, (16 - len(rows)) // 2, {"pressed": black, "disabled": t.dim}.get(state, cyan))

    inks = {"normal": cyan, "focused": white, "pressed": black, "disabled": t.dim}
    chosen = text_colours(white, on_hot)
    return replace(
        skin, boxes=boxes, check=check, radio=radio, handle=handle, scroll_draw=arrow, arrow=inks, flat_arrow=inks | {"pressed": hot}, header_line=cyan,
        text=skin.text | {
            "PanelButtonCommand": text_colours(white, white, black, on_hot), "Tab": text_colours(t.dim, white, on_hot, on_hot),
            "ItemView": text_colours(white, white, on_hot, white), "MenuItem": chosen, "MenuBarItem": chosen,
            "HeaderSection": text_colours(cyan, white, on_hot),
        },
        panel={
            "panel": box(black), "popup": box(black, cyan, 4), "tooltip": box(black, hot), "normal": box(black, low), "hover": box(black, white),
            "focus": box(black, hot), "minimized": box(black, black), "attention": box(low, hot), "progress": Box(low, (), 3),
        },
    )  # fmt: skip


def zx81(t: Theme) -> Skin:
    return one_bit(t, width=2)


def smalltalk(t: Theme) -> Skin:
    """Lines of two pixels; menus have a heavier side, and scroll bars a grey mark on white."""
    skin, ink = one_bit(t, width=2), t.border
    grey = "#808080"  # every other pixel
    menu = Box(t.popup, ((ink, ink), (t.popup, ink), (t.popup, ink)), 4)
    boxes = {
        **skin.boxes, "menu": states(menu), "groove": states(Box(t.view, ((ink, ink),), 2)),
        "thumb": states(Box(grey, ((t.view, t.view),), 1), Box(mix(grey, BLACK, 0.3), ((t.view, t.view),), 1)),
    }  # fmt: skip
    return replace(skin, boxes=boxes, panel={**skin.panel, "popup": menu})


def star(t: Theme) -> Skin:
    """Xerox Star: commands in white boxes with round corners on a grey bar, and what is chosen black. Toolbars
    go on where the title bar ends, as the second row of its headers did."""
    skin, ink = one_bit(t, radius=3), t.border
    line, bar = ((ink, ink),), t.section  # every other pixel
    command, held = Box(t.button, line, 3, 3), Box(ink, line, 3, 3)
    lit = Box(t.hover, line, 3, 3)
    choice = Box(t.button, line, 4)
    boxes = {
        **skin.boxes, "button": states(command, lit, held, Box(ink, line, 3, 3)), "tool": states(command, lit, held),
        "tab": states(choice, Box(t.hover, line, 4), None, Box(ink, line, 4)),
        "toolbar": states(Box(bar, (), 3)), "menubar": states(Box(bar, (), 0)),
        "groove": states(Box(t.view, line, 1)), "thumb": states(Box(bar, line, 3), Box(mix(bar, ink, 0.2), line, 3)),
    }  # fmt: skip
    on_ink = text_colours(ink, ink, t.highlight_text)
    text = {**skin.text, "PanelButtonCommand": on_ink, "Tab": text_colours(ink, ink, ink, t.highlight_text)}
    return replace(skin, boxes=boxes, text=text, general={**skin.general, "group_toolbar_buttons": True},
                   panel={**skin.panel, "panel": Box(t.bar, line, 1),
                          "normal": Box(t.bar, line, 3, 3), "hover": Box(t.hover, line, 3, 3),
                          "focus": Box(bar, line, 3, 3), "minimized": Box(t.bar, ((bar, bar),), 3, 3),
                          "attention": Box(t.hover, line * 2, 3, 3)})  # fmt: skip


# ------------------------------------------------------------------ text screens (DOS programs)


def dos(t: Theme) -> Skin:
    """Blocks of colour, double lines and buttons that throw a hard shadow."""
    text, line = t.text, (t.border, t.border)
    dark = mix(t.bg, BLACK, 0.55)
    depth = 3
    hot, on_hot = t.highlight, t.highlight_text
    face = t.button
    face_text = legible(text, face)
    lit = mix(face, WHITE, 0.18)
    double = lambda fill: (line, (fill, fill), line)

    def button(fill: str, pushed: bool = False) -> Box:
        return Box(fill, (), 5, shadow=(dark, depth), pushed=pushed)

    edge = mix(t.border, t.frame, 0.35)
    field = Box(t.frame, ((edge, edge),), 2)
    menu = Box(t.popup, ((t.popup, t.popup), line), 4)
    tip, tip_text = tooltip_colours(t)
    head = t.heading if t.heading != t.bg else mix(t.bg, text, 0.12)
    boxes = {
        "button": states(button(face), button(lit), button(hot, True), button(hot)),
        "tool": states(Box(face, (), 3), Box(lit, (), 3), Box(hot, (), 3), Box(hot, (), 3)),
        "field": states(field, Box(t.frame, (line,), 2)),
        "common": states(Box(t.bg, ((edge, edge),), 1)),
        "group": states(Box(t.bg, double(t.bg), 5)),
        "tab": states(Box(mix(t.bg, face, 0.5), (), 4), Box(lit, (), 4), None, Box(hot, (), 4)),
        "tabframe": states(Box(t.bg, (line,), 3)),
        "item": states(Box(t.view, (), 1), Box(mix(t.view, hot, 0.3), (), 1), Box(hot, (), 1),
                       Box(mix(t.view, hot, 0.5), (), 1)),
        "menu": states(menu),
        "menuitem": states(Box(hot)),
        "menubar": states(Box(t.bar)),
        "menubaritem": states(Box(hot)),
        "header": states(Box(head, ((head, edge),), 2), *[Box(hot, ((hot, edge),), 2)] * 3),
        "tooltip": states(Box(tip, (line,), 3)),
        "toolbar": states(Box(t.bar)),
        "dock": states(Box(t.bg)),
        "titlebar": states(Box(t.caption), Box(t.title)),
        "thumb": states(Box(mix(t.accent, t.border, 0.35)), Box(t.border)),
        "groove": states(Box(mix(t.bg, t.border, 0.22))),
        "slider": states(Box(mix(t.bg, t.border, 0.3), (), 2)),
        "progress": states(Box(mix(t.bg, t.border, 0.22))),
        "bar": states(Box(hot if hot != t.bg else t.accent)),
        "splitter": states(Box(t.bg)),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        # "[x]", as far as a square allows
        ink = t.dim if state == "disabled" else text
        for x in (0, 12):
            c.rect(x, 1, 2, 12, ink)
            c.rect(min(x, 10), 1, 4, 1, ink)
            c.rect(min(x, 10), 12, 4, 1, ink)
        if mark == "checked":
            c.bitmap(("##..##", "##..##", ".####.", "..##..", ".####.", "##..##", "##..##"), 4, 4, ink)
        elif mark == "tristate":
            c.rect(4, 6, 6, 2, ink)

    def radio(c: Canvas, on: bool, state: str) -> None:
        # "(\u2022)"
        ink = t.dim if state == "disabled" else text
        for x, side in ((0, 1), (12, -1)):
            c.rect(x, 4, 2, 6, ink)
            c.rect(x + side, 2, 2, 2, ink)
            c.rect(x + side, 10, 2, 2, ink)
            c.rect(x + 2 * side, 1, 2, 1, ink)
            c.rect(x + 2 * side, 12, 2, 1, ink)
        if on:
            c.rect(5, 6, 4, 2, ink)
            c.rect(6, 5, 2, 4, ink)

    def handle(c: Canvas, state: str) -> None:
        fill = t.dim if state == "disabled" else mix(t.accent, t.border, 0.5)
        c.rect(0, 0, 9, 16, t.border if state in ("focused", "pressed") else fill)

    def arrow(c: Canvas, way: str, state: str) -> None:
        from default_themes.draw.kvantum import ARROWS

        fill = t.border if state == "pressed" else t.accent
        c.rect(0, 0, 16, 16, fill)
        rows = ARROWS[way]
        ink = legible(BLACK if not t.dark else t.bg, fill)
        c.bitmap(rows, (16 - max(map(len, rows))) // 2, (16 - len(rows)) // 2, ink)

    inks = {"normal": face_text, "focused": legible(face_text, lit), "pressed": on_hot,
            "disabled": t.dim}  # fmt: skip
    flat = {"normal": text, "focused": text, "pressed": text, "disabled": t.dim}
    chosen = text_colours(text, on_hot)
    row = mix(t.view, hot, 0.5)
    panel = {
        "panel": Box(t.bar, (line,), 3), "popup": Box(t.popup, ((t.popup, t.popup), line), 5),
        "tooltip": Box(tip, (line,), 3), "normal": Box(mix(t.bar, t.border, 0.14), (), 3),
        "hover": Box(mix(t.bar, t.border, 0.3), (), 3),
        "focus": Box(mix(t.bar, hot, 0.6), (line,), 3),
        "minimized": Box(t.bar, (), 3), "attention": Box(mix(t.bar, t.accent2, 0.6), (line,), 3),
        "progress": Box(mix(t.bar, t.accent, 0.5), (), 3),
    }  # fmt: skip
    return Skin(
        boxes,
        text={
            "PanelButtonCommand": text_colours(face_text, legible(face_text, lit), on_hot),
            "Tab": text_colours(legible(text, mix(t.bg, face, 0.5)), legible(text, lit), None, on_hot),
            "ItemView": text_colours(text, legible(text, mix(t.view, hot, 0.3), 3), on_hot,
                                     legible(text, row, 3)),
            "MenuItem": chosen, "MenuBarItem": chosen, "ToolTip": text_colours(tip_text),
            "HeaderSection": text_colours(legible(t.heading_text, head), on_hot),
            "TitleBar": text_colours(t.caption_text, t.title_text),
        },
        general={"scroll_arrows": True, "layout_spacing": 6,
                 "button_contents_shift": False, "menu_separator_height": 7},
        check=check, radio=radio, handle=handle, handle_size=(9, 16), scroll_width=16,
        scroll_draw=arrow, arrow=inks, flat_arrow=flat, header_line=edge, panel=panel,
    )  # fmt: skip


# ------------------------------------------------------------------ Amiga Workbench 1.3


def workbench(t: Theme) -> Skin:
    """Four colours and lines two pixels high: these screens had twice as many columns as
    square pixels would need."""
    text, hot, on_hot = t.text, t.highlight, t.highlight_text
    line, black = (text, text), (t.border, t.border)
    outline_ = lambda fill, n=3: Box(fill, (line, line), n)
    hover = mix(t.button, WHITE, 0.16)
    tip, tip_text = tooltip_colours(t)
    boxes = {
        "button": states(outline_(t.button), outline_(hover), Box(hot, (line, line), 3)),
        "tool": states(Box(t.button, (line,), 3), Box(hover, (line,), 3), Box(hot, (line,), 3)),
        "field": states(Box(t.frame, (black, black), 3), Box(t.frame, ((hot, hot),) * 2, 3)),
        "common": states(Box(t.bg, (line,), 2)),
        "group": states(Box(t.bg, (line, line), 4)),
        "tab": states(Box(t.bar, (line,), 4), Box(hover, (line,), 4), None, Box(hot, (line,), 4)),
        "tabframe": states(Box(t.bg, (line,), 3)),
        "item": states(Box(t.view, (), 1), Box(mix(t.view, WHITE, 0.16), (), 1), Box(hot, (), 1),
                       Box(mix(hot, t.view, 0.45), (), 1)),
        "menu": states(Box(t.popup, (line, line), 3)),
        "menuitem": states(Box(hot)),
        "menubar": states(Box(t.bar)),
        "menubaritem": states(Box(hot)),
        "header": states(Box(t.heading, ((t.heading, text),), 2), Box(hover, ((hover, text),), 2),
                         Box(hot, ((hot, text),), 2)),
        "tooltip": states(Box(tip, (line,), 3)),
        "toolbar": states(Box(t.bar)),
        "dock": states(Box(t.bg)),
        "titlebar": states(Box(t.caption), Box(t.title)),
        "thumb": states(Box(text, ((t.bg, t.bg),) * 2, 3), None, Box(hot, ((t.bg, t.bg),) * 2, 3)),
        "groove": states(Box(t.bg, (line,), 1)),
        "slider": states(Box(t.frame, (line,), 2)),
        "progress": states(Box(t.frame, (line, line), 2)),
        "bar": states(Box(hot)),
        "splitter": states(Box(t.bg)),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        ink = t.dim if state == "disabled" else text
        c.rect(0, 0, 14, 14, hot if state == "focused" else ink)
        c.rect(2, 2, 10, 10, t.frame)
        if mark == "checked":
            c.rect(4, 4, 6, 6, t.dim if state == "disabled" else hot)
        elif mark == "tristate":
            c.rect(4, 6, 6, 2, hot)

    def radio(c: Canvas, on: bool, state: str) -> None:
        ink = t.dim if state == "disabled" else text
        c.circle(7, 7, 7, hot if state == "focused" else ink)
        c.circle(7, 7, 5, t.frame)
        if on:
            c.circle(7, 7, 3, t.dim if state == "disabled" else hot)

    def handle(c: Canvas, state: str) -> None:
        c.rect(0, 0, 10, 18, t.dim if state == "disabled" else hot if state != "normal" else text)

    marks = {"normal": text, "focused": text, "pressed": on_hot, "disabled": t.dim}
    chosen = text_colours(text, on_hot)
    quiet = mix(hot, t.view, 0.45)
    return Skin(
        boxes,
        text={
            "PanelButtonCommand": text_colours(text, text, on_hot),
            "Tab": text_colours(text, text, None, on_hot),
            "ItemView": text_colours(text, text, on_hot, legible(text, quiet, 3)),
            "MenuItem": chosen, "MenuBarItem": chosen, "ToolTip": text_colours(tip_text),
            "HeaderSection": text_colours(t.heading_text, text, on_hot),
            "TitleBar": text_colours(t.caption_text, t.title_text),
        },
        general={"layout_spacing": 7, "menu_separator_height": 7},
        check=check, radio=radio, handle=handle, handle_size=(10, 18), scroll_width=16,
        arrow=marks, flat_arrow=marks | {"pressed": hot}, header_line=text,
        panel={
            "panel": Box(t.bar, (line, line), 3), "popup": Box(t.popup, (line, line), 4),
            "tooltip": Box(tip, (line,), 3), "normal": Box(t.button, (line,), 3),
            "hover": Box(hover, (line,), 3), "focus": Box(mix(t.bar, hot, 0.55), (line,), 3),
            "minimized": Box(t.bar, ((t.dim, t.dim),), 3), "attention": Box(hot, (line,), 3),
            "progress": Box(mix(t.bar, hot, 0.4), (), 3),
        },
    )  # fmt: skip


def teletext(t: Theme) -> Skin:
    """Blocks of pure colour on black: blue is what one can press, a cyan edge is under the mouse, a yellow one is
    chosen. Edges, not blocks, since most of these have white icons."""
    skin = dos(t)
    blue, cyan, yellow, black = t.button, t.accent, t.highlight, t.bg
    key = lambda n: (Box(blue, ((cyan, cyan),), n), Box(blue, ((yellow, yellow),), n), Box(black, ((yellow, yellow),), n))
    edge = lambda colour, n=2: Box(black, ((colour, colour),), n)
    boxes = {
        **skin.boxes, "button": states(Box(blue, (), 4), *key(4)), "tool": states(Box(black, (), 3), *key(3)),
        "field": states(edge(cyan), edge(yellow)), "common": states(edge(blue, 1)), "group": states(edge(blue, 4)),
        "tab": states(Box(blue, (), 4), *key(4)), "tabframe": states(edge(yellow, 3)),
        "item": states(Box(black, (), 1), edge(blue, 1), Box(blue, (), 1), Box(blue, (), 1)),
        "menu": states(edge(cyan, 3)), "menuitem": states(Box(yellow)), "menubaritem": states(Box(yellow)),
        "header": states(Box(black, ((black, blue),), 2), Box(blue, ((blue, blue),), 2), Box(yellow, ((yellow, yellow),), 2)),
        "thumb": states(Box(blue), Box(cyan), Box(yellow)), "groove": states(edge(blue, 1)),
        "slider": states(Box(blue, (), 2)), "progress": states(edge(blue)), "bar": states(Box(t.states["good"])),
    }  # fmt: skip
    on = text_colours(t.text, t.text, yellow)
    text = {
        **skin.text, "PanelButtonCommand": on, "PanelButtonTool": on, "ToolbarButton": on, "Tab": on,
        "MenuItem": text_colours(t.text, BLACK), "MenuBarItem": text_colours(t.text, BLACK),
        "ItemView": text_colours(t.text, t.text, yellow, t.text),
        "HeaderSection": text_colours(t.states["good"], t.text, BLACK),
    }  # fmt: skip
    popup = edge(cyan, 4)
    panel = {
        "panel": Box(black, ((blue, black),), 2), "popup": popup, "tooltip": skin.panel["tooltip"],
        "normal": Box(blue, (), 3), "hover": Box(blue, ((cyan, cyan),), 3), "focus": Box(black, ((yellow, yellow),), 3),
        "minimized": edge(blue, 3), "attention": Box(t.states["bad"], (), 3), "progress": Box(blue, (), 3),
    }  # fmt: skip

    def handle(c: Canvas, state: str) -> None:
        c.rect(0, 0, 9, 16, {"disabled": t.dim, "normal": cyan}.get(state, yellow))

    return replace(skin, boxes=boxes, text=text, panel=panel, handle=handle)


def flat(t: Theme) -> Skin:
    """Plain areas with thin lines and round corners; what is under the mouse gets lighter, what has the focus gets a
    coloured edge."""
    skin, r, line, hot = outline(t), round(t.rounding), t.border, t.accent
    n = r + 1

    def box(fill: str, edge: str = "") -> Box:
        return Box(fill, ((edge, edge),) if edge else (), n, r)

    lit, faint = box(t.hover), mix(t.view, t.hover, 0.45)
    knob = mix(t.hover, t.text, 0.25)
    boxes = {
        **skin.boxes,
        "button": states(box(t.button, line), box(t.hover, line), box(t.hover, hot), box(t.hover, hot)),
        "tool": states(Box(t.bar, (), n, r), lit, box(t.hover, hot), box(t.button, hot)),
        "field": states(box(t.frame, line), box(t.frame, hot)), "common": states(box(t.bg, line)),
        "group": states(box(t.bg, line)), "tabframe": states(box(t.bg, line)),
        "tab": states(box(behind(t)), box(mix(behind(t), t.hover, 0.5)), box(t.hover), box(t.bg, line)),
        "item": states(Box(t.view, (), n, r), box(faint), box(t.highlight), box(t.hover)),
        "menu": states(box(t.popup, line)), "menuitem": states(box(t.highlight)), "menubaritem": states(box(t.highlight)),
        "header": states(Box(t.heading, ((t.heading, line),), 2), Box(t.hover, ((t.hover, line),), 2)),
        "thumb": states(box(t.hover), box(knob), box(hot)), "groove": states(Box(t.bg)),
        "slider": states(Box(t.hover, (), 2, 2)), "progress": states(box(t.frame, line)), "bar": states(box(t.highlight)),
    }  # fmt: skip
    plain, chosen = text_colours(t.text), text_colours(t.text, t.text, t.highlight_text, t.text)
    text = {
        **skin.text, "PanelButtonCommand": plain, "PanelButtonTool": plain, "ToolbarButton": plain,
        "Tab": text_colours(legible(t.dim, behind(t)), t.text), "ItemView": chosen, "HeaderSection": text_colours(t.heading_text),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        edge = {"focused": hot, "disabled": mix(line, t.bg, 0.4)}.get(state, t.dim)
        full = {"disabled": mix(line, t.bg, 0.2)}.get(state, t.highlight)
        c.rounded(0, 0, 14, 14, 3, full if mark in ("checked", "tristate") else edge)
        if mark == "checked":
            c.bitmap(("........##", ".......###", "......###.", "##...###..", "###.###...", ".#####....", "..###.....",
                      "...#......"), 2, 3, t.highlight_text)  # fmt: skip
        elif mark == "tristate":
            c.rect(3, 6, 8, 2, t.highlight_text)
        else:
            c.rounded(1, 1, 12, 12, 2, t.frame)

    def radio(c: Canvas, on: bool, state: str) -> None:
        full = {"disabled": mix(line, t.bg, 0.2)}.get(state, t.highlight)
        c.circle(7, 7, 7, full if on else {"focused": hot, "disabled": mix(line, t.bg, 0.4)}.get(state, t.dim))
        c.circle(7, 7, 3 if on else 6, t.highlight_text if on else t.frame)

    def handle(c: Canvas, state: str) -> None:
        c.circle(7, 7, 7, {"disabled": line, "normal": t.highlight}.get(state, hot))

    marks = {"normal": t.dim, "focused": t.text, "pressed": t.text, "disabled": mix(t.dim, t.bg, 0.5)}
    panel = {
        "panel": Box(t.bar, ((t.bar, line),), 2), "popup": Box(t.popup, ((line, line),), 5, r + 1),
        "tooltip": skin.panel["tooltip"], "normal": Box(t.bar, (), n, r), "hover": lit, "focus": box(t.hover, hot),
        "minimized": Box(t.bar, (), n, r), "attention": box(mix(t.bar, t.states["bad"], 0.5)),
        "progress": box(mix(t.bar, t.highlight, 0.45)),
    }  # fmt: skip
    return replace(skin, boxes=boxes, text=text, check=check, radio=radio, handle=handle, handle_size=(14, 14),
                   arrow=marks, flat_arrow=marks, header_line=line, panel=panel, radius=r)  # fmt: skip


def war_room(t: Theme) -> Skin:
    """Thin blue lines on black. What is in use has the bright frame of the largest screen; marks are the crosses and
    noughts of a game, and what is ready is a row of green lamps."""
    skin, line, hot, white = outline(t), t.border, t.accent, t.text
    dull = mix(line, t.bg, 0.35)

    def box(fill: str, edge: str, n: int = 3, inner: str = "") -> Box:
        return Box(fill, ((edge, edge), *(((inner, inner),) if inner else ())), n)

    def bright(fill: str, n: int = 3) -> Box:
        return box(fill, white, n, mix(fill, line, 0.75))

    on = t.highlight
    boxes = {
        **skin.boxes,
        "button": states(box(t.button, line), box(t.hover, hot), box(on, white), bright(t.hover)),
        "tool": states(box(t.bar, t.bar), box(t.hover, hot), box(on, white), box(t.hover, line)),
        "field": states(box(t.frame, dull), bright(t.frame)), "common": states(box(t.bg, dull)),
        "group": states(box(t.bg, dull, 4)), "tabframe": states(box(t.bg, line)),
        "tab": states(box(behind(t), dull, 4), box(t.hover, hot, 4), box(t.hover, hot, 4), bright(t.bg, 4)),
        "item": states(Box(t.view, (), 2), box(mix(t.view, t.hover, 0.7), mix(t.view, line, 0.8), 2), Box(on, (), 2),
                       box(t.hover, line, 2)),
        "menu": states(box(t.popup, line, 4)), "menuitem": states(Box(on, (), 2)), "menubaritem": states(Box(on, (), 2)),
        "header": states(Box(t.bg, ((t.bg, dull),), 2), Box(t.hover, ((t.hover, hot),), 2)),
        "thumb": states(box(t.hover, line), box(mix(t.hover, line, 0.5), hot), box(on, white)), "groove": states(Box(t.bg)),
        "slider": states(box(t.frame, line, 2), None, None, box(hot, hot, 2)), "progress": states(box(t.frame, dull)),
        "bar": states(Box(t.states["good"])),
    }  # fmt: skip
    plain = text_colours(t.text, WHITE, WHITE, WHITE)
    text = {
        **skin.text, "PanelButtonCommand": plain, "PanelButtonTool": plain, "ToolbarButton": plain,
        "Tab": text_colours(legible(t.dim, behind(t)), t.text, t.text, t.heading_text),
        "ItemView": text_colours(t.text, t.text, t.highlight_text, t.text), "HeaderSection": text_colours(t.heading_text),
    }  # fmt: skip

    def edge(state: str) -> str:
        return {"focused": white, "disabled": dull}.get(state, line)

    def check(c: Canvas, mark: str, state: str) -> None:
        c.rect(0, 0, 14, 14, edge(state))
        c.rect(1, 1, 12, 12, t.frame)
        ink = dull if state == "disabled" else t.states["warn"]
        if mark == "checked":
            c.bitmap(("##....##", "###..###", ".######.", "..####..", "..####..", ".######.", "###..###", "##....##"), 3, 3, ink)
        elif mark == "tristate":
            c.rect(3, 6, 8, 2, ink)

    def radio(c: Canvas, chosen: bool, state: str) -> None:
        c.circle(7, 7, 7, edge(state))
        c.circle(7, 7, 6, t.frame)
        if chosen:
            c.circle(7, 7, 4.5, dull if state == "disabled" else t.states["warn"])
            c.circle(7, 7, 2.5, t.frame)

    def handle(c: Canvas, state: str) -> None:  # a target
        ink = {"disabled": dull, "normal": hot}.get(state, white)
        c.circle(7, 7, 7, ink)
        c.circle(7, 7, 5.5, t.frame)
        c.circle(7, 7, 2.5, ink)

    marks = {"normal": t.dim, "focused": hot, "pressed": WHITE, "disabled": dull}
    panel = {
        "panel": Box(t.bar, ((line, line),), 2), "popup": box(t.popup, line, 5), "tooltip": skin.panel["tooltip"],
        "normal": box(t.bar, dull, 4), "hover": box(t.hover, hot, 4), "focus": bright(t.section, 4), "minimized": Box(t.bar, (), 4),
        "attention": box(mix(t.bar, t.states["bad"], 0.45), t.states["bad"], 4),
        "progress": box(mix(t.bar, t.states["good"], 0.35), t.states["good"], 4),
    }  # fmt: skip
    return replace(skin, boxes=boxes, text=text, check=check, radio=radio, handle=handle, handle_size=(14, 14), arrow=marks,
                   flat_arrow=marks, header_line=dull, panel=panel, progress_block=(8, 3))  # fmt: skip


def housing(t: Theme) -> Skin:
    """Beige plastic and grey sheet metal: keys that stand out a little, doors that lie in a groove, and lamps for what is on."""
    skin, r, line, metal = flat(t), 3, t.border, t.highlight
    n, dark, groove = r + 1, mix(metal, BLACK, 0.45), mix(line, BLACK, 0.12)
    red, yellow, off = "#ff4030", "#ffd23c", "#8f887b"

    def key(fill: str, edge: str, lift: float = 0.5, more: float = 0.09) -> Box:
        return Box(fill, ((edge, edge), (mix(fill, WHITE, lift), mix(fill, BLACK, more))), n, r,
                   shade=((0, mix(fill, WHITE, 0.22)), (1, mix(fill, BLACK, 0.05))))  # fmt: skip

    def box(fill: str, edge: str = "") -> Box:
        return Box(fill, ((edge, edge),) if edge else (), n, r)

    down = Box(mix(t.button, BLACK, 0.1), ((dark, dark), (mix(t.button, BLACK, 0.25), mix(t.button, BLACK, 0.04))), n, r)
    sunk = Box(t.frame, ((groove, line), (mix(t.frame, BLACK, 0.12), t.frame)), n, r)
    chosen = Box(metal, ((dark, dark), (mix(metal, WHITE, 0.25), mix(metal, BLACK, 0.1))), n, r)
    shell = shell_theme(t)
    door = Box(mix(shell.bar, WHITE, 0.07), ((mix(shell.bar, BLACK, 0.5), mix(shell.bar, WHITE, 0.3)),), n, 2)
    boxes = {
        **skin.boxes,
        "button": states(key(t.button, groove), key(t.hover, dark), down, down),
        "tool": states(Box(t.bar, (), n, r), key(t.hover, line), down, Box(mix(t.bar, BLACK, 0.07), ((groove, line),), n, r)),
        "field": states(sunk, replace(sunk, rings=((metal, metal), (mix(metal, t.frame, 0.6),) * 2))), "common": states(box(t.bg, line)),
        "group": states(box(mix(t.bg, WHITE, 0.14), line)), "tabframe": states(box(t.bg, line)),
        "tab": states(box(mix(t.bg, BLACK, 0.06), line), key(t.hover, line), key(t.hover, line), key(t.bg, line)),
        "item": states(Box(t.view, (), n, r), box(mix(t.view, BLACK, 0.05)), chosen, box(mix(t.view, BLACK, 0.1))),
        "menu": states(box(t.popup, groove)), "menuitem": states(box(metal)), "menubaritem": states(box(metal)),
        "header": states(Box(t.bar, ((mix(t.bar, WHITE, 0.5), line),), 2), Box(t.hover, ((WHITE, line),), 2)),
        "thumb": states(key(mix(metal, WHITE, 0.38), mix(metal, WHITE, 0.05), 0.35), key(mix(metal, WHITE, 0.2), metal, 0.3), key(metal, dark, 0.25)),
        "groove": states(Box(mix(t.bg, BLACK, 0.06))),
        "slider": states(Box("#1d1c1b", ((dark, line),), 2, 2)), "progress": states(Box("#1d1c1b", ((dark, line), ("#1d1c1b", "#1d1c1b")), n, 2)),
        "bar": states(Box(red)),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:  # a little display
        edge = {"focused": metal, "disabled": mix(line, t.bg, 0.3)}.get(state, mix(line, BLACK, 0.3))
        c.rounded(0, 0, 14, 14, 2, edge)
        glass = mix(line, t.bg, 0.5) if state == "disabled" else "#1d1c1b" if mark in ("checked", "tristate") else t.frame
        c.rounded(1, 1, 12, 12, 1, glass)
        ink = t.bg if state == "disabled" else yellow
        if mark == "checked":
            c.bitmap(("........##", ".......###", "......###.", "##...###..", "###.###...", ".#####....", "..###.....", "...#......"), 2, 3, ink)
        elif mark == "tristate":
            c.rect(3, 6, 8, 2, ink)

    def radio(c: Canvas, on: bool, state: str) -> None:  # a lamp
        c.circle(7, 7, 7, {"focused": metal, "disabled": mix(line, t.bg, 0.3)}.get(state, mix(line, BLACK, 0.3)))
        c.circle(7, 7, 6, "#1d1c1b" if on and state != "disabled" else t.frame)
        if on:
            c.circle(7, 7, 4.5, off if state == "disabled" else red)
            c.circle(6, 5.6, 1.5, mix(off if state == "disabled" else red, WHITE, 0.6))

    def handle(c: Canvas, state: str) -> None:  # a latch
        plate = {"disabled": mix(line, t.bg, 0.4), "normal": "#c9c6bf"}.get(state, "#f0ede4")
        c.circle(8, 8, 8, dark if state != "disabled" else line)
        c.circle(8, 8, 7, plate)
        c.circle(8, 8, 5.8, mix(plate, BLACK, 0.14))
        c.rounded(6.5, 3, 3, 10, 1, mix(plate, BLACK, 0.55))

    def task(edge: str, glow: str = "") -> Box:
        fill = mix(shell.bar, glow, 0.5) if glow else mix(shell.bar, WHITE, 0.16)
        return Box(fill, ((edge, edge), (mix(fill, WHITE, 0.25), mix(fill, BLACK, 0.15))), n, 2)

    panel = {
        **skin.panel,
        "panel": Box(shell.bar, ((mix(shell.bar, BLACK, 0.5),) * 2, (mix(shell.bar, WHITE, 0.4), mix(shell.bar, BLACK, 0.2))), 2,
                     shade=((0, mix(shell.bar, WHITE, 0.12)), (0.4, shell.bar), (1, mix(shell.bar, BLACK, 0.12)))),
        "popup": Box(shell.popup, ((mix(shell.bar, BLACK, 0.5),) * 2, (mix(shell.bar, WHITE, 0.25), mix(shell.bar, BLACK, 0.1))), 5, r + 1),
        "tooltip": Box(shell.popup, ((mix(shell.bar, BLACK, 0.5),) * 2,), 3, r),
        "normal": door, "hover": task(mix(shell.bar, BLACK, 0.5)), "focus": Box("#2b2d2f", ((mix(shell.bar, BLACK, 0.7), mix(shell.bar, WHITE, 0.3)),), n, 2),
        "minimized": Box(shell.bar, ((mix(shell.bar, BLACK, 0.25), mix(shell.bar, WHITE, 0.15)),), n, 2),
        "attention": task("#5a1710", "#c83a2c"), "progress": task("#5a4a10", "#8a7420"),
    }  # fmt: skip
    return replace(skin, boxes=boxes, tab_strip=None, check=check, radio=radio, handle=handle, handle_size=(16, 16), panel=panel, progress_block=(6, 3), radius=2)


def clear(t: Theme) -> Skin:
    """For high contrast: strong lines around all that can be used, thicker ones in the accent where the keyboard is, and
    nothing that only a shade tells. Pictures lie on the background's side of the scale, but for chosen rows."""
    skin, r, n, ink, here = flat(t), round(t.rounding), 5, t.text, t.accent

    def box(fill: str, edge: str = ink, wide: int = 2) -> Box:
        return Box(fill, ((edge, edge),) * wide, n, r)

    lit, held = box(t.hover), box(t.hover, here, 3)
    chosen, still = box(t.highlight, t.highlight, 1), Box(t.view, (), n, r)
    tip, tip_text = tooltip_colours(t)
    boxes = {
        **skin.boxes,
        "button": states(box(t.button), lit, held, held), "tool": states(Box(t.bar, (), n, r), lit, held, box(t.button, here)),
        "field": states(box(t.frame), box(t.frame, here, 3)), "common": states(box(t.bg, t.dim, 1)),
        "group": states(box(t.bg, t.dim, 1)), "tabframe": states(box(t.bg, ink, 1)),
        "tab": states(box(t.hover, t.dim, 1), lit, held, box(t.bg, here, 3)),
        "item": states(still, box(t.view, ink, 1), chosen, box(t.hover, here)),
        "menu": states(box(t.popup)), "menuitem": states(chosen), "menubaritem": states(chosen),
        "header": states(Box(t.heading, ((t.heading, ink),), 2), Box(t.hover, ((t.hover, ink),), 2)),
        "tooltip": states(box(tip)), "thumb": states(box(ink, t.bg), box(here, t.bg), box(here, t.bg)),
        "groove": states(box(t.bg, t.dim, 1)), "slider": states(Box(t.dim, (), 2, 2), None, None, Box(here, (), 2, 2)),
        "progress": states(box(t.frame)), "bar": states(Box(t.highlight, (), n, r)),
    }  # fmt: skip
    plain = text_colours(ink)
    text = {
        **skin.text, "PanelButtonCommand": plain, "PanelButtonTool": plain, "ToolbarButton": plain, "Tab": plain,
        "ItemView": text_colours(ink, ink, t.highlight_text, ink), "HeaderSection": plain, "ToolTip": text_colours(tip_text),
    }  # fmt: skip

    def edge_of(state: str) -> str:
        return {"focused": here, "disabled": t.dim}.get(state, ink)

    def check(c: Canvas, mark: str, state: str) -> None:
        c.rounded(0, 0, 14, 14, 2, edge_of(state))
        if mark == "checked":
            c.bitmap(("........##", ".......###", "......###.", "##...###..", "###.###...", ".#####....", "..###.....",
                      "...#......"), 2, 3, t.bg)  # fmt: skip
        else:
            c.rect(2, 2, 10, 10, t.frame)
            if mark == "tristate":
                c.rect(4, 6, 6, 2, edge_of(state))

    def radio(c: Canvas, on: bool, state: str) -> None:
        c.circle(7, 7, 7, edge_of(state))
        c.circle(7, 7, 5, t.frame)
        if on:
            c.circle(7, 7, 3.5, edge_of(state))

    def handle(c: Canvas, state: str) -> None:
        c.circle(8, 8, 8, t.bg)
        c.circle(8, 8, 7, edge_of(state))

    marks = {"normal": ink, "focused": ink, "pressed": ink, "disabled": t.dim}
    panel = {
        "panel": Box(t.bar, ((ink, ink),), 2), "popup": Box(t.popup, ((ink, ink),) * 2, 5, r + 1),
        "tooltip": Box(tip, ((ink, ink),) * 2, 4, r), "normal": box(t.bar, t.dim, 1), "hover": lit, "focus": held,
        "minimized": Box(t.bar, (), n, r), "attention": box(t.bar, t.states["bad"], 3),
        "progress": box(mix(t.bar, t.highlight, 0.4)),
    }  # fmt: skip
    return replace(skin, boxes=boxes, tab_strip=None, text=text, check=check, radio=radio, handle=handle, handle_size=(16, 16), scroll_width=16,
                   arrow=marks, flat_arrow=marks, header_line=ink, panel=panel, radius=r, disabled=t.dim)  # fmt: skip


_SMALL_ARROW = ("...#...", "..###..", ".#####.", "#######")


def veranda(t: Theme) -> Skin:
    """Veranda: lines of one dot with round corners around white, blue for what is chosen, and dots behind scroll bars."""
    skin, ink = one_bit(t, radius=3, thick_focus=1), t.text
    line, pale = ((ink, ink),), t.hover
    chrome, grey = t.bar, mix(t.bg, ink, 0.3)
    tip, tip_text = tooltip_colours(t)

    def box(fill: str, n: int = 3, r: int = 3) -> Box:
        return Box(fill, line, n, r)

    chosen = text_colours(ink, t.highlight_text)
    clear = Box(chrome, (), 3, opacity=0.0)
    boxes = skin.boxes | {
        "button": states(box(t.button, 2, 1), Box(t.button, line * 2, 2, 1), box(ink, 2, 1), box(t.highlight, 2, 1)),
        "tool": states(box(t.button, 2, 2), box(pale, 2, 2), box(ink, 2, 2), box(t.highlight, 2, 2)),
        "field": states(box(t.frame, 4, 1), Box(t.frame, line * 2, 4, 1)),  # text has four dots at its sides
        "group": states(Box(t.bg, ((grey, grey),), 4, 3)),
        "tab": states(Box(chrome, line, 4, 3), Box(pale, line, 4, 3), None, Box(t.bg, line, 4, 3)),
        "item": states(Box(t.view, (), 1), Box(pale, (), 1), Box(t.highlight, (), 1), Box(mix(t.view, t.highlight, 0.5), (), 1)),
        "menuitem": states(Box(t.highlight)), "menubaritem": states(Box(t.highlight)),
        "header": states(Box(chrome, ((chrome, ink),), 2), Box(pale, ((pale, ink),), 2), Box(t.highlight, ((t.highlight, ink),), 2)),
        "thumb": states(box(t.button), box(pale), box(t.highlight)),
        "groove": states(Box(mix(t.frame, t.section, 0.6), line, 1)),
        "slider": states(box(t.frame, 2, 2)), "progress": states(box(t.frame, 2, 2)), "bar": states(box(t.highlight, 2, 2)),
    }  # fmt: skip

    def check(c: Canvas, mark: str, state: str) -> None:
        colour = t.dim if state == "disabled" else ink
        draw_box(c, 0, 0, 11, 11, Box(pale if state == "focused" else t.frame, ((colour, colour),) * (1 + (state == "pressed")), 2, 0))
        if mark == "checked":
            c.rect(3, 3, 5, 5, colour)
        elif mark == "tristate":
            c.rect(3, 5, 5, 1, colour)

    def radio(c: Canvas, on: bool, state: str) -> None:
        colour = t.dim if state == "disabled" else ink
        c.circle(5.5, 5.5, 5.5, colour)
        c.circle(5.5, 5.5, 4.5 - (state == "pressed"), pale if state == "focused" else t.frame)
        if on:
            c.circle(5.5, 5.5, 2.5, colour)

    def handle(c: Canvas, state: str) -> None:
        c.rect(0, 0, 8, 15, {"disabled": t.dim, "pressed": t.accent, "focused": mix(ink, t.accent, 0.5)}.get(state, ink))

    def arrow(c: Canvas, way: str, state: str) -> None:
        """A small full one in a box."""
        c.rect(0, 0, 16, 16, ink)
        c.rect(1, 1, 14, 14, ink if state == "pressed" else pale if state == "focused" else chrome)
        rows = turned(_SMALL_ARROW, way)
        c.bitmap(rows, (16 - len(rows[0])) // 2, (16 - len(rows)) // 2, {"pressed": t.frame, "disabled": t.dim}.get(state, ink))

    def drop(c: Canvas, state: str) -> None:
        """The same without a box, in a list that one can open."""
        c.bitmap(_SMALL_ARROW[::-1], 4, 6, t.dim if state == "disabled" else ink)

    def grip(c: Canvas, state: str) -> None:
        for y in (1, 4, 7):
            c.rect(1, y, 7, 1, ink)

    return replace(
        skin, boxes=boxes, check=check, radio=radio, check_size=11, handle=handle, handle_size=(8, 15), scroll_draw=arrow, drop_draw=drop, grip=grip, card=(t.view, ink, not t.dark), running=True,
        text=skin.text | {
            "PanelButtonCommand": text_colours(ink, ink, t.bg, t.highlight_text), "ItemView": text_colours(ink, ink, t.highlight_text, ink),
            "MenuItem": chosen, "MenuBarItem": chosen, "HeaderSection": text_colours(ink, ink, t.highlight_text),
        },
        panel={
            "panel": Box(chrome, line, 3, 3), "popup": box(t.popup, 4), "tooltip": box(tip, 3),
            "normal": clear, "hover": Box(pale, (), 3, 3), "focus": Box(t.highlight, (), 3, 3), "minimized": clear,
            "attention": Box(t.states["warn"] if t.dark else "#ffdd55", (), 3, 3), "progress": Box(t.highlight, (), 3, 3),
        },
    )  # fmt: skip


FAMILIES: dict[str, Callable[[Theme], Skin]] = {
    "outline": outline, "lcars": lcars, "mac": mac, "gem": gem, "zx81": zx81, "geos": geos, "mousedesk": mousedesk, "cga": cga, "screen": cga, "dos": dos, "tab": smalltalk, "star": star, "teletext": teletext, "flat": flat, "paper": flat, "instrument": flat, "cells": flat, "warroom": war_room, "housing": housing, "contrast": clear,
    "workbench": workbench, "spectrum": outline, "veranda": veranda,
}  # fmt: skip
