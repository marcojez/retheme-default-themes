"""Putting an icon theme together from several sources: the first to bring an icon wins."""

from __future__ import annotations

import io
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path

from default_themes.icons import Files, Link, data, names, pixels, tray

#: sizes, and what they are made of: a picture of 16, 20 or 32 pixels, with space around it. That of 20 is the one of 16,
#: made larger (``pixels.larger``)
SIZES = {16: (16, 0), 22: (pixels.MIDDLE, 1), 24: (pixels.MIDDLE, 2), 32: (32, 0), 48: (32, 8)}
#: the folder for drawings that do for every size
ANY = 64
CONTEXTS = {"actions": "Actions", "apps": "Applications", "categories": "Categories", "devices": "Devices",
            "emblems": "Emblems", "mimetypes": "MimeTypes", "places": "Places", "preferences": "Categories",
            "status": "Status"}  # fmt: skip

_CREDITS = """{title}: icons for a theme of retheme
https://github.com/marcojez/retheme-default-themes

{parts}
"""
OURS = """Pictures of folders, files, devices, programs and messages were drawn for retheme and are under the MIT
licence (LICENSE)."""
LINES = """Line icons of one colour (actions, status, emblems and others at 16, 22 and 24 pixels) are KDE's Breeze
icons, made into pixels: Copyright (C) 2014 Uri Herrera <uri_herrera@nitrux.in> and others, under the GNU Lesser
General Public License, version 3 or later (COPYING-ICONS, COPYING.LIB).
https://invent.kde.org/frameworks/breeze-icons"""
BREEZE = """Some icons for toolbars and the system tray are those of KDE's Breeze: Copyright (C) 2014 Uri Herrera
<uri_herrera@nitrux.in> and others, under the GNU Lesser General Public License, version 3 or later (COPYING-ICONS,
COPYING.LIB). https://invent.kde.org/frameworks/breeze-icons"""
#: the texts of these
LICENCES = ("LICENSE", "COPYING-ICONS", "COPYING.LIB")


