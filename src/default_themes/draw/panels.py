"""The panels of the built-in themes: where the originals had their menus, tasks and clocks.

A layout is a list of bars, and a bar a list of widgets by the short names below. Themes of one
kind share a layout. What belongs to the user (pinned programs, the weather's place) is put in
when a theme is loaded, see ``retheme.layers``; what is on the desktop is left alone.
"""

from __future__ import annotations

from dataclasses import dataclass

from retheme import layout, paths
from default_themes.draw import start
from retheme.parts import APPLETS
from retheme.personal import Layout
from default_themes.theme import Theme

WIDE = 100  # a bar at the side in which there is room for words
MARGIN = 4  # what Plasma leaves free around widgets: the hints in the style's panel background
LOWEST = 26  # the lowest bar, but for a menu bar that has the original's height because everything in the theme has its size
EXACT = ("veranda",)
ICONS = {LOWEST: 22, 40: 32}  # from this height on, icons of programs have this size at least
MODERN = 40  # the bar of modern themes
FIRST = 701  # number of the first panel: high enough not to be taken by a desktop
EDGES = {"top": ("3", "2"), "bottom": ("4", "2"), "left": ("5", "3"), "right": ("6", "3")}
ALIGN = {"start": "1", "end": "2", "centre": "132"}  # Qt::Alignment

_GENERAL, _LOOKS = "Configuration][General", "Configuration][Appearance"
#: name -> (plugin, its settings)
WIDGETS: dict[str, tuple[str, dict[str, dict[str, str]]]] = {
    # (without the first of these it would add its own favourites to the user's)
    "start": ("org.kde.plasma.kicker", {_GENERAL: {"favoritesPortedToKAstats": "true"}}),
    "menus": (layout.MENUS, {}),
    "tasks": ("org.kde.plasma.taskmanager", {_GENERAL: {"groupingStrategy": "0", "maxTextLines": "1"}}),
    "icons": ("org.kde.plasma.icontasks", {}),
    "minimized": ("org.kde.plasma.icontasks", {_GENERAL: {"showOnlyMinimized": "true"}}),
    "windows": ("org.kde.plasma.windowlist", {}),
    "pager": ("org.kde.plasma.pager", {}),
    "gap": ("org.kde.plasma.panelspacer", {}),
    "tray": ("org.kde.plasma.systemtray", {}),
    "clock": ("org.kde.plasma.digitalclock", {_LOOKS: {"showDate": "false"}}),
    "date": ("org.kde.plasma.digitalclock", {_LOOKS: {"dateDisplayFormat": "BelowTime"}}),
    "dial": ("org.kde.plasma.analogclock", {}),
    "lock": ("org.kde.plasma.lock_logout", {}),
    "bin": ("org.kde.plasma.trash", {}),
    "peek": ("org.kde.plasma.showdesktop", {}),
}


@dataclass(frozen=True)
class Bar:
    edge: str
    size: int
    widgets: str
    align: str = ""  # a side: only as long as what is in it; else all along the edge
    clear: bool = False  # lets the desktop shine through
    afloat: bool = False  # off the edge, until a window gets there


def _taskbar(size: int, clear: bool = False) -> tuple[Bar, ...]:
    """Icons have 22 pixels in bars of 26 to 39, with pictures of 20 in most sets, and 32 from 40 on."""
    return (Bar("bottom", size, "start tasks tray clock", clear=clear),)


#: the menus at the top of the screen, as where one program had it for itself
_MENU_AND_STATUS = (Bar("top", 26, "start menus gap clock"), Bar("bottom", 34, "tasks tray"))
_STATUS = (Bar("bottom", 36, "start tasks tray clock"),)
_MODERN = _taskbar(MODERN)

#: by the recipe's relief, or by the theme's own name
LAYOUTS: dict[str, tuple[Bar, ...]] = {
    "win95": _taskbar(32),  # its icons have 22 pixels, which have to fit between the edges of the buttons
    "win31": (Bar("bottom", 44, "start windows minimized gap tray clock"),),
    "luna": _taskbar(38),  # 30 with icons of 16 in the originals
    "winvista": _taskbar(38, clear=True),
    "win7": (Bar("bottom", 48, "start icons tray date peek", clear=True),),
    "mac": (Bar("top", 26, "start menus gap clock tray windows"),),
    # the menu bar, and the Control Strip with what runs
    "platinum": (Bar("top", 26, "start menus gap clock windows"), Bar("bottom", 36, "tray icons", align="start")),
    "workbench": (Bar("top", 26, "start menus gap tray clock windows"),),
    "gem": (Bar("top", 26, "start menus gap tray clock windows"),),
    "beos": (Bar("right", 150, "start tray clock tasks", align="start"),),
    "presenter": (Bar("top", 28, "start tasks tray clock"),),  # the WarpCenter
    "slab": (Bar("bottom", 50, "icons tray clock start"),),  # the icon bar, with the menu where the Task Manager was
    # the Toolchest at the top left, with what runs below
    "indigo": (Bar("left", 160, "start tasks tray clock", align="start"),),
    "motif": (Bar("bottom", 64, "dial icons pager lock tray start bin", align="centre"),),
    # the Dock: tiles of 64 by 64 down the right side
    "next": (Bar("right", 64, "start clock icons tray bin", align="start"),),
    "lcars": (Bar("left", 72, "start icons gap tray clock"),),
    # the message line, with the menu at its right end
    "star": (Bar("top", 26, "tasks tray clock start"),),
    "dos": _MENU_AND_STATUS, "tab": _taskbar(30), "teletext": _taskbar(34),
    "flat": (Bar("bottom", MODERN, "start pager tasks tray clock"),), "contrast": _taskbar(48), "paper": _MODERN,
    "instrument": _MODERN, "warroom": _MODERN, "housing": _MODERN,
    **dict.fromkeys(("synthwave", "synthwave_sunset", "synthwave_night", "synthwave_cga", "vaporwave"), _MODERN),
    "cells": (Bar("top", MODERN, "start tasks tray clock"),),
    # the menus in a box in the corner, only as wide as they are, the clock in another, and at the right side disks and the bin
    "geos": (Bar("top", 28, "start menus", align="start"), Bar("top", 28, "tray clock", align="end"), Bar("right", 64, "icons gap bin")),
    # the row of large buttons that programs had at their foot
    "ensemble": (Bar("bottom", 64, "start icons gap tray clock"),),
    # the menu bar, and down the right side of the desktop what is there as pictures, with the bin at its foot
    "mousedesk": (Bar("top", 26, "start menus gap tray clock"), Bar("right", 56, "icons gap bin")),
    # the menu bar, and the dock: a card with pictures in the middle of the lower edge
    "veranda": (Bar("top", 16, "start menus gap tray clock"), Bar("bottom", 50, "icons bin", align="centre", afloat=True)),
    "outline": _STATUS, "screen": _taskbar(30), "zx81": _STATUS, "spectrum": _STATUS,
    "grid": (Bar("bottom", 50, "start gap icons gap tray clock"),),
}  # fmt: skip


