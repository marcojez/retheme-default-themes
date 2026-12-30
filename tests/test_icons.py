"""The icon sets: complete, without loose ends, and the ones that are recorded."""

import posixpath
import re
import xml.etree.ElementTree as ET

import pytest

from default_themes import extras, icons
from default_themes.icons import Link, greys, names, pixels, platinum, spectrum
from default_themes.icons.sets import SETS
from default_themes.icons.shelf import ANY, LINES
from default_themes.theme import themes

#: what these are made of is downloaded; without that they are only checked when they are packed
_NEEDS = {
    "Windows 95": (extras.CHICAGO95,), "CDE": (extras.CDE, extras.NSCDE), "BeOS": (extras.HAIKU, extras.BREEZE),
    "Windows XP": (extras.OXYGEN_ICONS, extras.BREEZE), "Windows 7": (extras.OXYGEN_ICONS, extras.BREEZE),
    "Grid": (extras.BREEZE,), "Starship": (extras.BREEZE,),
}  # fmt: skip
OWN = [name for name in SETS if not any(name.startswith(n) for n in _NEEDS)]


def _here(name: str) -> bool:
    needs = next((v for k, v in _NEEDS.items() if name.startswith(k)), ())
    return all((extras.CACHE / commit).is_dir() for _, commit in needs)


@pytest.fixture(scope="module", params=list(SETS))
def built(request):
    if not _here(request.param):
        pytest.skip("its sources are not downloaded")
    return request.param, SETS[request.param]()


def test_sets_are_recorded_as_they_are_now(built):
    """Otherwise run tools/record_versions.py."""
    name, files = built
    assert icons.recorded()[name] == icons.digest(files)


def test_links_lead_somewhere(built):
    _, files = built
    for path, content in files.items():
        if isinstance(content, Link):
            end = posixpath.normpath(posixpath.join(posixpath.dirname(path), content))
            assert not end.startswith(("/", "..")), path
            assert end in files or ("/" not in end and any(f.startswith(f"{end}/") for f in files)), path


def test_the_index_has_every_folder(built):
    _, files = built
    listed = re.search("^Directories=(.*)$", files["index.theme"].decode(), re.M)[1].split(",")
    assert {posixpath.dirname(f) for f in files if f.count("/") == 2} <= set(listed)
    linked = {f: str(c) for f, c in files.items() if isinstance(c, Link) and "/" not in f}
    for folder in listed:
        size, kind = folder.split("/")
        assert any(f.startswith(f"{linked.get(size, size)}/{kind}/") for f in files), folder


def test_programs_find_what_they_ask_for(built):
    _, files = built
    have = {f.rpartition(".")[0] for f in files}
    sizes = {int(f.split("/")[0]) for f in have if f.endswith("/places/folder")}
    assert sizes == {ANY} or sizes >= {16, 22, 32, 48}
    for size in sizes:
        for kind, shown in names.shown().items():
            for picture, wanted in shown.items():
                assert all(f"{size}/{kind}/{n}" in have for n in wanted), (size, kind, picture)
    if LINES.encode() in files["CREDITS.txt"]:  # others get them from Breeze
        for size in (16, 22, 24):
            assert {f"{size}/actions/{n}" for n in ("edit-copy", "go-previous", "document-save")} <= have


def test_nothing_is_taken_for_something_else(built):
    """KDE shortens audio-volume-muted until this theme has something, and only then asks Breeze."""
    _, files = built
    have: dict[str, set[str]] = {}
    for path in files:
        if path.count("/") == 2:
            _, kind, file = path.split("/")
            have.setdefault(file.rpartition(".")[0], set()).add(kind)
    breeze = {(kind, name) for drawn in pixels.lines() for kind, _, name in (n.split("/") for n in drawn)}
    assert not {name for kind, name in breeze if names.mistaken(name, kind, have)}


def test_whose_they_are(built):
    _, files = built
    named = set(re.findall(r"\b(?:LICENSE|COPYING)[\w.-]*\b", files["CREDITS.txt"].decode()))
    assert named and named == {f for f in files if f.startswith(("LICENSE", "COPYING"))}


@pytest.mark.parametrize("name", OWN)
def test_drawings_are_svg(name):
    for path, content in SETS[name]().items():
        if path.endswith(".svg") and not isinstance(content, Link):
            assert ET.fromstring(content).tag.endswith("svg"), path


def test_there_is_a_picture_for_every_name():
    known = pixels.pictures("pixels.txt")
    for kind, shown in names.shown().items():
        for picture in shown:
            assert {(picture, 16), (picture, 32)} <= set(known), (kind, picture)


@pytest.mark.parametrize("file", ["pixels.txt", "macintosh.txt", "windows31.txt", "gem.txt", "amiga.txt",
                                  "floppies.txt", "cassette.txt", "c64.txt", "apple2.txt", "zx.txt"])
def test_pictures_have_known_colours(file):
    for name, picture in pixels.pictures(file).items():
        assert set("".join(picture)) <= {".", *pixels.VGA}, name


def test_nextstep_has_large_pictures_for_all_names():
    """Not those of 32 with space around them. All are in the characters for four greys, and fill their tile."""
    for name, size in pixels.pictures("pixels.txt"):
        if size == 32:
            picture = greys.picture(name)
            assert picture and len(picture) == 48 and set("".join(picture)) <= set(".#=-o"), name
            used = [y for y, row in enumerate(picture) if set(row) != {"."}]
            wide = [x for x in range(48) if any(row[x] != "." for row in picture)]
            assert max(used[-1] - used[0], wide[-1] - wide[0]) >= 36, name


def test_mac_os_9_can_paint_all_pictures():
    for file in ("pixels.txt", "macos9.txt"):
        for name, picture in pixels.pictures(file).items():
            assert set("".join(picture)) <= {".", *platinum.COLOURS}, name
            assert any(c and "/" in c for row in platinum.painted(picture) for c in row), name  # its shadow


def test_the_spectrum_has_two_colours_in_each_block():
    for name, picture in pixels.pictures("pixels.txt").items():
        grid = spectrum.painted(picture)
        for top in range(0, len(grid), 8):
            for left in range(0, len(grid), 8):
                block = {c for row in grid[top : top + 8] for c in row[left : left + 8] if c}
                assert len(block) <= 2, name


def test_themes_name_sets_that_exist():
    for t in themes().values():
        if t.recipe.icons in SETS:
            assert re.fullmatch(r"Retheme-[\w.-]+-[0-9a-f]{7}", t.icons), t.id
            assert t.icons.endswith(icons.recorded()[t.recipe.icons])
        else:
            assert t.icons == t.recipe.icons
    assert set(icons.recorded()) == set(SETS)
