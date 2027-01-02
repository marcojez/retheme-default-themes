"""Every theme: readable colours, and no reference to a shape that is not drawn."""

import configparser
import io
import json
import posixpath
import re
import xml.etree.ElementTree as ET
from functools import cache
from importlib import resources
from pathlib import Path

import pytest
from PIL import Image, ImageFont

from default_themes import make
from default_themes.draw import (
    aurorae, colorscheme, decoration, editors, fontconfig, konsole, kvantum, lock, package, panels, plasmastyle, start,
    wallpaper,
)  # fmt: skip
from default_themes.draw.heights import HEIGHTS, even
from default_themes.draw.skins import for_dolphin, skin_for
from default_themes.draw.titlebars import FAMILIES
from default_themes.colour import contrast, rgb
from default_themes.svg import EDGE
from default_themes.theme import (
    KNOWN, _VGA_COLOURS, _ZX_COLOURS, ansi_colours, terminal_colours, themes,
)  # fmt: skip

THEMES = list(themes().values())
each = pytest.mark.parametrize("t", THEMES, ids=lambda t: t.id)


def hexed(triple: str) -> str:
    return "#" + "".join(f"{int(v):02x}" for v in triple.split(","))


def ids(svg: str) -> set[str]:
    return {e.get("id") for e in ET.fromstring(svg).iter() if e.get("id")}


@each
def test_colour_scheme_is_readable(t):
    for name, group in colorscheme.groups(t).items():
        if not name.startswith("Colors:"):
            continue
        back = hexed(group["BackgroundNormal"])
        for key, value in group.items():
            if key.startswith("Foreground"):
                need = 3.5 if key == "ForegroundInactive" else 4.5
                assert contrast(hexed(value), back) >= need, (name, key)
    wm = colorscheme.groups(t)["WM"]
    for state in ("active", "inactive"):
        pair = hexed(wm[f"{state}Foreground"]), hexed(wm[f"{state}Background"])
        assert contrast(*pair) >= 3, state


@each
def test_widget_text_is_readable(t):
    skin = skin_for(t)
    where = {"PanelButtonCommand": "button", "ItemView": "item", "MenuItem": "menuitem",
             "Tab": "tab", "HeaderSection": "header", "ToolTip": "tooltip"}  # fmt: skip
    state = {"normal": "normal", "focus": "focused", "press": "pressed", "toggle": "toggled"}
    for section, box in where.items():
        for key, ink in skin.text.get(section, {}).items():
            if section == "MenuItem" and key == "normal":
                back = skin.boxes["menu"]["normal"].fill  # an item is drawn only when active
            else:
                back = skin.boxes[box][state[key]].fill
            assert contrast(ink, back) >= 3, (section, key, ink, back)


@each
def test_terminal_is_readable(t):
    back, text = terminal_colours(t)
    # Solarized is made to have little contrast
    assert contrast(text, back) >= (7 if t.recipe.terminal and not t.id.startswith("solarized") else 4.5)
    colours = ansi_colours(t)
    assert len(colours) == 16
    # the machines' own, dark blue included, and those of palettes that people know
    if t.recipe.ansi not in (_VGA_COLOURS, _ZX_COLOURS, *KNOWN):
        for c in colours[1:7] + colours[9:]:
            assert contrast(c, back) >= 4.5, c
    assert konsole.scheme(t).count("Color=") == 30


@pytest.mark.parametrize("t", [t for t in THEMES if t.recipe.relief == "contrast"], ids=lambda t: t.id)
def test_high_contrast(t):
    """Text has 7 to 1, as WCAG's level AAA asks, also where it is disabled; lines around what can be used have 4.5."""
    skin, back = skin_for(t), terminal_colours(t)[0]
    for name, group in colorscheme.groups(t).items():
        if name.startswith("Colors:"):
            for key in ("ForegroundNormal", "ForegroundLink", "ForegroundNegative", "ForegroundNeutral", "ForegroundPositive",
                        "ForegroundInactive", "ForegroundVisited"):
                assert contrast(hexed(group[key]), hexed(group["BackgroundNormal"])) >= 7, (name, key)
    for c in ansi_colours(t)[1:]:
        assert contrast(c, back) >= 7, c
    for name, ink in editors.syntax(t).items():
        assert contrast(ink.colour, t.paper) >= 7, name
    for text, paper in ((t.dim, t.bg), (t.title_text, t.title), (t.caption_text, t.caption), (t.highlight_text, t.highlight)):
        assert contrast(text, paper) >= 7
    for box in ("button", "field", "menu", "tooltip"):
        for state, look in skin.boxes[box].items():
            assert len(look.rings) >= 2 and contrast(look.rings[0][0], look.fill) >= 4.5, (box, state)
            assert contrast(t.text, look.fill) >= 7, (box, state)
    assert t.recipe.ui.points >= 12


@each
def test_kvantum_elements_exist(t):
    files = kvantum.build(t)
    drawn = ids(files[f"{t.asset}.svg"])
    config = files[f"{t.asset}.kvconfig"]
    for key, name in re.findall(r"^(\w+)\.element=(\S+)$", config, re.M):
        if name in ("none", "mdi", "tab", "toolbar", "resize-grip"):
            continue
        found = {i for i in drawn if i == name or i.startswith(f"{name}-")}
        assert found, (key, name)
        if key == "frame" and name != "focus":
            size = re.search(rf"frame\.element={name}\n(?:.*\n)*?frame\.top=(\d+)", config)
            if size and int(size[1]):
                assert f"{name}-normal-topleft" in drawn, name


@each
def test_selected_files_are_readable_in_dolphin(t):
    """It writes their names in the usual text colour, and folders have the highlight's."""
    skin = for_dolphin(t, skin_for(t))
    item = skin.boxes["item"]
    for state in ("pressed", "toggled"):
        back = item[state].fill
        assert contrast(t.text, back) >= 4.5, state
        assert contrast(skin.text["ItemView"][{"pressed": "press"}.get(state, "toggle")],
                        back) >= 3, state  # fmt: skip
        if t.recipe.icons.startswith("breeze"):
            assert contrast(t.highlight, back) >= 1.5, state
        assert contrast(t.view, back) >= 1.15 or item[state].rings, state
    config = kvantum.build_dolphin(t)[f"{t.dolphin}.kvconfig"]
    assert f"text.press.color={skin.text['ItemView']['press']}" in config


def sizes(config: str, section: str) -> dict[str, int]:
    """Frame and margins at the top and at the bottom."""
    keys = dict(line.split("=", 1) for line in config.split(f"[{section}]\n")[1].split("\n[")[0].splitlines())
    return {side: (int(keys[f"frame.{side}"]), int(keys.get(f"text.margin.{side}", 0))) for side in ("top", "bottom")}


