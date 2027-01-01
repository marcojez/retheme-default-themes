"""Windows 95: Chicago95's icons, under the names that KDE's programs use."""

from __future__ import annotations

import functools
import io
import re
from pathlib import Path

from PIL import Image

from default_themes.icons import Files, pixels
from default_themes.icons.pixels import Grid
from default_themes.icons.shelf import LICENCES, LINES, OURS, SIZES, Shelf

CREDITS = """Most of the pictures are those of the icon theme Chicago95 by Grassmunk, AdrianoML, EMH-Mark-I and others, some
of them put on others or renamed here. Its licence, as the project states it: GPL-3.0+/MIT (COPYING). It does
not say where the pictures come from. The logos of companies and their programs were left out.
https://github.com/grassmunk/Chicago95"""

#: kind of icons -> its folders for them
_FOLDERS = {"places": ("places",), "devices": ("devices",), "mimetypes": ("mimes",), "apps": ("apps", "categories"),
            "categories": ("categories",), "preferences": ("apps", "categories", "devices"), "actions": ("actions",),
            "status": ("status", "panel"), "emblems": ("emblems",)}  # fmt: skip
#: pictures with logos of companies and products on them; everything that looks the same is left out as well
_LOGOS = """places/start-here places/folder-download-open places/folder-download devices/media-zip
devices/network-firewall mimes/application-illustrator mimes/application-msword mimes/application-pdf
mimes/application-vnd.ms-excel mimes/application-vnd.ms-powerpoint mimes/application-vnd.oasis.opendocument.chart
mimes/application-vnd.oasis.opendocument.presentation-template mimes/application-vnd.rar
mimes/application-vnd.oasis.opendocument.spreadsheet-template mimes/application-vnd.oasis.opendocument.text-template
mimes/application-vnd.oasis.opendocument.formula mimes/application-x-java mimes/application-x-ms-dos-executable
mimes/application-x-ms-shortcut mimes/application-x-mswinurl apps/acroread apps/chromium apps/firefox apps/dragonplayer
apps/elisa apps/juk apps/amarok apps/gmusicbrowser apps/com.visualstudio.code actions/find-location
mimes/application-x-flash-video
mimes/application-vnd.ms-access apps/google-chrome apps/org.mozilla.firefox apps/firefox_2 apps/libreoffice-startcenter apps/libreoffice-main
apps/libreoffice-writer apps/libreoffice-calc apps/libreoffice-impress apps/libreoffice-draw apps/libreoffice-base
apps/libreoffice-math""".split()
#: icons of others that are of no use here, and names from before there were any rules for them
_OTHERS = re.compile(r"(gnome|gtk|stock|xfce|xfsm|novell|redhat|suse)[-_].*|.*\.(icon|old)|start-here.*|distributor.*")
#: our picture -> theirs of the same thing, for names that they do not have
_SAME = {
    "folder": "places/folder", "folder-open": "places/folder-drag-accept", "folder-home": "places/user-home",
    "folder-music": "places/folder-music", "folder-pictures": "places/folder-images",
    "folder-videos": "places/folder-video", "folder-documents": "places/folder-documents",
    "folder-remote": "places/folder-remote", "folder-recent": "places/folder-recent",
    "folder-templates": "places/folder-templates", "folder-public": "places/folder-publicshare",
    "folder-search": "places/folder-saved-search", "desktop": "places/desktop", "trash": "places/user-trash",
    "trash-full": "places/user-trash-full", "network": "places/network-workgroup", "speaker": "devices/audio-speakers",
    "microphone": "devices/audio-input-microphone", "battery": "devices/battery", "camera": "devices/camera-photo",
    "computer": "devices/computer", "laptop": "devices/computer-laptop", "printer": "devices/printer",
    "disk": "devices/drive-harddisk", "removable": "devices/drive-removable-media", "optical": "devices/media-optical-audio",
    "game": "devices/input-gaming", "keyboard": "devices/input-keyboard", "mouse": "devices/input-mouse",
    "display": "devices/monitor", "scanner": "devices/scanner", "floppy": "devices/media-floppy",
    "sound": "mimes/audio-x-generic", "video": "mimes/application-vnd.rn-realmedia", "web": "mimes/text-html",
    "archive": "mimes/application-gzip", "package": "mimes/application-x-deb", "program": "mimes/application-x-executable",
    "key": "mimes/application-pgp", "contact": "mimes/x-office-address-book", "text": "mimes/text-plain",
    "script": "mimes/application-x-javascript", "image": "mimes/application-vnd.oasis.opendocument.drawing",
    "drawing": "mimes/application-vnd.oasis.opendocument.drawing",
    "font": "apps/preferences-desktop-font", "files": "apps/system-file-manager", "settings": "apps/preferences-system",
    "terminal": "apps/utilities-terminal", "editor": "apps/accessories-text-editor",
    "calculator": "apps/accessories-calculator", "browser": "apps/internet-web-browser", "software": "apps/plasmadiscover",
    "monitor": "apps/utilities-system-monitor", "help": "apps/help-browser", "clock": "apps/preferences-system-time",
    "screenshot": "apps/spectacle", "usage": "apps/filelight", "find": "apps/catfish", "mail": "apps/kmail",
    "paint": "apps/preferences-desktop-theme", "calendar": "apps/office-calendar", "lock": "status/dialog-password",
    "user": "status/avatar-default", "error": "status/dialog-error", "warning": "status/dialog-warning",
    "information": "status/dialog-information", "question": "status/dialog-question",
}  # fmt: skip


