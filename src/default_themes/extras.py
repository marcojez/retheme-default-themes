"""What the themes need besides their own files: icon sets, pointers and complete fonts, most by others.

They go into the packs, each with its licence, and are not part of a theme's version. Our own icon sets
and those that we change are made by ``icons``, from sources that are listed here too. Each source is
pinned: by its commit, which git checks, or by a checksum. They are fetched once and kept in ``.cache``.
"""

from __future__ import annotations

import functools
import hashlib
import os
import shutil
import subprocess
import urllib.request
import zipfile
from collections.abc import Callable
from importlib import resources
from pathlib import Path

from default_themes import icons
from default_themes.icons.sets import SETS
from default_themes.theme import IOSEVKA, Theme

CACHE = Path(__file__).resolve().parents[2] / ".cache"

ICONS = "data/icons"
FONTS = "data/fonts"
WE10X = ("https://github.com/yeyushengfan258/We10X-icon-theme", "0f52ff2dce554146f8f76ab2c7a5968fd773400d")
OXYGEN = ("https://github.com/KDE/oxygen", "953a891ff8b14efcd26d6fe5b30563459134cca9")
BREEZE = ("https://github.com/KDE/breeze-icons", "a806a2dbc75b9d7d089c2d0053bc5db46a31340a")
CHICAGO95 = ("https://github.com/grassmunk/Chicago95", "5da19b8b1e2a886ebf6628403023d5fac3acc3ee")
WINFILE = ("https://github.com/microsoft/winfile", "b25c3426d88858b7612cc25fedfbe63d4649e305")
EMUTOS = ("https://github.com/emutos/emutos", "e970bd4b847c272124e5b1cab719b0de650b5b5e")
HAIKU = ("https://github.com/darealshinji/haiku-icons", "ccf434a0cf31aae47cc8aac91934651619c1b9b2")
CDE = ("https://github.com/cdesktopenv/cde", "d35c607e3a722201c6cd3213491a9483d40ef13e")
NSCDE = ("https://github.com/NsCDE/NsCDE", "2d26bbece7e9c0dbee31bfe23ebfc1e1c88792bd")
DEJAVU = ("https://github.com/dejavu-fonts/dejavu-fonts/releases/download/version_2_37/"
          "dejavu-fonts-ttf-2.37.zip", "7576310b219e04159d35ff61dd4a4ec4cdba4f35c00e002a136f00e96a908b0a")  # fmt: skip
IBM3270 = ("https://github.com/rbanffy/3270font/releases/download/v3.0.1/3270_fonts_d916271.zip",
           "623fb815b16d6c4940b5014a21c5474ef6cddb02c325d03f153341b676b4cffa")  # fmt: skip


def _checkout(source: tuple[str, str], *folders: str) -> Path:
    """These folders of a repository at a commit."""
    address, commit = source
    target = CACHE / commit
    if not target.is_dir():
        work = CACHE / f"{commit}.part"
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir(parents=True)

        def git(*args: str) -> None:
            env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}
            subprocess.run(["git", "-C", str(work), *args], check=True, env=env)

        git("init", "-q")
        git("remote", "add", "origin", address)
        git("sparse-checkout", "set", "--no-cone", *folders)
        git("fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", commit)
        git("-c", "advice.detachedHead=false", "checkout", "-q", commit)
        work.rename(target)
    return target


def _archive(source: tuple[str, str]) -> zipfile.ZipFile:
    address, checksum = source
    target = CACHE / f"{checksum}.zip"
    if not target.is_file():
        CACHE.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(address, timeout=60) as answer:
            content = answer.read()
        if hashlib.sha256(content).hexdigest() != checksum:
            raise SystemExit(f"{address} is not the file it was")
        target.write_bytes(content)
    return zipfile.ZipFile(target)


# ------------------------------------------------------------------ what there is


def _we10x(out: Path) -> None:
    """Its default variant, as its install.sh puts it together."""
    top = _checkout(WE10X, "/src/", "/links/", "/COPYING", "/AUTHORS")
    kinds = ("actions", "animations", "apps", "categories", "devices", "emotes", "emblems", "mimes",
             "places", "preferences")  # fmt: skip
    out.mkdir(parents=True)
    for file in (top / "COPYING", top / "AUTHORS", top / "src/index.theme"):
        shutil.copy(file, out)
    for kind in kinds:
        shutil.copytree(top / "src" / kind, out / kind, symlinks=True)
    for size in ("16", "22", "24", "32", "symbolic"):
        shutil.copytree(top / "src/status" / size, out / "status" / size, symlinks=True)
    for name in ("user-trash-dark.svg", "user-trash-full-dark.svg"):
        (out / "places/scalable" / name).unlink(missing_ok=True)
    for kind in (*(k for k in kinds if k != "animations"), "status"):
        for link in sorted((top / "links" / kind).rglob("*")):
            target = out / kind / link.relative_to(top / "links" / kind)
            if link.is_symlink() or link.is_file():  # some replace a file, as cp does
                target.parent.mkdir(parents=True, exist_ok=True)
                target.unlink(missing_ok=True)
                shutil.copy(link, target, follow_symlinks=False)
    if not (out / "preferences/22").exists():
        (out / "preferences/22").symlink_to("32")
    for kind in (*kinds, "status"):
        (out / f"{kind}@2x").symlink_to(kind)
    for path in sorted(out.rglob("*")):  # a few lead nowhere in the original, too
        if path.is_symlink() and not path.exists():
            path.unlink()