@each
def test_kates_status_bar_shows_whole_letters(t):
    """Its buttons are as high as a line and twice the margin of rows; Kvantum takes a button's frame from that."""
    config = kvantum.build_editor(t)[f"{t.editor}.kvconfig"]
    margin = max(map(sum, sizes(config, "ItemView").values()))
    frame = min(max(f for f, _ in sizes(config, "PanelButtonCommand").values()), 3)
    assert margin >= frame + (not t.recipe.ui.pixels)
    used = package.settings(t)["Kvantum/kvantum.kvconfig"]["Applications"]
    assert {"kate", "kwrite"} <= set(used[t.editor].split(","))
    files = make.files(t)
    assert all(f"config/Kvantum/{name}/{name}.kvconfig" in files for name in (t.editor, t.settings))


@each
def test_number_fields_in_the_settings_show_whole_digits(t):
    """KDE's pages keep 12 pixels of the field free, so it needs 10 besides the line: two rows above digits are empty."""
    config, usual = (kvantum.kvconfig(t, skin_for(t), settings=s) for s in (True, False))
    for name in ("LineEdit", "ToolbarLineEdit"):
        around = sum(map(sum, sizes(config, name).values())) - 2  # Kvantum takes a pixel off each margin
        taller = "min_height=0\n" not in config.split(f"[{name}]\n")[1].split("\n[")[0] + "\n"  # by a fifth of the letters
        assert around + taller * int((t.recipe.ui.pixels or t.recipe.ui.points * 4 / 3) / 5) >= kvantum.FREE == 10
    sections = [dict(part.split("]\n", 1) for part in text.split("[")[1:]) for text in (config, usual)]
    assert {k for k in sections[1] if sections[0][k] != sections[1][k]} <= {"LineEdit", "ToolbarLineEdit"}
    used = package.settings(t)["Kvantum/kvantum.kvconfig"]["Applications"]
    assert {"systemsettings", "plasmashell"} <= set(used[t.settings].split(","))


@each
def test_rows_of_lists_are_low_elsewhere(t):
    """As in the originals. What Kate needs stays in Kate."""
    config = kvantum.build(t)[f"{t.asset}.kvconfig"]
    assert all(margin == 0 for _, margin in sizes(config, "ItemView").values())


@each
def test_title_bar_pieces_match_their_sizes(t):
    files = aurorae.build(t)
    drawn = ids(files["decoration.svg"])
    for prefix in ("decoration", "decoration-inactive"):
        for piece in ("top", "bottom", "left", "right", "center", "topleft", "topright",
                      "bottomleft", "bottomright"):  # fmt: skip
            assert f"{prefix}-{piece}" in drawn
    for button in ("close", "minimize", "maximize", "restore"):
        assert {"active-center", "inactive-center", "hover-center", "pressed-center"} <= ids(
            files[f"{button}.svg"]
        )


@each
def test_repeated_pieces_of_the_frame_have_no_seams(t):
    """Aurorae repeats or stretches them: whatever is drawn has to go all the way through."""
    svg = aurorae.build(t)["decoration.svg"]
    for prefix in ("decoration", "decoration-inactive"):
        for piece, axis in (("top", 0), ("bottom", 0), ("left", 1), ("right", 1)):
            for shape in pixels(svg, f"{prefix}-{piece}"):
                assert (shape[axis], shape[axis + 2]) == (0, EDGE), (prefix, piece)


@each
def test_titles_do_not_lie_on_lines(t):
    """Where the bar has a pattern, the decoration that stops it at the title is used. (And for some other bars that
    Aurorae cannot do.)"""
    files, chosen = decoration.build(t), package.settings(t)["kwinrc"]["org.kde.kdecoration2"]
    f = FAMILIES[t.recipe.relief](t)[0]
    lines = f.lines
    assert bool(files) == bool(lines or f.own) == decoration.wanted(t)
    if not files:
        assert chosen["theme"] == f"__aurorae__svg__{t.asset}"
        return
    assert (chosen["library"], chosen["theme"]) == ("org.kde.kwin.aurorae", t.asset)
    assert json.loads(files["metadata.json"])["KPlugin"]["Id"] == t.asset
    look = dict(re.findall(r"property var (\w+): (.+)", files["contents/ui/Look.qml"]))
    code = "".join(files[f"contents/ui/{name}"] for name in decoration.CODE)
    assert set(re.findall(r"theme\.(\w+)", code)) == set(look)
    names = [n for line in re.findall(r" picture: (.+)", code) for n in re.findall(r'"(\w+)"', line)]
    assert {"close", "minimize", "maximize", "restore", "menu"} < set(names)
    for name in set(names) - ({"menu"} if not f.menu else set()):
        assert f"contents/pictures/{name}.svg" in files
    for paper, text in zip(json.loads(look["paper"]), json.loads(look["text"]), strict=True):
        assert contrast(paper, text) >= (4.5 if lines else 3)
    if not lines:
        assert look["lined"] == "false" and "contents/pictures/lines.svg" not in files
        return
    for rows in lines.rows:
        assert len(rows) == int(look["title"])
        wide = max(EDGE, len(rows[0]))  # of the piece that is repeated
        assert all(wide % len(row) == 0 for row in rows)  # or the pieces do not match
    assert "#" in "".join(lines.rows[0]) or {"notches", "line"} & set(look)


@each
def test_title_bars_leave_room_around_the_text(t):
    """The pixel fonts are 14 to 16 pixels high; bars copied from the originals are exempt."""
    f = FAMILIES[t.recipe.relief](t)[0]
    copied = {"win95": 23, "win31": 23, "beos": 23, "mac": 21, "platinum": 22, "next": 23, "tab": 22, "indigo": 32, "presenter": 26, "slab": 20, "ensemble": 21, "veranda": 16}
    small = {"teletext": 24}  # its letters are only 14 pixels high, also in minitel
    assert f.top >= (copied | small).get(t.recipe.relief, 26)


@cache
def bundled() -> dict[tuple[str, bool], bytes]:
    """The fonts in this repository, by family and whether they are bold."""
    data = resources.files("default_themes") / "data"
    found = {}
    for file in (f for folder in data.iterdir() if folder.is_dir() for f in folder.iterdir() if f.name.endswith(".ttf")):
        family, style = ImageFont.truetype(io.BytesIO(file.read_bytes()), 16).getname()
        found[family, "Bold" in style] = file.read_bytes()
    return found


