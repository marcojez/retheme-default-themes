#!/usr/bin/env python3
"""Make the one-bit line icons that the themes with pixel icons share (data/icons/breeze.txt), and list the
names that Breeze has for other icons (data/icons/names.txt).

    tools/build_icons.py

The first are Breeze's, for toolbars, menus and the system tray, at the two sizes it draws on whole pixels.
What is dark enough becomes a pixel; the themes give it their own colour. Needs rsvg-convert
(librsvg2-bin), whose results differ a little between versions, so the outcome is kept in the
repository. Also cuts up the strips of small pictures that Windows File Manager has (data/icons/windows31.txt).
"""

import io
import os
import re
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from default_themes import extras  # noqa: E402
from default_themes.icons import pixels  # noqa: E402

FAINT = re.compile(r"opacity[=:]\s*[\"']?0?\.[2-5]")
OUT = ROOT / "src/default_themes/data/icons"
KINDS = {"actions": (16, 22), "status": (16, 22), "devices": (16, 22), "places": (16, 22),
         "apps": (16, 22), "emblems": (16, 22), "categories": (22,), "preferences": (22,)}  # fmt: skip


def bits(file: Path, size: int) -> str:
    """The picture's rows, as hexadecimal numbers; empty if nothing is left of it."""
    done = subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), str(file)],
                          capture_output=True)  # fmt: skip
    if done.returncode:
        return ""
    image = Image.open(io.BytesIO(done.stdout)).convert("RGBA")
    # what a signal has not reached is faint in Breeze: every other pixel here
    faint = 40 if FAINT.search(file.read_text(encoding="utf-8")) else 256
    rows = []
    for y in range(size):
        row = 0
        for x in range(size):
            r, g, b, a = image.getpixel((x, y))
            light = (0.299 * r + 0.587 * g + 0.114 * b) / 255
            on = a >= 110 or a >= faint and (x + y) % 2
            row = row << 1 | (on and light < 0.8)  # light: a sign on a coloured disc
        rows.append(f"{row:0{(size + 3) // 4}x}")
    return "" if not any(int(r, 16) for r in rows) else "".join(rows)


#: Windows File Manager's strips: file, the size of a picture, the first row -> what is where, from the left
STRIPS = (
    ("wbbitmap.bmp", 16, 16, 16, 16, "program text document . . folder . folder-open . . . folder-public . user computer"),
    ("wbbitmap.bmp", 15, 9, 46, 23, "optical removable disk . network-drive"),
    ("toolbar.bmp", 16, 15, 0, 16, ". . . . view-list-icons view-list-details view-sort-ascending view-sort-descending"
     " . . . edit-copy . edit-delete"),
    ("xtratool.bmp", 16, 15, 0, 16, "edit-rename document-properties document-print folder-new edit-find . . ."
     " preferences-desktop-font . view-split-top-bottom help-contents view-split-left-right object-locked"),
)  # fmt: skip


def windows31() -> str:
    """The pictures of Microsoft's own File Manager, which it published in 2018."""
    top = extras.winfile() / "src"
    letters = {tuple(int(c[i : i + 2], 16) for i in (1, 3, 5)): k for k, c in pixels.VGA.items()}
    ours, out = pixels.pictures("pixels.txt"), {}
    for file, w, h, y0, step, names in STRIPS:
        strip = Image.open(top / file).convert("RGB")
        behind = {(255, 0, 255), (0, 255, 0)} if file == "wbbitmap.bmp" else {(192, 192, 192)}
        for i, name in enumerate(names.split()):
            if name != ".":
                rows = ["".join("." if (p := strip.getpixel((i * step + x, y0 + y))) in behind else letters[p]
                                for x in range(w)).ljust(16, ".") for y in range(h)]  # fmt: skip
                above = (16 - h) // 2
                out[name, 16] = ["." * 16] * above + rows + ["." * 16] * (16 - h - above)
    for (name, size), picture in ours.items():  # their folder with our signs on it
        if size == 16 and name.startswith("folder-") and (name, 16) not in out:
            plain = ours["folder", 16]
            out[name, 16] = ["".join(theirs if mine == bare else mine for mine, bare, theirs in zip(*rows, strict=True))
                             for rows in zip(picture, plain, out["folder", 16], strict=True)]  # fmt: skip
    cabinet = Image.open(top / "winfile.ico").convert("RGBA")
    out["files", 32] = ["".join(letters[p[:3]] if (p := cabinet.getpixel((x, y)))[3] else "." for x in range(32))
                        for y in range(32)]  # fmt: skip
    blocks = ("\n".join([f"{name} {size}", *rows]) for (name, size), rows in out.items())
    return "# Pictures of Windows File Manager, Copyright (c) Microsoft Corporation, MIT licence\n\n" + "\n\n".join(blocks) + "\n"