def inside(size: int) -> int:
    """How much of a bar's height its widgets get: Plasma narrows its margins before that is less than 22 pixels."""
    return size - 2 * min(MARGIN, max(1, size - 22) // 2)


def beside_icons(size: int, usual: int) -> int:
    """What is free around the icon on a task's button, also at its sides: those count for pinned programs. Plasma has icons
    of 16, 22 and 32 pixels, and takes the largest that fits. With a thicker edge than others', a bar would have smaller
    icons than others of its height, if there were not just enough left for them."""
    icon = max((icon for low, icon in ICONS.items() if size >= low), default=0)
    return (size - icon) // 2 if 0 < size - icon < 2 * usual else usual


def bars(t: Theme) -> tuple[Bar, ...]:
    return LAYOUTS.get(t.id) or LAYOUTS[t.recipe.relief]


def menus(t: Theme) -> str:
    """Where programs show their menus."""
    found = any("menus" in b.widgets.split() for b in bars(t))
    return layout.GLOBAL if found else layout.WINDOW


def settings(t: Theme) -> dict[str, Layout]:
    """The layout, by file and group."""
    groups: Layout = {}
    views: Layout = {}
    number = FIRST
    for bar in bars(t):
        panel, number = number, number + 1
        top = f"Containments][{panel}"
        edge, form = EDGES[bar.edge]
        groups[top] = {"activityId": "", "formfactor": form, "immutability": "1",
                       "lastScreen": "0", "location": edge, "plugin": layout.PANEL,
                       "wallpaperplugin": "org.kde.image"}  # fmt: skip
        order = []
        for name in bar.widgets.split():
            plugin, own = WIDGETS[name]
            place = f"{top}][Applets][{number}"
            groups[place] = {"immutability": "1", "plugin": plugin}
            for group, keys in own.items():
                groups[f"{place}][{group}"] = dict(keys)
            if name in ("clock", "date") and (form == "2" or bar.size >= WIDE):
                groups[f"{place}][{_LOOKS}"] |= _clock(t)
                # Plasma gives the time 0.71 of the height: too little in a bar as low as the original's. It gets all of it if the
                # date would be beside it, also when there is none; but other fonts are then drawn between the dots
                if name == "clock" and form == "2" and round(inside(bar.size) * 0.71) < int(pixels(t)):
                    groups[f"{place}][{_LOOKS}"]["dateDisplayFormat"] = "BesideTime"
            if name == "start":
                groups[f"{place}][{_GENERAL}"] |= _button(t)
            order.append(str(number))
            number += 1
        groups[f"{top}][General"] = {"AppletOrder": ";".join(order)}
        view = f"{layout.VIEW}][Panel {panel}"
        views[view] = {"floating": str(int(bar.afloat)), "panelOpacity": "2" if bar.clear else "1",
                       "panelLengthMode": "1" if bar.align else "0",
                       "alignment": ALIGN[bar.align or "centre"]}  # fmt: skip
        views[f"{view}][Defaults"] = {"thickness": str(bar.size)}
    return {APPLETS: groups, layout.VIEWS: views}


def pixels(t: Theme) -> float:
    """The size of the desktop's letters."""
    return t.recipe.ui.pixels or t.recipe.ui.points * 96 / 72


def _clock(t: Theme) -> dict[str, str]:
    """Letters as large as elsewhere, in the desktop's font: by itself, the clock fills the bar. Its points depend on how fine
    the screen is, unlike all others, so retheme makes them from the pixels; what is here is for versions before 0.9."""
    size = pixels(t)
    return {"autoFontAndSize": "false", "fontSize": f"{size * 72 / 96:.0f}", "rethemePixels": f"{size:.0f}",
            "fontWeight": str(t.recipe.ui.weight)}  # fmt: skip


def _button(t: Theme) -> dict[str, str]:
    """The settings for the picture on the menu's button."""
    if t.recipe.relief not in start.DRAWN and t.id not in start.DRAWN:
        return {"icon": "start-here-kde-symbolic"}
    folder = paths.data() / "plasma/desktoptheme" / t.asset
    # only a plain path may be wider than it is high
    return {"useCustomButtonImage": "true", "customButtonImage": str(folder / start.FILE)}


def build(t: Theme) -> dict[str, str]:
    """Files next to those of the Plasma style."""
    bar = next(b for b in bars(t) if "start" in b.widgets.split())
    picture = start.draw(t, inside(bar.size))
    return {start.FILE: picture} if picture else {}