class Shelf:
    """``scalable``: the drawings in the folder ``ANY`` do for every size."""

    def __init__(self, *, scalable: bool = False) -> None:
        self.files: Files = {}
        self.scalable = scalable
        #: size, kind and name of an icon -> its file's name
        self.at: dict[tuple[int, str, str], str] = {}
        self._same: dict[int, int] = {}

    def put(self, size: int, kind: str, name: str, content: bytes, end: str = ".svg") -> None:
        if (size, kind, name) not in self.at:
            self.at[size, kind, name] = file = name + end
            self.files[f"{size}/{kind}/{file}"] = content

    def link(self, size: int, kind: str, name: str, other: str, target: str) -> None:
        """``name`` is the same as ``target``, of the kind ``other``, if that is here."""
        file = self.at.get((size, other, target))
        if file and (size, kind, name) not in self.at:
            end = file[len(target) :]
            self.at[size, kind, name] = name + end
            self.files[f"{size}/{kind}/{name}{end}"] = Link(file if kind == other else f"../{other}/{file}")

    def fill(self, draw: Callable[[str, int], bytes | None], sizes: Iterable[int] = tuple(SIZES)) -> None:
        """What programs ask for and is not here yet. ``draw``: by the picture's name and the size."""
        for size in sizes:
            for kind, shown in names.shown().items():
                for picture, wanted in shown.items():
                    missing = [n for n in wanted if (size, kind, n) not in self.at]
                    if missing and (content := draw(picture, size)):
                        first, *others = missing
                        self.put(size, kind, first, content, ".png" if content.startswith(b"\x89PNG") else ".svg")
                        for other in others:
                            self.link(size, kind, other, kind, first)

    def lines(self, *, low: bool = False) -> None:
        """The line icons for what has no picture. ``low``: also at 16 pixels those that Breeze has at 22 only, for a theme with a
        bar that is so low."""
        for size in SIZES:  # Dolphin shows it among the places
            self.link(size, "actions", "folder-open-recent", "places", "folder-recent")
        drawn, same = pixels.lines()
        for size, base, pad in ((16, 16, 0), (22, 22, 0), (24, 22, 1)):
            for name, picture in drawn.items():
                kind, own, file = name.split("/")
                if own == str(base) and (size, kind, file) not in self.at:
                    self.put(size, kind, file, pixels.svg(pixels.painted(picture, {"#": pixels.TEXT}), pad))
            for name, end in same.items():
                (kind, own, file), (other, theirs, target) = name.split("/"), end.split("/")
                if own == theirs == str(base):
                    self.link(size, kind, file, other, target)
        for name, picture in tray.pictures().items() if low else ():
            kind, file = name.split("/")
            self.put(16, kind, file, pixels.svg(pixels.painted(picture, {"#": pixels.TEXT})))

    def exact(self, breeze: Path) -> None:
        """Breeze's own icons, for names that KDE would otherwise shorten to those of something else here."""
        before = -1
        while before != len(self.at):  # what is added may be taken for other things in turn
            before = len(self.at)
            have: dict[str, set[str]] = {}
            for _, kind, name in self.at:
                have.setdefault(name, set()).add(kind)
            for size in (16, 22, 32):
                for kind in CONTEXTS:
                    self._add_exact(breeze / "icons" / kind / str(size), size, kind, have)

    def _add_exact(self, folder: Path, size: int, kind: str, have: dict[str, set[str]]) -> None:
        first: dict[bytes, str] = {}
        for file in sorted(folder.glob("*.svg")):
            if file.is_file() and names.mistaken(file.stem, kind, have):
                content = file.read_bytes()
                if content in first:
                    self.link(size, kind, file.stem, kind, first[content])
                else:
                    first[content] = file.stem
                    self.put(size, kind, file.stem, content)

    def enlarge(self, size: int, larger: int) -> None:
        """Pictures as they are, but as a drawing, so that their pixels stay sharp when enlarged."""
        from PIL import Image

        for (own, kind, name), file in list(self.at.items()):
            if own == size:
                content = self.files[f"{size}/{kind}/{file}"]
                if isinstance(content, Link):
                    folder, _, target = content.rpartition("/")
                    other = folder.removeprefix("../") or kind
                    content = self.files[f"{size}/{other}/{target}"]
                    self.link(larger, kind, name, other, target.rpartition(".")[0])
                if file.endswith(".png") and isinstance(content, bytes):
                    content = pixels.svg(pixels.of_image(Image.open(io.BytesIO(content))))
                self.put(larger, kind, name, content)

    def same(self, size: int, *larger: int) -> None:
        """These sizes have the same files, as multiples."""
        for other in larger:
            self._same[other] = size
            self.files[str(other)] = Link(str(size))

    def finish(self, title: str, comment: str, credits: Iterable[str], licences: Iterable[str] = LICENCES,
               others: Mapping[str, bytes] | None = None, dark: bool = False) -> Files:  # fmt: skip
        """The files, with what the theme is about and whose they are.

        ``licences``: their texts in ``data/icons``; ``others``: more files. ``dark``: for light text.
        """
        for size in {size for size, _, _ in self.at}:  # a bin in a panel asks for these, however large it is
            for name in ("user-trash", "user-trash-full"):
                self.link(size, "places", f"{name}-symbolic", "places", name)
        folders = {(size, kind) for size, kind, _ in self.at}
        folders |= {(other, kind) for other, size in self._same.items() for own, kind in folders if own == size}
        order = sorted(folders)
        lines = ["[Icon Theme]", f"Name={title}", f"Comment={comment}", f"Inherits={'breeze-dark,' if dark else ''}breeze,hicolor", "Example=folder",
                 "FollowsColorScheme=true", "DesktopDefault=48", "ToolbarDefault=22", "MainToolbarDefault=22",
                 "SmallDefault=16", "PanelDefault=48", "DialogDefault=32",
                 "Directories=" + ",".join(f"{size}/{kind}" for size, kind in order)]  # fmt: skip
        for size, kind in order:
            any_size = self.scalable and size == ANY
            fits = ["Type=Scalable", "MinSize=8", "MaxSize=512"] if any_size else ["Type=Fixed"]
            lines += ["", f"[{size}/{kind}]", f"Size={size}", f"Context={CONTEXTS[kind]}", *fits]
        about = {"index.theme": "\n".join(lines) + "\n",
                 "CREDITS.txt": _CREDITS.format(title=title, parts="\n\n".join(credits))}  # fmt: skip
        about |= {name: data(name) for name in licences}
        return self.files | {name: text.encode() for name, text in about.items()} | dict(others or {})