#: the icons of EmuTOS's desktop in its order; the last one has a logo on it
GEM = "disk floppy folder trash printer removable program document optical cartridge network usb card".split()


def gem() -> str:
    """The pictures of EmuTOS's desktop: two bits for each pixel, black or not and there or not."""
    content = (extras.emutos() / "desk/icon.rsc").read_bytes()
    first = struct.unpack(">4H", content[:8])[3]
    out = {}
    for i, name in enumerate(GEM):
        there, black, *_, width, height = struct.unpack(">3L7H", content[first + 34 * i :][:26])
        if (width, height) != (32, 32):
            raise SystemExit(f"{name} is {width} by {height}")
        shapes = ([f"{int.from_bytes(content[at + 4 * y :][:4], 'big'):032b}" for y in range(32)] for at in (black, there))
        out[name] = ["".join("#" if b == "1" else "o" if t == "1" else "." for b, t in zip(*row, strict=True))
                     for row in zip(*shapes, strict=True)]  # fmt: skip
    blocks = ("\n".join([f"{name} 32", *rows]) for name, rows in out.items() if name != "cartridge")
    return ("# Icons of EmuTOS, Copyright (C) The EmuTOS development team, GPL 2 or later (COPYING-EmuTOS)\n\n"
            + "\n\n".join(blocks) + "\n")  # fmt: skip


