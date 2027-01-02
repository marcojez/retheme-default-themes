"""The files a theme consists of, and its versions."""

import io
import json
import re
import subprocess
import sys
from importlib import resources
from pathlib import Path

import pytest
from PIL import Image

from default_themes import extras, make
from default_themes.draw import wallpaper
from default_themes.theme import themes
from retheme import archive, show, store

ROOT = Path(__file__).parents[1]


def test_themes_are_recorded_as_they_are_drawn_now():
    """Otherwise run tools/record_versions.py (at the very end: each change makes a version)."""
    run = subprocess.run([sys.executable, ROOT / "tools/build.py", "--check"], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr


def test_releases_of_one_day_have_different_times():
    """The twelfth one was to come out at 24 o'clock, and did not."""
    sys.path.insert(0, str(ROOT / "tools"))
    from build import moment

    moments = [moment("2026.12.30" + (f".{n}" if n else "")) for n in range(60)]
    assert moments == sorted(set(moments)) and moments[-1] < moment("2026.12.31")
    assert moments[11] == "2026-12-30T23:00:00+00:00"  # in packs that are out


def test_the_record():
    record = make.record()
    assert set(record) == set(themes())
    for versions in record.values():
        assert versions and all(re.fullmatch("[0-9a-f]{64}", h) for h in versions)
        assert all(r == "next" or re.fullmatch(r"\d{4}\.\d\d?\.\d\d?(\.\d+)?", r) for r in versions.values())


def test_a_theme_can_be_stored_and_only_has_files_of_its_own(home):
    for name in ("amiga", "grid", "win95"):
        t = themes()[name]
        content = make.files(t)
        v, _ = store.put(make.version(t, content), content)
        assert store.damage(v) == [] and all(archive.OWN.fullmatch(n) for n in v.assets)
        lacks = [x.text for x in store.missing(store.follow(v)[0], {})]
        packed = f"icon theme “{t.icons}” is not installed"  # extras.py adds that, and the fonts
        assert not [x for x in lacks if "etheme" in x and not x.startswith("font") and x != packed]
        for path in (p for p in v.folder.rglob("*") if p.is_file() and p.name != "theme.json"):
            assert b"@VERSION@" not in path.read_bytes() and "@VERSION@" not in str(path)


def test_words_for_every_part_of_every_theme():
    for t in themes().values():
        layer = make.manifest(t)
        assert all(show.words(layer, p) for p in layer.parts), t.id
        assert "gap" not in show.words(layer, "look.titlebars.buttons"), t.id


def test_wallpapers_are_pictures():
    files = wallpaper.build(themes()["lcars"])
    for size in ("3840x2160", "1920x1080"):
        assert files[f"contents/images/{size}.png"].startswith(b"\x89PNG")


def test_every_theme_has_previews():
    from default_themes.draw import preview

    for t in themes().values():
        assert set(preview.build(t)) == {
            "contents/previews/preview.png", "contents/previews/fullscreenpreview.jpg"
        }, t.id  # fmt: skip


def test_font_files_match_the_recipes():
    for t in themes().values():
        for path in map(Path, make.fonts(t)):
            if path.suffix == ".ttf":
                source = str(make.resources.files("default_themes").joinpath("data/fonts", path.name))
                out = subprocess.run(["fc-scan", "-f", "%{family}\n", source], text=True,
                                     capture_output=True, check=True).stdout  # fmt: skip
                used = {f.family for f in (t.recipe.ui, t.recipe.title, t.recipe.mono)}
                assert out.strip() in used


def test_everything_a_theme_names_is_in_its_pack():
    """Or comes with Plasma, or is said to be needed from elsewhere."""
    plasma = {"breeze", "breeze-dark", "breeze_cursors", "Breeze_Light"}
    for t in themes().values():
        said = " ".join(extras.elsewhere(t))
        for name in filter(None, (t.recipe.icons, t.recipe.cursors, *t.recipe.needs)):
            assert name in plasma or name in extras.names(t) or name.split()[0] in said, (t.id, name)
        own = {f.name for f in make.resources.files("default_themes").joinpath("data/fonts").iterdir()}
        assert set(t.recipe.fonts) <= own


@pytest.mark.parametrize("name", wallpaper.FINISHED)
def test_finished_wallpapers_are_sharp_and_say_where_they_come_from(name):
    t, (file, about) = themes()[name], wallpaper.FINISHED[name]
    files = wallpaper.build(t)
    for size in ((3840, 2160), (1920, 1080)):
        assert Image.open(io.BytesIO(files[f"contents/images/{size[0]}x{size[1]}.jpg"])).size == size
    assert json.loads(files["metadata.json"])["KPlugin"]["Description"] == about
    assert f"`{file}`" in resources.files("default_themes").joinpath("data/wallpapers/README.md").read_text()


@pytest.mark.parametrize("name", wallpaper.MORE)
def test_other_wallpapers_are_in_the_theme_under_a_name_of_their_own(name):
    t = themes()[name]
    others = wallpaper.others(t)
    about = [json.loads(f["metadata.json"])["KPlugin"] for f in (wallpaper.build(t), *others.values())]
    assert [a["Id"] for a in about[1:]] == list(others) and len(others) == len(wallpaper.MORE[name])
    assert all("Marcin Spoczynski" in a["Description"] for a in about) or not name.startswith("veranda")  # the pictures are after those of Veranda
    assert len({a["Id"] for a in about}) == len({a["Name"] for a in about}) == len(about)
    for folder, files in others.items():
        assert archive.OWN.match(f"data/wallpapers/{folder}") and any("3840x2160" in f for f in files)