@each
def test_title_bars_do_not_cut_off_letters(t):
    """The tail of a g, and the top of a capital, in the middle of the part for the title."""
    font, frame = t.recipe.title, FAMILIES[t.recipe.relief](t)[0]
    file = bundled().get((font.family, font.weight >= 600)) or bundled().get((font.family, False))
    if not file:
        return  # downloaded with the pack
    scale = (font.pixels or font.points * 96 / 72) / 1000
    letters = ImageFont.truetype(io.BytesIO(file), 1000)
    above, below = letters.getmetrics()
    line = (frame.title - (above + below) * scale) / 2 + above * scale - frame.raised
    assert line + letters.getbbox("gjpqy", anchor="ls")[3] * scale <= frame.title + 0.5
    assert line + letters.getbbox("HTd", anchor="ls")[1] * scale >= -0.5


@each
def test_buttons_are_where_the_originals_had_them(t):
    """As on screenshots of each system: left and right of the title. ``M`` is the window's icon, or its menu's box.
    Those that could not put a window away got a button for that, next to the one for its size."""
    seen = {
        "macintosh": ("X", "IA"), "macos9": ("X", "AI"), "beos": ("X", "IA"), "nextstep": ("I", "AX"), "smalltalk": ("X", "IA"),
        "riscos": ("IX", "A"), "amiga": ("X", "IA"), "atari_st": ("X", "IA"), "win31": ("M", "IA"), "win95": ("M", "IAX"),
        **dict.fromkeys(("apple2_mousedesk", "apple2_mousedesk_amber", "apple2_mousedesk_inv", "apple2_mousedesk_amber_inv"), ("X", "IA")),
        "c64_geos": ("", "IAX"), "pc_geos": ("M", "IA"), "apple2_geos": ("A", "IX"), "winxp": ("M", "IAX"), "winvista": ("M", "IAX"), "win7": ("M", "IAX"), "os2_warp": ("M", "XIA"),
    }  # fmt: skip
    seen |= {name: ("M", "IA") for name in themes() if name.startswith(("cde_", "irix"))}
    if t.id in seen:
        assert t.recipe.buttons == seen[t.id]
    f = FAMILIES[t.recipe.relief](t)[0]
    assert f.menu == (t.id in ("win31", "pc_geos", "wopr_light") or t.id.startswith(("cde_", "irix")))  # these had a box there, and no icon
    assert f.menu or "X" in "".join(t.recipe.buttons)  # two clicks on that box close the window


@each
def test_rows_side_by_side_have_no_gaps(t):
    """On a screen that is scaled by 120 % an edge falls between two pixels. Of two shapes that only touch there, both are
    drawn half, and what is behind them shines through: so one of them has to go on behind the other."""
    pieces = {name: text for name, text in {**aurorae.build(t), **plasmastyle.build(t)}.items() if name.endswith(".svg")}
    for name, text in pieces.items():
        for element in ET.fromstring(text).iter():
            if not re.search(r"(^|-)(top|bottom|left|right|center)$", element.get("id") or ""):
                continue
            shapes = [tuple(float(e.get(k)) for k in ("x", "y", "width", "height")) for e in element
                      if e.tag.endswith("rect") and not e.get("fill-opacity")]  # fmt: skip
            for boxes in (shapes, [(y, x, h, w) for x, y, w, h in shapes]):
                for x, y, w, h in boxes:
                    for x2, y2, w2, _ in boxes:
                        first, last = max(x, x2), min(x + w, x2 + w2)
                        if y + h == y2 and last - first > 2:
                            assert any(a <= first and a + c >= last and b < y2 < b + d for a, b, c, d in boxes), (name, element.get("id"))


@each
def test_windows_stand_out_from_the_desktop(t):
    """By the title bar's colour, or by a line around the window."""
    f = FAMILIES[t.recipe.relief](t)[0]
    side = next(e for e in ET.fromstring(aurorae.build(t)["decoration.svg"]).iter() if e.get("id") == "decoration-left")
    bounds, *shapes = [e for e in side if e.tag.endswith("rect")]
    edge = float(bounds.get("x")) + f.pad
    outer = [e.get("fill") for e in shapes if not e.get("fill-opacity") and e.get("fill")[0] == "#"
             and float(e.get("x")) <= edge < float(e.get("x")) + float(e.get("width"))]  # fmt: skip
    assert max(contrast(c, t.desktop) for c in (t.title, *outer[-1:])) >= 1.45


@pytest.mark.parametrize("t", [t for t in THEMES if FAMILIES[t.recipe.relief](t)[0].middle], ids=lambda t: t.id)
def test_titles_are_in_the_middle_of_the_window(t):
    """Aurorae centres them between the buttons, of which there are more on one side."""
    values = {k: int(v) for k, v in re.findall(r"(\w+)=(-?\d+)\b", aurorae.build(t)[f"{t.asset}rc"])}

    def taken(buttons: str, side: str) -> int:
        wide = [values["ButtonWidthMenu" if b == "M" else "ButtonWidth"] for b in buttons]
        return sum(wide) + values["ButtonSpacing"] * (len(wide) - 1) + values[f"TitleBorder{side}"]

    assert taken(t.recipe.buttons[0], "Left") == taken(t.recipe.buttons[1], "Right")


@each
def test_kwin_leaves_the_frame_as_wide_as_it_is_drawn(t):
    """It makes the borders of Aurorae's pictures 4 to 6 pixels wide, or 0 without borders; what it added would be a strip
    in the colour of windows beside the tool bar. Our own title bars say themselves how wide they are."""
    f, size = FAMILIES[t.recipe.relief](t)[0], package.settings(t)["kwinrc"]["org.kde.kdecoration2"]["BorderSize"]
    if decoration.wanted(t):
        assert size == "Normal"
        return
    values = dict(re.findall(r"(\w+)=(-?\d+)", aurorae.build(t)[f"{t.asset}rc"]))
    for side, whole in (("Left", f.side), ("Right", f.side), ("Bottom", f.bottom)):
        inside, around = int(values[f"Border{side}"]), int(values[f"Padding{side}"])
        assert inside in range(4, 7) if size == "Normal" else (size, inside) == ("None", 0)
        assert inside + around == whole + f.pad


@each
def test_shaded_title_bars_have_our_own_decoration(t):
    """KWin's shows a maximised window's bar in the colour of the first row."""
    f = FAMILIES[t.recipe.relief](t)[0]
    if f.rows and not (f.own or f.lines):
        for rows in f.rows:
            assert rows.count(rows[0]) >= 0.8 * len(rows)


