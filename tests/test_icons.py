"""The icon sets: complete, without loose ends, and the ones that are recorded."""

import itertools
import posixpath
import re
import xml.etree.ElementTree as ET
from collections import Counter

import pytest
from PIL import Image

from default_themes import extras, icons
from default_themes.colour import contrast
from default_themes.icons import Link, greys, names, pixels, platinum, spectrum, tray, vectors, veranda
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


#: what is in the task bar and among the start menu's favourites after installing these, by the icons the programs ask for
PINNED = {
    "Plasma": "preferences-system plasmadiscover org.kde.dolphin kontact",  # where a distribution has no list of its own
    "Kubuntu": "preferences-system kubuntu-manage-software org.kde.dolphin utilities-terminal kate libreoffice-startcenter "
               "utilities-system-monitor",  # and Firefox, a snap: that names a file, not an icon
    "Fedora": "org.mozilla.firefox firefox kontact preferences-system org.kde.dolphin kwrite utilities-terminal plasmadiscover",
    "Manjaro": "org.kde.dolphin utilities-terminal firefox org.manjaro.pamac.manager",
    "EndeavourOS": "org.kde.dolphin utilities-terminal firefox",
}  # fmt: skip


@pytest.mark.parametrize("distribution", PINNED)
def test_pinned_programs_have_icons_of_ours(distribution):
    """That every set has them is in the test above."""
    ours = {name for shown in names.shown()["apps"].values() for name in shown}
    assert not set(PINNED[distribution].split()) - ours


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


def _shown(files, name: str, size: int) -> bytes:
    """What a program gets for its icon."""
    path = next(f for f in files if re.fullmatch(rf"({size}|{ANY})/apps/{re.escape(name)}\.(svg|png)", f))
    while isinstance(files[path], Link):
        path = posixpath.normpath(posixpath.join(posixpath.dirname(path), files[path]))
    return files[path]


def test_a_bin_in_a_panel_is_as_large_as_the_others(built):
    """There Plasma asks for the ``-symbolic`` one, and enlarges the small picture if there is no other."""
    _, files = built
    have = {f.rpartition(".")[0] for f in files}
    for size in {f.split("/")[0] for f in have if f.endswith("/places/user-trash")}:
        assert {f"{size}/places/user-trash-symbolic", f"{size}/places/user-trash-full-symbolic"} <= have, size


