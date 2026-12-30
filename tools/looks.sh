#!/bin/bash
# What the preview does not show, as one picture: long titles, Dolphin's lists, a maximised window, a
# menu, text that is selected, System Settings. In private sessions, two at a time, in half a minute.
#
#   tools/looks.sh THEME OUT.png        (its version has to be recorded: tools/record_versions.py)
set -eu
repo=$(cd "$(dirname "$0")/.." && pwd)
retheme=$(cd "${RETHEME:-$repo/../retheme}" && pwd)
theme=$1 out=$(realpath "$2")
PYTHONPATH="$repo/src:$retheme/src" python3 "$repo/tools/build.py" "$theme" >/dev/null  # not an old pack
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

cat "$repo/tools/scene.sh" - > "$tmp/common.sh" <<'S'
pin
retheme "$ARGS"
long="A folder with quite a long name so that its title needs more room than there is"
mkdir -p ~/"$long"/{Letters,Pictures} ~/.local/share/dolphin/view_properties/global
echo "Some text" > ~/"$long/notes about the sizes of title bars and task bars.txt"
call() { gdbus call --session --dest "$1" --object-path "$2" --method "${@:3}" >/dev/null 2>&1; }
put() {  # NAME X Y WIDTH HEIGHT, or NAME full
  local how="w.frameGeometry = {x: ${2/full/0}, y: ${3:-0}, width: ${4:-0}, height: ${5:-0}};"
  [ "$2" != full ] || how="w.setMaximize(true, true);"
  echo "for (const w of workspace.windowList()) if (w.resourceClass.toString().includes('$1')) { $how workspace.activeWindow = w; }" > ~/.put.js
  placed=$((placed + 1)); kwin loadScript ss ~/.put.js "put$placed"; kwin start; settle 1
}
S
cat "$tmp/common.sh" - > "$tmp/one.sh" <<'S'
printf '[Dolphin]\nVersion=4\nViewMode=1\nPreviewsShown=true\n' > ~/.local/share/dolphin/view_properties/global/.directory
dolphin --select ~/"$long/Letters" >/dev/null 2>&1 & d=$!
kate --new ~/"$long/notes about the sizes of title bars and task bars.txt" >/dev/null 2>&1 & k=$!
ready org.kde.dolphin-$d; ready org.kde.kate-$k; settle 3
put dolphin 40 40 560 330; put kate 330 300 720 400
call org.kde.kate-$k /kate/MainWindow_1 org.kde.KMainWindow.activateAction edit_select_all; settle 1
shot one
S
cat "$tmp/common.sh" - > "$tmp/two.sh" <<'S'
systemsettings kcm_mouse >/dev/null 2>&1 &
dolphin ~/"$long" >/dev/null 2>&1 & d=$!
ready org.kde.dolphin-$d; settle 2.5
put systemsettings 500 180 780 520; put dolphin full; shot two-full
put systemsettings 500 180 780 520
busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell activateLauncherMenu >/dev/null 2>&1 || true
settle 1.5; shot two-menu
S
for part in one two; do
  mkdir -p "$tmp/$part/home"
  env HOME="$tmp/$part/home" XDG_CONFIG_HOME= XDG_DATA_HOME= XDG_STATE_HOME= PYTHONPATH="$retheme/src" \
    python3 -m retheme install "$repo/dist/$theme.tar.gz" --yes >/dev/null
  "$retheme/tools/nested.sh" "$tmp/$part" "$tmp/$part.sh" "$theme" || true &
done
wait
python3 - "$out" "$tmp"/one/one.png "$tmp"/two/two-full.png "$tmp"/two/two-menu.png <<'P'
import sys
from pathlib import Path
from PIL import Image
out, *files = sys.argv[1:]
found = [Image.open(f).convert("RGB") for f in files if Path(f).exists()]
if len(found) < len(files):
    print("missing:", *(Path(f).name for f in files if not Path(f).exists()))
sheet = Image.new("RGB", (max(i.width for i in found), sum(i.height + 8 for i in found)), "#ff00ff")
y = 0
for image in found:
    sheet.paste(image, (0, y)); y += image.height + 8
sheet.save(out)
P
echo "$out"
