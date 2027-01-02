"""The themes' panels."""

import xml.etree.ElementTree as ET

import pytest

from default_themes.draw import panels, plasmastyle, start
from default_themes.theme import themes
from retheme import layout
from retheme.parts import APPLETS

THEMES = list(themes().values())
each = pytest.mark.parametrize("t", THEMES, ids=lambda t: t.id)


def plugins(where, top):
    order = where[f"{top}][General"]["AppletOrder"].split(";")
    return [where[f"{top}][Applets][{n}"]["plugin"].rpartition(".")[2] for n in order]


@each
def test_built_in_panels(t):
    settings = panels.settings(t)
    have, views = settings[APPLETS], settings[layout.VIEWS]
    tops = layout.panels(have)
    assert tops and layout.menus(have) == panels.menus(t)
    numbers = [n for g in have for n in layout._NUMBER.findall(g)[-1:] if "plugin" in have[g]]
    assert len(set(numbers)) == len(numbers)
    kinds = [p for top in tops for p in plugins(have, top)]
    assert kinds.count("kicker") == kinds.count("systemtray") == 1
    assert {"digitalclock", "analogclock"} & set(kinds)
    assert {"taskmanager", "icontasks", "windowlist"} & set(kinds), "a way to every window"
    for group, keys in have.items():  # a long title would take two lines, if the bar is high enough
        if keys.get("plugin") == "org.kde.plasma.taskmanager":
            assert have[f"{group}][Configuration][General"]["maxTextLines"] == "1"
    for top in tops:
        assert f"{layout.VIEW}][Panel {top.rpartition('[')[2]}" in views
    picture = panels.build(t)
    general = next(k for k in have.values() if "favoritesPortedToKAstats" in k)
    assert bool(picture) == ("customButtonImage" in general) != ("icon" in general)
    for name, text in picture.items():
        assert general["customButtonImage"].endswith(f"/{t.asset}/{name}")
        root = ET.fromstring(text)
        w, h = (int(root.get(k)) / 4 for k in ("width", "height"))
        assert root.get("viewBox") == f"0 0 {w:g} {h:g}" and h <= 100 and w <= max(100, panels.bars(t)[0].size)
        for e in root.iter():  # nothing sticks out
            if e.tag.endswith("rect"):
                x, y, *size = (float(e.get(k)) for k in ("x", "y", "width", "height"))
                assert min(x, y) >= 0 and x + size[0] <= w and y + size[1] <= h, e.attrib


def test_pictures_are_as_high_as_plasma_shows_them():
    """Or it stretches them: letters are then blurred, and larger than those next to them."""
    assert [panels.inside(n) for n in (26, 28, 30, 36, 48)] == [22, 22, 22, 28, 40]
    for t in themes().values():
        bar = next(b for b in panels.bars(t) if "start" in b.widgets.split())
        for text in panels.build(t).values() if bar.edge in ("top", "bottom") else ():
            assert ET.fromstring(text).get("viewBox").endswith(f" {panels.inside(bar.size)}"), t.id


def test_icons_in_bars_are_not_the_smallest():
    """Plasma shows the largest of 16, 22 and 32 pixels that fits between the margins of a task's button."""
    for t in themes().values():
        bars = [b for b in panels.bars(t) if b.edge in ("top", "bottom")]
        if t.recipe.relief in panels.EXACT:  # with all symbols at 16 pixels, see test_icons
            bars = [b for b in bars if b.size != 16]
        assert min((b.size for b in bars), default=99) >= panels.LOWEST, t.id
        sheet = ET.fromstring(plasmastyle.build(t)["widgets/tasks.svg"])
        high = {e.get("id"): float(next(iter(e)).get("height", 0)) for e in sheet.iter() if "hint-" in e.get("id", "") and len(e)}
        for b in bars:
            if {"tasks", "icons"} & set(b.widgets.split()):
                left = b.size - high["normal-hint-top-margin"] - high["normal-hint-bottom-margin"]
                assert left >= 22 and panels.inside(b.size) >= 22, (t.id, b.size, left)


def test_square_pictures_have_the_size_of_an_icon():
    """Plasma rounds them down to one, which blurs them; others are as high as the bar allows."""
    for t in themes().values():
        for text in panels.build(t).values():
            wide, high = map(float, ET.fromstring(text).get("viewBox").split()[2:])
            assert wide != high or high in start.ICONS, t.id


def test_text_in_pixels():
    assert start.pixels("]", "../apple/RethemeApple2-Regular.ttf", 16) and all(
        set(row) <= {"#", "."} for row in start.pixels("Start", "Retheme-W95FA-Bold.ttf", 16))  # fmt: skip
