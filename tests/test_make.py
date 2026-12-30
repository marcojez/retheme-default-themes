"""The files a theme consists of, and its versions."""

import re
import subprocess
import sys
from pathlib import Path

from default_themes import extras, make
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
    from default_themes.draw import wallpaper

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