@each
def test_icons_in_task_bars_have_room(t):
    """Plasma takes the largest that fits between the margins of a button. Bars of the same height have icons of the same size,
    however thick their edges are; there are at least three pixels between an icon and the edge of the bar, or two in low ones."""
    usual = len(skin_for(t).panel["panel"].rings) + 3
    for bar in panels.bars(t):
        if bar.edge in ("top", "bottom") and "tasks" in bar.widgets.split():
            free = bar.size - 2 * panels.beside_icons(bar.size, usual)
            icon = max(size for size in (16, 22, 32, 48) if size <= free)
            assert icon == (22 if bar.size < 40 else 32 if bar.size < 56 else 48), (bar.size, icon)
            assert bar.size - icon >= (4 if bar.size < 34 else 6), (bar.size, icon)


@each
def test_maximized_windows_keep_their_title_bars(t):
    """Few of the originals did without, and the menus of these themes are often in there."""
    assert package.settings(t)["kwinrc"]["Windows"]["BorderlessMaximizedWindows"] == "false"


@each
def test_the_logout_screen_is_readable(t):
    """It is almost black in every theme, and takes its text from the colours for that."""
    group = colorscheme.groups(t)["Colors:Complementary"]
    assert contrast(hexed(group["ForegroundNormal"]), "#262626") >= 7


@each
def test_terminal_letters_go_with_the_others(t):
    def size(font):
        return font.pixels or font.points * 96 / 72

    # dots next to outlines have only one size: test_terminal_letters_are_as_high_as_the_others compares what one sees
    most = 4 / 3 if t.recipe.mono.pixels and not t.recipe.ui.pixels else 1.2
    assert size(t.recipe.mono) / size(t.recipe.ui) <= most


@each
def test_vs_code_has_letters_for_reading(t):
    """Its own size is 14. The terminal below its documents has the same as those."""
    size = json.loads(editors.code(t)["editor.fontSize"])
    assert size >= (15 if not t.recipe.mono.pixels else 14)
    assert json.loads(editors.code(t)["terminal.integrated.fontSize"]) == size


@each
def test_titles_are_as_large_as_other_text(t):
    def size(font):
        return font.pixels or font.points * 96 / 72

    # Windows XP has letters of 8 pixels in menus and of 10 in titles
    most = 1.25 if t.recipe.relief == "luna" else 1.1
    assert 0.9 <= size(t.recipe.title) / size(t.recipe.ui) <= most


#: here the chosen tab is lit up like a chosen row, as in the originals or for want of other colours
LIT_TABS = {"lcars", "screen", "cga", "dos", "workbench", "presenter", "star"}


@pytest.mark.parametrize("t", [t for t in THEMES if t.recipe.relief not in LIT_TABS], ids=lambda t: t.id)
def test_the_chosen_tab_belongs_to_its_page(t):
    """It has the page's colour. Those behind it may have another, but not the other way round."""
    skin = skin_for(t)
    tab, page = skin.boxes["tab"], skin.boxes["tabframe"]["normal"].fill
    assert tab["toggled"].fill == page
    if skin.tab_strip:
        assert tab["normal"].fill == skin.tab_strip and contrast(skin.tab_strip, page) >= 1.04
        assert contrast(skin.text["Tab"]["normal"], skin.tab_strip) >= 4.5


def test_xp_has_the_proportions_of_the_original():
    """All its parts are a fifth larger than in the original, so that they still suit each other, and the text, which is wider."""
    t = next(t for t in THEMES if t.id == "winxp")
    f, skin, h = FAMILIES["luna"](t)[0], skin_for(t), HEIGHTS["luna"]
    for ours, original in (
        (f.top, 29), (f.button[0], 21), (skin.scroll_width, 17), (skin.check_size, 13), (skin.handle_size[0], 11),
        (skin.handle_size[1], 21), (h.button, 21), (h.drop, 21), (h.field, 21), (h.tab, 21), (h.menus, 22), (h.head, 21),
    ):  # fmt: skip
        assert abs(ours - original * 1.2) < 0.7, (ours, original)
    assert 1.05 < t.recipe.ui.points * 96 / 72 / 11 <= 1.2  # Tahoma, 8 points


@pytest.mark.parametrize("t", [t for t in THEMES if t.recipe.relief in HEIGHTS], ids=lambda t: t.id)
def test_widgets_are_as_high_as_in_the_original(t):
    """A widget is as high as a line of text, its frame and its margins. Kvantum takes a pixel off each margin of buttons
    and fields. ``tools/sizes.py --check`` asks Qt itself."""
    h, config = HEIGHTS[t.recipe.relief], configparser.RawConfigParser(strict=False, interpolation=None)
    config.optionxform = str
    config.read_string(kvantum.build(t)[f"{t.asset}.kvconfig"])

    def height(name: str, less: int = 0, line: int = even(h.line)) -> int:
        s = config[name]
        assert s["min_height"] == "0"
        margins = [max(int(s[f"text.margin.{side}"]) - less, 0) for side in ("top", "bottom")]
        return line + sum(margins) + int(s["frame.top"]) + int(s["frame.bottom"])

    bar = 2 * int(config["MenuBar"]["frame.top"])
    assert height("PanelButtonCommand", 1) == h.button
    assert height("ComboBox", 1) == h.drop
    assert {height(name, 1) for name in ("LineEdit", "ToolbarLineEdit", "IndicatorSpinBox")} == {h.field}
    assert height("HeaderSection") == h.head
    assert height("MenuBarItem") + bar == h.menus
    assert height("MenuItem") <= round(h.line) + 8  # the least that Kvantum allows
    assert height("Tab", line=max(even(h.line), 16)) == h.tab
    tab = skin_for(t).boxes["tab"]["toggled"]
    assert int(config["Tab"]["frame.top"]) >= len(tab.rings) * (1 + tab.high) + 2  # else its focus frame is on its lines
    for box, section in (("button", "PanelButtonCommand"), ("field", "LineEdit"), ("header", "HeaderSection"), ("tab", "Tab")):
        # else Kvantum stretches the lines of a frame
        assert {b.thickness for b in skin_for(t).boxes[box].values()} == {int(config[section]["frame.top"])}, box


#: pixels in screenshots of the originals: the scroll bar with its lines, and the slider in it
SCROLL_BARS = {
    "win31": (17, 17), "aero": (17, 15), "presenter": (14, 12), "beos": (15, 15), "mac": (16, 16), "platinum": (16, 16), "next": (19, 16),
    "slab": (20, 14), "motif": (13, 11), "indigo": (18, 18), "ensemble": (14, 12),
}  # fmt: skip


@pytest.mark.parametrize("t", [t for t in THEMES if t.recipe.relief in SCROLL_BARS], ids=lambda t: t.id)
def test_scroll_bars_are_as_wide_as_in_the_original(t):
    skin = skin_for(t)
    for box in skin.boxes["thumb"].values():
        assert (skin.scroll_width, skin.scroll_width - 2 * box.inset - sum(box.aside)) == SCROLL_BARS[t.recipe.relief]


