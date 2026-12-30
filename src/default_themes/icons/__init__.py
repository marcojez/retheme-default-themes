"""Icon sets: our own pictures, and those of others that are changed or put together here.

``pixels.py`` turns pictures made of characters into SVG files, ``names.py`` knows which of them programs
ask for by which name, and ``sets.py`` has the sets. A set's folder has a hash of its content in its name:
retheme never replaces icons that are there already, so a changed set needs another name. The hashes are in
``data/icons/versions.json`` (``tools/record_versions.py``), so that a theme can name its icons without
drawing them.
"""

from __future__ import annotations

import functools
import hashlib
import json
from importlib import resources
from pathlib import Path

#: a file's content, or where a link leads
Files = dict[str, "bytes | Link"]


class Link(str):
    """A link, relative to where it is."""


def data(name: str) -> str:
    return resources.files("default_themes").joinpath("data/icons", name).read_text(encoding="utf-8")


@functools.cache
def recorded() -> dict[str, str]:
    return json.loads(data("versions.json"))


def digest(files: Files) -> str:
    sums = hashlib.sha256()
    for path, content in sorted(files.items()):
        kind, body = (b"link", content.encode()) if isinstance(content, Link) else (b"file", content)
        sums.update(b"%s %s %d\n" % (kind, path.encode(), len(body)) + body)
    return sums.hexdigest()[:7]


def folder(name: str, version: str = "") -> str:
    """What the set is called in the settings; other names are those of finished sets."""
    from default_themes.icons.sets import SETS

    if name not in SETS:
        return name
    return f"Retheme-{name.replace(' ', '-')}-{version or recorded()[name]}"


def write(files: Files, out: Path) -> None:
    for path, content in files.items():
        file = out / path
        file.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, Link):
            file.symlink_to(content)
        else:
            file.write_bytes(content)


def make(name: str, out: Path) -> None:
    """Put a set together in this folder, if it is still the one that is recorded."""
    from default_themes.icons.sets import SETS

    files = SETS[name]()
    if digest(files) != recorded().get(name):
        raise SystemExit(f"icons “{name}” have changed. If that is meant: tools/record_versions.py")
    write(files, out)
