"""Windows XP, Vista and 7: KDE's Oxygen icons of the same years, with folders, drives and a bin drawn for retheme."""

from __future__ import annotations

import re

from default_themes.icons import Files, names
from default_themes.icons.shelf import BREEZE, LICENCES, OURS, Shelf

CREDITS = """Most of the pictures are KDE's Oxygen icons: Copyright (C) 2007 Nuno Pinheiro, David Vignoni, David Miller, Johann
Ollivier Lapeyre, Kenneth Wimer, Riccardo Iaconelli and others, under the GNU Lesser General Public License, version 3
or later (COPYING-Oxygen, COPYING.LIB). https://github.com/KDE/oxygen-icons"""

#: kind -> the sizes of Oxygen's pictures that are packed
_SIZES = {"actions": (16, 22, 32), "apps": (16, 22, 32, 48, 64), "categories": (16, 22, 32, 48, 64),
          "devices": (16, 22, 32, 48, 64, 128), "emblems": (16, 22, 32), "mimetypes": (16, 22, 32, 48, 64, 128),
          "places": (16, 22, 32, 48, 64, 128), "status": (16, 22, 32, 48, 64)}  # fmt: skip
#: what has the logo of a company or of a program that is not KDE's, or is of no use here
_OTHERS = re.compile(
    r"acroread|inkscape.*|java|kde-(windows|gtk-config)|wine|wayland|xorg|scribus|fontforge|qelectrotech|semn|esd|"
    r"start-here.*|folder-network|.*(android|apple|adobe|google|java|vlc|dropbox|gdrive|onedrive|owncloud|photoshop|flash-video|shockwave).*")
#: our picture -> Oxygen's, the first that has the size, for names that it does not have
OXYGEN = {
    "network": "places/network-workgroup", "laptop": "devices/computer-laptop", "display": "devices/video-display",
    "optical": "devices/media-optical", "floppy": "devices/media-floppy", "card": "devices/media-flash-sd-mmc", "phone": "devices/phone",
    "scanner": "devices/scanner", "printer": "devices/printer", "keyboard": "devices/input-keyboard",
    "mouse": "devices/input-mouse", "game": "devices/input-gaming", "speaker": "devices/audio-card",
    "headphones": "devices/audio-headset", "microphone": "devices/audio-input-microphone",
    "camera": "devices/camera-photo", "battery": "devices/battery", "wireless": "devices/network-wireless",
    "document": "mimetypes/unknown", "text": "mimetypes/text-plain",
    "letter": "mimetypes/application-vnd.oasis.opendocument.text",
    "image": "mimetypes/image-x-generic", "sound": "mimetypes/audio-x-generic", "video": "mimetypes/video-x-generic",
    "code": "mimetypes/text-x-csrc", "script": "mimetypes/application-x-shellscript", "web": "mimetypes/text-html",
    "book": "mimetypes/application-epub+zip", "archive": "mimetypes/application-x-archive",
    "package": "mimetypes/application-x-deb", "sheet": "mimetypes/x-office-spreadsheet",
    "slides": "mimetypes/x-office-presentation", "database": "mimetypes/application-vnd.oasis.opendocument.database",
    "font": "mimetypes/application-x-font-ttf", "program": "mimetypes/application-x-executable",
    "key": "mimetypes/application-pgp-keys", "unknown": "mimetypes/unknown", "mail": "mimetypes/message",
    "calendar": "mimetypes/text-calendar", "contact": "apps/office-address-book", "files": "apps/system-file-manager",
    "settings": "categories/preferences-system", "terminal": "apps/utilities-terminal",
    "editor": "apps/accessories-text-editor", "calculator": "apps/accessories-calculator", "viewer": "apps/gwenview",
    "reader": "apps/okular apps/graphics-viewer-document", "browser": "categories/applications-internet", "software": "apps/system-software-update",
    "monitor": "apps/utilities-system-monitor", "help": "apps/help-browser", "clock": "apps/preferences-system-time",
    "music": "apps/juk", "player": "apps/kmplayer apps/kaffeine", "screenshot": "apps/ksnapshot", "usage": "apps/kdf",
    "find": "apps/kfind actions/edit-find", "paint": "apps/kolourpaint", "chat": "apps/kopete", "lock": "status/object-locked status/dialog-password",
    "user": "places/user-identity", "error": "status/dialog-error", "warning": "status/dialog-warning",
    "information": "status/dialog-information", "studio": "categories/applications-development",
    "browser-window": "apps/internet-web-browser",
    "office": "categories/applications-office", "drawing": "mimetypes/application-vnd.oasis.opendocument.graphics",
    "equation": "mimetypes/application-vnd.oasis.opendocument.formula",
}  # fmt: skip

