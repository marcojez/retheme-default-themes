"""Title bars that Aurorae cannot do: a KWin decoration in QML.

It shows the pictures of the theme's Aurorae theme, and adds what Aurorae has no notion of: a pattern at full
strength that stops at the title, a tab as wide as the title, a box for the window's menu instead of its icon, and
the icon in the middle of the bar where the buttons are not. It also measures the title in the title's own font. The
QML is the same for all (``data/decoration``); ``Look.qml`` has the theme's sizes and colours.
"""

from __future__ import annotations

import json
from importlib import resources

from default_themes import LICENCE
from default_themes.colour import WHITE
from default_themes.draw import aurorae
from default_themes.draw.titlebars import FAMILIES, Frame, Lines
from default_themes.svg import EDGE, Canvas, Clip, Sheet
from default_themes.theme import Font, Theme

CODE = ("main.qml", "TitleButton.qml", "TitleButtons.qml", "MenuBox.qml", "Letters.qml")


#: The bar at a window's foot that resizes it, cut in three; only for frames with ``notches``. (In the QML for
#: all, it would make new versions of the other themes.)
NOTCHES = """
    Repeater {
        model: root.full ? 0 : 4
        Rectangle {
            required property int index
            x: (index < 2 ? theme.notches : root.width - theme.notches - 2) + index % 2
            y: root.height - height - 1
            width: 1
            height: theme.bottom - 2
            color: theme.notch[index % 2]
        }
    }
    Item {
        Component.onCompleted: root.extendedBorders.left = root.extendedBorders.right = 4
    }
}
"""


def _pilled(code: str, inside: int) -> str:
    """The title's box lower than the bar, with a line and round corners. (Also not in the QML for all.)"""
    old = "            height: bar.height\n            visible:"
    new = (f"            y: {inside}\n            height: bar.height - {2 * inside}\n            radius: 3\n"
           "            border.color: theme.text[root.shade]\n            visible:")  # fmt: skip
    if code.count(old) != 1:
        raise ValueError("main.qml has changed")
    return code.replace(old, new)


def _raised(code: str, by: int) -> str:
    """The title above the middle of the bar. (Nor is this.)"""
    old = "letters.above(caption, parent.height)"
    if code.count(old) != 1:
        raise ValueError("main.qml has changed")
    return code.replace(old, f"{old} - {by}")


def wanted(t: Theme) -> bool:
    f = FAMILIES[t.recipe.relief](t)[0]
    return f.own or f.lines is not None


def _wider(title: Font, text: Font) -> bool:
    """Not if it is only a smooth font's bold: the older plugin gives smooth letters coloured edges."""
    pixels = title.pixels and (title.family != text.family or title.weight > text.weight)
    return bool(pixels) or title.points > 1.2 * text.points


def choice(t: Theme) -> dict[str, str]:
    """KWin's settings for the theme's title bars."""
    if wanted(t):
        return {"library": "org.kde.kwin.aurorae", "theme": t.asset}
    if _wider(t.recipe.title, t.recipe.ui):
        # The newer plugin measures the title in the desktop's font before it writes it in its own: a long one
        # ran under the buttons (decoration.cpp of Aurorae 6.7.5). The older one shows the same pictures.
        return {"library": "org.kde.kwin.aurorae", "theme": f"__aurorae__svg__{t.asset}"}
    return {"library": "org.kde.kwin.aurorae.v2", "theme": f"__aurorae__svg__{t.asset}"}


def borders(t: Theme) -> str:
    """KWin's word for how wide the windows' borders are. Only the pictures heed it, not our own title bars."""
    return "None" if not wanted(t) and aurorae.outside(FAMILIES[t.recipe.relief](t)[0]) else "Normal"