#: black, and the logout screen shows them on black: KDE's lines are used there, which it gives a colour
_BLACK = {"dialog-cancel", "button_cancel"}


#: a key with a tag, which has a logo on it in all sizes but one
_KEY = "actions/system-log-out"


def _blank(key: Image.Image) -> Image.Image:
    """The key with nothing on its tag, as it is at 24 pixels."""
    key = key.copy()
    for y in range(key.height):
        row = [key.getpixel((x, y)) for x in range(key.width)]
        seen = [x for x, (*_, a) in enumerate(row) if a]
        if not seen:
            continue
        first, last = seen[0], seen[-1]
        red, green, blue, _ = row[first]
        if min(red, green) > blue + 60:  # from here on it is the key
            break
        while max(row[first][:3]) < 60 and first < last:  # its ring
            first += 1
        for x in range(first + 1, last - 1):
            key.putpixel((x, y), (255, 255, 255, 255))
    return key


def _source() -> Path:
    from default_themes import extras

    return extras.chicago95()


def build() -> Files:
    top = _source()

    @functools.cache
    def picture(name: str, size: int) -> Image.Image | None:
        folder, _, file = name.partition("/")
        path = top / folder / str(size) / f"{file}.png"
        if not path.is_file():
            return None
        image = Image.open(path).convert("RGBA")
        return image if image.size == (size, size) else None

    def same(name: str, size: int) -> bool:
        """If it is no more than the folder."""
        plain, found = picture("places/folder", size), picture(name, size)
        return bool(plain and found) and plain.tobytes() == found.tobytes()

    shelf = Shelf()
    sizes = (16, 22, 24, 32, 48)
    logos = {(size, image.tobytes()) for size in sizes for name in _LOGOS if (image := picture(name, size))}
    barred = {(folder.name, file.stem) for size in sizes for folder in sorted(top.iterdir()) if folder.is_dir()
              for file in (folder / str(size)).glob("*.png")
              if (image := picture(f"{folder.name}/{file.stem}", size)) and (size, image.tobytes()) in logos}  # fmt: skip
    from default_themes.icons import names

    wanted = {kind: {n for group in shown.values() for n in group} for kind, shown in names.shown().items()}
    for size in sizes:
        for kind, folders in _FOLDERS.items():
            for folder in folders:
                first: dict[bytes, str] = {}
                for file in sorted((top / folder / str(size)).glob("*.png")):
                    name = file.stem
                    if (folder, name) in barred or _OTHERS.fullmatch(name) or (size, kind, name) in shelf.at:
                        continue
                    if size > 16 and name in _BLACK:
                        continue
                    if kind not in ("actions", "status", "emblems") and name not in wanted[kind]:
                        continue
                    if size in (22, 24) and name.startswith("folder-") and same(f"{folder}/{name}", size):
                        continue  # only the folder, where the others have a sign
                    if image := picture(f"{folder}/{name}", size):
                        content, ending = file.read_bytes(), ".png"
                        if size != 24 and (key := picture(_KEY, size)) and image.tobytes() == key.tobytes():
                            content, ending = pixels.svg(pixels.of_image(_blank(image))), ".svg"
                        if content in first:
                            shelf.link(size, kind, name, kind, first[content])
                        else:
                            first[content] = name
                            shelf.put(size, kind, name, content, ending)

    ours = pixels.pictures("pixels.txt")

    def draw(name: str, size: int) -> bytes:
        """Their picture of it; or ours, where a folder has a sign on theirs."""
        base, pad = SIZES[size]
        theirs = _SAME.get(name, "")
        if (image := picture(theirs, size)) and not (name.startswith("folder-") and same(theirs, size)):
            return pixels.svg(pixels.of_image(image))
        if middle := base == pixels.MIDDLE:
            base = 16

        def file(grid: Grid) -> bytes:
            return pixels.svg(pixels.larger_grid(grid) if middle else grid, pad)

        if image := picture(_SAME.get(name, ""), base):
            return file(pixels.of_image(image))
        plain = picture("places/folder", base)
        if name.startswith("folder-") and plain:
            grid = pixels.larger_grid(pixels.of_image(plain)) if middle else pixels.of_image(plain)
            sign = {(x + 2 * middle, y + 2 * middle): c for (x, y), c in pixels.sign(name, base).items()}
            for (x, y), character in pixels.settled(grid, sign).items():
                grid[y][x] = pixels.VGA[character]
            return pixels.svg(grid, pad)
        return file(pixels.painted(ours[name, base], pixels.VGA))

    shelf.fill(draw)
    shelf.enlarge(32, 64)
    shelf.same(64, 96, 128, 256)
    shelf.lines()
    return shelf.finish("Windows 95 (retheme)", "Chicago95's icons for KDE", (CREDITS, OURS, LINES), (*LICENCES, "COPYING"))
