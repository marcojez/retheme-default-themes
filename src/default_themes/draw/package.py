"""The Global Theme package, and the settings a theme consists of."""

from __future__ import annotations

import hashlib
import json
from importlib import resources

from retheme import paths
from default_themes import LICENCE
from default_themes.draw import colorscheme, decoration, editors, wallpaper
from default_themes.theme import Theme

SPLASH = "org.kde.breeze.desktop"
#: themes with one of their own, from ``data/splash``
SPLASHES = {"wopr", "wopr_light"}
#: programs with Kate's editor and its status bar, by the name they give Qt (``kvantum.build_editor``)
EDITORS = "kate,kwrite,kdevelop,kile"
#: programs made of KDE's own pages instead of Qt's widgets (``kvantum.build_settings``)
SETTINGS = "systemsettings,kcmshell6,kinfocenter,plasmashell,plasmawindowed,plasma-discover,plasma-systemmonitor"
#: how Alt+Tab shows the windows, by relief or by name: a row of icons, a list, ...
SWITCHERS = {
    "win95": "big_icons", "win31": "big_icons", "luna": "big_icons", "winvista": "flipswitch",
    "win7": "thumbnail_grid", "beos": "big_icons", "motif": "big_icons", "next": "big_icons", "indigo": "big_icons", "lcars": "sidebar",
    "grid": "coverswitch", "synthwave": "coverswitch", "synthwave_sunset": "coverswitch", "synthwave_night": "coverswitch", "cga": "big_icons", "screen": "big_icons", "geos": "big_icons", "ensemble": "big_icons", "mousedesk": "big_icons", "instrument": "sidebar", "warroom": "sidebar", "housing": "sidebar", "flat": "thumbnail_grid", "contrast": "big_icons",
}  # fmt: skip


#: themes that are like no old system, by name or by relief
MODERN = ("flat", "paper", "contrast", "grid", "lcars", "synthwave", "synthwave_sunset", "synthwave_night", "instrument", "warroom", "housing", "cells")

#: How large Dolphin shows folders and files, by name or by relief: 32 pixels unless it is here. What counts is how high a
#: folder is next to the capitals of its name (docs/themes.md): several old systems had 32 pixels with smaller letters than
#: here. Modern themes have what Dolphin has by itself. Pictures made of pixels have to be 32 or 64, or to be made larger.
FOLDERS = {"luna": 48, "winvista": 48, "win7": 48, "next": 48, "indigo": 48, "geos": 48, "macintosh": 48, "macos9": 48, "win31": 48,
           "riscos": 48, "beos": 48, "workbench": 64, "star": 64, "ensemble": 64, **dict.fromkeys(MODERN, 64)}


def splash(t: Theme) -> str:
    """What is shown while Plasma starts."""
    return t.package if t.id in SPLASHES else SPLASH


def dolphin(t: Theme) -> dict[str, dict[str, str]]:
    """The size of its icons: in each of its views, with and without previews, and in the list of places."""
    size = FOLDERS.get(t.id) or FOLDERS.get(t.recipe.relief, 32)
    row = 22 if {t.id, t.recipe.relief} & {*MODERN, "luna", "winvista", "win7"} else 16  # in lists, where the old systems had 16
    sizes = {"IconsMode": size, "CompactMode": row, "DetailsMode": row}
    places = "16" if t.id == "win95" or t.recipe.relief == "veranda" else "22"  # sets of pixels have the picture of 16 there, too
    return {**{view: {"IconSize": str(n), "PreviewSize": str(n)} for view, n in sizes.items()},
            "PlacesPanel": {"IconSize": places}}  # fmt: skip


def defaults(t: Theme) -> dict[str, dict[str, dict[str, str]]]:
    """What the Global Theme selects, by file and group: Plasma keeps these in
    ``~/.config/kdedefaults``."""
    return {
        "kcminputrc": {"Mouse": {"cursorTheme": t.recipe.cursors}},
        "kdeglobals": {
            "General": {"ColorScheme": t.scheme},
            "Icons": {"Theme": t.icons},
            "KDE": {"widgetStyle": "kvantum"},
        },
        # only here: whoever has chosen a size in Dolphin keeps it
        "dolphinrc": dolphin(t),
        "ksplashrc": {"KSplash": {"Engine": "KSplashQML", "Theme": splash(t)}},
        "kwinrc": {
            "org.kde.kdecoration2": {
                "NoPlugin": "false", **decoration.choice(t),
            }
        },
        "plasmarc": {"Theme": {"name": t.asset}},
    }