#: the two looks of a folder: back, front from top to bottom, and edges
_LOOKS = {"xp": ("#f7d774 #e0a62f", "#fff3b5 #f6c447", "#a97a1f"), "aero": ("#f2df9c #d9b659", "#fffbe6 #f3d98b", "#b8963f")}

_PAGE = '<path d="M7 2h13l6 6v22h-19z" fill="#fff" stroke="#8a93a0"/><path d="M20 2v6h6" fill="#dfe6ee" stroke="#8a93a0"/>'
#: what is on special folders, on 32 by 32
_SIGNS = {
    "folder-documents": _PAGE + '<path d="M10 12h12M10 16h12M10 20h12M10 24h8" stroke="#5d7fae" stroke-width="1.6"/>',
    "folder-music": '<path d="M11 25v-18l14-3v18" fill="none" stroke="#1f5fb0" stroke-width="3"/><path d="M11 10l14-3" '
    'stroke="#1f5fb0" stroke-width="4"/><circle cx="8" cy="25" r="4.5" fill="#3a86dd" stroke="#174a8b"/>'
    '<circle cx="22" cy="22" r="4.5" fill="#3a86dd" stroke="#174a8b"/>',
    "folder-pictures": '<path d="M2 6h28v21h-28z" fill="#fff" stroke="#8a93a0"/><path d="M4 8h24v17h-24z" fill="#7cc0f2"/>'
    '<path d="M4 25l8-10 6 6 4-4 6 8z" fill="#4f9a3b"/><circle cx="22" cy="12" r="2.6" fill="#ffd94a"/>',
    "folder-videos": '<path d="M3 5h26v22h-26z" fill="#30363f" stroke="#14181d"/><path d="M8 9h16v14h-16z" fill="#8fd0f5"/>'
    '<path d="M13 11v10l8-5z" fill="#fff"/><path d="M5.500 7v18M26.500 7v18" stroke="#fff" stroke-width="2" '
    'stroke-dasharray="2 2"/>',
    "folder-downloads": '<circle cx="16" cy="16" r="13" fill="#3f9ae0" stroke="#1c5c97"/><path d="M16 7v14M9.500 15l6.500 7 '
    '6.500-7" fill="none" stroke="#fff" stroke-width="4"/>',
    "folder-public": '<circle cx="11" cy="10" r="5" fill="#f0c9a0" stroke="#8c6239"/><path d="M2 27c0-13 18-13 18 0z" '
    'fill="#4d9b4a" stroke="#2c5f2a"/><circle cx="22" cy="13" r="4.500" fill="#f0c9a0" stroke="#8c6239"/>'
    '<path d="M14 29c0-12 16-12 16 0z" fill="#3f86d0" stroke="#1f4f86"/>',
    "folder-templates": '<g opacity=".75">' + _PAGE + '</g><path d="M10 13h12v12h-12z" fill="none" stroke="#5d7fae" '
    'stroke-width="1.600" stroke-dasharray="3 2"/>',
    "folder-remote": '<circle cx="16" cy="16" r="13" fill="#5cb0ee" stroke="#1c5c97"/><path d="M3 16h26M16 3v26M16 3c-9 7-9 '
    '19 0 26c9-7 9-19 0-26" fill="none" stroke="#e9f6ff" stroke-width="1.600"/>',
    "folder-favorites": '<path d="M16 2l4.300 9.300 10 1.200-7.400 7 2 10-8.900-5-8.900 5 2-10-7.400-7 10-1.200z" fill="#ffd23c" '
    'stroke="#b07f0c"/>',
    "folder-locked": '<path d="M10 15v-5a6 6 0 0 1 12 0v5" fill="none" stroke="#8a93a0" stroke-width="3.500"/>'
    '<path d="M6 14h20v15h-20z" fill="#f5c338" stroke="#9c6f0b"/><path d="M16 19v5" stroke="#6d4c05" stroke-width="3"/>',
    "folder-recent": '<circle cx="16" cy="16" r="13" fill="#fff" stroke="#5f6d7c" stroke-width="2.500"/>'
    '<path d="M16 7v9h7" fill="none" stroke="#2f5f9e" stroke-width="2.500"/>',
    "folder-development": '<path d="M3 6h26v21h-26z" fill="#fff" stroke="#5f7f9f"/><path d="M3 6h26v5h-26z" fill="#4a8fd6"/>'
    '<path d="M12 14l-5 5 5 5M20 14l5 5-5 5" fill="none" stroke="#2f5f9e" stroke-width="2.500"/>',
    "folder-games": '<path d="M7 9h18c5 0 7 16 3 16c-3 0-4-5-7-5h-10c-3 0-4 5-7 5c-4 0-2-16 3-16z" fill="#5a6470" '
    'stroke="#2b3138"/><path d="M10 11v6M7 14h6" stroke="#fff" stroke-width="2"/><circle cx="21" cy="13" r="1.800" '
    'fill="#ff6a5a"/><circle cx="24" cy="16" r="1.800" fill="#6adf6a"/>',
    "folder-mail": '<path d="M2 7h28v19h-28z" fill="#fff" stroke="#8a93a0"/><path d="M2 7l14 11 14-11" fill="#e8eef5" '
    'stroke="#8a93a0"/>',
    "folder-search": '<path d="M19 19l9 9" stroke="#7a5a2a" stroke-width="5"/><circle cx="13" cy="13" r="9.500" '
    'fill="#cfeafc" fill-opacity=".85" stroke="#5f6d7c" stroke-width="3"/>',
    "folder-desktop": '<path d="M2 4h28v19h-28z" fill="#3c434c" stroke="#1d2127"/><path d="M4 6h24v15h-24z" fill="#4fa3e3"/>'
    '<path d="M13 23h6v4h4v2h-14v-2h4z" fill="#8a93a0"/>',
    "folder-home": '<path d="M6 15h20v14h-20z" fill="#fff" stroke="#8a93a0"/><path d="M1 16l15-13 15 13-2 2-13-11-13 11z" '
    'fill="#d2553d" stroke="#8c2f1c"/><path d="M13 20h6v9h-6z" fill="#8c6239"/>',
}