def test_icons_in_low_bars_are_larger_than_small_ones(built):
    """Plasma has 22 pixels for them, and most sets had those of 16 with space around."""
    name, files = built
    wide = {}
    for size in (16, 22):
        found = [grid for _, grid in _pictures(files, size, "calculator terminal files settings software calendar disk")]
        sides = [max(len({x for row in grid for x, dot in enumerate(row) if dot}), sum(any(row) for row in grid)) for grid in found]
        wide[size] = sorted(sides)[len(sides) // 2] if sides else 0
    if not wide[16]:
        pytest.skip("not made of dots")
    assert wide[22] >= 18 and wide[22] > wide[16], (name, wide)


def test_browsers_can_be_told_apart(built):
    _, files = built
    for size in (16, 32):
        assert len({_shown(files, name, size) for name in ("microsoft-edge", "firefox", "google-chrome")}) == 3, size


def test_no_logos_of_others(built):
    """Of OpenOffice, Office, Windows and the browsers, which NsCDE and Chicago95 have at some sizes."""
    name, files = built
    there = {"CDE": (extras.NSCDE, "xdg/icons/NsCDE/{0}x{0}/apps/{1}.png", "xdg/icons/NsCDE/{0}x{0}/mimetypes/{1}.png"),
             "Windows": (extras.CHICAGO95, "Icons/Chicago95/apps/{0}/{1}.png", "Icons/Chicago95/mimes/{0}/{1}.png")}  # fmt: skip
    if name.split()[0] not in there or name == "Windows 3.1":
        return
    (_, commit), *places = there[name.split()[0]]
    logos = ("libreoffice-writer libreoffice-calc libreoffice-impress libreoffice-draw libreoffice-base libreoffice-math firefox "
             "google-chrome chromium libreoffice-database application-vnd.oasis.opendocument.presentation "
             "application-x-flash-video system-log-out system-switch-user").split()  # fmt: skip
    have = {content: path for path, content in files.items() if isinstance(content, bytes)}
    for size in (16, 32):
        for logo in logos:
            for place in places:
                file = extras.CACHE / commit / place.format(size, logo)
                if file.is_file():
                    drawn = pixels.svg(pixels.of_image(Image.open(file)))
                    assert file.read_bytes() not in have and drawn not in have, (logo, size)


def test_signs_on_pages_are_seen(built):
    name, files = built
    for path, content in files.items():
        if isinstance(content, bytes) and path.startswith("32/mimetypes/") and vectors._SHEET.encode() in content:
            page = re.search(rb'fill="(#[0-9a-f]{6})"', content)[1].decode()
            for sign in re.findall(rb'fill="none" stroke="(#[0-9a-f]{6})"', content):
                assert contrast(page, sign.decode()) >= 3, (name, path)


def _dots(content: bytes | Link | None, text: str = "#808080") -> list[list[str | None]]:
    """A picture made of dots, or nothing if it is another one."""
    if not isinstance(content, bytes) or b"crispEdges" not in content:
        return []
    size = int(re.search(rb'width="(\d+)"', content)[1])
    pad = -int(re.search(rb'viewBox="(-?\d+)', content)[1])
    grid: list[list[str | None]] = [[None] * size for _ in range(size)]
    for path in re.findall(r"<path [^>]*/>", content.decode()):
        colour = re.search(r'fill="(#\w{6})"', path)
        for x, y, long in re.findall(r"M(\d+) (\d+)h(\d+)", path):
            for i in range(int(long)):
                grid[int(y) + pad][int(x) + pad + i] = colour[1] if colour else text
    return grid


def _pictures(files, size: int, wanted: str = "", text: str = "#808080"):
    for kind, shown in names.shown().items():
        for name, places in shown.items():
            if not wanted or name in wanted.split():
                content = next((c for p in places if isinstance(c := files.get(f"{size}/{kind}/{p}.svg"), bytes)), None)
                if grid := _dots(content, text):
                    yield name, grid


def test_signs_are_not_as_bright_as_what_they_are_on(built):
    """White on cyan cannot be read. What is within two dots of the edge is the line around."""
    name, files = built
    signs = "terminal font unknown sound equation information question help"
    for size, wanted in ((16, signs), (32, signs + " studio monitor" + " browser" * (name == "CGA"))):
        for picture, grid in _pictures(files, size, wanted):
            if len({c for row in grid for c in row if c}) < 2:
                continue  # one colour, and holes in it
            inside = {(x, y) for y in range(2, size - 2) for x in range(2, size - 2)
                      if all(grid[y + j][x + i] for i in range(-2, 3) for j in range(-2, 3))}  # fmt: skip
            pairs = Counter((grid[y][x], grid[b][a]) for x, y in inside for a, b in ((x + 1, y), (x, y + 1)) if (a, b) in inside)
            assert sum(n for (a, b), n in pairs.items() if contrast(a, b) >= 2) >= size / 4, (name, picture, size)


def test_pictures_are_seen_on_their_ground(built):
    """Black lines are lost on black or dark blue."""
    name, files = built
    for view, text in {(t.view, t.colours["text"]) for t in themes().values() if t.recipe.icons == name}:
        for size in (16, 32):
            for picture, grid in _pictures(files, size, text=text):
                dots = Counter(c for row in grid for c in row if c)
                seen = sum(n for c, n in dots.items() if contrast(c, view) >= 1.7)
                assert seen >= min(size * size / 25, 0.09 * dots.total()), (name, picture, size, view)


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
        if name[1] == pixels.MIDDLE:  # made of those of 16
            continue
        grid = spectrum.painted(picture)
        for top in range(0, len(grid), 8):
            for left in range(0, len(grid), 8):
                block = {c for row in grid[top : top + 8] for c in row[left : left + 8] if c}
                assert len(block) <= 2, name


def test_the_spectrum_shows_what_is_on_pages():
    known = pixels.pictures("pixels.txt")
    for size in (16, 32):
        page = spectrum.painted(known["document", size])
        for name in ("letter", "sheet", "slides", "drawing", "equation"):
            assert sum(a != b for a, b in zip(sum(spectrum.painted(known[name, size]), []), sum(page, []), strict=True)) >= size / 2, name


def test_themes_name_sets_that_exist():
    for t in themes().values():
        if t.recipe.icons in SETS:
            assert re.fullmatch(r"Retheme-[\w.-]+-[0-9a-f]{7}", t.icons), t.id
            assert t.icons.endswith(icons.recorded()[t.recipe.icons])
        else:
            assert t.icons == t.recipe.icons
    assert set(icons.recorded()) == set(SETS)


FOLDERS = [(file, size) for file in ("pixels.txt", "macintosh.txt", "macos9.txt", "riscos.txt", "windows31.txt", "geoworks.txt", "os2.txt",
                                      "nextstep.txt", "gem.txt", "geos.txt", "amiga.txt")
           for size in (16, 20, 32, 40) if ("folder", 16 if size < 32 else 32) in pixels.pictures(file)]  # fmt: skip


@pytest.mark.parametrize(("file", "size"), FOLDERS)
def test_signs_do_not_touch_the_lines_of_a_folder(file, size):
    """They ran into the line below the tab, or into the one at the foot."""
    own, base = pixels.pictures(file), 16 if size < 32 else 32
    folder = own.get(("folder-plain", base)) or own["folder", base]
    folder = pixels.larger(folder, size) if size > base else folder
    free = pixels.front(folder)
    for name, at in pixels.pictures("pixels.txt"):
        if at == base and name.startswith("folder-") and name != "folder-open":
            sign = (pixels.best(folder, name) if size < 32 else pixels.settled(
                folder, {(x + (size - base) // 2, y + (size - base) // 2): c for (x, y), c in pixels.sign(name, base).items()}))  # fmt: skip
            beside = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if size > 16 else ((0, 0),)  # some fronts of 16 have only six rows
            around = {(x + i, y + j) for x, y in sign for i, j in beside}
            assert around <= free, (name, around - free)


def test_small_signs_are_large_enough_to_read():
    """They had four or five dots each way: a blot, next to folders twice as high."""
    for lines in (False, True):
        signs = pixels.signs(lines=lines)
        for (name, size), rows in signs.items():
            used = [(x, y) for y, row in enumerate(rows) for x, dot in enumerate(row) if dot == "#"]
            wide, high = (max(at[i] for at in used) - min(at[i] for at in used) + 1 for i in (0, 1))
            most = {14: (10, 6), 16: (10, 7), 20: (10, 8)}[size]
            assert set("".join(rows)) <= {"#", "."} and max(len(rows[0]) - wide, len(rows) - high) <= 1, (name, size)
            assert wide <= most[0] and most[1] - 1 <= high <= most[1] and wide >= 6, (name, size, wide, high)
        folders = {name for name, lines in vectors._lines().items() if lines.startswith("@folder @")}
        assert {name for name, _ in signs} == folders
        assert all((name, size) in signs for name in folders for size in (14, 16, 20))
    plain = pixels.pictures("pixels.txt")["folder", 16]
    for folder, least in ((plain, 6), (pixels.larger(plain), 8)):  # where most sets have them
        for name in folders - {"folder-network"}:  # those have a picture of a network
            rows = [y for _, y in pixels.best(folder, name)]
            assert max(rows) - min(rows) + 1 >= least - 1, (name, len(folder))


def test_small_signs_keep_away_from_the_edges_of_a_folder():
    """The frame of a picture was one pixel from the folder's edge, and looked like a part of it."""
    plain = pixels.pictures("pixels.txt")["folder", 16]
    for folder, room in ((plain, 1), (pixels.larger(plain), 2)):  # the front of the small one has eight rows
        free = pixels.front(folder)
        for name in {name for name, _ in pixels.signs()}:
            around = {(x + i, y + j) for x, y in pixels.best(folder, name) for i, j in ((room, 0), (-room, 0), (0, room), (0, -room))}
            assert around <= free, (name, len(folder))


@pytest.mark.parametrize(("size", "front", "middle"), [  # where it is free, in pixels from the top
    (16, (5, 15), vectors._SMALL[16][2]), (22, (6, 18), vectors._SMALL[22][2]),
    (16, (5, 15), vectors._WHOLE[16][1]), (22, (5, 17), vectors._WHOLE[22][1]),
])  # fmt: skip
def test_small_signs_keep_away_from_the_edges_of_a_shape(size, front, middle):
    for name in {name for name, _ in pixels.signs()}:
        rows = [int(y) // 2 for y in re.findall(r"M\d+ (\d+)h2", vectors.dots(name, size, middle))]
        assert front[0] + 2 <= min(rows) and max(rows) + 2 < front[1], (name, min(rows), max(rows))


#: where KDE puts previews of what is in a folder on its picture, in parts of its size: left, top, right and bottom
PREVIEWS = (1 / 13, 0.30, 12 / 13, 5 / 6)
#: the same with their corners, as it turns them by up to eight degrees
TURNED = (1.7 / 32, 8 / 32, 30.3 / 32, 28.3 / 32)
#: folders like their originals, which are not as wide or as high as that
NARROW = {"IRIX", "IRIX dark", "BeOS", "Mac OS 9", "OS2 Warp", "Windows 7", "GeoWorks", "Workbench"}


def _extent(picture: bytes) -> tuple[float, float, float, float]:
    """What a drawing covers, in parts of its size: left, top, right and bottom of its paths, with the lines around them."""
    root = ET.fromstring(picture)
    x0, y0, wide, high = map(float, root.get("viewBox").split())
    boxes = []

    def walk(part: ET.Element, dx: float, dy: float, line: float) -> None:
        moved = re.fullmatch(r"translate\((\S+?)[ ,](\S+)\)", part.get("transform", "translate(0 0)"))
        dx, dy = dx + float(moved[1]), dy + float(moved[2])
        line = float(part.get("stroke-width", line)) if float(part.get("stroke-opacity", 1)) == 1 else 0
        x = y = 0.0
        for command, text in re.findall(r"([A-Za-z])([^A-Za-z]*)", part.get("d", "")):
            n = [float(v) for v in re.findall(r"-?(?:\d+\.?\d*|\.\d+)", text)]
            own, kind = command.islower(), command.lower()
            for at in range(0, len(n), step := {"h": 1, "v": 1, "a": 7, "c": 6, "q": 4, "s": 4}.get(kind, 2)):
                here = n[at : at + step]
                x = x if kind == "v" else here[-1 if kind == "h" else -2] + own * x
                y = y if kind == "h" else here[-1] + own * y
                boxes.append((x + dx - line / 2, y + dy - line / 2, x + dx + line / 2, y + dy + line / 2))
        for inner in part:
            walk(inner, dx, dy, line)

    walk(root, -x0, -y0, 0)
    return tuple(f(box[i] for box in boxes) / (high if i % 2 else wide) for i, f in enumerate((min, min, max, max)))


def _places(files, size: str, icon: str) -> bytes:
    path = next(p for end in ("svg", "png") if (p := f"{size}/places/{icon}.{end}") in files)
    while isinstance(files[path], Link):
        path = posixpath.normpath(posixpath.join(posixpath.dirname(path), files[path]))
    return files[path]


def test_previews_do_not_stick_out_of_a_folder(built):
    """Dolphin shows what is in a folder on its picture: it was wider than ours, and lower."""
    name, files = built
    size = files.get("128", "64")  # it takes that one, which is the same as a smaller one in most sets
    if name in NARROW or not (picture := _places(files, size, "folder")).startswith(b"<"):
        pytest.skip("like the original")
    left, top, right, bottom = _extent(picture)
    there = TURNED if b'viewBox="0 0 32 32"' in picture and b"crisp" not in picture else PREVIEWS
    slack = 1 / 128
    assert left <= there[0] + slack and top <= there[1] and right >= there[2] - slack and bottom >= there[3], (left, top, right, bottom)


TILES = ["Gruvbox light", "Nord", "WOPR light", "High contrast", "Electronic paper", "Magi"]


@pytest.mark.parametrize("name", TILES)
def test_previews_do_not_cover_a_folders_tab(name):
    """It has another colour than the front, and a picture that begins on it seems to be in the wrong place."""
    back, front = re.findall(rb"<path [^>]*/>", _places(SETS[name](), "64", "folder"))
    left, top, right, bottom = _extent(b'<svg viewBox="0 0 32 32">' + front + b"</svg>")
    assert left <= TURNED[0] and top <= TURNED[1] and right >= TURNED[2] and bottom >= TURNED[3], (left, top, right, bottom)
    assert _extent(b'<svg viewBox="0 0 32 32">' + back + b"</svg>")[1] <= top - 4 / 32, "the tab is still there"


@pytest.mark.parametrize("name", TILES)
def test_places_that_are_folders_have_signs_of_one_colour(name):
    """The desktop and the network were tiles with a light sign among folders with dark ones."""
    files = SETS[name]()

    def colours(size: str, icon: str) -> set[bytes]:
        return set(re.findall(rb"#[0-9a-f]{6}", _places(files, size, icon)))

    for size in ("16", "22", "32", "64"):
        assert len({frozenset(colours(size, icon)) for icon in ("folder-documents", "user-desktop", "network-workgroup", "user-home")}) == 1


@pytest.mark.parametrize(("size", "front", "middle", "room"), [(32, (12, 27), (2, 29), 2), (20, (8, 17), (1, 18), 2), (16, (7, 13), (1, 14), 1)])
def test_signs_on_the_folders_of_veranda_have_room(size, front, middle, room):
    """Some of its own touched the lines, and so did ours: a dot is free, or two where there is room, between a sign and the front's
    edges. The shade and the light at its sides are not counted."""
    drawn = veranda.pictures()
    plain = drawn["folder", size]
    for name in {name for name, _ in drawn if name.startswith("folder-")} - {"folder-open"}:
        sign = pixels.added(plain, drawn[name, size])
        rows, columns = {y for _, y in sign}, {x for x, _ in sign}
        assert front[0] + room <= min(rows) and max(rows) <= front[1] - room, (name, min(rows), max(rows))
        assert middle[0] + room <= min(columns) and max(columns) <= middle[1] - room, (name, min(columns), max(columns))


def test_veranda_has_its_own_colours_in_the_dark():
    """It halves each part of a colour, of which it has sixteen; its lines are pale."""
    assert veranda.DARK["y"] == "#777722" and veranda.DARK["b"] == "#224466" and veranda.DARK["o"] == "#777777"
    assert veranda.DARK["#"] == "#eeeeff" and set(veranda.DARK) == set(veranda.COLOURS)


def test_a_bar_of_16_pixels_has_sharp_symbols():
    """Breeze has wireless networks, notifications and more at 22 only: scaled down, their lines were grey."""
    for name in ("Veranda", "Veranda dark"):
        files = SETS[name]()
        for symbol in ("network-wireless-80-locked", "network-wired-activated", "network-bluetooth-activated", "notification-inactive-symbolic",
                       "klipper-symbolic", "network-unavailable", "network-offline", "update-none", "network-wireless-connected-75"):  # fmt: skip
            assert any(f"16/{kind}/{symbol}.svg" in files for kind in ("status", "apps", "actions")), (name, symbol)
    for picture in tray.pictures().values():
        assert len(picture) == 16 and {len(row) for row in picture} == {16} and any("#" in row for row in picture)
    shut, open_ = tray.pictures()["status/network-wireless-60-locked"], tray.pictures()["status/network-wireless-60"]
    assert shut[:9] == open_[:9] and shut[10:] != open_[10:]


@pytest.mark.parametrize("size", [48, 64])
def test_the_folders_of_pc_geos_are_whole(size):
    """A black line above the tab, and a grey shadow below."""
    rows = [set(row) - {"."} for row in pixels.pictures("geoworks.txt")["folder", size] if set(row) != {"."}]
    assert rows[0] == {"#"} and rows[-1] == {"-"} and len(rows) == size * 5 // 8


def test_folders_with_a_sign_have_it_at_all_sizes(built):
    """Chicago95 has a mere folder for music at 22 pixels."""
    _, files = built
    for size in {f.split("/")[0] for f in files if re.fullmatch(r"\w+/places/folder\.\w+", f)}:
        def shown(name, size=size):
            path = next(f"{size}/places/{name}.{end}" for end in ("svg", "png") if f"{size}/places/{name}.{end}" in files)
            while isinstance(files[path], Link):
                path = posixpath.normpath(posixpath.join(posixpath.dirname(path), files[path]))
            return files[path]

        for name in ("documents", "music", "pictures", "videos", "download", "templates", "publicshare"):
            assert shown(f"folder-{name}") != shown("folder"), (size, name)


def test_signs_made_of_lines_have_room_on_a_folder():
    """The front of a folder is from 3 to 29 and from 12 to 27, and lines are two wide."""
    for name, lines in vectors._lines().items():
        if name[0] != "@" or name in ("@folder", "@page", "@circle"):
            continue
        x = y = 0.0
        for command, text in re.findall(r"([A-Za-z])([^A-Za-z]*)", vectors.path(name, size=32)):
            n = [float(part) for part in re.findall(r"-?(?:\d+\.?\d*|\.\d+)", text)]
            step = {"h": 1, "v": 1, "a": 7}.get(command, 2)
            for at in range(0, len(n), step):
                part = n[at : at + step]
                if command == "M":
                    x, y = part
                else:
                    x += 0 if command == "v" else part[-1] if command == "h" else part[-2]
                    y += 0 if command == "h" else part[-1]
                assert 8 <= x <= 24 and 14 <= y <= 24, (name, lines, x, y)


def test_what_is_made_larger_keeps_its_lines():
    """Of 16 pixels, 14 or 15 are used: they become 18 or 19, with lines as thin as before."""
    box = ("." * 16, *("." + row + "." for row in ("#" * 14, *["#" + "o" * 12 + "#"] * 12, "#" * 14)), "." * 16)
    larger = pixels.larger(box)
    assert larger == ("." * 20, "." + "#" * 18 + ".", *[".#" + "o" * 16 + "#."] * 16, "." + "#" * 18 + ".", "." * 20)
    dots = tuple("".join("#" if (x + y) % 2 else "o" for x in range(16)) for y in range(16))
    assert pixels.larger(dots) == tuple("".join("#" if (x + y) % 2 else "o" for x in range(20)) for y in range(20))
    for (name, size), picture in pixels.pictures("pixels.txt").items():
        if size == 16:
            larger = pixels.larger(picture)
            assert {len(row) for row in larger} == {len(larger)} == {20}, name
            assert {c for row in picture for c in row} == {c for row in larger for c in row}, name


def test_lines_stay_sharp_at_twenty_pixels():
    """Those of 16 are at odd numbers, which are the middle of a pixel. At 20 they have to be there again."""

    def blurred(d: str) -> int:
        points = [tuple(map(float, p)) for p in re.findall(r"[ML](-?[\d.]+) (-?[\d.]+)", d)]
        assert points and all(0 <= v <= 40 for p in points for v in p), d
        return sum((a[0] if a[0] == b[0] else a[1]) % 2 != 1 for a, b in itertools.pairwise(points) if a[0] == b[0] or a[1] == b[1])

    for name in vectors._lines():
        d = vectors.path(name)
        assert blurred(vectors.fitted(d, 22)) <= blurred(vectors.fitted(d, 16)), name
