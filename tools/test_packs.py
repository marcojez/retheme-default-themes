"""Make the small packs that retheme's own tests use: real themes without their pictures.

    python3 tools/test_packs.py ../retheme/tests/packs
"""

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
NAMES = ("amiga", "apple2", "cde_grass", "grid", "macintosh", "win95")


def main(target: Path) -> None:
    from default_themes import make
    from default_themes.theme import themes
    from retheme import archive, store

    target.mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        files = {n: c for n, c in make.files(themes()[name]).items()
                 if not n.endswith((".png", ".jpg"))}  # fmt: skip
        v = make.version(themes()[name], files)
        v.date = "2026-12-29T12:00:00+00:00"
        store.add(v, files, dated=True)
        archive.write(target / f"{name}.tar.gz", [v], {}, dated=False)


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as home:
        for variable in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME"):
            os.environ.pop(variable, None)
        os.environ["HOME"] = home
        main(folder)