@pytest.mark.parametrize("t", [t for t in THEMES if t.recipe.relief in HEIGHTS], ids=lambda t: t.id)
def test_a_slider_does_not_stick_out_of_its_slot(t):
    """One with a line around it is as wide as the slot with its lines, or lies inside and leaves the slot's free."""
    skin = skin_for(t)
    groove = skin.boxes["groove"]["normal"]
    for box in skin.boxes["thumb"].values():
        room = min(box.aside) + box.inset
        if room:
            assert len(groove.rings) <= room
        elif box.rings and box.rings[0][0] == box.rings[0][1]:
            assert box.rings[0][0] in (groove.fill, *(groove.rings[0] if groove.rings else ()))


@pytest.mark.parametrize("t", [t for t in THEMES if t.recipe.relief in HEIGHTS], ids=lambda t: t.id)
def test_lists_do_not_show_the_slot_of_a_scroll_bar(t):
    """A narrow scroll bar's arrow, or one with the slot around it, is not the one of drop-down lists."""
    skin = skin_for(t)
    files = kvantum.build(t)
    found = re.search(r"\[DropDownButton\][^\[]*?indicator\.element=([\w-]+)", files[f"{t.asset}.kvconfig"])[1]
    picture = re.search(rf'<g id="{found}-normal">.*?</g>', files[f"{t.asset}.svg"], re.S)[0]
    if found.startswith("scroll"):
        assert skin.scroll_width >= 15
        if sum(skin.boxes["thumb"]["normal"].aside):
            assert skin.boxes["groove"]["normal"].fill not in picture


@pytest.mark.parametrize("t", [t for t in THEMES if skin_for(t).grip], ids=lambda t: t.id)
def test_the_mark_on_a_slider_keeps_its_shape(t):
    """Kvantum makes it as wide as the slider inside its frame, unless it is a square and told not to."""
    skin = skin_for(t)
    wide, high = skin.grip_size
    inside = skin.scroll_width - 2 * skin.boxes["thumb"]["normal"].thickness
    config = kvantum.build(t)[f"{t.asset}.kvconfig"]
    assert ("center_scrollbar_indicator=true" in config) == (wide == high)
    assert inside >= wide if wide == high else inside == wide


@pytest.mark.parametrize("t", [t for t in THEMES if t.recipe.relief == "flat"], ids=lambda t: t.id)
def test_shadows_follow_round_corners(t):
    """Each corner fades in a circle, and nothing is left out between it and the window."""
    corners = re.findall(r"<radialGradient[^>]*>(.*?)</radialGradient>", aurorae.build(t)["decoration.svg"], re.S)
    assert len(corners) >= 8  # four around the active window and four around the others
    for stops in corners:
        shades = [float(v) for v in re.findall(r'stop-opacity="([\d.]+)"', stops)]
        assert shades[0] == max(shades) > 0 == shades[-1]


@each
def test_plasma_style(t):
    files = plasmastyle.build(t)
    for name, text in files.items():
        if name.endswith(".svg"):
            drawn = ids(text)
            assert any(i == "center" or i.endswith("-center") for i in drawn), name


@each
def test_frames_lie_on_the_edge_of_what_they_go_around(t):
    """Plasma lays these frames as far outside of a field or button as their margins say."""
    files = plasmastyle.build(t)
    for name, inside, around in (("lineedit", "base", ("hover", "focus", "focusframe")),
                                 ("button", "normal", ("hover", "focus", "toolbutton-focus", "shadow"))):  # fmt: skip
        found = {e.get("id"): e for e in ET.fromstring(files[f"widgets/{name}.svg"]).iter() if e.get("id")}

        def margin(state: str, found=found) -> float:
            return float(next(iter(found[f"{state}-hint-left-margin"])).get("width"))

        assert margin(inside) >= 4
        assert all(margin(state) < 0.01 for state in around)


def test_start_screens():
    folder = resources.files("default_themes").joinpath("data/splash")
    assert {f.name for f in folder.iterdir()} == {f"{name}.qml" for name in package.SPLASHES}
    for name in package.SPLASHES:
        t = themes()[name]
        code = package.build(t)["contents/splash/Splash.qml"]
        assert set(re.findall(r'font.family: "([^"]+)"', code)) <= set(t.families)
        assert package.settings(t)["ksplashrc"]["KSplash"]["Theme"] == t.package


@each
def test_the_lock_screen_can_be_read(t):
    """Plasma writes on the picture itself, in light letters, and blurs and dims it once somebody types."""
    veil, ink = colorscheme.veiled(t)
    assert max(rgb(veil)) <= 127  # or it makes the picture brighter instead
    if t.id in wallpaper.FINISHED and t.id not in wallpaper.LOCKED:
        pytest.fail("a finished picture needs a look, and one for the lock screen in LOCKED")
    picture = (wallpaper.LOCKED.get(t.id) or wallpaper.DRAWN.get(t.id, wallpaper._plain))(t)
    assert lock.legibility(picture, ink, veil) >= lock.LEAST
    image = package.settings(t)["kscreenlockerrc"]["Greeter][Wallpaper][org.kde.image][General"]["Image"]
    assert image.endswith(f"/{t.asset}/{wallpaper.lock_file(t)}")


@pytest.mark.parametrize(("idle", "veil", "typing"), [
    ("255,255,255", "#575757", "161,161,161"), ("94,129,172", "#4e4f52", "62,91,127"), ("229,233,240", "#4e4f52", "145,148,154"),
    ("192,192,192", "#000080", "255,255,255"), ("91,149,46", "#00399b", "134,245,46"),
])  # fmt: skip
def test_what_plasma_does_to_the_lock_screen(idle, veil, typing):
    """Measured in photos of Plasma 6.7's lock screen, before and after a key was pressed."""
    found = lock.typing(tuple(int(v) / 255 for v in idle.split(",")), veil)
    assert all(abs(v * 255 - int(w)) <= 2 for v, w in zip(found, typing.split(","), strict=True))


@pytest.mark.parametrize("name", ["wopr", "wopr_light", "teletext", "minitel", "msdos"])
def test_the_clock_of_the_lock_screen_has_room(name):
    """Plasma puts it and the date into the upper 28 % of the screen, whatever its size: nothing else may be there."""
    picture = wallpaper.LOCKED[name](themes()[name]).convert("L").crop((1250, 170, 2590, 590))
    low, high = picture.getextrema()
    assert high - low < 60


