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

cat > "$tmp/scene.sh" <<'S'
# only KDE's own programs on the taskbar; retheme takes them along
pins="'applications:systemsettings.desktop', 'applications:org.kde.dolphin.desktop', 'applications:org.kde.konsole.desktop', 'applications:org.kde.kate.desktop'"
busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s \
  "for (const p of panels()) for (const w of p.widgets('org.kde.plasma.icontasks')) { w.currentConfigGroup = ['General']; w.writeConfig('launchers', [$pins]); }" >/dev/null
settle 1
retheme "$ARGS"
mkdir -p ~/Documents ~/Pictures ~/Music ~/Projects
cat > ~/.ls.sh <<'L'
printf '\e[1;32mretheme\e[0m:\e[1;34m~/Projects\e[0m$ ls --color\n'
printf '\e[1;34mdocs\e[0m  \e[1;34msrc\e[0m  \e[1;34mtests\e[0m  \e[1;32mrun.sh\e[0m  \e[1;31mdata.tar\e[0m  \e[1;35mlogo.png\e[0m  README\n'
for i in 0 1 2 3 4 5 6 7; do printf '\e[4%sm    \e[0m' $i; done; echo
for i in 0 1 2 3 4 5 6 7; do printf '\e[10%sm    \e[0m' $i; done; echo
sleep 60
L
cat > ~/.place.js <<'J'
const spots = {konsole: [84, 60, 720, 380], dolphin: [560, 230, 740, 480]};
for (const w of workspace.windowList())
  for (const [name, [x, y, width, height]] of Object.entries(spots))
    if (w.resourceClass.toString().includes(name)) {
      w.frameGeometry = {x, y, width, height};
      if (name == "dolphin") workspace.activeWindow = w;  // in front, whichever came last
    }
J
konsole -e bash ~/.ls.sh >/dev/null 2>&1 &
dolphin ~/Projects/.. >/dev/null 2>&1 & ready org.kde.dolphin-$!; settle 2
kwin() { busctl --user call org.kde.KWin /Scripting org.kde.kwin.Scripting "$@"; }
kwin loadScript s ~/.place.js; kwin start; settle 1.5
shot preview
S

one() {
  local t=$1 work=$tmp/$1
  mkdir -p "$work/home"
  env HOME="$work/home" XDG_CONFIG_HOME= XDG_DATA_HOME= XDG_STATE_HOME= \
    python3 -m retheme install "$repo/dist/$t.tar.gz" --yes >/dev/null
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
    echo "$t: done"
  else
    echo "$t: no picture"; tail -5 "$work/session.log" "$work/kwin.log"; return 1
  fi
}
python3 "$repo/tools/build.py" "$@" >/dev/null
export -f one; export repo retheme out tmp
printf '%s\n' "$@" | xargs -P "${PREVIEW_JOBS:-3}" -I{} bash -c 'one {}'