def _fill(name: str, colours: str) -> str:
    top, bottom = colours.split()
    return (f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bottom}"/></linearGradient>')  # fmt: skip


def _folder(look: str, name: str, *, small: bool) -> str:
    """Upright; XP's is closed, and that of Vista and 7 has a page in it and leans open a little."""
    back, front, edge = _LOOKS[look]
    parts = [_fill("back", back), _fill("front", front)]
    line = f'stroke="{edge}" stroke-width="{3 if small else 1.5}"'
    if small:
        parts += [f'<path d="M6 50v-36h20l4 6h28v30z" fill="url(#back)" {line}/>',
                  f'<path d="M6 54v-28h52v28z" fill="url(#front)" {line}/>']  # fmt: skip
    elif look == "xp":
        parts += ['<ellipse cx="34" cy="55" rx="28" ry="4" fill="#000" fill-opacity=".18"/>',
                  f'<path d="M6 50v-36a3 3 0 0 1 3-3h15a3 3 0 0 1 2.500 1.500l3 4.500h25a3 3 0 0 1 3 3v30z" fill="url(#back)" {line}/>',
                  f'<path d="M4 25a3 3 0 0 1 3-3h52a2.500 2.500 0 0 1 2.500 3l-3.500 26a3 3 0 0 1-3 3h-45a3 3 0 0 1-3-3z" '
                  f'fill="url(#front)" {line}/>',
                  '<path d="M7 26v-1.500h52" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="1.500"/>']  # fmt: skip
    else:
        parts += ['<ellipse cx="33" cy="58" rx="26" ry="3.500" fill="#000" fill-opacity=".18"/>',
                  f'<path d="M10 54v-42a2 2 0 0 1 2-2h13l3 4h26a2 2 0 0 1 2 2v38z" fill="url(#back)" {line}/>',
                  '<path d="M15 50v-32h36v32z" fill="#fff" stroke="#b9c2cc"/><path d="M19 22h28" stroke="#b7cbe4" stroke-width="1.500"/>',
                  f'<path d="M5 27l49-3a2 2 0 0 1 2 2v29a3 3 0 0 1-3 3h-41a3 3 0 0 1-3-2.500l-6-26a2 2 0 0 1 2-2.500z" '
                  f'fill="url(#front)" {line}/>',
                  '<path d="M5.500 29l48.500-3.500" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="1.500"/>']  # fmt: skip
    if sign := _SIGNS.get(name):
        place = "translate(20 20) scale(1.35)" if small else "translate(30 29)"
        parts.append(f'<g transform="{place}">{sign}</g>')
    return "".join(parts)


