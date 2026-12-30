#!/usr/bin/env python3
"""Write down which versions of the themes there have been (data/versions.json), and how our icon sets are
now (data/icons/versions.json).

    tools/record_versions.py                       add the themes as they are drawn now, as "next"
    tools/record_versions.py --release 2026.12.30  "next" becomes this release

A version from between two releases is dropped again when the theme changes before the release:
nobody has it. Those of releases stay for good, with the date that their packs carry.
"""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from default_themes import icons, make  # noqa: E402
from default_themes.icons.sets import SETS  # noqa: E402
from default_themes.theme import themes  # noqa: E402

FILE = ROOT / "src/default_themes/data/versions.json"
ICONS = ROOT / "src/default_themes/data/icons/versions.json"
NEXT = "next"


def drawn(name: str) -> str:
    t = themes()[name]
    return make.version(t, make.files(t)).digest()


def _icons(name: str) -> str:
    return icons.digest(SETS[name]())


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    p.add_argument("--release", metavar="NAME")
    args = p.parse_args()
    with ProcessPoolExecutor() as pool:
        now = dict(zip(SETS, pool.map(_icons, SETS), strict=True))
    changed = [name for name, digest in now.items() if icons.recorded().get(name) != digest]
    ICONS.write_text(json.dumps(now, indent=1) + "\n", encoding="utf-8")
    icons.recorded.cache_clear()  # themes name their icons by it
    print("icons:", ", ".join(changed) or "no changes")
    with ProcessPoolExecutor() as pool:
        now = dict(zip(themes(), pool.map(drawn, themes()), strict=True))
    record, new = make.record(), 0
    for name, digest in now.items():
        past = {h: r for h, r in record.get(name, {}).items() if r != NEXT or h == digest}
        if digest in past and list(past)[-1] != digest:  # an older one is back
            past[digest] = past.pop(digest)
        new += digest not in past
        past.setdefault(digest, NEXT)
        if args.release:
            past = {h: args.release if r == NEXT else r for h, r in past.items()}
        record[name] = past
    FILE.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    waiting = sum(NEXT in past.values() for past in record.values())
    print(f"{new} new versions; {waiting} themes changed since the last release")


if __name__ == "__main__":
    main()