def settings(t: Theme) -> dict[str, dict[str, dict[str, str | None]]]:
    """Everything the theme sets in ``~/.config``, by file and group (None: removed)."""
    scheme = colorscheme.text(t)
    ui, fixed = t.recipe.ui.kde(), t.recipe.mono.kde()
    title = t.recipe.title.kde(grey=decoration.wanted(t))  # it would give smooth letters coloured edges
    colours = {k: v for k, v in colorscheme.groups(t).items() if k.startswith("Color")}
    wm = colorscheme.groups(t)["WM"]
    out: dict[str, dict[str, dict[str, str | None]]] = {
        "kdeglobals": {
            **colours,
            "General": {
                "ColorScheme": t.scheme,
                "ColorSchemeHash": hashlib.sha1(scheme.encode()).hexdigest(),
                # an accent taken from the wallpaper would recolour the theme
                "accentColorFromWallpaper": "false", "AccentColor": None,
                "font": ui, "menuFont": t.recipe.menu.kde() if t.recipe.menu else ui, "toolBarFont": ui, "fixed": fixed,
                "smallestReadableFont": ui if t.recipe.ui.pixels else smaller(t),
            },
            "KDE": {"LookAndFeelPackage": t.package, "widgetStyle": "kvantum", "contrast": "4"},
            "Icons": {"Theme": t.icons},
            "WM": {**wm, "activeFont": title},
        },
        "kcminputrc": {"Mouse": {"cursorTheme": t.recipe.cursors}},
        "kwinrc": {
            "org.kde.kdecoration2": {
                **decoration.choice(t),
                "ButtonsOnLeft": t.recipe.buttons[0], "ButtonsOnRight": t.recipe.buttons[1],
                "NoPlugin": "false",
                "BorderSize": decoration.borders(t), "BorderSizeAuto": "false",
            },
            # maximized windows keep their title bar, as in all of the originals; only a menu bar for all could replace it
            "Windows": {"BorderlessMaximizedWindows": "false"},
            "TabBox": {"LayoutName": SWITCHERS.get(t.id) or SWITCHERS.get(t.recipe.relief, "compact")},
        },
        "kscreenlockerrc": {
            "Greeter": {"WallpaperPlugin": "org.kde.image"},
            "Greeter][Wallpaper][org.kde.image][General": {
                "Image": f"file://{paths.data() / 'wallpapers' / t.asset}/{wallpaper.lock_file(t)}"},
        },
        "plasmarc": {"Theme": {"name": t.asset}},
        "ksplashrc": {"KSplash": {"Engine": "KSplashQML", "Theme": splash(t)}},
        "Kvantum/kvantum.kvconfig": {
            "General": {"theme": t.asset}, "Applications": {t.dolphin: "dolphin", t.editor: EDITORS, t.settings: SETTINGS},
        },
        "konsolerc": {"Desktop Entry": {"DefaultProfile": f"{t.terminal}.profile"}},
        "katerc": editors.kate_settings(t), "kwriterc": editors.kate_settings(t),
        **{file: {"": dict(editors.code(t))} for file in editors.CODE},
    }  # fmt: skip
    for name, groups in defaults(t).items():
        out[f"kdedefaults/{name}"] = groups
    return out


def smaller(t: Theme) -> str:
    from dataclasses import replace

    return replace(t.recipe.ui, points=t.recipe.ui.points - 2).kde()


def build(t: Theme) -> dict[str, str]:
    """The Global Theme's files (no panel layout: Plasma would put it in place of
    everything on the panels, see ``build.panels``)."""
    about = {
        "Authors": [{"Name": "retheme"}], "Category": "",
        "Description": t.source_title, "Id": t.package, "License": LICENCE,
        "Name": t.name, "Version": "1.0", "Website": "",
    }  # fmt: skip
    meta = {"KPackageStructure": "Plasma/LookAndFeel", "KPlugin": about, "X-Plasma-APIVersion": "2"}
    lines = []
    for file, groups in defaults(t).items():
        for group, keys in groups.items():
            lines.append(f"[{file}][{group}]\n" + "".join(f"{k}={v}\n" for k, v in keys.items()))
    files = {"metadata.json": json.dumps(meta, indent=4) + "\n", "contents/defaults": "\n".join(lines)}
    if t.id in SPLASHES:
        code = resources.files("default_themes").joinpath(f"data/splash/{t.id}.qml").read_text(encoding="utf-8")
        files["contents/splash/Splash.qml"] = code
    return files