def _open(look: str) -> str:
    back, front, edge = _LOOKS[look]
    line = f'stroke="{edge}" stroke-width="1.500"'
    return (_fill("back", back) + _fill("front", front)
            + f'<path d="M6 52v-38a3 3 0 0 1 3-3h15l4 5h23a3 3 0 0 1 3 3v33z" fill="url(#back)" {line}/>'
            '<path d="M12 48v-26h38v26z" fill="#fff" stroke="#b9c2cc"/>'
            f'<path d="M6 54l9-24a3 3 0 0 1 3-2h43a2 2 0 0 1 2 3l-8 21a3 3 0 0 1-3 2z" fill="url(#front)" {line}/>')  # fmt: skip


def _disk() -> str:
    return (_fill("top", "#f4f6f8 #c3cad2") + _fill("face", "#dfe4e9 #98a2ad")
            + '<ellipse cx="32" cy="51" rx="29" ry="4" fill="#000" fill-opacity=".2"/>'
            '<path d="M12 22h40l9 14h-58z" fill="url(#top)" stroke="#7d8792"/>'
            '<path d="M3 36h58v11a3 3 0 0 1-3 3h-52a3 3 0 0 1-3-3z" fill="url(#face)" stroke="#6b7580"/>'
            '<path d="M9 43h30" stroke="#6b7580" stroke-width="2"/><circle cx="53" cy="43" r="2.500" fill="#5fe05a" stroke="#2c8a2a"/>')  # fmt: skip


def _removable() -> str:
    return (_fill("body", "#f4f6f8 #a5afba") + '<g transform="rotate(35 32 32)">'
            '<path d="M24 4h16v13h-16z" fill="#d5dbe1" stroke="#6b7580" stroke-width="1.500"/>'
            '<path d="M28 8h3v4h-3zM34 8h3v4h-3z" fill="#6b7580"/>'
            '<path d="M20 17h24v36a6 6 0 0 1-6 6h-12a6 6 0 0 1-6-6z" fill="url(#body)" stroke="#6b7580" stroke-width="1.500"/>'
            '<path d="M26 26h12v18h-12z" fill="#4fa3e3" stroke="#2b6ba3"/></g>')  # fmt: skip


def _computer() -> str:
    return (_fill("case", "#4b535d #1f242a") + _fill("screen", "#9fdcff #1f6fc0")
            + '<ellipse cx="32" cy="58" rx="22" ry="3" fill="#000" fill-opacity=".2"/>'
            '<path d="M4 9a3 3 0 0 1 3-3h50a3 3 0 0 1 3 3v34a3 3 0 0 1-3 3h-50a3 3 0 0 1-3-3z" fill="url(#case)" stroke="#14181d"/>'
            '<path d="M8 10h48v32h-48z" fill="url(#screen)"/><path d="M8 10h48v8c-20 2-34 8-48 16z" fill="#fff" fill-opacity=".3"/>'
            '<path d="M26 46h12l2 8h-16z" fill="#8a939d" stroke="#5a636d"/><path d="M17 54h30v3h-30z" fill="#c3cad2" stroke="#5a636d"/>')  # fmt: skip


def _question() -> str:
    return (_fill("ball", "#7db8ee #1d5fb0") + '<circle cx="32" cy="32" r="28" fill="url(#ball)" stroke="#174a8b" stroke-width="2"/>'
            '<path d="M8 28a24 24 0 0 1 48 0c-14-6-34-6-48 0z" fill="#fff" fill-opacity=".3"/>'
            '<path d="M22 25c0-13 20-13 20 0c0 7-10 7-10 15" fill="none" stroke="#fff" stroke-width="6"/>'
            '<circle cx="32" cy="48" r="3.800" fill="#fff"/>')  # fmt: skip