_DESK, _LATER, _TINY = "Appl/FileMgrs/CommonDesktop/CArt/PCX.bak", "Appl/FileMgrs2/CommonIS/CArt/PCX", "Appl/FileMgrs2/CommonIS/CArt/PCX/newdesk.tiny.pcx"
_PREFS, _APPS, _SAVER = "Appl/Preferences/PrefMgr/Art/PCX", "Appl/Safari2/Art/g20apps1.pcx", "Library/AccPnt/Saver.old/saver.pcx"
_CARDS, _BETA = "Appl/Games/Solitaire/Art/solitaire.tiny.pcx", "Appl/WClock/Art/PCX/betaicon.pcx"
#: PC/GEOS's pictures: sheet, row, column. Not those with the logos of GEOS, other companies and the Compact Disc
GEOWORKS = {
    "letter": (_APPS, 1, 1), "drawing": (_APPS, 3, 1), "sheet": (_APPS, 5, 1), "database": (_APPS, 6, 1), "office": (_APPS, 0, 1),
    "paint": (_APPS, 2, 1), "usage": (_APPS, 4, 1), "clock": (_SAVER, 1, 1), "lock": (_SAVER, 4, 1), "calculator": (_BETA, 4, 1),
    "browser": (f"{_DESK}/deskicon.pcx", 3, 1), "text": (f"{_DESK}/deskicon.pcx", 4, 1), "document": (f"{_LATER}/nd.pcx", 4, 1),
    "optical": (f"{_LATER}/nd.pcx", 6, 1), "settings": (f"{_PREFS}/prefmgr.pcx", 0, 1), "display": (f"{_PREFS}/prefmgr.pcx", 6, 0),
    "music": (f"{_PREFS}/prefmgr2.pcx", 2, 0), "computer": (f"{_PREFS}/GPC.pcx", 1, 1), "mail": ("Appl/GPCMail/Art/MAIL.PCX", 0, 1),
    "game": (f"{_DESK}/gdesk04.pcx", 4, 1), "image": (f"{_DESK}/gdesk03.pcx", 7, 1), "editor": (f"{_DESK}/folder.pcx", 5, 1),
    "program": ("Appl/FileMgrs2/CommonDesktop/CArt/PCX/appicon.pcx", 2, 1), "card": (f"{_DESK}/drives.pcx", 3, 1),
    "folder": (f"{_DESK}/folder.pcx", 0, 1), "folder-open": (f"{_DESK}/cab2icon.pcx", 2, 1), "files": (f"{_DESK}/filecab.pcx", 0, 1),
    "trash": (f"{_DESK}/deskicon.pcx", 0, 1), "floppy": (f"{_DESK}/drives.pcx", 0, 1), "removable": (f"{_DESK}/drives.pcx", 1, 1),
    "disk": (f"{_DESK}/drives.pcx", 2, 1), "network": (f"{_DESK}/drives.pcx", 4, 1), "help": (f"{_DESK}/cab2icon.pcx", 5, 1),
    "unknown": (f"{_DESK}/cab1icon.pcx", 1, 1), "terminal": (f"{_DESK}/folder.pcx", 3, 1), "script": (f"{_DESK}/folder.pcx", 4, 1),
    "printer": ("Library/Spool/Art/PCX/gpaper.pcx", 6, 1),
}  # fmt: skip
#: the small ones, for lists
_SMALL = {
    "folder": (_TINY, 0), "floppy": (_TINY, 1), "removable": (_TINY, 2), "disk": (_TINY, 3), "network": (_TINY, 4), "optical": (_TINY, 5),
    "files": ("Appl/FileMgrs2/CommonDesktop/CArt/PCX/newmanager.tiny.pcx", 0), "folder-open": ("Appl/FileMgrs2/CommonDesktop/CArt/PCX/newmanager.tiny.pcx", 1),
    "editor": ("Appl/TEdit/Art/tedit.tiny.pcx", 0), "drawing": ("Appl/GeoDraw/Art/newdraw.tiny.pcx", 0),
    "letter": ("Appl/GeoWrite/Art/newwrite.tiny.pcx", 0), "game": (_CARDS, 0), "calculator": ("Appl/BigCalc/Art/bigcalc.tiny.pcx", 0),
    "calendar": ("Appl/Calendar/Art/newplanner.tiny.pcx", 0), "contact": ("Appl/GeoDex/Art/newdex.tiny.pcx", 0),
}  # fmt: skip


