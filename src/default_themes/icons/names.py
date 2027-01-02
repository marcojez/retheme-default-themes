"""Which picture is meant by the names that programs ask for.

The names are those that Breeze has (``data/icons/names.txt``), and the rules say what they show: the first
that fits counts. What none fits is left to Breeze.
"""

from __future__ import annotations

import functools
import re
from collections.abc import Collection, Iterator, Mapping

from default_themes import icons

_FOLDERS = (
    ("home", "home"), ("music|sound|podcast", "music"), ("image|picture|drawing|paint|design|blender", "pictures"),
    ("video", "videos"), ("download", "downloads"), ("public(?:share)?|image-people", "public"), ("templates?", "templates"),
    ("cloud|dropbox|gdrive|owncloud|onedrive|remote|network|html", "remote"), ("bookmark|favorites|important",
    "favorites"), ("locked|encrypted|decrypted|unlocked|sign", "locked"), ("recent|temp|log", "recent"),
    ("development|build|git|script|java|docker|godot|extension|database|root", "development"), ("games", "games"),
    ("mail", "mail"), ("search|saved-search", "search"), ("desktop", "desktop"),
    ("documents?|text|txt|notes|book|library|presentation|table|calculate|chart|print|comic|language", "documents"),
)  # fmt: skip

#: kind -> what a name looks like, all of it -> the picture
RULES: dict[str, tuple[tuple[str, str], ...]] = {
    "places": (
        (r".*-symbolic|start-here.*|folder-activities", ""),
        (r"folder-open|document-open-folder", "folder-open"), (r"folder-trash|user-trash", "trash"),
        (r"user-trash-full", "trash-full"), (r"user-home", "folder-home"), (r"user-desktop|desktop", "desktop"),
        (r"network-(server|workgroup)|folder-network", "network"), (r"certificate-server", "key"), (r"favorites", "folder-favorites"),
        (r"library-music", "folder-music"),
        *((rf"folder[-_]({words})s?", f"folder-{picture}") for words, picture in _FOLDERS),
        (r"folder.*|stock_folder|inode-directory", "folder"),
    ),
    "devices": (
        (r".*-symbolic", ""), (r"audio-(card|speakers?)", "speaker"), (r"audio-head.*", "headphones"),
        (r"audio-input-.*", "microphone"), (r"battery.*", "battery"), (r"camera.*", "camera"),
        (r"computer-laptop", "laptop"), (r"computer|cpu|memory", "computer"), (r"cups.*|printer.*", "printer"),
        (r"scanner", "scanner"), (r"drive-harddisk-encrypted", "lock"), (r"drive-optical|media-(optical|write).*", "optical"),
        (r"drive-removable-media-usb.*|media-flash-memory-stick", "usb"), (r"drive-removable-media", "removable"),
        (r"drive-.*", "disk"), (r"media-flash.*|auth-sim", "card"), (r"media-floppy.*", "floppy"),
        (r"input-gam.*", "game"), (r"input-keyboard.*", "keyboard"), (r"input-(mouse|touchpad|tvremote)", "mouse"),
        (r"input-(tablet|touchscreen)", "phone"), (r"network-wireless.*", "wireless"), (r"network-.*", "network"),
        (r".*phone.*|multimedia-player", "phone"), (r"monitor|video-.*", "display"),
    ),
    "mimetypes": (
        (r".*-symbolic", ""), (r"inode-directory", "folder"), (r"unknown|none|application-x-zerosize", "unknown"),
        (r"application-x-trash", "trash"),
        (r".*(certificate|cert|cerl?|pkcs|pgp|pem-key|encrypted|keygroup).*", "key"),
        (r".*(calendar).*", "calendar"), (r".*(vcard|address-book|contact).*", "contact"),
        (r"message.*|x-mail.*|.*(msoutlook|stardivision\.mail)", "mail"),
        (r".*font.*", "font"), (r"image.*|.*(drawing|graphics|\.draw|\.image|libreoffice-draw|illustrator|visio|krita"
         r"|tgif|wmf|scribus|publisher|dicom|kontour|blender).*", "image"),
        (r"video.*|.*(realvideo|realmedia|flash|mplayer|kdenlive|matroska).*", "video"),
        (r"audio.*|.*(ogg|cda|audacity|podcast).*", "sound"),
        (r".*(spreadsheet|excel|\.calc|sheet|xlsx?|xltx?|gnumeric|applix-spread|quattro|siag|csv|kmymoney|skgc?|chart).*",
         "sheet"),
        (r".*(presentation|powerpoint|impress|pptx?|potx?|egon).*", "slides"),
        (r".*(iso|cd-image|cue|k3b|raw-disk|apple-diskimage|\bwim|ms-wim|[-.]rom|vdi|vhd|vmdk|hdd|qemu|squashfs).*",
         "optical"),
        (r".*(package|deb|rpm|flatpak|snap|appimage|xpinstall|extension|extpack|app-bundle|ova|ovf|pkpass).*", "package"),
        (r".*(zip|compress|tar|rar|7z|archive|gzip|bzip|xz|lz|lha|ace|arc|arj|cpio|zoo|-ar|partial|binhex|macbinary"
         r"|nzb|torrent|kgetlist).*", "archive"),
        (r".*(html|mswinurl|web-template|uri-|xhtml).*", "web"),
        (r".*(sqlite|access|kexi|database|sql).*", "database"),
        (r".*(pdf|postscript|dvi|epub|djvu|fictionbook|fb2|chm|viewps|viewbib).*", "book"),
        (r".*(msword|ms-word|wordprocessing|writer|opendocument\.text|office\.do|libreoffice-(oasis-)?(text|master)"
         r"|rtf|abiword|kword|wordperfect|mswrite|applix-word|sxw|office-document|onenote|odf|lyx).*", "letter"),
        (r".*(executable|msdownload|sharedlib|object|core|desktop|dos-exec|virtualbox|it87|theme|plasma).*", "program"),
        (r".*(shellscript|script|awk|perl|python|ruby|php|tcl|lua|makefile|cmake|dockerfile|install|m4).*", "script"),
        (r".*(c\+\+|csrc|chdr|csharp|java|rust|go$|haskell|kotlin|scala|pascal|fortran|ada|nim|objc|qml|-r$|json|xml|toml"
         r"|dtd|xsd|xslt|css|patch|spec|relaxng|sgml|rdf|designer|gdscript|godot|opml|linguist|typst|wml|hex|x-tex|bibtex|texinfo|po$"
         r"|gettext|katefilelist).*", "code"),
        (r"text.*|application-x-(sr.*|sub.*|sami|kcsrc|troff.*)|x-office.*", "text"),
        (r".*", "document"),
    ),
    "categories": (
        (r".*-symbolic|applications-all", ""), (r"applications-(accessories|utilities)", "calculator"),
        (r"applications-development", "script"), (r"applications-education.*|applications-science", "book"),
        (r"applications-(games)", "game"), (r"applications-graphics", "paint"), (r"applications-(internet|network)", "browser"),
        (r"applications-multimedia", "player"), (r"applications-office", "letter"),
        (r"applications-(system|engineering)", "settings"), (r"applications-other", "program"),
    ),
    "preferences": (
        (r".*-symbolic|yast.*|plasma.*|preferences-(git|smart-status|scroll|tabs)", ""),
        (r".*(network-server|network-share|network-sharing|network-(ldap|nis|iscsi|ethernet|dsl)|system-network).*", "network"),
        (r".*(bluetooth|wireless|proxy|thunderbolt).*", "wireless"), (r".*(sound|speech|notification-bell).*", "speaker"),
        (r".*(keyboard).*", "keyboard"), (r".*(mouse|touchpad|cursors|gestures).*", "mouse"),
        (r".*(tablet|touchscreen|kdeconnect|kde-connect).*", "phone"), (r".*(gaming).*", "game"),
        (r".*(color|theme|icons|effects|animations|wallpaper|splash).*", "paint"), (r".*font.*", "font"),
        (r".*(display|screensaver|randr|virtual).*", "display"), (r".*(login|users?|accounts|identification|sudo).*", "user"),
        (r".*(password|cryptography|security|firewall|ssl|lock-screen|kerberos|vpn).*", "lock"),
        (r".*(search|baloo|krunner|filter).*", "find"), (r".*(printer).*", "printer"), (r".*(scanner).*", "scanner"),
        (r".*(disks|drive|backup).*", "disk"), (r".*(cpu|performance|power|services|startup|session|virtualization).*", "computer"),
        (r".*(time|schedule|recurring).*", "clock"), (r".*(web-browser|locale|language).*", "browser"),
        (r".*(windows|document|applications|menu|navigation|activities|launch).*", "program"),
        (r".*(notification|log|releasenotes).*", "letter"), (r".*(filetype).*", "document"),
        (r".*(multimedia).*", "player"), (r"preferences.*", "settings"),
    ),
}  # fmt: skip

