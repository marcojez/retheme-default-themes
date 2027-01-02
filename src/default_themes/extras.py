"""What the themes need besides their own files: icons, pointers and complete fonts, most by others.

They go into the packs, each with its licence, and are not part of a theme's version. Our own icon sets
and those that we change are made by ``icons``, from sources that are listed here too. Each source is
pinned: by its commit, which git checks, or by a checksum. They are fetched once and kept in ``.cache``.
"""

from __future__ import annotations

import fcntl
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
from default_themes.draw.fontconfig import BLANK, LOOSE
from default_themes.icons.sets import SETS
from default_themes.theme import (
    APPLE, ARCHIVO, ATKINSON, ATKINSON_MONO, BAY, BEAM, BEDSTEAD, CAMPUS, CAMPUS_QUAD, CAMPUS_SLIM, CGA, GATE, GATE_MONO, IBM3270,
    IOSEVKA,    KODE, MDA_TALL, MERLIN, MSX, OPERATOR, OPERATOR_MONO, PLEX, PLEX_MONO, PLEX_NARROW, PLEX_SERIF, PRAIRIE, SANS_BOLD, SCREEN,
    SLANTED, SWISS, SYSTEM, VDU, VGA_TALL, WIDE_SLAB, Theme,
)  # fmt: skip

CACHE = Path(__file__).resolve().parents[2] / ".cache"

ICONS = "data/icons"
FONTS = "data/fonts"
OXYGEN = ("https://github.com/KDE/oxygen", "953a891ff8b14efcd26d6fe5b30563459134cca9")
OXYGEN_ICONS = ("https://github.com/KDE/oxygen-icons", "afb80e6930b130116ea379c9f1867fac8ebb9665")
BREEZE = ("https://github.com/KDE/breeze-icons", "a806a2dbc75b9d7d089c2d0053bc5db46a31340a")
CHICAGO95 = ("https://github.com/grassmunk/Chicago95", "5da19b8b1e2a886ebf6628403023d5fac3acc3ee")
WINFILE = ("https://github.com/microsoft/winfile", "b25c3426d88858b7612cc25fedfbe63d4649e305")
EMUTOS = ("https://github.com/emutos/emutos", "e970bd4b847c272124e5b1cab719b0de650b5b5e")
PCGEOS = ("https://github.com/bluewaysw/pcgeos", "83f288f8364120952a4e6cffe71bf395d1f57724")
VERANDA = ("https://github.com/veranda-x16/veranda", "d658bdfac20e3e14b5af37120839b83ab7c72d70")
HAIKU = ("https://github.com/darealshinji/haiku-icons", "ccf434a0cf31aae47cc8aac91934651619c1b9b2")
CDE = ("https://github.com/cdesktopenv/cde", "d35c607e3a722201c6cd3213491a9483d40ef13e")
NSCDE = ("https://github.com/NsCDE/NsCDE", "2d26bbece7e9c0dbee31bfe23ebfc1e1c88792bd")
DEJAVU = ("https://github.com/dejavu-fonts/dejavu-fonts/releases/download/version_2_37/"
          "dejavu-fonts-ttf-2.37.zip", "7576310b219e04159d35ff61dd4a4ec4cdba4f35c00e002a136f00e96a908b0a")  # fmt: skip
IBM_PLEX = ("https://github.com/IBM/plex", "63f350c122ddcf6d36be39d1a363bb623e45533a")
HYPERLEGIBLE = ("https://github.com/googlefonts/atkinson-hyperlegible-next", "7925f50f649b3813257faf2f4c0b381011f434f1")
HYPERLEGIBLE_MONO = ("https://github.com/googlefonts/atkinson-hyperlegible-next-mono", "154d50362016cc3e873eb21d242cd0772384c8f9")
ARCHIVO_NARROW = ("https://github.com/Omnibus-Type/ArchivoNarrow", "9793ec77b6682a26bc7a6ed523ca65cc3cb90aec")
KODE_MONO = ("https://github.com/isaozler/kode-mono", "e406ab730760dcd351f2f8d18764ab41b6eb0ab0")