@each
def test_tooltips_in_popups(t):
    """Plasma has other files for those. Without them it uses Breeze's, in colours that do not go with the text."""
    files = plasmastyle.build(t)
    own, solid = (ids(files[f"{folder}widgets/tooltip.svg"]) for folder in ("", "solid/"))
    assert solid == own | {"shadow-center"}  # or it draws the frame twice
    assert files["solid/widgets/panel-background.svg"] == files["widgets/panel-background.svg"]


@each
def test_tooltips_of_the_panel(t):
    """Their text has the colour of the text in windows, not that for tooltips."""
    colours = plasmastyle.build(t)["colors"]
    ink = hexed(re.search(r"\[Colors:Window\].*?ForegroundNormal=([\d,]+)", colours, re.S)[1])
    for name, text in (("widgets/tooltip.svg", ink), ("solid/widgets/tooltip.svg", hexed(re.search(
            r"\[Colors:Tooltip\].*?ForegroundNormal=([\d,]+)", colours, re.S)[1]))):  # fmt: skip
        centre = next(e for e in ET.fromstring(plasmastyle.build(t)[name]).iter() if e.get("id") == "center")
        paper = [e.get("fill") for e in centre if e.get("fill", "").startswith("#") and e.get("fill-opacity") != "0"][-1]
        assert contrast(paper, text) >= 4.5, name


def pixels(svg: str, name: str) -> list[tuple[float, float, float, float]]:
    """The visible rectangles of an element, relative to its corner."""
    element = next(e for e in ET.fromstring(svg).iter() if e.get("id") == name)
    boxes = [[float(r.get(k)) for k in ("x", "y", "width", "height")] for r in element
             if r.tag.endswith("rect")]  # fmt: skip
    (x0, y0, *_), *shapes = boxes
    return [(x - x0, y - y0, w, h) for x, y, w, h in shapes]


def whole(svg: str, name: str) -> list[tuple[float, float, float, float]]:
    """The box that gives an element its size."""
    element = next(e for e in ET.fromstring(svg).iter() if e.get("id") == name)
    return [tuple(float(r.get(k)) for k in ("x", "y", "width", "height")) for r in element if r.tag.endswith("rect")][:1]


@each
def test_task_buttons_stay_off_the_panels_border(t):
    files = plasmastyle.build(t)
    border = len(skin_for(t).panel["panel"].rings)
    for state in plasmastyle.TASKS:
        for side, axis in (("top", 1), ("left", 0)):
            drawn = pixels(files["widgets/tasks.svg"], f"{state}-{side}")
            assert (drawn or skin_for(t).running) and min((r[axis] for r in drawn), default=99) > border, (state, side)


@each
def test_global_theme_and_settings_agree(t):
    settings = package.settings(t)
    for file, groups in package.defaults(t).items():
        assert settings[f"kdedefaults/{file}"] == groups
        if file == "dolphinrc":  # a size somebody chose in Dolphin is theirs
            assert file not in settings
            continue
        for group, keys in groups.items():
            for key, value in keys.items():
                assert settings[file][group][key] == value


@each
def test_lists_have_small_icons_and_folders_a_size_that_is_drawn(t):
    """Pictures made of pixels have no size in between, unless they are drawn or made larger for it."""
    views = package.dolphin(t)
    icons = views["IconsMode"]
    late = {t.id, t.recipe.relief} & {*package.MODERN, "luna", "winvista", "win7"}
    for name in ("CompactMode", "DetailsMode"):  # by itself, Dolphin has 48 there
        assert set(views[name].values()) == {"22" if late else "16"}
    size = int(icons["PreviewSize"])
    assert icons["IconSize"] == icons["PreviewSize"] and size in (32, 48, 64)
    if {t.id, t.recipe.relief} & {*package.MODERN}:
        assert size == 64


#: the height of a folder, or of the icon of a program if there was none, and of a capital in screenshots of the originals
ORIGINALS = {"pc_geos": (30, 7), "apple2_geos": (42, 13), "apple2_mousedesk": (22, 12), "win31": (30, 9), "win95": (27, 9), "macos9": (31, 8),
             "macintosh": (24, 7), "os2_warp": (30, 9), "riscos": (24, 9), "cde_solaris": (24, 9), "irix": (40, 9), "nextstep": (46, 9), "veranda": (27, 9)}  # fmt: skip


@pytest.mark.parametrize("name", ORIGINALS)
def test_folders_are_as_large_for_the_letters_as_in_the_original(name):
    """Not the size that Dolphin is told: what there is of it."""
    from default_themes.icons import Link
    from default_themes.icons.sets import SETS

    t = themes()[name]
    files, path = SETS[t.recipe.icons](), f"{package.dolphin(t)['IconsMode']['IconSize']}/places/folder.svg"
    while isinstance(files[path], Link):
        path = posixpath.normpath(posixpath.join(posixpath.dirname(path), files[path]))
    rows = {int(y) for y in re.findall(r"M\d+ (\d+)h", files[path].decode())}
    high, letter = ORIGINALS[name]
    assert 0.8 <= (max(rows) + 1 - min(rows)) / capital(t.recipe.ui) / (high / letter) <= 1.1


def test_the_frame_of_pc_geos_is_as_wide_as_the_original():
    """A white line, four grey ones and a dark one, in a screenshot of GeoWorks 1.2."""
    frame = FAMILIES["ensemble"](themes()["pc_geos"])[0]
    assert (frame.side, frame.bottom) == (6, 6)


@each
def test_panels_cast_a_shadow_if_windows_do(t):
    """All nine pieces and the four margins, or none: with some of them missing, Plasma draws none or a torn one."""
    from default_themes.draw import plasmastyle

    wanted = {f"shadow-{side}" for side in ("top", "bottom", "left", "right", "topleft", "topright", "bottomleft", "bottomright", "center")}
    wanted |= {f"shadow-hint-{side}-margin" for side in ("top", "bottom", "left", "right")}
    files = plasmastyle.build(t)
    for name in ("widgets/panel-background.svg", "dialogs/background.svg"):
        found = {i for i in re.findall(r'id="([^"]+)"', files[name].decode() if isinstance(files[name], bytes) else files[name]) if "shadow" in i}
        assert found == (wanted if t.recipe.relief in plasmastyle.SHADOWS else set()), name


@each
def test_known_palettes_have_titles_on_the_surface_of_the_tool_bar(t):
    if t.recipe.relief == "flat":
        assert t.title == t.caption == t.bar == skin_for(t).boxes["toolbar"]["normal"].fill
        assert set(FAMILIES["flat"](t)[0].rows[0]) == {t.bar}


