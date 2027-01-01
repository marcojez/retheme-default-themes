"""How large Qt's widgets are in themes, as Kvantum really draws them: off-screen, each in a private home.

    python3 tools/sizes.py winxp win95          # a table, in pixels
    python3 tools/sizes.py --check              # all themes in draw/heights.py, compared with it

To compare with a screenshot, divide by the height of the capitals, there and here.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]


def measure(theme_id: str) -> dict[str, float]:
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QFont, QFontMetricsF
    from PyQt6.QtWidgets import (
        QApplication, QComboBox, QLineEdit, QMainWindow, QMenu, QPushButton, QScrollBar, QSlider, QSpinBox, QStyle, QTabBar,
        QTreeWidget, QTreeWidgetItem,
    )  # fmt: skip

    from default_themes.draw import titlebars
    from default_themes.theme import themes

    t = themes()[theme_id]
    app = QApplication(["sizes"])
    app.setStyle("kvantum")
    font = QFont()
    font.fromString(t.recipe.ui.kde())
    app.setFont(font)
    letters, style, mark = QFontMetricsF(font), app.style(), QStyle.PixelMetric
    win = QMainWindow()
    win.show()
    tabs, menu, tree, drop = QTabBar(win), QMenu(), QTreeWidget(win), QComboBox()
    tabs.addTab("Settings")
    tabs.show()
    win.menuBar().addMenu("File")
    entry = menu.addAction("Open")
    menu.popup(win.pos())
    tree.setHeaderLabels(["Name"])
    tree.addTopLevelItem(QTreeWidgetItem(["x"]))
    tree.show()
    drop.addItem("All files")
    app.processEvents()
    return {
        "capital": round(letters.capHeight(), 1), "line": letters.height(),
        "button": QPushButton("Cancel").sizeHint().height(), "drop": drop.sizeHint().height(),
        "field": QLineEdit("x").sizeHint().height(), "spin": QSpinBox().sizeHint().height(),
        "tab": tabs.sizeHint().height(), "menus": win.menuBar().sizeHint().height(),
        "entry": menu.actionGeometry(entry).height(), "head": tree.header().height(),
        "row": tree.visualItemRect(tree.topLevelItem(0)).height(),
        "scroll": QScrollBar(Qt.Orientation.Vertical, win).sizeHint().width(),
        "check": style.pixelMetric(mark.PM_IndicatorWidth), "radio": style.pixelMetric(mark.PM_ExclusiveIndicatorWidth),
        "slider": QSlider(Qt.Orientation.Horizontal).sizeHint().height(),
        "title": titlebars.FAMILIES[t.recipe.relief](t)[0].top,
    }  # fmt: skip


def sizes(theme_id: str) -> dict[str, float]:
    import gallery
    from retheme import paths

    with tempfile.TemporaryDirectory() as home:
        gallery.prepare(theme_id, Path(home))
        env = {"HOME": home, "XDG_RUNTIME_DIR": home, "PATH": os.environ["PATH"], "LANG": "C.UTF-8", "QT_QPA_PLATFORM": "offscreen",
               "DBUS_SESSION_BUS_ADDRESS": "unix:path=/nonexistent", "PYTHONPATH": str(Path(paths.__file__).parent.parent)}
        got = subprocess.run([sys.executable, __file__, "--measure", theme_id], env=env, capture_output=True, text=True)
    if got.returncode:
        raise SystemExit(f"{theme_id}: {got.stderr[-600:]}")
    return json.loads(got.stdout)


def main(names: list[str]) -> int:
    from default_themes.draw.heights import HEIGHTS
    from default_themes.theme import themes

    check = names == ["--check"]
    if check:
        names = [name for name, t in themes().items() if t.recipe.relief in HEIGHTS]
    with ThreadPoolExecutor(4) as pool:
        found = dict(zip(names, pool.map(sizes, names), strict=True))
    wrong = 0
    for name, got in found.items():
        if not check:
            print(name.ljust(18), " ".join(f"{k} {v:g}" for k, v in got.items()))
            continue
        want = vars(HEIGHTS[themes()[name].recipe.relief])
        want = want | {"spin": want["field"], "entry": round(want["line"]) + 8}
        off = [f"{k} {got[k]:g} instead of {v:g}" for k, v in want.items() if abs(got[k] - v) > 0.01]
        wrong += bool(off)
        print(name.ljust(18), ", ".join(off) or "as in heights.py")
    return bool(wrong)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--measure"]:
        print(json.dumps(measure(sys.argv[2])))
    else:
        raise SystemExit(main(sys.argv[1:]))
