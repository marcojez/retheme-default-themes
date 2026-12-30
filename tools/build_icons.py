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


def main() -> None:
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