@pytest.mark.parametrize("name", ["veranda", "veranda_dark"])
def test_veranda_has_the_sizes_of_the_original(name):
    """Its letters and icons are the original's, dot for dot, so all else is, too: a menu bar of 26 and a title bar of 22 pixels
    looked heavy around them. Measured in screenshots of 1.1.1."""
    from default_themes.draw import panels

    t = themes()[name]
    frame, top, dock = FAMILIES["veranda"](t)[0], *panels.LAYOUTS["veranda"]
    assert (frame.top, frame.button[0], top.size, skin_for(t).check_size, skin_for(t).scroll_width) == (16, 15, 16, 11, 16)
    assert dock.size == 48 + plasmastyle.DEEP  # the card, and its shadow
    places = package.dolphin(t)
    assert (places["IconsMode"]["IconSize"], places["DetailsMode"]["IconSize"], places["PlacesPanel"]["IconSize"]) == ("32", "16", "16")
    clock = next(g for g in panels.settings(t)[panels.APPLETS].values() if "autoFontAndSize" in g)
    assert clock["dateDisplayFormat"] == "BesideTime"  # or it has 0.71 of the bar, and letters of 11 pixels
    menus = plasmastyle.build(t)["widgets/menubaritem.svg"]  # they were left out: Plasma's own margins leave them 8 pixels
    margins = sum(whole(menus, f"normal-hint-{side}-margin")[0][3] for side in ("top", "bottom"))
    assert margins + t.recipe.ui.pixels <= top.size + 0.01


@pytest.mark.parametrize("name", ["veranda", "veranda_dark"])
def test_the_dock_of_veranda_is_a_card_with_dots_under_what_runs(name):
    """In screenshots of 1.1.1 it has a shadow in the light and none in the dark."""
    from default_themes.draw import panels

    t, files = themes()[name], plasmastyle.build(themes()[name])
    top, dock = panels.LAYOUTS["veranda"]
    assert (top.edge, dock.edge, dock.afloat) == ("top", "bottom", True)
    panel = files["widgets/panel-background.svg"]
    assert {f"south-{side}" for side in ("top", "bottom", "left", "right", "center", "topleft", "bottomright")} <= set(re.findall(r'id="([^"]+)"', panel))
    dots = [r for r in pixels(panel, "south-bottomright") if r[2:] == (1, 1)]
    assert (len(dots) > 4) == (not t.dark)
    wide = dock.size + 8  # Plasma: as wide as the panel is high, and the margins
    for state in ("normal", "focus", "minimized", "attention", "hover"):
        left, right = (next(float(w) for x, y, w, h in whole(files["widgets/tasks.svg"], f"{state}-{side}")) for side in ("bottomleft", "bottomright"))
        feet = [r for r in pixels(files["widgets/tasks.svg"], f"{state}-bottom") if r[3] == 3]
        assert bool(feet) == (state != "hover") and wide - left - right == 2, state  # and one more in each corner


def test_nextstep_has_files_on_grey_and_documents_on_white():
    """As in its File Viewer: only text is on white, and what is chosen."""
    t = themes()["nextstep"]
    assert t.view == t.bg == "#aaaaaa" and t.paper == t.frame == "#ffffff"
    item = skin_for(t).boxes["item"]
    assert item["normal"].fill == t.view and item["pressed"].fill == "#ffffff"


#: How much of a font's size a capital has, for those that are not in this repository
CAPITALS = {"DejaVu Sans": 0.729, "DejaVu Sans Condensed": 0.729, "DejaVu Sans Mono": 0.729, "IBM Plex Sans": 0.698, "IBM Plex Sans Condensed": 0.698,             "IBM Plex Serif": 0.698, "Kode Mono": 0.7, "Archivo Narrow": 0.686, "IBM Plex Mono": 0.698,
            "Atkinson Hyperlegible Next": 0.668, "Atkinson Hyperlegible Mono": 0.668, "Retheme 3270": 0.594}  # fmt: skip


def capital(font) -> float:
    """The height of an H in pixels."""
    size = font.pixels or font.points * 96 / 72
    if font.family in CAPITALS:
        return CAPITALS[font.family] * size
    data = resources.files("default_themes") / "data"
    for file in (f for folder in data.iterdir() if folder.is_dir() for f in folder.iterdir() if f.name.endswith(".ttf")):
        found = ImageFont.truetype(io.BytesIO(file.read_bytes()), 1000)
        if found.getname()[0] == font.family:
            return -found.getbbox("H", anchor="ls")[1] * size / 1000
    raise LookupError(font.family)


def test_terminal_letters_are_as_high_as_the_others():
    for t in themes().values():
        # zx81, teletext, minitel and veranda: the characters of the original, at the size of its grid; lcars: only the narrow capitals are high
        if t.id not in ("zx81", "teletext", "minitel", "lcars", "veranda", "veranda_dark"):
            mono, ui = capital(t.recipe.mono), capital(t.recipe.ui)
            if t.recipe.mono.pixels and not t.recipe.ui.pixels:
                ui = round(ui)  # hinting makes them whole pixels high, like the dots
            most = 1.15 if t.recipe.relief == "flat" else 1.125  # Iosevka is as narrow as at a point less, so it does not look larger
            assert 0.95 <= mono / ui <= most, (t.id, mono, ui)


def test_the_wallpaper_of_windows_vista_has_the_originals_colours():
    """Measured in it: dark teal above, green at the left, yellow in the corner below that, cyan in the other one."""
    small = wallpaper.DRAWN["winvista"](themes()["winvista"]).resize((12, 8), Image.Resampling.BOX)
    for (x, y), colour in {(6, 0): "#047a83", (9, 0): "#05535a", (0, 1): "#27843d", (0, 7): "#e8d62f", (1, 6): "#d4d02f", (11, 7): "#56e6fa", (11, 4): "#3299b9"}.items():
        assert all(abs(a - b) <= 48 for a, b in zip(small.getpixel((x, y)), rgb(colour), strict=True)), (x, y, small.getpixel((x, y)), colour)


def test_windows_vista_and_7_have_the_size_of_segoe():
    """A sentence as wide as in screenshots, where it has 224 pixels."""
    font = ImageFont.truetype(io.BytesIO((resources.files("default_themes") / "data/fonts/Retheme-Sans.ttf").read_bytes()), 1000)
    wide = font.getlength("Make text and other items larger or smaller") / 1000
    for name in ("winvista", "win7"):
        assert abs(wide * themes()[name].recipe.ui.points * 96 / 72 - 224) < 8