#: programs of KDE and things that every desktop has. Those of others keep their own faces, but for some that are on
#: many taskbars: these get a picture of what they are for, not one that looks like their logo. Browsers have three, so
#: that they can be told apart
APPS: dict[str, str] = {
    "files": "system-file-manager org.kde.dolphin dolphin file-manager",
    "settings": "preferences-system systemsettings org.kde.systemsettings breeze-settings",
    "terminal": "utilities-terminal org.kde.konsole konsole yakuake org.kde.yakuake terminal xterm",
    "editor": "accessories-text-editor kate org.kde.kate kwrite org.kde.kwrite text-editor",
    "calculator": "accessories-calculator kcalc org.kde.kcalc kalgebra org.kde.kalgebra kmplot org.kde.kmplot",
    "viewer": "gwenview org.kde.gwenview graphics-viewer koko org.kde.koko photos",
    "reader": "okular org.kde.okular graphics-viewer-document",
    "archive": "ark org.kde.ark utilities-file-archiver",
    "browser": "internet-web-browser konqueror org.kde.konqueror web-browser microsoft-edge com.microsoft.Edge",
    "studio": "vscode code visual-studio-code com.visualstudio.code com.visualstudio.code-oss code-oss vscodium codium "
              "com.vscodium.codium",
    "browser-pointer": "firefox firefox-esr firefox-developer-edition firefoxdeveloperedition firefox-nightly "
                       "org.mozilla.firefox org.mozilla.FirefoxNightly",
    "browser-window": "google-chrome google-chrome-stable google-chrome-beta google-chrome-unstable com.google.Chrome "
                      "com.google.ChromeDev chromium chromium-browser org.chromium.Chromium",
    "office": "libreoffice-startcenter libreoffice-main libreoffice org.libreoffice.LibreOffice "
              "org.libreoffice.LibreOffice.startcenter",
    "letter": "libreoffice-writer org.libreoffice.LibreOffice.writer",
    "sheet": "libreoffice-calc org.libreoffice.LibreOffice.calc",
    "slides": "libreoffice-impress org.libreoffice.LibreOffice.impress",
    "drawing": "libreoffice-draw org.libreoffice.LibreOffice.draw",
    "database": "libreoffice-base org.libreoffice.LibreOffice.base",
    "equation": "libreoffice-math org.libreoffice.LibreOffice.math",
    "software": "plasmadiscover org.kde.discover muondiscover kubuntu-manage-software org.manjaro.pamac.manager "
                "system-software-install system-software-update",
    "monitor": "utilities-system-monitor org.kde.plasma-systemmonitor ksysguardd utilities-energy-monitor",
    "help": "help-browser system-help khelpcenter org.kde.khelpcenter",
    "clock": "kalarm org.kde.kalarm ktimer kclock org.kde.kclock org.kde.ktimetracker ktimetracker kteatime org.kde.kteatime",
    "music": "elisa org.kde.elisa juk org.kde.juk amarok org.kde.amarok",
    "player": "dragonplayer org.kde.dragonplayer haruna org.kde.haruna kaffeine org.kde.kaffeine",
    "screenshot": "spectacle org.kde.spectacle ksnapshot accessories-screenshot-tool",
    "usage": "filelight org.kde.filelight partitionmanager org.kde.partitionmanager",
    "find": "kfind org.kde.kfind baloo system-search",
    "paint": "kolourpaint org.kde.kolourpaint kcolorchooser org.kde.kcolorchooser",
    "mail": "internet-mail kmail org.kde.kmail2 mail-client kontact org.kde.kontact",
    "calendar": "office-calendar korganizer org.kde.korganizer merkuro org.kde.merkuro.calendar",
    "contact": "office-address-book kaddressbook org.kde.kaddressbook",
    "chat": "konversation org.kde.konversation org.kde.neochat neochat kopete org.kde.kopete internet-telephony",
    "lock": "kwalletmanager kwalletmanager2 org.kde.kwalletmanager5 kleopatra org.kde.kleopatra kgpg org.kde.kgpg",
    "font": "kfontview org.kde.kfontview preferences-desktop-font-installer accessories-character-map kcharselect org.kde.kcharselect",
    "computer": "hwinfo org.kde.kinfocenter kinfocenter", "network": "krdc org.kde.krdc krfb org.kde.krfb knetattach",
    "phone": "kdeconnect org.kde.kdeconnect.app org.kde.kdeconnect", "scanner": "skanlite org.kde.skanlite skanpage org.kde.skanpage",
    "program": "system-run application-x-executable", "script": "utilities-log-viewer org.kde.kjournaldbrowser",
    "settings ": "kmenuedit org.kde.kmenuedit", "text": "klipper org.kde.klipper", "camera": "kamoso org.kde.kamoso",
    "code": "kdiff3 org.kde.kdiff3 kompare org.kde.kompare",
}  # fmt: skip

