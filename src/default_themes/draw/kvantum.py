"""Kvantum theme: the widget shapes (``<name>.svg``) and their metrics (``<name>.kvconfig``)."""

from __future__ import annotations

from default_themes.draw.heights import HEIGHTS
from default_themes.draw.skins import Skin, for_dolphin, skin_for, slot
from default_themes.colour import BLACK, WHITE, legible, mix
from default_themes.svg import EDGE, Box, Canvas, Sheet, draw_box
from default_themes.theme import Theme, tooltip_colours

ARROWS = {
    "down": ("#######", ".#####.", "..###..", "...#..."),
    "up": ("...#...", "..###..", ".#####.", "#######"),
    "right": ("#...", "##..", "###.", "####", "###.", "##..", "#..."),
    "left": ("...#", "..##", ".###", "####", ".###", "..##", "...#"),
    "plus": ("...#...", "...#...", "...#...", "#######", "...#...", "...#...", "...#..."),
    "minus": ("#######",),
}
CROSS = ("##....##", ".##..##.", "..####..", "...##...", "..####..", ".##..##.", "##....##")
ARROW_SIZE = 9
STATES = ("normal", "focused", "pressed", "toggled")

#: our box names -> Kvantum's elements (one box can serve several)
ELEMENTS = {
    "button": ("button",),
    "tool": ("tbutton",),
    "field": ("lineedit",),
    "common": ("common",),
    "group": ("group",),
    "tabframe": ("tabframe",),
    "item": ("itemview",),
    "menu": ("menu",),
    "menuitem": ("menuitem",),
    "menubar": ("menubar",),
    "menubaritem": ("menubaritem",),
    "header": ("header",),
    "tooltip": ("tooltip",),
    "toolbar": ("toolbar",),
    "dock": ("dock",),
    "titlebar": ("titlebar",),
    "thumb": ("scrollbarslider",),
    "groove": ("scrollbargroove",),
    "slider": ("slider",),
    "progress": ("progress",),
    "splitter": ("splitter",),
}


