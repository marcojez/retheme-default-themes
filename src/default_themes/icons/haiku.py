"""BeOS: the icons of Haiku, its successor."""

from __future__ import annotations

import functools
import re

from default_themes.icons import Files, names
from default_themes.icons.shelf import ANY, BREEZE, LICENCES, Shelf

CREDITS = """The pictures are those of Haiku: Copyright (c) 2007-2026 Haiku, Inc., under the MIT licence (LICENSE-Haiku), some
of them put on others here. Those with its trademarks were left out.
https://github.com/haiku/haiku/tree/master/data/artwork, as SVG: https://github.com/darealshinji/haiku-icons"""

#: our picture -> Haiku's; with a plus, a small one on another, as Haiku does with folders
_SAME = {
    "folder": "Folder_generic", "folder-open": "Folder_generic", "folder-home": "Folder_home",
    "folder-downloads": "Folder_download", "folder-development": "Folder_development", "folder-mail": "Folder_mail",
    "folder-public": "Folder_people", "folder-search": "Folder_queries", "folder-templates": "Folder_config",
    "folder-remote": "Folder_generic + Misc_Earth", "folder-music": "Folder_generic + File_Audio",
    "folder-pictures": "Folder_generic + File_Image_3", "folder-videos": "Folder_generic + File_Video",
    "folder-documents": "Folder_generic + File_Text", "folder-games": "Folder_generic + App_Pairs",
    "folder-favorites": "Folder_generic + HaikuDepot_StarBlue", "folder-locked": "Folder_generic + Overlay_padlock",
    "folder-recent": "Folder_generic + App_Clock", "folder-desktop": "Folder_generic + App_Deskbar",
    "desktop": "App_Deskbar", "trash": "Trash_Empty", "trash-full": "Trash_Full", "network": "Misc_LAN",
    "computer": "Prefs_Screen", "laptop": "Prefs_Screen", "display": "Prefs_Screen", "disk": "Device_Harddisk",
    "removable": "Device_Pendrive", "usb": "Device_Pendrive", "optical": "Device_CD", "floppy": "Device_Floppy",
    "card": "Device_SD", "phone": "Device_Mobile", "scanner": "Device_FlatbedScanner", "printer": "Prefs_Printer",
    "keyboard": "Prefs_Keyboard", "mouse": "Prefs_Mouse", "game": "Prefs_Joystick", "speaker": "Misc_Speaker_Box",
    "headphones": "Misc_Speaker_Box", "microphone": "App_SoundRecorder", "camera": "App_CodyCam",
    "battery": "App_PowerStatus", "wireless": "Misc_Antenna", "document": "File_Generic", "text": "File_Text",
    "letter": "File_Text", "image": "File_Image_3", "sound": "File_Audio", "video": "File_Video",
    "code": "File_SourceCode", "script": "File_SourceCode", "web": "File_HTML", "book": "Misc_Book",
    "archive": "File_Archive", "package": "Misc_Box", "sheet": "File_Spreadsheet_Open", "slides": "File_Chart",
    "database": "App_DiskUsage", "font": "Prefs_Fonts", "program": "App_Generic", "key": "Overlay_padlock",
    "unknown": "File_Generic", "mail": "File_Mail", "calendar": "File_Task", "contact": "File_Person",
    "files": "App_Tracker", "settings": "Folder_prefs", "terminal": "App_Terminal", "editor": "App_StyledEdit",
    "calculator": "App_Calculator", "viewer": "App_ShowImage", "reader": "App_Magnify", "browser": "App_NetSurf",
    "software": "App_PackageInstaller", "monitor": "App_Pulse", "help": "Alert_Idea", "clock": "App_Clock",
    "music": "App_CDPlayer", "player": "App_MediaPlayer", "screenshot": "App_Screenshot", "usage": "App_DiskUsage",
    "find": "App_TextSearch", "paint": "App_Wonderbrush", "chat": "App_Chat", "lock": "Overlay_padlock",
    "user": "File_Person", "error": "Alert_Stop", "warning": "Alert_Warning", "information": "Alert_Info",
    "question": "Alert_Idea", "studio": "App_Pe", "browser-pointer": "Prefs_Locale + cursors/Pointer@24 24 1.15",
    "browser-window": "Misc_Window + Misc_Earth@14 12 .75", "office": "File_Stack", "drawing": "File_Graphics_Open",
    "equation": "File_Generic + App_Calculator_2",
}  # fmt: skip
#: names that have their own
_NAMED = {
    "application-zip": "File_Archive_ZIP", "application-x-7z-compressed": "File_Archive_7zip",
    "application-x-tar": "File_Archive_TAR", "application-x-compressed-tar": "File_Archive_TAR",
    "application-gzip": "File_Archive_GZ", "application-x-gzip": "File_Archive_GZ",
    "application-x-bzip": "File_Archive_BZ2", "application-x-xz": "File_Archive_XZ",
    "application-x-lzip": "File_Archive_LZIP", "application-x-lha": "File_Archive_LHA",
    "application-pdf": "File_PDF", "application-postscript": "File_Postscript", "text-x-patch": "File_Patch",
    "text-x-readme": "File_Text", "internet-mail": "App_Mail", "kmail": "App_Mail", "ark": "App_Expander",
    "utilities-file-archiver": "App_Expander", "accessories-character-map": "App_CharacterMap",
    "preferences-desktop-font": "Prefs_Fonts", "preferences-desktop-wallpaper": "Prefs_Backgrounds",
    "preferences-desktop-theme": "Prefs_Appearance", "preferences-desktop-locale": "Prefs_Locale",
    "preferences-system-network": "Prefs_Network", "preferences-system-bluetooth": "Prefs_Bluetooth",
    "preferences-desktop-sound": "Prefs_Sounds", "preferences-desktop-screensaver": "Prefs_ScreenSaver",
    "preferences-desktop-notification": "Server_InfoPopper", "system-software-update": "App_SoftwareUpdater",
    "drive-harddisk-root": "Device_Harddisk_boot", "network-vpn": "Device_VPN", "network-server": "Device_NAS",
    "microsoft-edge": "Prefs_Locale", "com.microsoft.Edge": "Prefs_Locale",
    **{f"{start}{end}": f"File_{picture}_Open" for start in ("libreoffice-", "org.libreoffice.LibreOffice.") for end, picture in
       (("writer", "Text"), ("calc", "Spreadsheet"), ("impress", "Chart"), ("base", "Database"))},
}  # fmt: skip
#: for toolbars; the rest of those are Breeze's
_ACTIONS = {
    "go-previous": "Action_GoBack_3", "go-next": "Action_GoForward_3", "go-down": "Action_GoDown_3",
    "go-up": "Action_GoUp", "go-home": "Action_GoHome_3", "edit-find": "Action_Search",
    "document-save": "Document_Save", "mail-send": "Mail_Send", "mail-message-new": "Mail_New",
    "mail-reply-sender": "Mail_Reply", "mail-forward": "Mail_Forward", "mail-mark-junk": "Mail_Junk",
}  # fmt: skip


