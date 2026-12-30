# What the pictures show, for a script in a session of retheme's tools/nested.sh: only KDE's own
# programs on the taskbar, and a terminal and a file manager that are always in the same places.

js() { busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s "$1" >/dev/null; }
kwin() { busctl --user call org.kde.KWin /Scripting org.kde.kwin.Scripting "$@" >/dev/null; }

pins="['applications:systemsettings.desktop', 'applications:org.kde.dolphin.desktop', 'applications:org.kde.konsole.desktop', 'applications:org.kde.kate.desktop']"

# retheme takes them along to the panels of a theme
pin() {
  js "for (const p of panels()) for (const w of p.widgets('org.kde.plasma.icontasks')) { w.currentConfigGroup = ['General']; w.writeConfig('launchers', $pins); }"
  settle 1
}

windows() {
  mkdir -p ~/Documents ~/Pictures ~/Music ~/Projects
  # in the shell itself: a terminal started with a command does not follow the theme
  cat > ~/.bashrc <<'L'
printf '\e[1;32mretheme\e[0m:\e[1;34m~/Projects\e[0m$ ls --color\n'
printf '\e[1;34mdocs\e[0m  \e[1;34msrc\e[0m  \e[1;34mtests\e[0m  \e[1;32mrun.sh\e[0m  \e[1;31mdata.tar\e[0m  \e[1;35mlogo.png\e[0m  README\n'
for i in 0 1 2 3 4 5 6 7; do printf '\e[4%sm    \e[0m' $i; done; echo
for i in 0 1 2 3 4 5 6 7; do printf '\e[10%sm    \e[0m' $i; done; echo
PS1=
L
  cat > ~/.place.js <<'J'
const spots = {konsole: [84, 60, 720, 380], dolphin: [560, 230, 740, 480]};
for (const w of workspace.windowList())
  for (const [name, [x, y, width, height]] of Object.entries(spots))
    if (w.resourceClass.toString().includes(name)) {
      // beside a panel at the side, not under it
      const free = workspace.clientArea(KWin.MaximizeArea, w), end = free.x + free.width;
      const at = Math.min(Math.max(x, free.x > 0 ? free.x + 10 : 0), end < 1366 ? end - width - 10 : 1366);
      w.frameGeometry = {x: at, y, width, height};
      if (name == "dolphin") workspace.activeWindow = w;  // in front, whichever came last
    }
J
  SHELL=/bin/bash konsole >/dev/null 2>&1 &
  dolphin ~/Projects/.. >/dev/null 2>&1 & ready org.kde.dolphin-$!; settle 2
  place
}

# again after each theme: other title bars move the windows
placed=0
place() {
  placed=$((placed + 1))
  kwin loadScript ss ~/.place.js "place$placed"; kwin start; settle 1.5
}
