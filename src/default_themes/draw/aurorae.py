"""Title bars: an Aurorae theme per relief family (the drawings are in ``titlebars``)."""

from __future__ import annotations

import json

from default_themes import LICENCE
from default_themes.draw.titlebars import FAMILIES, GLYPHS, Draw, Frame
from default_themes.colour import triple
from default_themes.svg import EDGE, Canvas, Clip, Sheet
from default_themes.theme import Theme

#: file name of each button, by what it does
BUTTONS = ("close", "minimize", "maximize", "restore", "alldesktops", "keepabove", "keepbelow",
           "shade", "help", "menu", "appmenu")  # fmt: skip
BUTTON_STATES = ("active", "inactive", "hover", "hover-inactive", "pressed", "pressed-inactive",
                 "deactivated", "deactivated-inactive")  # fmt: skip


def _pieces(sheet: Sheet, prefix: str, f: Frame, draw: Draw, active: bool) -> None:
    """Cut ``draw`` (the whole window frame, at a nominal size) into Aurorae's nine pieces.

    Shapes are clipped to each piece by drawing every piece from the same function with
    its own offset and keeping only whole rectangles inside it (``Clip``)."""
    side, top, bottom = f.side + f.pad + f.corner, f.top + f.pad, f.bottom + f.pad
    w, h = 2 * side + EDGE, top + bottom + EDGE
    for name, x, y, pw, ph in (
        ("topleft", 0, 0, side, top), ("top", side, 0, EDGE, top),
        ("topright", side + EDGE, 0, side, top), ("left", 0, top, side, EDGE),
        ("center", side, top, EDGE, EDGE), ("right", side + EDGE, top, side, EDGE),
        ("bottomleft", 0, top + EDGE, side, bottom), ("bottom", side, top + EDGE, EDGE, bottom),
        ("bottomright", side + EDGE, top + EDGE, side, bottom),
    ):  # fmt: skip

        def piece(c: Canvas, x=x, y=y, pw=pw, ph=ph) -> None:
            clip = Clip(c, x, y, pw, ph)
            draw(clip, w, h, active)

        sheet.add(f"{prefix}-{name}", pw, ph, piece)


def outside(f: Frame) -> bool:
    """Whether the lines at the sides and the foot are to lie around the window instead of in it. KWin makes the borders of
    these pictures 4 pixels wide at least, unless there are none: beside a line of 1 there were 3 pixels in the colour
    of windows, which one saw beside tool bars. Without borders, one can also take hold of a window from farther away."""
    return f.side < 4


def _rc(t: Theme, f: Frame) -> str:
    p, (above, below), (bw, bh) = f.pad, f.edge, f.button
    side, bottom = (0, 0) if outside(f) else (f.side, f.bottom)
    left, foot = p + f.side - side, p + f.bottom - bottom  # the room around the window, lines included
    wide = [sum(f.icon or 16 if b == "M" else bw for b in side) + f.gap * max(len(side) - 1, 0) for side in t.recipe.buttons]
    more = [max(other - own, 0) if f.middle else 0 for own, other in (wide, wide[::-1])]
    general = {
        "ActiveTextColor": triple(t.title_text) + ",255",
        "InactiveTextColor": triple(t.caption_text) + ",255",
        "UseTextShadow": "false", "TitleAlignment": f.align, "TitleVerticalAlignment": "Center",
        "Animation": "0", "Shadow": str(f.pad == 0).lower(), "LeftButtons": t.recipe.buttons[0],
        "RightButtons": t.recipe.buttons[1], "DecorationPosition": "0",
    }  # fmt: skip
    layout = {
        "BorderLeft": side, "BorderRight": side, "BorderBottom": bottom,
        "TitleEdgeTop": above, "TitleEdgeBottom": below, "TitleEdgeLeft": side + f.title_side,
        "TitleEdgeRight": side + f.title_side, "TitleBorderLeft": f.text_gap + more[0],
        "TitleBorderRight": f.text_gap + more[1], "TitleHeight": f.title, "ButtonWidth": bw,
        "ButtonWidthMenu": 16 if f.own else f.icon or 16, "ButtonHeight": bh, "ButtonSpacing": f.gap,
        "ButtonMarginTop": f.button_top, "ExplicitButtonSpacer": 8, "PaddingTop": p,
        "PaddingBottom": foot, "PaddingLeft": left, "PaddingRight": left, "TitleEdgeTopMaximized": 0,
        "TitleEdgeBottomMaximized": below, "TitleEdgeLeftMaximized": max(f.title_side, 0),
        "TitleEdgeRightMaximized": max(f.title_side, 0),
    }  # fmt: skip
    if f.close_width:
        layout["ButtonWidthClose"] = f.close_width
    return "".join(
        f"[{name}]\n" + "".join(f"{k}={v}\n" for k, v in keys.items()) + "\n"
        for name, keys in (("General", general), ("Layout", layout))
    )


def build(t: Theme) -> dict[str, str]:
    """File name -> contents."""
    f, draw, button = FAMILIES[t.recipe.relief](t)
    if f.top != sum(f.edge) + f.title:
        raise ValueError(f"{t.id}: the title bar's parts do not add up to its height")
    sheet = Sheet()
    for active, prefix in ((True, "decoration"), (False, "decoration-inactive")):
        _pieces(sheet, prefix, f, draw, active)
        name = "decoration-maximized" + ("" if active else "-inactive")
        rows = f.rows[not active] if f.rows else (t.title if active else t.caption,)
        height = len(rows) if f.rows else EDGE

        def bar(c: Canvas, rows=rows, height=height) -> None:
            for y, colour in enumerate(rows):
                c.rect(0, y, EDGE, height - y, colour)  # behind those below, as in titlebars._rows

        sheet.add(f"{name}-center", EDGE, height, bar)
    files = {"decoration.svg": sheet.text(), f"{t.asset}rc": _rc(t, f)}
    for name in BUTTONS:
        if name not in GLYPHS and not (name == "menu" and f.menu):
            continue
        s = Sheet()
        for state in BUTTON_STATES:
            width = f.close_width if name == "close" and f.close_width else f.button[0]
            s.add(f"{state}-center", width, f.button[1], lambda c, n=name, k=state: button(c, n, k))
        files[f"{name}.svg"] = s.text()
    about = {"Id": t.asset, "Name": t.name, "Description": f"{t.name} title bars",
             "Authors": [{"Name": "retheme"}], "License": LICENCE, "Version": "1.0"}  # fmt: skip
    files["metadata.json"] = json.dumps({"KPlugin": about}, indent=4) + "\n"
    files["metadata.desktop"] = (
        f"[Desktop Entry]\nName={t.name}\nX-KDE-PluginInfo-Author=retheme\n"
        f"X-KDE-PluginInfo-Name={t.asset}\nX-KDE-PluginInfo-Version=1.0\n"
        f"X-KDE-PluginInfo-License={LICENCE}\nType=Service\n"
    )
    return files