def build() -> Files:
    from default_themes import extras

    top = extras.haiku()

    @functools.cache
    def picture(names_: str) -> bytes:
        whole = ""
        for i, part in enumerate(names_.split(" + ")):
            name, _, place = part.partition("@")
            drawing = _inside((top / "svg" / f"{name}.svg").read_text(encoding="utf-8"), f"p{i}-")
            x, y, scale = (place or "-1 30 .55").split()
            whole += f'<g transform="translate({x} {y}) scale({scale})">{drawing}</g>' if i else drawing
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64" '
                f'color-interpolation="linearRGB">{whole}</svg>\n').encode()  # fmt: skip

    shelf = Shelf(scalable=True)
    known = {kind: {n for group in shown.values() for n in group} for kind, shown in names.shown().items()}
    for kind, wanted in known.items():
        for name in sorted(wanted & set(_NAMED)):
            shelf.put(ANY, kind, name, picture(_NAMED[name]))
    for name, other in _ACTIONS.items():
        shelf.put(ANY, "actions", name, picture(other))
    for name in ("start-here", "start-here-kde", "start-here-kde-plasma"):
        for end in ("", "-symbolic"):
            shelf.put(ANY, "places", name + end, picture("App_Deskbar"))
    shelf.fill(lambda name, _: picture(_SAME[name]), (ANY,))
    shelf.link(ANY, "actions", "folder-open-recent", "places", "folder-recent")
    shelf.exact(extras.breeze())
    licence = {"LICENSE-Haiku": (top / "LICENSE").read_bytes()}
    return shelf.finish("BeOS (retheme)", "Haiku's icons for KDE", (CREDITS, BREEZE), LICENCES[1:], licence)


_SPACE = re.compile(r">\s+<|\s{2,}|\n")


def _inside(drawing: str, own: str) -> str:
    """What is in it, with ids that nothing else has."""
    drawing = drawing[drawing.index(">", drawing.index("<svg")) + 1 : drawing.rindex("</svg>")]
    drawing = re.sub(r'\bid="', f'id="{own}', drawing)
    drawing = re.sub(r"url\(#", f"url(#{own}", drawing)
    drawing = re.sub(r'href="#', f'href="#{own}', drawing)
    return _SPACE.sub(lambda m: "><" if m[0][0] == ">" else " ", drawing).strip()