def _centred(c: Canvas, rows: tuple[str, ...], w: int, h: int, fill: str) -> None:
    c.bitmap(rows, (w - max(map(len, rows))) // 2, (h - len(rows)) // 2, fill)


def _tab(sheet: Sheet, name: str, box: Box, lift: int) -> None:
    """A tab: open at the bottom, and ``lift`` pixels lower at the top (tabs behind)."""
    s = box.thickness
    rings = box.rings

    def body(c: Canvas, w: int, h: int, left: bool, right: bool, top: bool) -> None:
        y0 = lift if top else 0
        # a gradient runs from the top piece's colour to the bottom piece's
        fill = box.top if top else box.paint(c, h) if h == EDGE else box.bottom
        q = box.radius if top else 0
        if q and (left or right):
            for i, (tl, br) in enumerate((*rings, (fill, fill))):
                r = max(q - i, 0)
                colour = tl if left else br
                x = (lambda v: v) if left else (lambda v: w - v)
                cmds = [("M", x(i), h), ("L", x(i), y0 + i + r)]
                if r:
                    cmds.append(("A", r, 1 if left else 0, x(i + r), y0 + i))
                cmds += [("L", x(w), y0 + i), ("L", x(w), h), ("Z",)]
                c.path(cmds, colour)
            return
        c.rect(0, y0, w, h - y0, fill)
        for i, (tl, br) in enumerate(rings):
            if top:
                thick = 1 + box.high
                c.rect(i if left else 0, y0 + i * thick, w - (i if left else 0) - (i if right else 0), thick, tl)
            y = y0 + (i if top else 0)
            if left:
                c.rect(i, y, 1, h - y, tl)
            if right:
                c.rect(w - 1 - i, y, 1, h - y, br)

    sheet.add(name, EDGE, EDGE, lambda c: c.rect(0, 0, EDGE, EDGE, box.paint(c, EDGE)))
    for side, w, h, flags in (
        ("top", EDGE, s, (False, False, True)),
        ("bottom", EDGE, s, (False, False, False)),
        ("left", s, EDGE, (True, False, False)),
        ("right", s, EDGE, (False, True, False)),
        ("topleft", s, s, (True, False, True)),
        ("topright", s, s, (False, True, True)),
        ("bottomleft", s, s, (True, False, False)),
        ("bottomright", s, s, (False, True, False)),
    ):
        sheet.add(f"{name}-{side}", w, h, lambda c, w=w, h=h, f=flags: body(c, w, h, *f))


def svg(t: Theme, skin: Skin) -> str:
    sheet = Sheet()
    for key, names in ELEMENTS.items():
        for name in names:
            for state in STATES:
                sheet.frame(f"{name}-{state}", skin.boxes[key][state])
    for state in STATES:
        lift = 0 if state == "toggled" else skin.tab_lift
        _tab(sheet, f"tab-{state}", skin.boxes["tab"][state], lift)
    if strip := skin.tab_strip:
        sheet.add("tabbar-normal", EDGE, EDGE, lambda c: c.rect(0, 0, EDGE, EDGE, strip))
    # where the current tab meets the pane, the pane's line ends in the tab's sides
    pane = skin.boxes["tabframe"]["normal"]
    s = pane.thickness
    for side in ("top", "bottom", "left", "right"):
        for end in ("leftjunct", "rightjunct"):
            sheet.add(f"tabframe-normal-{side}-{end}", s, s,
                      lambda c: c.rect(0, 0, s, s, pane.fill))  # fmt: skip
    _progress(sheet, skin)
    _indicators(sheet, t, skin)
    return sheet.text()


def _progress(sheet: Sheet, skin: Skin) -> None:
    bar = skin.boxes["bar"]["normal"]
    if skin.progress_block:
        block, gap = skin.progress_block

        def draw(c: Canvas) -> None:
            c.rect(gap / 2, 0, block, EDGE, bar.paint(c, EDGE))

        for state in ("normal", "disabled"):
            sheet.add(f"progress-pattern-{state}", block + gap, EDGE, draw)
        return
    sheet.frame("progress-pattern-normal", bar)
    sheet.frame("progress-pattern-disabled", bar.filled(mix(bar.fill, BLACK, 0.4)))


def _indicators(sheet: Sheet, t: Theme, skin: Skin) -> None:
    n = ARROW_SIZE
    for way, rows in ARROWS.items():
        for state in ("normal", "focused", "pressed", "disabled"):
            for name, inks in (("arrow", skin.arrow), ("flat-arrow", skin.flat_arrow)):
                sheet.add(f"{name}-{way}-{state}", n, n,
                          lambda c, r=rows, k=inks[state]: _centred(c, r, n, n, k))  # fmt: skip
    if skin.scroll_draw:
        w = skin.scroll_width
        for way in ("up", "down", "left", "right"):
            for state in ("normal", "focused", "pressed", "disabled"):
                sheet.add(f"scrollarrow-{way}-{state}", w, w,
                          lambda c, way=way, state=state: skin.scroll_draw(c, way, state))
    elif skin.scroll_button:
        w, box = skin.scroll_width, skin.scroll_button
        for way in ("up", "down", "left", "right"):
            for state in ("normal", "focused", "pressed", "disabled"):

                def draw(c: Canvas, way=way, state=state) -> None:
                    rows, push = skin.scroll_marks.get(way, ARROWS[way]), state == "pressed"
                    x, y = (w - max(map(len, rows))) // 2, (w - len(rows)) // 2
                    if any(box.aside):  # it lies in the trough, as the slider does
                        slot(c, way, w, skin.boxes["groove"]["normal"])
                        n, k = w - 2, min(len(box.rings), 2)
                        rings = tuple((b, a) for a, b in box.rings) if state == "pressed" else box.rings
                        draw_box(c, 1, 1, n, n, Box(box.fill, rings, k))
                        c.bitmap(rows, x + push, y + push, skin.arrow[state])
                        return
                    c.rect(0, 0, w, w, box.fill)
                    for i, (tl, br) in enumerate(box.rings):
                        if state == "pressed":
                            tl = br = box.rings[1][1] if i == 0 else box.fill
                        c.rect(i, i, w - 2 * i, 1, tl)
                        c.rect(i, i, 1, w - 2 * i, tl)
                        c.rect(i, w - 1 - i, w - 2 * i, 1, br)
                        c.rect(w - 1 - i, i, 1, w - 2 * i, br)
                    c.bitmap(rows, x + push, y + push, skin.arrow[state])

                sheet.add(f"scrollarrow-{way}-{state}", w, w, draw)
    if skin.drop_draw:
        for state in ("normal", "focused", "pressed", "disabled"):
            sheet.add(f"droparrow-down-{state}", 16, 16, lambda c, k=state: skin.drop_draw(c, k))
    if skin.grip:
        for state in ("normal", "focused", "pressed", "disabled"):
            sheet.add(f"grip-{state}", *skin.grip_size, lambda c, k=state: skin.grip(c, k))
    size = skin.check_size
    for state in ("normal", "focused", "pressed", "disabled"):
        for mark, infix in (("", ""), ("checked", "-checked"), ("tristate", "-tristate")):
            sheet.add(f"checkbox{infix}-{state}", size, size,
                      lambda c, m=mark, k=state: skin.check(c, m, k))  # fmt: skip
        for on in (False, True):
            sheet.add(f"radio{'-checked' if on else ''}-{state}", size, size,
                      lambda c, o=on, k=state: skin.radio(c, o, k))  # fmt: skip
        sheet.add(f"slidercursor-{state}", *skin.handle_size[:: -1 if skin.handle_upright else 1],
                  lambda c, k=state: skin.handle(c, k))  # fmt: skip
        close = skin.flat_arrow[state]
        sheet.add(f"tab-close-{state}", 10, 10, lambda c, k=close: _centred(c, CROSS, 10, 10, k))
        for button, rows in (
            ("close", CROSS),
            ("minimize", ("........",) * 5 + ("#######.",) * 2),
            ("maximize", ("########",) * 2 + ("#......#",) * 5 + ("########",)),
            ("restore", ("..######", "..#....#", "######.#", "######.#", "#....###", "######..")),
            ("shade", ARROWS["up"]),
        ):
            ink = t.caption_text if state != "focused" else t.title_text
            sheet.add(f"mdi-{button}-{state}", 12, 12,
                      lambda c, r=rows, k=ink: _centred(c, r, 12, 12, k))  # fmt: skip
    sheet.add("mdi-menu-normal", 12, 12, lambda c: _centred(c, ARROWS["down"], 12, 12,
                                                            t.caption_text))  # fmt: skip
    line, light = mix(t.border, t.bg, 0.3), mix(t.bg, WHITE, 0.6)
    bevelled = skin.bevelled

    def separator(c: Canvas) -> None:
        if skin.dots:
            for x in range(0, EDGE, 4):
                c.rect(x, 2, 2, 2, t.border)
            return
        c.rect(0, 2, EDGE, 1, line)
        if bevelled:
            c.rect(0, 3, EDGE, 1, light)

    sheet.add("menuitem-separator", EDGE, 6, separator)

    sheet.add("header-separator", 3, EDGE,
              lambda c: c.rect(1, 0, 1, EDGE, skin.header_line) if skin.header_line else None)
    for state in ("normal", "focused", "pressed", "disabled"):
        ink = skin.flat_arrow[state]
        for way in ("down", "right", "left", "up", "plus", "minus"):

            def expander(c: Canvas, way=way, ink=ink) -> None:
                if skin.boxed_tree:
                    opened = way in ("down", "minus")
                    c.rect(0, 0, 9, 9, t.dim)
                    c.rect(1, 1, 7, 7, t.view)
                    c.rect(2, 4, 5, 1, ink)
                    if not opened:
                        c.rect(4, 2, 1, 5, ink)
                else:
                    shape = {"plus": "right", "minus": "down"}.get(way, way)
                    _centred(c, ARROWS[shape], 9, 9, ink)

            sheet.add(f"tree-{way}-{state}", 9, 9, expander)

    def toolbar_separator(c: Canvas) -> None:
        c.rect(1, 1, 1, EDGE - 2, line)
        if bevelled:
            c.rect(2, 1, 1, EDGE - 2, light)

    sheet.add("toolbar-separator", 4, EDGE, toolbar_separator)

    def toolbar_handle(c: Canvas) -> None:
        for x in (1, 4) if bevelled else (2,):
            c.rect(x, 1, 1, EDGE - 2, light if bevelled else line)
            if bevelled:
                c.rect(x + 1, 1, 1, EDGE - 2, line)

    sheet.add("toolbar-handle", 7, EDGE, toolbar_handle)

    def grip(c: Canvas) -> None:
        for d in (3, 7, 11):
            for i in range(d):
                c.rect(12 - i, 13 - d + i, 1, 1, line)
                if bevelled:
                    c.rect(12 - i, 12 - d + i, 1, 1, light) if d - i > 0 else None

    sheet.add("resize-grip-normal", 13, 13, grip)
    for state in ("normal", "focused", "pressed"):
        sheet.add(f"splitter-grip-{state}", 3, EDGE,
                  lambda c, k=state: None if bevelled else c.rect(
                      1, 1, 1, EDGE - 2, t.accent if k != "normal" else line))  # fmt: skip
    sheet.add("slider-tick-normal", 1, 4, lambda c: c.rect(0, 0, 1, 4, t.text))

    def dial(c: Canvas) -> None:
        c.circle(20, 20, 19, mix(t.bg, t.text, 0.4))
        c.circle(20, 20, 18, t.button)

    sheet.add("dial", 40, 40, dial)
    sheet.add("dial-notches", 40, 40, lambda c: None)
    sheet.add("dial-handle", 8, 8, lambda c: c.circle(4, 4, 3, t.accent))
    # keyboard focus: a dotted line, as wide as Kvantum's pattern
    ink = t.text if not t.mono else t.accent

    def dots(c: Canvas, w: int, h: int) -> None:
        for i in range(max(w, h)):
            if i % 2 == 0:
                c.rect(i if w > 1 else 0, i if h > 1 else 0, 1, 1, ink)

    for side, w, h in (("top", EDGE, 1), ("bottom", EDGE, 1), ("left", 1, EDGE),
                       ("right", 1, EDGE)):  # fmt: skip
        sheet.add(f"focus-{side}", w, h, lambda c, w=w, h=h: dots(c, w, h))
    for corner in ("topleft", "topright", "bottomleft", "bottomright"):
        sheet.add(f"focus-{corner}", 1, 1, lambda c: None)


def _frame(element: str, box: Box, **more: object) -> dict[str, object]:
    n = box.thickness
    return {
        "frame": n > 0, "frame.element": element, "interior": True, "interior.element": element,
        "frame.top": n, "frame.bottom": n, "frame.left": n, "frame.right": n, **more,
    }  # fmt: skip


def _margins(x: int, y: int) -> dict[str, object]:
    return {"text.margin.left": x, "text.margin.right": x, "text.margin.top": y,
            "text.margin.bottom": y}  # fmt: skip


#: What a number field in KDE's pages needs besides a line of text. They keep 12 pixels of it free whatever its height, and cut
#: off what does not fit at the top, where a line has two rows or more above its digits.
FREE = 10


def kvconfig(t: Theme, skin: Skin, editor: bool = False, settings: bool = False) -> str:
    b = {k: v["normal"] for k, v in skin.boxes.items()}
    tip, tip_text = tooltip_colours(t)
    link = legible(t.colours["text_link"], t.bg)
    general: dict[str, object] = {
        "author": "retheme", "comment": t.source_title,
        "x11drag": "menubar_and_primary_toolbar", "alt_mnemonic": True, "left_tabs": True,
        "attach_active_tab": False, "mirror_doc_tabs": True, "group_toolbar_buttons": False,
        "toolbar_item_spacing": 1, "toolbar_interior_spacing": 2, "spread_progressbar": True,
        "progressbar_thickness": 16, "composite": False, "menu_shadow_depth": 0,
        "tooltip_shadow_depth": 0, "scroll_width": skin.scroll_width,
        "scroll_arrows": False, "scroll_min_extent": 24, "transient_scrollbar": False,
        "slider_width": max(4, 2 * b["slider"].thickness),
        "slider_handle_width": skin.handle_size[1], "slider_handle_length": skin.handle_size[0],
        "center_toolbar_handle": True, "check_size": skin.check_size,
        "textless_progressbar": False, "menubar_mouse_tracking": True, "toolbutton_style": 1,
        "click_behavior": 0, "translucent_windows": False, "blurring": False,
        "popup_blurring": False, "vertical_spin_indicators": False, "spin_button_width": 16,
        "fill_rubberband": False, "merge_menubar_with_toolbar": False, "small_icon_size": 16,
        "large_icon_size": 32, "button_icon_size": 16, "toolbar_icon_size": 22,
        "combo_as_lineedit": False, "animate_states": False, "button_contents_shift": False,
        "combo_menu": True, "hide_combo_checkboxes": True, "combo_focus_rect": False,
        "groupbox_top_label": True, "inline_spin_indicators": True, "joined_inactive_tabs": True,
        "layout_spacing": 6, "layout_margin": 8, "scrollbar_in_view": False,
        # Qt widens the grab area of 1 px splitters itself, and Dolphin cuts the text of its
        # small status bar short when they are wider
        "splitter_width": 1,
        "submenu_overlap": 0, "tooltip_delay": -1, "tree_branch_line": False,
        "no_window_pattern": True, "respect_DE": True, "opaque": "kaffeine,kmplayer,vlc",
        **({"center_scrollbar_indicator": True} if skin.grip and skin.grip_size[0] == skin.grip_size[1] else {}),
        **skin.general,
    }  # fmt: skip
    colours = {
        "window.color": t.bg, "base.color": t.view,
        "alt.base.color": mix(t.view, t.text, 0.045), "button.color": b["button"].fill,
        "light.color": mix(t.button, WHITE, 0.6), "mid.light.color": mix(t.button, WHITE, 0.3),
        "dark.color": mix(t.button, BLACK, 0.5), "mid.color": mix(t.button, BLACK, 0.3),
        "highlight.color": t.highlight,
        "inactive.highlight.color": skin.boxes["item"]["toggled"].fill,
        "tooltip.base.color": tip, "text.color": t.text, "window.text.color": t.text,
        "button.text.color": skin.text["PanelButtonCommand"]["normal"],
        "disabled.text.color": skin.disabled or t.dim, "tooltip.text.color": tip_text,
        "highlight.text.color": t.highlight_text, "link.color": link,
        "link.visited.color": legible(mix(link, t.dim, 0.5), t.bg),
        "progress.indicator.text.color": legible(t.highlight_text, b["bar"].fill),
    }  # fmt: skip
    hacks = {
        "transparent_ktitle_label": True, "transparent_dolphin_view": False,
        "transparent_menutitle": True, "respect_darkness": True, "force_size_grip": False,
        "normal_default_pushbutton": True, "single_top_toolbar": False, "tint_on_mouseover": 0,
        "no_selection_tint": True, "disabled_icon_opacity": 60, "iconless_pushbutton": False,
        "scroll_jump_workaround": True, "centered_forms": False, "kinetic_scrolling": False,
    }  # fmt: skip
    arrow = {"indicator.element": "arrow", "indicator.size": ARROW_SIZE}
    flat_arrow = arrow | {"indicator.element": "flat-arrow"}
    base = {"inherits": "PanelButtonCommand"}
    bare = {"frame": False, "interior": False}
    arrows = bool(skin.scroll_button or skin.scroll_draw)
    scroll = "scrollarrow" if arrows else "arrow"
    pattern = {"interior.x.patternsize": sum(skin.progress_block)} if skin.progress_block else {}
    sections: dict[str, dict[str, object]] = {
        "PanelButtonCommand": {
            **_frame("button", b["button"]), **arrow, "text.shadow": 0, "text.margin": 1,
            "text.iconspacing": 4, **_margins(3, 1), "focusFrame": True, "frame.expansion": 0,
            "min_height": "+0.2font",
        },
        "PanelButtonTool": {**base, **_frame("tbutton", b["tool"]), **flat_arrow, **_margins(2, 1)},
        "ToolbarButton": {**base, **_frame("tbutton", b["tool"]), **flat_arrow, **_margins(2, 1)},
        "ToolbarComboBox": {**base},
        "Dock": {**base, **_frame("dock", b["dock"])},
        "DockTitle": {**base, **bare, "text.bold": False},
        "IndicatorSpinBox": {**base, **_frame("lineedit", b["field"]), "indicator.element": "flat-arrow",
                             "indicator.size": ARROW_SIZE},
        "RadioButton": {**base, "frame": False, "interior.element": "radio"},
        "CheckBox": {**base, "frame": False, "interior.element": "checkbox"},
        "Focus": {**base, "frame": True, "interior": False, "frame.element": "focus",
                  "frame.top": 1, "frame.bottom": 1, "frame.left": 1, "frame.right": 1,
                  "frame.patternsize": EDGE},
        "GenericFrame": {**base, **_frame("common", b["common"], interior=False)},
        "LineEdit": {**base, **_frame("lineedit", b["field"]), **_margins(2, 1)},
        "ToolbarLineEdit": {**base, **_frame("lineedit", b["field"]), **_margins(2, 1)},
        "DropDownButton": {**base, "indicator.element": "droparrow-down" if skin.drop_draw else f"{scroll}-down", "indicator.size":
                           16 if skin.drop_draw else skin.scroll_width if arrows else ARROW_SIZE},
        "IndicatorArrow": {**flat_arrow},
        "ToolboxTab": {**base, **_frame("header", b["header"])},
        "Tab": {**base, **_frame("tab", b["tab"]), **_margins(6, 2), "text.margin.top":
                2 + skin.tab_lift // 2, "indicator.element": "tab", "indicator.size": 10,
                "focusFrame": False},
        "TabFrame": {**base, **_frame("tabframe", b["tabframe"])},
        "TabBarFrame": {**base, **bare, **({"interior": True, "interior.element": "tabbar"} if skin.tab_strip else {})},
        "TreeExpander": {**base, **bare, "indicator.element": "tree",
                         "indicator.size": ARROW_SIZE},
        "HeaderSection": {**base, **_frame("header", b["header"]), **_margins(3, 1),
                          "focusFrame": False},
        "SizeGrip": {**base, **bare, "indicator.element": "resize-grip", "indicator.size": 13},
        "Toolbar": {**base, **_frame("toolbar", b["toolbar"]), "indicator.element": "toolbar",
                    "indicator.size": 5, "text.margin": 0},
        "Slider": {**base, **_frame("slider", b["slider"]), "focusFrame": True},
        "SliderCursor": {**base, "frame": False, "interior.element": "slidercursor"},
        "Progressbar": {**base, **_frame("progress", b["progress"]), "text.margin": 0,
                        "min_height": ""},
        "ProgressbarContents": {**base, **_frame("progress-pattern", b["bar"]), **pattern},
        "ItemView": {**base, **_frame("itemview", b["item"]), **_margins(2, 0), "min_height": 0,
                     "text.margin": True},
        "Splitter": {**base, **_frame("splitter", b["splitter"]), "indicator.element":
                     "splitter-grip", "indicator.size": 16},
        "Scrollbar": {**base, **bare, "indicator.element": scroll, "indicator.size":
                      skin.scroll_width if arrows else ARROW_SIZE},
        "ScrollbarSlider": {**base, **_frame("scrollbarslider", b["thumb"]),
                            "indicator.element": "none", "focusFrame": False,
                            **({"indicator.element": "grip", "indicator.size": skin.grip_size[1]} if skin.grip else {})},
        "ScrollbarGroove": {**base, **_frame("scrollbargroove", b["groove"])},
        "MenuItem": {**base, **_frame("menuitem", b["menuitem"]), **_margins(5, 2),
                     "indicator.element": "flat-arrow", "min_height": 0},
        "MenuBar": {**base, **_frame("menubar", b["menubar"])},
        "MenuBarItem": {**base, **_frame("menubaritem", b["menubaritem"]), **_margins(5, 2),
                        "min_height": 0},
        "TitleBar": {**base, **_frame("titlebar", b["titlebar"]), "indicator.element": "mdi",
                     "indicator.size": 12, "text.margin": 0},
        "ComboBox": {**base, **_margins(3, 1)},
        "Menu": {**base, **_frame("menu", b["menu"]), "text.margin": 0},
        "GroupBox": {**base, **_frame("group", b["group"], interior=False), "text.margin": 0},
        "ToolTip": {**base, **_frame("tooltip", b["tooltip"]), "text.margin": 0},
        "StatusBar": {**base, **bare},
        "Window": {"interior": False},
    }  # fmt: skip
    # sections drawn on the window rather than on a button keep the window's text colour
    on_window = {"RadioButton", "CheckBox", "GenericFrame", "LineEdit", "ToolbarLineEdit", "Dock",
                 "DockTitle", "IndicatorSpinBox", "Tab", "TabFrame", "ItemView", "Menu",
                 "MenuItem", "MenuBar", "MenuBarItem", "GroupBox", "ToolTip", "StatusBar",
                 "Toolbar", "Progressbar", "ToolboxTab", "HeaderSection"}  # fmt: skip
    for name in on_window:
        sections[name] |= {f"text.{s}.color": t.text for s in ("normal", "focus", "press",
                                                               "toggle")}  # fmt: skip
    for name, inks in skin.text.items():
        sections[name] |= {f"text.{s}.color": c for s, c in inks.items()}
    if "HeaderSection" in skin.text:
        sections["ToolboxTab"] |= {
            f"text.{s}.color": c for s, c in skin.text["HeaderSection"].items()
        }
    if t.recipe.relief in HEIGHTS:
        # the other sections inherit from this one, but not the height it has in this theme
        usual = {k: v for k, v in sections["PanelButtonCommand"].items() if k == "min_height" or k.startswith("text.margin.")}
        for name, section in sections.items():
            if "inherits" in section:
                sections[name] = usual | section
    for name, more in skin.sections.items():
        sections[name] |= more
    if editor:
        # The buttons in Kate's status bar are as high as a line and twice the margin of rows. Kvantum takes the frame of
        # buttons from that, 3 pixels at most, and cuts off the text that does not fit. Smooth letters need one more:
        # their accents reach a little above the height that the font states.
        row = sections["ItemView"]
        need = min(int(str(sections["PanelButtonCommand"]["frame.top"])), 3) + (not t.recipe.ui.pixels)
        for side in ("top", "bottom"):
            has = int(str(row[f"text.margin.{side}"]))
            row[f"text.margin.{side}"] = max(has, need - int(str(row[f"frame.{side}"])))
    if settings:
        # a number field is as high as a text field of Qt's
        px = t.recipe.ui.pixels or t.recipe.ui.points * 4 / 3
        for name in ("LineEdit", "ToolbarLineEdit"):
            field = sections[name]
            n, above, below = (int(str(field[k])) for k in ("frame.top", "text.margin.top", "text.margin.bottom"))
            has = 2 * n + above + below - 2  # Kvantum takes a pixel off each margin
            if has + (0 if "min_height" in field else int(px / 5)) < FREE:
                rest = FREE + 2 - 2 * n
                field |= {"min_height": 0, "text.margin.top": rest // 2, "text.margin.bottom": rest - rest // 2}

    def value(v: object) -> str:
        return str(v).lower() if isinstance(v, bool) else str(v)

    parts = {"%General": general, "GeneralColors": colours, "Hacks": hacks, **sections}
    return "\n".join(
        f"[{name}]\n" + "".join(f"{k}={value(v)}\n" for k, v in keys.items() if v != "")
        for name, keys in parts.items()
    )


def build(t: Theme) -> dict[str, str]:
    """File name -> contents."""
    return _files(t, t.asset, skin_for(t))


def build_dolphin(t: Theme) -> dict[str, str]:
    """The same for the variant that only Dolphin uses."""
    return _files(t, t.dolphin, for_dolphin(t, skin_for(t)))


def build_editor(t: Theme) -> dict[str, str]:
    """The same for programs with Kate's editor, whose status bar needs higher rows (``kvconfig``)."""
    return _files(t, t.editor, skin_for(t), editor=True)


def build_settings(t: Theme) -> dict[str, str]:
    """The same for programs made of KDE's own pages, whose number fields have to be higher (``kvconfig``)."""
    return _files(t, t.settings, skin_for(t), settings=True)


def _files(t: Theme, name: str, skin: Skin, editor: bool = False, settings: bool = False) -> dict[str, str]:
    return {f"{name}.svg": svg(t, skin), f"{name}.kvconfig": kvconfig(t, skin, editor, settings)}
