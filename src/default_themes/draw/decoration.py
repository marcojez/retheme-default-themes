"""Title bars with a pattern that stops at the title: a KWin decoration in QML.

It shows the pictures of the theme's Aurorae theme, and adds what Aurorae has no notion of: the
pattern at full strength, and a box as wide as the title for it to lie on. The QML is the same for
all (``data/decoration``); ``Look.qml`` has the theme's sizes and colours.
"""

from __future__ import annotations

import json
from importlib import resources

from default_themes import LICENCE
from default_themes.colour import WHITE
from default_themes.draw import aurorae
from default_themes.draw.titlebars import FAMILIES, Frame, Lines
from default_themes.svg import EDGE, Canvas, Sheet
from default_themes.theme import Font, Theme

CODE = ("main.qml", "TitleButton.qml", "TitleButtons.qml")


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


def _through(code: str) -> str:
    """The title's box without a colour, so that the pattern shows behind it."""
    old = '            visible: decoration.client.caption !== ""\n            color: theme.paper[root.shade]\n'
    if code.count(old) != 1:
        raise ValueError("main.qml has changed")
    return code.replace(old, old.replace("theme.paper[root.shade]", '"transparent"'))


def wanted(t: Theme) -> bool:
    return FAMILIES[t.recipe.relief](t)[0].lines is not None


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


def _look(t: Theme) -> str:
    f = FAMILIES[t.recipe.relief](t)[0]
    if f.lines is None or f.pad or f.close_width or f.button_top:
        raise ValueError(f"{t.id}: the decoration cannot draw such a frame")
    code = "".join(_code(name, f) for name in CODE)
    values = {
        "side": f.side, "top": f.top, "bottom": f.bottom, "above": f.edge[0], "below": f.edge[1],
        "title": f.title, "buttonWidth": f.button[0], "buttonGap": f.gap,
        "buttonSide": f.title_side, "textGap": f.text_gap if f.align == "Left" else 7,
        "centred": f.align == "Center", "inset": f.lines.inset,
        "paper": (t.title, t.caption), "text": (t.title_text, t.caption_text),
    }  # fmt: skip
    values |= {"notches": f.notches, "notch": (t.border, WHITE), "line": t.border}
    values = {k: v for k, v in values.items() if f"theme.{k}" in code}
    body = "".join(f"    readonly property var {k}: {json.dumps(v)}\n" for k, v in values.items())
    return f"import QtQuick\n\n// colours: active, inactive\nQtObject {{\n{body}}}\n"


def _code(name: str, f: Frame) -> str:
    """The QML for such a frame."""
    folder = resources.files("default_themes").joinpath("data/decoration")
    if name == "main.qml" and f.tab:
        name = "tab.qml"
    text = folder.joinpath(name).read_text("utf-8")
    if name == "main.qml" and f.pill:
        return _pilled(text, f.pill)
    if name == "main.qml" and f.through:
        return _through(text)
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


def build(t: Theme) -> dict[str, str]:
    """File name -> contents; nothing for themes whose title bars are Aurorae's."""
    f = FAMILIES[t.recipe.relief](t)[0]
    if f.lines is None:
        return {}
    about = {"Id": t.asset, "Name": t.name, "Description": f"{t.name} title bars",
             "Authors": [{"Name": "retheme"}], "License": LICENCE, "Version": "1.0"}  # fmt: skip
    meta = {"KPackageStructure": "KWin/Decoration", "KPlugin": about}
    return {
        "metadata.json": json.dumps(meta, indent=4) + "\n",
        "contents/ui/Look.qml": _look(t),
        "contents/pictures/lines.svg": _tiles(f.lines),
        **{f"contents/ui/{name}": _code(name, f) for name in CODE},
        **{f"contents/pictures/{name}": text for name, text in aurorae.build(t).items()
           if name.endswith(".svg")},
    }  # fmt: skip