def _checkout(source: tuple[str, str], *folders: str) -> Path:
    """These folders of a repository at a commit."""
    address, commit = source
    target = CACHE / commit

    def git(where: Path, *args: str) -> None:
        env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}
        subprocess.run(["git", "-C", str(where), *args], check=True, env=env)

    CACHE.mkdir(parents=True, exist_ok=True)
    with (CACHE / f"{commit}.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)  # sets are made at the same time, and some need the same repository
        if not target.is_dir():
            work = CACHE / f"{commit}.part"
            shutil.rmtree(work, ignore_errors=True)
            work.mkdir(parents=True)
            git(work, "init", "-q")
            git(work, "remote", "add", "origin", address)
            git(work, "sparse-checkout", "set", "--no-cone", *folders)
            git(work, "fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", commit)
            git(work, "-c", "advice.detachedHead=false", "checkout", "-q", commit)
            work.rename(target)
        elif more := [f for f in folders if f[0] != "/" and not (target / f).exists()]:  # another font of the same project
            git(target, "sparse-checkout", "add", *(f"/{f}" for f in more))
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


def pcgeos(*sheets: str) -> Path:
    """GEOS for PCs, with sheets of its icons."""
    return _checkout(PCGEOS, *(f"/{sheet}" for sheet in sheets), "/LICENSE.txt")


def veranda() -> Path:
    """A desktop for the Commander X16, with its icons as text."""
    return _checkout(VERANDA, "/shell/icons3.txt", "/shell/icons3s.txt", "/apps/**/icon.txt", "/LICENSE")


def haiku() -> Path:
    """Haiku's icons as SVG."""
    return _checkout(HAIKU, "/svg/", "/LICENSE")


def oxygen_icons() -> Path:
    """The icons of KDE 4, of the same years as Windows Vista and 7."""
    folders = (f"/{size}x{size}/" for size in (16, 22, 32, 48, 64, 128))
    return _checkout(OXYGEN_ICONS, *folders, "/AUTHORS", "/COPYING", "/COPYING.LIB")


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


def _styles(source: tuple[str, str], licence: str, fonts: str,
            styles: tuple[str, ...] = ("Regular", "Bold", "Italic", "BoldItalic")) -> Callable[[Path], None]:  # fmt: skip
    """The usual styles of a family, unchanged. ``fonts``: the files' path up to the style."""

    def make(out: Path) -> None:
        files = [licence, *(f"{fonts}-{style}.ttf" for style in styles)]
        top = _checkout(source, *files)
        out.mkdir(parents=True)
        for file in files:
            shutil.copy(top / file, out)

    return make


def _ours(name: str, without: str = "") -> Callable[[Path], None]:
    """A folder of ``data`` with fonts, most of them made by ``tools/build_fonts.py``, and their licence."""

    def make(out: Path) -> None:
        with resources.as_file(resources.files("default_themes").joinpath(f"data/{name}")) as folder:
            shutil.copytree(folder, out, ignore=shutil.ignore_patterns(without) if without else None)

    return make


#: what a theme names -> where it goes, and what puts it together there
KINDS: dict[str, tuple[str, Callable[[Path], None]]] = {
    "KDE_Classic": (f"{ICONS}/KDE_Classic", _kde_classic),
    "DejaVu Sans": (f"{FONTS}/DejaVuSans", _dejavu("DejaVuSans")),
    "DejaVu Sans Mono": (f"{FONTS}/DejaVuSansMono", _dejavu("DejaVuSansMono")),
    "DejaVu Sans Condensed": (f"{FONTS}/DejaVuSansCondensed", _dejavu("DejaVuSansCondensed")),
    IBM3270: (f"{FONTS}/Retheme3270", _ours("ibm3270")),
    IOSEVKA: (f"{FONTS}/RethemeIosevka2", _ours("iosevka")),
    SWISS: (f"{FONTS}/RethemeSwiss4", _ours("swiss")),
    SANS_BOLD: (f"{FONTS}/RethemeSansBold2", _ours("sans")),
    WIDE_SLAB: (f"{FONTS}/RethemeWideSlab4", _ours("slab")),
    KODE: (f"{FONTS}/KodeMono", _styles(KODE_MONO, "OFL.txt", "fonts/ttf/KodeMono", ("Regular", "Bold"))),
    ARCHIVO: (f"{FONTS}/ArchivoNarrow", _styles(ARCHIVO_NARROW, "OFL.txt", "fonts/ttf/ArchivoNarrow",
                                                ("Regular", "Medium", "Bold", "Italic", "BoldItalic"))),
    BLANK: (f"{FONTS}/RethemeBlank", _ours("blank")),
    APPLE: (f"{FONTS}/RethemeApple2", _ours("apple")),
    GATE: (f"{FONTS}/RethemeGateSans", _ours("gate", without="*Mono*")),
    GATE_MONO: (f"{FONTS}/RethemeGateMono", _ours("gate", without="*Sans*")),
    CAMPUS: (f"{FONTS}/RethemeCampus", _ours("campus")),
    CAMPUS_QUAD: (f"{FONTS}/RethemeCampusQuad", _ours("quad")),
    CAMPUS_SLIM: (f"{FONTS}/RethemeCampusSlim", _ours("slim")),
    BAY: (f"{FONTS}/RethemeBay", _ours("bay")),
    PRAIRIE: (f"{FONTS}/RethemePrairie", _ours("prairie")),
    CGA: (f"{FONTS}/RethemeCga", _ours("cga")),
    VGA_TALL: (f"{FONTS}/RethemeVgaTall", _ours("tall", without="*Mda*")),
    MDA_TALL: (f"{FONTS}/RethemeMdaTall", _ours("tall", without="*Vga*")),
    MSX: (f"{FONTS}/RethemeMsx2", _ours("msx")),
    VDU: (f"{FONTS}/RethemeVdu3", _ours("vdu")),
    SYSTEM: (f"{FONTS}/RethemeSystem3", _ours("system")),
    SCREEN: (f"{FONTS}/RethemeScreen3", _ours("screen")),
    MERLIN: (f"{FONTS}/RethemeMerlin3", _ours("merlin")),
    SLANTED: (f"{FONTS}/RethemeSwissSlanted3", _ours("slanted")),
    BEAM: (f"{FONTS}/RethemeBeam", _ours("beam")),
    BEDSTEAD: (f"{FONTS}/RethemeBedstead", _ours("bedstead")),
    OPERATOR: (f"{FONTS}/RethemeOperator2", _ours("operator", without="*Mono*")),
    OPERATOR_MONO: (f"{FONTS}/RethemeOperatorMono2", _ours("operator", without="RethemeOperator2-*")),
    PLEX: (f"{FONTS}/IBMPlexSans", _styles(IBM_PLEX, "packages/plex-sans/LICENSE.txt",
                                           "packages/plex-sans/fonts/complete/ttf/IBMPlexSans")),
    PLEX_NARROW: (f"{FONTS}/IBMPlexSansCondensed",
                  _styles(IBM_PLEX, "packages/plex-sans-condensed/LICENSE.txt",
                          "packages/plex-sans-condensed/fonts/complete/ttf/IBMPlexSansCondensed",
                          ("Text", "Bold", "TextItalic", "BoldItalic"))),
    PLEX_SERIF: (f"{FONTS}/IBMPlexSerif", _styles(IBM_PLEX, "packages/plex-serif/LICENSE.txt",
                                                  "packages/plex-serif/fonts/complete/ttf/IBMPlexSerif")),
    PLEX_MONO: (f"{FONTS}/IBMPlexMono", _styles(IBM_PLEX, "packages/plex-mono/LICENSE.txt",
                                                "packages/plex-mono/fonts/complete/ttf/IBMPlexMono")),
    ATKINSON: (f"{FONTS}/AtkinsonHyperlegibleNext", _styles(HYPERLEGIBLE, "OFL.txt", "fonts/ttf/AtkinsonHyperlegibleNext")),
    ATKINSON_MONO: (f"{FONTS}/AtkinsonHyperlegibleMono",
                    _styles(HYPERLEGIBLE_MONO, "OFL.txt", "fonts/ttf/AtkinsonHyperlegibleMono")),
}
#: what comes with Plasma
PLASMA = {"breeze", "breeze-dark", "breeze_cursors", "Breeze_Light"}


def names(t: Theme) -> list[str]:
    """What it names that is neither its own nor Plasma's."""
    r = t.recipe
    blank = [BLANK] if LOOSE & set(t.families) else []
    return [n for n in dict.fromkeys((r.icons, r.cursors, *r.needs, *blank)) if n and n not in PLASMA]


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