#: messages, and what else has a picture instead of lines
STATUS: dict[str, str] = {
    "error": "dialog-error error", "warning": "dialog-warning", "information": "dialog-information",
    "question": "dialog-question", "lock": "dialog-password", "user": "avatar-default user-identity",
    "trash-full": "user-trash-full",
}


@functools.cache
def known() -> dict[str, tuple[str, ...]]:
    """Kind -> the names Breeze has, and the usual ones that it lacks."""
    out: dict[str, list[str]] = {"devices": ["media-floppy"]}
    for line in icons.data("names.txt").splitlines():
        kind, _, name = line.partition(" ")
        out.setdefault(kind, []).append(name)
    return {kind: tuple(names) for kind, names in out.items()}


#: words that KDE takes for the first half of a file type
_MEDIA = {"text", "application", "image", "audio", "inode", "video", "message", "model", "multipart"}
#: kinds that may stand in for each other
_ALIKE = {"categories": "apps", "preferences": "apps"}


def shortened(name: str) -> Iterator[str]:
    """What KDE tries next in the same theme, before it asks the ones that this inherits from."""
    while (cut := name.rfind("-")) > 1:
        name = name[:cut].removesuffix("-x")
        yield name
    if name in _MEDIA:
        yield f"{name}-x-generic"


def mistaken(name: str, kind: str, have: Mapping[str, Collection[str]]) -> bool:
    """Whether a theme with these names, and their kinds, would show something else for this one."""
    if name in have:
        return False
    found = next((n for n in shortened(name) if n in have), None)
    return found is not None and _ALIKE.get(kind, kind) not in {_ALIKE.get(k, k) for k in have[found]}


@functools.cache
def shown() -> dict[str, dict[str, tuple[str, ...]]]:
    """Kind -> picture -> its names."""
    out: dict[str, dict[str, list[str]]] = {}
    for kind, rules in RULES.items():
        patterns = [(re.compile(pattern), picture) for pattern, picture in rules]
        for name in known()[kind]:
            picture = next((p for pattern, p in patterns if pattern.fullmatch(name)), "")
            if picture:
                out.setdefault(kind, {}).setdefault(picture, []).append(name)
    for kind, table in (("apps", APPS), ("status", STATUS)):
        for picture, names in table.items():
            out.setdefault(kind, {}).setdefault(picture.strip(), []).extend(names.split())
    return {kind: {p: tuple(dict.fromkeys(n)) for p, n in table.items()} for kind, table in out.items()}