def geos(large: dict[str, tuple[str, int, int]]) -> str:
    """The pictures of GEOS for PCs: 48 by 30 or 64 by 40 in the sixteen colours of EGA, and 15 by 15."""
    top = extras.pcgeos(*{sheet for sheet, *_ in (*GEOWORKS.values(), *_SMALL.values())})
    colours = {tuple(int(c[i : i + 2], 16) for i in (1, 3, 5)): k for k, c in pixels.EGA.items()}

    def nearest(p: tuple[int, int, int]) -> str:
        return colours[min(colours, key=lambda c: sum((a - b) ** 2 for a, b in zip(c, p, strict=True)))]

    def cut(sheet: str, x0: int, y0: int, w: int, h: int, size: int) -> list[str]:
        image = Image.open(top / sheet).convert("RGB")
        dots = [[image.getpixel((x0 + x, y0 + y)) for x in range(w)] for y in range(h)]
        edge = [*dots[0], *(row[0] for row in dots), *(row[-1] for row in dots)]
        # magenta, or orange or green if there is none
        behind = max(sorted(set(edge)), key=lambda p: (nearest(p) == "m", edge.count(p)))
        beyond = {(x, y): image.getpixel((x, y)) for x in range(x0 - 1, x0 + w + 1) for y in range(y0 - 1, y0 + h + 1)
                  if 0 <= x < image.width and 0 <= y < image.height}  # fmt: skip
        for side in (1, 0) if x0 != 2 else (1,):  # beside those with a frame is a part of it
            for line in ((x0, y0)[side] - 1, (x0 + w, y0 + h)[side]):
                if len({c for at, c in beyond.items() if at[side] == line and at[1 - side] in range((x0, y0)[1 - side], (x0 + w, y0 + h)[1 - side])}) > 1:
                    raise SystemExit(f"{sheet}: the cut at {x0}, {y0} goes through the picture")
        rows = [["." if p == behind else nearest(p) for p in row] for row in dots]
        for y in range(1, h - 1):  # the line behind some of the larger ones
            for side in (range(w), range(w - 1, -1, -1)):
                for x in side:
                    if rows[y][x] not in "o." or rows[y - 1][x] != "." or rows[y + 1][x] != ".":
                        break
                    rows[y][x] = "."
        filled = [x for x in range(w) if any(row[x] != "." for row in rows)]
        left, wide = min(filled), max(filled) + 1 - min(filled)
        if wide > size:
            raise SystemExit(f"{sheet}: {wide} pixels wide")
        start, above = (size - wide) // 2, (size - h + 1) // 2
        cells = ["." * start + "".join(row[left : left + wide]) + "." * (size - wide - start) for row in rows]
        return ["." * size] * above + cells + ["." * size] * (size - h - above)

    def whole(row: int, column: int) -> tuple[int, int, int, int]:
        """Where the picture of 64 by 40 is. Those that have no other one (column 0) have a frame around them."""
        return (1, 41 * row + 1, 64, 40) if column else (2, 41 * row + 2, 61, 39)

    out = {(name, 48): cut(sheet, *((131, 41 * row + 1, 48, 30) if column else whole(row, 0)), 48)
           for name, (sheet, row, column) in large.items()}  # fmt: skip
    for name, (sheet, row, column) in large.items():  # that of the editor is a folder with a page
        x, y, w, h = whole(row, column)
        if name != "editor" and len(Image.open(top / sheet).convert("RGB").crop((x, y, x + w, y + h)).getcolors()) > 2:
            out[name, 64] = cut(sheet, x, y, w, h, 64)
    out |= {(name, 16): cut(sheet, 1, 16 * row + 1, 15, 15, 16) for name, (sheet, row) in _SMALL.items()}
    blocks = ("\n".join([f"{name} {size}", *rows]) for (name, size), rows in out.items())
    return ("# Icons of PC/GEOS, Copyright (c) Berkeley Softworks, GeoWorks and Breadbox, Apache License 2.0 (LICENSE-PC-GEOS)\n\n"
            + "\n\n".join(blocks) + "\n")  # fmt: skip


#: Veranda's pictures, which are as large and as small as ours. Not those with its mark, but for the computer, whose screen is emptied
VERANDA = {
    "archive": "Archive", "book": "Wikipedia", "browser": "Veranda Web", "calculator": "Calculator", "calendar": "Calendar", "card": "SD card",
    "chat": "Veranda Chat", "computer": "About this X16", "contact": "Dex", "editor": "Note Pad", "font": "Font Editor", "help": "Veranda Ask",
    "image": "Colour Paint picture", "letter": "Veranda Write", "music": "MOD Player", "paint": "Paint", "player": "VIDKIT Player",
    "printer": "Printer", "reader": "Veranda PDF", "script": "VeraBASIC Run", "settings": "Preferences", "sheet": "Veranda Calc",
    "software": "Veranda Shop", "sound": "Music document", "studio": "Veranda Edit", "terminal": "Term", "text": "Document", "trash": "Trash",
    "usage": "Disk Tools", "video": "Video document", "viewer": "View", "web": "Web page", "folder": "Folder", "folder-documents": "Office folder",
    "folder-remote": "Internet folder", "folder-games": "Games folder", "folder-development": "Programming folder",
}  # fmt: skip
#: its letters for colours -> ours, in which D is a darker grey
_ITS = str.maketrans("Kabcdefghijklmno", "#o-=DcbByYRrgGmM")