def test_irix_has_the_colours_of_its_screenshots():
    t = themes()["irix"]
    assert (t.desktop, t.bg, t.title, t.view, t.frame) == ("#4c719e", "#c1c1c1", "#a59f80", "#729c9c", "#b98e8e")
    assert t.paper == "#ffffe7"  # what documents are on
    assert t.recipe.terminal == ("#000070", "#e6e6e6") and t.recipe.mono.family == "Retheme Screen 3"
    fonts = package.settings(t)["kdeglobals"]["General"]
    assert "Slanted" in fonts["menuFont"] and "Slanted" not in fonts["font"]


def test_irix_has_the_colours_of_its_other_schemes():
    """Windows, title, files, and white letters in all but the first."""
    for name, *colours in (
        ("lavender", "#95a5bd", "#b0bad7", "#86b0c9", "#000000"), ("teal", "#396375", "#0f7698", "#344e86", "#ffffff"),
        ("green", "#5f7a80", "#44848c", "#636386", "#ffffff"), ("plum", "#8c697e", "#925279", "#637586", "#ffffff"),
    ):  # fmt: skip
        t = themes()[f"irix_{name}"]
        assert [t.bg, t.title, t.view, t.text] == colours, name
        assert ansi_colours(t) == ansi_colours(themes()["irix"])  # the terminal is the same in all of them


@pytest.mark.parametrize("t", [t for t in THEMES if t.recipe.relief == "flat"], ids=lambda t: t.id)
def test_modern_themes_have_lists_like_windows(t):
    """Dolphin's line at the bottom has the colour of windows, and is seen on another one as a box."""
    assert contrast(t.view, t.bg) < 1.06


def test_pixel_fonts_have_a_rule():
    """Without one, they are smoothed like all others: a grey row above or below the letters."""
    known = fontconfig.PIXEL_FONTS
    for t in themes().values():
        for font in (t.recipe.ui, t.recipe.title, t.recipe.mono, t.recipe.menu):
            assert not font or not font.pixels or known.get(font.family) == font.pixels, (t.id, font)


def test_the_readme_counts_the_themes():
    """So does the description of the repository on GitHub, which no test sees."""
    readme = (Path(__file__).parents[1] / "README.md").read_text(encoding="utf-8")
    assert set(re.findall(r"(\d+) looks|See all (\d+)", readme)) == {(str(len(themes())), ""), ("", str(len(themes())))}


def test_the_gallery_has_the_categories_of_the_readme():
    """Each theme once, with its picture, under the same heading."""
    top = Path(__file__).parents[1]
    readme, gallery = ((top / f).read_text(encoding="utf-8") for f in ("README.md", "docs/gallery.md"))
    sections = {title: re.findall(r'<td width="33%"><img src="[^"]*previews/(\w+)\.png" alt="[^"]+"><br><code>(\w+)</code></td>', text)
                for title, text in re.findall(r"^## (.+)\n((?:(?!## ).*\n?)*)", gallery, re.M)}  # fmt: skip
    rows_of_cells = re.findall(r"<tr>\n(.*?)</tr>", gallery, re.S)
    assert "|---" not in gallery and all(row.count('<td width="33%">') == row.count("<td") == 3 for row in rows_of_cells)  # or the pictures differ in size
    assert all(picture == name for pairs in sections.values() for picture, name in pairs)
    rows = {title: re.findall(r"`(\w+)`", names) for title, names in re.findall(r"^\| ([^|]+) \| ([^|]+) \|$", readme, re.M)
            if title in sections}  # fmt: skip
    assert {title: [name for _, name in pairs] for title, pairs in sections.items()} == rows
    assert sorted(name for names in rows.values() for name in names) == sorted(t.id for t in themes().values())


def test_titles_have_no_icon_on_a_bright_bar():
    """The icons are drawn for dark windows there. Those of the DOS programs have a black ground of their own."""
    for t in themes().values():
        box = FAMILIES[t.recipe.relief](t)[0].menu  # a box with a mark instead
        if t.dark and contrast(t.title, "#000000") > 4.5 and t.recipe.relief != "dos" and not box:
            assert "M" not in "".join(t.recipe.buttons), t.id


def test_risc_os_has_its_sixteen_colours():
    t = themes()["riscos"]
    assert (t.bg, t.paper, t.title, t.desktop, t.frame) == ("#d0d0d0", "#f0f0f0", "#e0e0b0", "#909090", "#f0f0f0")
    assert t.recipe.ui.family == t.recipe.mono.family == "Retheme Vdu 3"
    assert "transparent" in decoration.build(t)["contents/ui/main.qml"]  # the title is on the marble itself


def test_os2_has_the_colours_of_its_screenshots():
    t = themes()["os2_warp"]
    assert (t.desktop, t.bg, t.title, t.view, t.caption) == ("#0000a0", "#cccccc", "#2800aa", "#ffffff", "#808080")
    boxes = skin_for(t).boxes
    assert boxes["menuitem"]["normal"].fill == "#0000aa" and boxes["tab"]["toggled"].fill == "#55deff"


def test_bars_at_the_side_have_letters_of_the_usual_size():
    """Both the clock and the picture on the menu's button grow with the bar unless told not to."""
    for name in ("irix", "beos"):
        t = themes()[name]
        clocks = [g for path, g in panels.settings(t)[panels.APPLETS].items() if "autoFontAndSize" in g]
        assert clocks and all(g["autoFontAndSize"] == "false" for g in clocks)
        assert f'viewBox="0 0 {panels.inside(panels.bars(t)[0].size)} ' in panels.build(t)[start.FILE]


def test_the_star_has_its_titles_in_boxes():
    """Lower than the bar, so that the dots show above and below."""
    t = themes()["xerox_star"]
    files = decoration.build(t)
    main = next(text for name, text in files.items() if name.endswith("main.qml"))
    main = main.decode() if isinstance(main, bytes) else main
    assert "radius: 3" in main and "height: bar.height - 6" in main
    assert t.recipe.title.pixels == t.recipe.ui.pixels == 16


@each
def test_pixel_fonts_are_not_smoothed_in_colour(t):
    """Whatever fontconfig says: System Settings' own rules do that to every font."""
    for font in (t.recipe.ui, t.recipe.title, t.recipe.mono):
        strategy = int(font.kde().rsplit(",", 1)[1])
        assert bool(strategy & 0x800) == bool(font.pixels), font.family
    if t.recipe.mono.pixels:
        assert "AntiAliasFonts=false" in konsole.profile(t)


def test_all_themes_have_the_same_parts():
    """So nothing of one theme is left when another is loaded."""
    first = make.manifest(THEMES[0]).parts
    assert not {"look.pointer.size", "look.gtk", "desktop", "widgets", "launchers.taskbar"} & set(first)
    assert {"panels", "menubar", "look.lockscreen", "look.switcher"} <= set(first)
    for t in THEMES[1:]:
        assert list(make.manifest(t).parts) == list(first), t.id
