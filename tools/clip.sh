#!/bin/bash
# Take the pictures of a mix that is changed by hand, saved, and loaded again, for the animation in
# retheme's README (tools/pictures.py puts it together). All in one private nested session.
#
#   tools/clip.sh
#
# Needs a checkout of retheme: ../retheme, or where RETHEME says.
set -eu
repo=$(cd "$(dirname "$0")/.." && pwd)
retheme=$(cd "${RETHEME:-$repo/../retheme}" && pwd)
export PYTHONPATH="$repo/src:$retheme/src"
out=$repo/docs/images/clip; mkdir -p "$out"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

cat "$repo/tools/scene.sh" - > "$tmp/scene.sh" <<'S'
for t in macintosh winxp lcars; do retheme install "$ARGS/$t.tar.gz" --yes; done
pin
retheme macintosh winxp:wallpaper
windows
shot mix
# what a user does in Plasma's edit mode
js "const p = new Panel; p.location = 'bottom'; p.height = 60; p.lengthMode = 'fit'; p.alignment = 'center'; p.floating = true;
const w = p.addWidget('org.kde.plasma.icontasks'); w.currentConfigGroup = ['General']; w.writeConfig('launchers', $pins);"
settle 2; place
shot dock
retheme save mine
retheme lcars; settle 1.5; place
retheme mine; settle 2; place
shot mine
S

python3 "$repo/tools/build.py" macintosh winxp lcars >/dev/null
NESTED_TIMEOUT=100 "$retheme/tools/nested.sh" "$tmp" "$tmp/scene.sh" "$repo/dist" || true
for n in mix dock mine; do
  [ -s "$tmp/$n.png" ] || { echo "no picture: $n"; tail -20 "$tmp/session.log"; exit 1; }
done
python3 - "$tmp" "$out" <<'P'
import re
import sys
from pathlib import Path

from PIL import Image

tmp, out = map(Path, sys.argv[1:])
for name in ("mix", "dock", "mine"):
    im = Image.open(tmp / f"{name}.png").convert("RGB")
    im.quantize(256, dither=Image.Dither.NONE).save(out / f"{name}.png", optimize=True)
said = re.search(r"^(Saved the desktop as \S+):", (tmp / "session.log").read_text(), re.MULTILINE)
(out / "saved.txt").write_text(said[1] + "\n")
P
cat "$out/saved.txt"
