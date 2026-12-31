"""Draw the themes and pack them, as they are published: dist/NAME.tar.gz and dist/index.json.

    python3 tools/build.py [NAME...]     only these themes (then without the index)
    python3 tools/build.py --check       only draw them, and compare their versions with the record
    python3 tools/build.py --release 2026.12.30
                                         for that release: adds where older versions are, from the
                                         index of the last one

Needs retheme, for the format of themes and packs. The same sources make the same files, byte for
byte. Runs in a temporary home of its own.
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
DIST = ROOT / "dist"
REPOSITORY = "https://github.com/marcojez/retheme-default-themes"


def moment(release: str) -> str:
    """When a release came out, by its name: 2026.12.30, or 2026.12.30.2 for a second one."""
    if release == "next":
        return datetime.now(timezone.utc).isoformat(timespec="seconds")
    year, month, day, *more = map(int, release.split("."))
    number = more[0] if more else 0
    # an hour for each release of a day, and a minute for each when there are no hours left
    hour, minute = 12 + min(number, 11), max(number - 11, 0)
    return datetime(year, month, day, hour, minute, tzinfo=timezone.utc).isoformat()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("names", nargs="*")
    p.add_argument("--check", action="store_true")
    p.add_argument("--release", metavar="NAME", default="")
    args = p.parse_args()
    for variable in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME"):
        os.environ.pop(variable, None)
    with tempfile.TemporaryDirectory(prefix="themes-") as home:
        os.environ["HOME"] = home
        if args.check:  # makes no files
            build(args.names, True, args.release)
            return
        (ROOT / ".cache").mkdir(exist_ok=True)
        with (ROOT / ".cache/build.lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)  # another build would take away the icons that this one is packing
            build(args.names, False, args.release)


def build(names: list[str], check: bool, release: str) -> None:
    from default_themes import extras, make
    from default_themes.theme import themes
    from retheme import archive, store

    known, record = themes(), make.record()
    chosen = names or list(known)
    if not check:
        DIST.mkdir(exist_ok=True)
        for old in DIST.glob("*.tar.gz") if not names else ():
            old.unlink()
    before = last_index() if release else {"themes": {}}
    if release and any("next" in past.values() for past in record.values()):
        raise SystemExit(f"first: tools/record_versions.py --release {release}")
    index: dict[str, dict] = {}
    wrong = []
    for name, content in make.build(chosen):
        t = known[name]
        v = make.version(t, content)
        v.date = "2000-01-01T00:00:00+00:00"
        store.add(v, content, dated=True)
        newest, since = list(record[name].items())[-1]
        if v.hash != newest:
            wrong.append(f"{name}: drawn {v.hash[:7]}, recorded {newest[:7]}")
            continue
        if check:
            continue
        store.rewrite(v, date=moment(since))
        file = DIST / f"{name}.tar.gz"
        contents = extras.contents(t)
        archive.write(file, [v], contents, extras.elsewhere(t), dated=False)
        index[name] = {
            "title": t.name, "group": t.group, "packs": [{
                "version": v.hash, "file": file.name, "assets": sorted(contents),
                "sha256": hashlib.sha256(file.read_bytes()).hexdigest(), "size": file.stat().st_size,
            }, *older(before, name, v.hash)],
        }  # fmt: skip
        print(f"{file.name:<24} {file.stat().st_size / 1e6:5.1f} MB  {v.ref.short}", flush=True)
    if wrong:
        raise SystemExit("\n".join(wrong) + "\nIf that is meant: tools/record_versions.py")
    if check:
        print(f"{len(chosen)} themes are as recorded")
    elif not names:
        text = json.dumps({"format": 1, "release": release, "themes": index}, indent=1, ensure_ascii=False) + "\n"
        (DIST / "index.json").write_text(text, encoding="utf-8")
        total = sum(f.stat().st_size for f in DIST.glob("*.tar.gz"))
        print(f"{len(index)} packs, {total / 1e6:.0f} MB")


def last_index() -> dict:
    """What the last release had. Nothing, before the first."""
    try:
        with urllib.request.urlopen(f"{REPOSITORY}/releases/latest/download/index.json", timeout=30) as f:
            return json.load(f)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return {"themes": {}}
        raise


def older(before: dict, name: str, now: str) -> list[dict]:
    """The packs of other versions, newest first. Those of the last release get its address."""
    packs = before["themes"].get(name, {}).get("packs", [])
    where = f"{REPOSITORY}/releases/download/{before.get('release')}/"
    return [p | {"file": urljoin(where, p["file"])} for p in packs if p["version"] != now]


if __name__ == "__main__":
    main()
