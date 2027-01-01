#!/bin/bash
# Take the themes' preview pictures (src/default_themes/data/previews) in private nested sessions.
#
#   tools/previews.sh [THEME...]      (PREVIEW_JOBS sessions at a time, 3 unless set)
#
# Needs a checkout of retheme: ../retheme, or where RETHEME says.
set -eu
repo=$(cd "$(dirname "$0")/.." && pwd)
retheme=$(cd "${RETHEME:-$repo/../retheme}" && pwd)
export PYTHONPATH="$repo/src:$retheme/src"
out=$repo/src/default_themes/data/previews; mkdir -p "$out"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
[ $# -gt 0 ] || set -- $(python3 -c 'from default_themes.theme import themes; print(*themes())')

cat "$repo/tools/scene.sh" - > "$tmp/scene.sh" <<'S'
pin
retheme "$ARGS"
windows
shot preview
S

one() {
  local t=$1 work=$tmp/$1
  mkdir -p "$work/home"
  env HOME="$work/home" XDG_CONFIG_HOME= XDG_DATA_HOME= XDG_STATE_HOME= \
    python3 -m retheme install "$repo/dist/$t.tar.gz" --yes >/dev/null ||
    { echo "$t: not installed"; return 1; }
  "$retheme/tools/nested.sh" "$work" "$tmp/scene.sh" "$t" || true
  if [ -s "$work/preview.png" ]; then
    python3 - "$work/preview.png" "$out/$t.png" <<'P'
import sys
from PIL import Image, ImageChops
im = Image.open(sys.argv[1]).convert("RGB")
small = im.quantize(256, dither=Image.Dither.NONE)
# a picture with many shades would take the window's colours away
off = max(high for _, high in ImageChops.difference(im, small.convert("RGB")).getextrema())
(small if off < 40 else im).save(sys.argv[2], optimize=True)
P
    rm -rf "$work"  # with all themes, they would fill a small /tmp
    echo "$t: done"
  else
    echo "$t: no picture"; tail -n 5 "$work/session.log" "$work/kwin.log"; return 1
  fi
}
python3 "$repo/tools/build.py" "$@" >/dev/null
export -f one; export repo retheme out tmp
printf '%s\n' "$@" | xargs -P "${PREVIEW_JOBS:-3}" -I{} bash -c 'one {}'