def _globe() -> str:
    """With a pointer on it."""
    return (_fill("sea", "#a6dbff #1c5fb8") + '<circle cx="29" cy="29" r="26" fill="url(#sea)" stroke="#174a8b" stroke-width="2"/>'
            '<path d="M3 29h52M29 3v52M29 3c-19 13-19 39 0 52c19-13 19-39 0-52M8 15c12 6 30 6 42 0M8 43c12-6 30-6 42 0" fill="none" '
            'stroke="#eef8ff" stroke-opacity=".8" stroke-width="2"/>'
            '<path d="M6 26a23 23 0 0 1 46 0c-14-5-32-5-46 0z" fill="#fff" fill-opacity=".3"/>'
            '<path d="M32 26v31l7.500-6.500 5 11 6-2.700-5-10.800h10z" fill="#fff" stroke="#14181d" stroke-width="2.500" '
            'stroke-linejoin="round"/>')  # fmt: skip


def _bin(*, full: bool) -> str:
    paper = ('<path d="M16 16l6-10 9 5 8-7 6 9 5 5z" fill="#fff" stroke="#9aa5b1"/><path d="M24 14l4-4M36 13l3-5" stroke="#b9c2cc"/>'
             if full else "")  # fmt: skip
    return (_fill("glass", "#e8f4fc #9cc3dd") + '<ellipse cx="33" cy="58" rx="19" ry="3.500" fill="#000" fill-opacity=".2"/>'
            + '<path d="M11 14h42v6h-42z" fill="#b9d3e4" stroke="#5d7f97"/>' + paper
            + '<path d="M11 18h42l-6 38a3 3 0 0 1-3 2h-24a3 3 0 0 1-3-2z" fill="url(#glass)" fill-opacity=".88" stroke="#5d7f97" '
            'stroke-width="1.500"/><path d="M20 24l3 28M32 24v28M44 24l-3 28" stroke="#fff" stroke-opacity=".75" stroke-width="3"/>'
            '<path d="M9 16h46v5h-46z" fill="#d9ebf6" stroke="#5d7f97" stroke-width="1.500"/>')  # fmt: skip


def drawn(look: str, name: str, *, small: bool = False) -> bytes | None:
    """One of ours, as a file."""
    others = {"folder-open": lambda: _open(look), "disk": _disk, "removable": _removable, "usb": _removable,
              "computer": _computer, "question": _question, "browser-pointer": _globe, "trash": lambda: _bin(full=False), "trash-full": lambda: _bin(full=True)}  # fmt: skip
    if name in others:
        body = others[name]()
    elif name == "folder" or name in _SIGNS:
        body = _folder(look, name, small=small)
    elif name == "desktop":
        body = f'<g transform="translate(2 1) scale(1.900)">{_SIGNS["folder-desktop"]}</g>'
    else:
        return None
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">{body}</svg>\n'.encode()


def build(look: str, title: str) -> Files:
    from default_themes import extras

    top = extras.oxygen_icons()
    shelf = Shelf()
    sizes = _SIZES["places"]
    for size in sizes:
        for kind, shown in names.shown().items():
            for picture, wanted in shown.items():
                if content := drawn(look, picture, small=size < 32):
                    first, *others = wanted
                    shelf.put(size, kind, first, content)
                    for other in others:
                        shelf.link(size, kind, other, kind, first)
        shelf.link(size, "actions", "folder-open-recent", "places", "folder-recent")
    for kind, listed in _SIZES.items():
        for size in listed:
            first_with: dict[bytes, str] = {}
            for file in sorted((top / f"{size}x{size}" / kind).glob("*.png")):
                if _OTHERS.fullmatch(file.stem) or not file.is_file():  # some links lead nowhere
                    continue
                content = file.read_bytes()
                if content in first_with:
                    shelf.link(size, kind, file.stem, kind, first_with[content])
                elif (size, kind, file.stem) not in shelf.at:
                    first_with[content] = file.stem
                    shelf.put(size, kind, file.stem, content, ".png")

    def theirs(name: str, size: int) -> bytes | None:
        files = (top / f"{size}x{size}" / f"{end}.png" for end in OXYGEN.get(name, "").split())
        return next((file.read_bytes() for file in files if file.is_file()), None)

    shelf.fill(theirs, sizes)
    shelf.exact(extras.breeze())
    comment, licence = "KDE's Oxygen icons, and folders drawn for retheme", {"COPYING-Oxygen": (top / "COPYING").read_bytes()}
    return shelf.finish(title, comment, (CREDITS, OURS, BREEZE), LICENCES, licence)