def _look(t: Theme) -> str:
    f = FAMILIES[t.recipe.relief](t)[0]
    code = "".join(_code(name, f) for name in CODE)
    values = {
        "side": f.side, "top": f.top, "bottom": f.bottom, "above": f.edge[0], "below": f.edge[1], "pad": f.pad,
        "clear": bool(f.pad or f.round), "lined": f.lines is not None, "boxed": f.lines is not None and not f.through,
        "title": f.title, "buttonWidth": f.button[0], "buttonHeight": f.button[1], "buttonTop": f.button_top,
        "closeWidth": f.close_width or f.button[0], "menuWidth": f.icon or f.button[0], "menuBox": f.menu, "buttonGap": f.gap,
        "buttonSide": f.title_side, "textGap": f.text_gap if f.align == "Left" else max(f.text_gap, 7),
        "centred": f.align == "Center", "inset": f.lines.inset if f.lines else 0,
        "paper": (t.title, t.caption), "text": (t.title_text, t.caption_text),
    }  # fmt: skip
    values |= {"notches": f.notches, "notch": (t.border, WHITE)}
    if f.tab:
        values |= {"tabSide": f.tab.side, "tabHeight": f.tab.height}
    values = {k: v for k, v in values.items() if f"theme.{k}" in code}
    body = "".join(f"    readonly property var {k}: {json.dumps(v)}\n" for k, v in values.items())
    return f"import QtQuick\n\n// colours: active, inactive\nQtObject {{\n{body}}}\n"


def _code(name: str, f: Frame) -> str:
    """The QML for such a frame."""
    folder = resources.files("default_themes").joinpath("data/decoration")
    if name == "main.qml" and f.tab:
        name = "tab.qml"
    text = folder.joinpath(name).read_text("utf-8")
    if name == "main.qml" and f.raised:
        text = _raised(text, f.raised)
    if name == "main.qml" and f.pill:
        return _pilled(text, f.pill)
    return text.rstrip().removesuffix("}") + NOTCHES if name == "main.qml" and f.notches else text


def _tiles(lines: Lines) -> str:
    """A piece of the pattern for each state, which KSvg repeats."""
    sheet = Sheet()
    for state, rows, ink in zip(("active", "inactive"), lines.rows, lines.ink, strict=True):
        wide = max(EDGE, len(rows[0]))
        piece = tuple((row * EDGE)[:wide] for row in rows)

        def draw(c: Canvas, piece=piece, ink=ink) -> None:
            c.bitmap(piece, 0, 0, ink)
            c.bitmap(tuple(row.replace("#", ".").replace("o", "#") for row in piece), 0, 0, WHITE)

        sheet.add(f"{state}-center", wide, len(rows), draw)
    sheet.add("hint-tile-center", 1, 1, lambda c: None)
    return sheet.text()


def _tab(f: Frame) -> str:
    """The tab in three pieces, of which KSvg stretches the middle one."""
    sheet, (side, high) = Sheet(), (f.tab.side, f.tab.height)
    for state in ("active", "inactive"):
        for name, x, wide in (("left", 0, side), ("center", side, EDGE), ("right", side + EDGE, side)):

            def draw(c: Canvas, x=x, wide=wide, active=state == "active") -> None:
                f.tab.draw(Clip(c, x, 0, wide, high), 2 * side + EDGE, high, active)

            sheet.add(f"{state}-{name}", wide, high, draw)
    return sheet.text()


def build(t: Theme) -> dict[str, str]:
    """File name -> contents; nothing for themes whose title bars are Aurorae's."""
    f = FAMILIES[t.recipe.relief](t)[0]
    if not wanted(t):
        return {}
    pictures = {"lines.svg": _tiles(f.lines)} if f.lines else {}
    if f.tab:
        pictures["tab.svg"] = _tab(f)
    about = {"Id": t.asset, "Name": t.name, "Description": f"{t.name} title bars",
             "Authors": [{"Name": "retheme"}], "License": LICENCE, "Version": "1.0"}  # fmt: skip
    meta = {"KPackageStructure": "KWin/Decoration", "KPlugin": about}
    return {
        "metadata.json": json.dumps(meta, indent=4) + "\n",
        "contents/ui/Look.qml": _look(t),
        **{f"contents/pictures/{name}": text for name, text in pictures.items()},
        **{f"contents/ui/{name}": _code(name, f) for name in CODE},
        **{f"contents/pictures/{name}": text for name, text in aurorae.build(t).items()
           if name.endswith(".svg")},
    }  # fmt: skip