def veranda() -> str:
    """The pictures of Veranda, which are text already: a heading, perhaps what they are for, and the rows."""
    top = extras.veranda()
    files = {32: [top / "shell/icons3.txt", *sorted(top.glob("apps/**/icon.txt"))], 16: [top / "shell/icons3s.txt"]}
    out = {}
    for size, found in files.items():
        its = {}
        for file in found:
            rows = rf"^icon (.+)\n(?:for .+\n)*((?:[.Ka-o]{{{size}}}\n){{{size}}})"
            for picture in re.finditer(rows, file.read_text(encoding="utf-8") + "\n", re.MULTILINE):
                its.setdefault(picture[1], picture[2].translate(_ITS).split())
        for name, whose in VERANDA.items():
            out[name, size] = [re.sub("(?<=#)b[bo]+b(?=#)", lambda row: "b" * len(row[0]), row) for row in its[whose]] if name == "computer" else its[whose]
    blocks = ("\n".join([f"{name} {size}", *rows]) for (name, size), rows in out.items())
    return ("# Icons of Veranda, Copyright (c) 2026 Marcin Spoczynski, MIT License (LICENSE-Veranda)\n\n" + "\n\n".join(blocks) + "\n")


def main() -> None:
    (OUT / "veranda.txt").write_text(veranda(), encoding="utf-8")
    (OUT / "LICENSE-Veranda").write_bytes((extras.veranda() / "LICENSE").read_bytes())
    (OUT / "geoworks.txt").write_text(geos(GEOWORKS), encoding="utf-8")
    (OUT / "LICENSE-PC-GEOS").write_bytes((extras.pcgeos() / "LICENSE.txt").read_bytes())
    (OUT / "gem.txt").write_text(gem(), encoding="utf-8")
    (OUT / "COPYING-EmuTOS").write_bytes((extras.emutos() / "doc/license.txt").read_bytes())
    (OUT / "windows31.txt").write_text(windows31(), encoding="utf-8")
    top = extras.breeze()
    pictures: list[tuple[str, Path, int]] = []
    links: list[tuple[str, str]] = []
    for kind, sizes in KINDS.items():
        for size in sizes:
            folder = top / "icons" / kind / str(size)
            for file in sorted(folder.glob("*.svg")):
                name = f"{kind}/{size}/{file.stem}"
                if not file.is_symlink():
                    pictures.append((name, file, size))
                    continue
                end = Path(os.path.realpath(file))
                if end.is_file() and end.is_relative_to(top):
                    links.append((name, str(end.relative_to(top / "icons").with_suffix(""))))
    with ThreadPoolExecutor() as pool:
        drawn = dict(zip((n for n, _, _ in pictures), pool.map(lambda p: bits(*p[1:]), pictures), strict=True))
    lines = [f"{name} {rows}" for name, rows in drawn.items() if rows]
    lines += [f"{name} = {end}" for name, end in links if drawn.get(end)]
    OUT.mkdir(parents=True, exist_ok=True)
    listed = [(kind, file.stem) for kind, size in (("places", 64), ("devices", 64), ("mimetypes", 16),
              ("categories", 32), ("preferences", 32)) for file in (top / "icons" / kind / str(size)).glob("*.svg")]  # fmt: skip
    (OUT / "names.txt").write_text("".join(f"{k} {n}\n" for k, n in sorted(set(listed))), encoding="utf-8")
    (OUT / "breeze.txt").write_text("\n".join(sorted(lines)) + "\n", encoding="utf-8")
    print(f"{sum(map(bool, drawn.values()))} pictures, {len(lines) - sum(map(bool, drawn.values()))} other names")


if __name__ == "__main__":
    main()