def breeze() -> Path:
    """Plasma's own icons, of which ``tools/build_icons.py`` makes pixels."""
    folders = (f"/icons/{kind}/{size}/" for kind in ("actions", "status", "devices", "places", "apps",
               "emblems", "categories", "preferences", "mimetypes") for size in (16, 22, 32, 64))  # fmt: skip
    return _checkout(BREEZE, *folders, "/COPYING-ICONS", "/COPYING.LIB")


def winfile() -> Path:
    """Windows File Manager as Microsoft published it, with the pictures it always had."""
    return _checkout(WINFILE, "/src/*.bmp", "/src/*.ico", "/LICENSE")


def chicago95() -> Path:
    """The icons of Chicago95, of which ``icons/chicago95.py`` makes a set for KDE."""
    return _checkout(CHICAGO95, "/Icons/Chicago95/", "/CREDITS") / "Icons/Chicago95"


def emutos() -> Path:
    """The free system for the Atari ST, with the icons of its desktop."""
    return _checkout(EMUTOS, "/desk/icon.rsc", "/doc/license.txt")


def haiku() -> Path:
    """Haiku's icons as SVG."""
    return _checkout(HAIKU, "/svg/", "/LICENSE")


def cde() -> Path:
    """The original icons of CDE, of which ``icons/cde.py`` makes a set for each palette."""
    return _checkout(CDE, "/cde/programs/icons/*.pm", "/cde/COPYING") / "cde/programs/icons"


def nscde() -> Path:
    """What NsCDE adds to them for programs of today."""
    sizes = (f"/xdg/icons/NsCDE/{size}x{size}/" for size in (16, 22, 24, 32, 48))
    return _checkout(NSCDE, *sizes, "/COPYING") / "xdg/icons/NsCDE"


def _kde_classic(out: Path) -> None:
    top = _checkout(OXYGEN, "/cursors/KDE_Classic/", "/cursors/LICENSE")
    shutil.copytree(top / "cursors/KDE_Classic", out, symlinks=True)
    shutil.copy(top / "cursors/LICENSE", out / "LICENSE")


def _dejavu(family: str) -> Callable[[Path], None]:
    def make(out: Path) -> None:
        out.mkdir(parents=True)
        with _archive(DEJAVU) as z:
            top = z.namelist()[0].partition("/")[0]
            (out / "LICENSE").write_bytes(z.read(f"{top}/LICENSE"))
            for style in ("", "-Bold", "-Oblique", "-BoldOblique"):
                (out / f"{family}{style}.ttf").write_bytes(z.read(f"{top}/ttf/{family}{style}.ttf"))

    return make


def _ibm3270(out: Path) -> None:
    out.mkdir(parents=True)
    with _archive(IBM3270) as z:
        for name in ("LICENSE.txt", "3270-Regular.ttf"):
            (out / name).write_bytes(z.read(name))


def _iosevka(out: Path) -> None:
    """Ours: it is cut down and renamed (``tools/build_fonts.py``)."""
    with resources.as_file(resources.files("default_themes").joinpath("data/iosevka")) as folder:
        shutil.copytree(folder, out)


#: what a theme names -> where it goes, and what puts it together there
KINDS: dict[str, tuple[str, Callable[[Path], None]]] = {
    "We10X": (f"{ICONS}/We10X", _we10x),
    "KDE_Classic": (f"{ICONS}/KDE_Classic", _kde_classic),
    "DejaVu Sans": (f"{FONTS}/DejaVuSans", _dejavu("DejaVuSans")),
    "DejaVu Sans Mono": (f"{FONTS}/DejaVuSansMono", _dejavu("DejaVuSansMono")),
    "DejaVu Sans Condensed": (f"{FONTS}/DejaVuSansCondensed", _dejavu("DejaVuSansCondensed")),
    "IBM 3270": (f"{FONTS}/IBM3270", _ibm3270),
    IOSEVKA: (f"{FONTS}/RethemeIosevka", _iosevka),
}
#: what comes with Plasma
PLASMA = {"breeze", "breeze-dark", "breeze_cursors", "Breeze_Light"}


def names(t: Theme) -> list[str]:
    """What it names that is neither its own nor Plasma's."""
    r = t.recipe
    return [n for n in dict.fromkeys((r.icons, r.cursors, *r.needs)) if n and n not in PLASMA]


def contents(t: Theme) -> dict[str, Path]:
    """Portable names, and the folders with what goes there."""
    out = {}
    for name in names(t):
        if name in SETS:
            place, make = f"{ICONS}/{icons.folder(name)}", functools.partial(icons.make, name)
        else:
            place, make = KINDS[name]
        folder = CACHE / "made" / Path(place).name
        shutil.rmtree(folder, ignore_errors=True)
        folder.parent.mkdir(parents=True, exist_ok=True)
        make(folder)
        out[place] = folder
    return out


def elsewhere(t: Theme) -> list[str]:
    return ["the widget style Kvantum for Qt 6 (Debian, Ubuntu: qt6-style-kvantum)"]
