"""Render a window of Qt widgets in a theme to a PNG, off-screen, in a private home.

    python3 tools/gallery.py win95 out.png
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


def prepare(theme_id: str, home: Path) -> None:
    from default_themes.draw import kvantum
    from default_themes.theme import themes

    t = themes()[theme_id]
    folder = home / ".config/Kvantum" / t.asset
    folder.mkdir(parents=True)
    for name, text in kvantum.build(t).items():
        (folder / name).write_text(text)
    (home / ".config/Kvantum/kvantum.kvconfig").write_text(f"[General]\ntheme={t.asset}\n")
    fonts = home / ".local/share/fonts"
    fonts.mkdir(parents=True)
    for f in t.recipe.fonts:
        shutil.copy(ROOT / "src/default_themes/data/fonts" / f, fonts)
    for folder in ("iosevka", "swiss", "slanted", "merlin", "screen", "sans", "vdu", "system", "slab", "bedstead", "operator"):
        for f in (ROOT / "src/default_themes/data" / folder).glob("*.[ot]tf"):
            shutil.copy(f, fonts)
    conf = home / ".config/fontconfig"
    conf.mkdir(parents=True)
    from default_themes.draw.fontconfig import LATER, rule

    (conf / "conf.d").mkdir()
    (conf / "conf.d/99-retheme.conf").write_text(rule([str(fonts), "/usr/share/fonts/truetype"], list(LATER)))


def show(theme_id: str, out: str) -> None:
    from PyQt6.QtCore import QPoint, Qt
    from PyQt6.QtGui import QFont, QIcon, QPainter, QPixmap
    from PyQt6.QtWidgets import (
        QApplication, QCheckBox, QComboBox, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit,
        QListWidget, QMainWindow, QMenu, QProgressBar, QPushButton, QRadioButton, QSlider,
        QSpinBox, QTableWidget, QTableWidgetItem, QTabWidget, QTextEdit, QToolBar, QTreeWidget,
        QTreeWidgetItem, QVBoxLayout, QWidget,
    )  # fmt: skip

    from default_themes.theme import themes

    t = themes()[theme_id]
    app = QApplication(["gallery"])
    app.setStyle("kvantum")
    f = QFont()
    f.fromString(t.recipe.ui.kde())
    app.setFont(f)
    win = QMainWindow()
    for name in ("File", "Edit", "View", "Help"):
        win.menuBar().addMenu(name)
    bar = QToolBar()
    win.addToolBar(bar)
    bar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
    for i, name in enumerate(("New", "Open", "Save")):
        a = bar.addAction(QIcon.fromTheme("document-" + name.lower()), name)
        if i == 1:
            a.setCheckable(True)
            a.setChecked(True)
            bar.addSeparator()
    bar.addWidget(QLineEdit("Search"))
    body = QWidget()
    grid = QGridLayout(body)
    left = QGroupBox("Options")
    v = QVBoxLayout(left)
    for i, (text, on) in enumerate((("Unchecked", 0), ("Checked", 2), ("Partial", 1))):
        c = QCheckBox(text)
        c.setTristate(on == 1)
        c.setCheckState(Qt.CheckState(on))
        v.addWidget(c)
    off = QCheckBox("Disabled")
    off.setChecked(True)
    off.setEnabled(False)
    v.addWidget(off)
    for text in ("First choice", "Second choice"):
        r = QRadioButton(text)
        r.setChecked(text.startswith("First"))
        v.addWidget(r)
    grid.addWidget(left, 0, 0)
    mid = QVBoxLayout()
    row = QHBoxLayout()
    ok, cancel, dead, held = (QPushButton(x) for x in ("OK", "Annulla è più", "Disabled", "On"))
    dead.setEnabled(False)
    held.setCheckable(True)
    held.setChecked(True)
    for b in (ok, cancel, dead, held):
        row.addWidget(b)
    mid.addLayout(row)
    combo = QComboBox()
    combo.addItems(["Combo box", "Other"])
    edit = QComboBox()
    edit.setEditable(True)
    edit.addItem("Editable")
    spin = QSpinBox()
    spin.setValue(42)
    row = QHBoxLayout()
    for w in (combo, edit, spin):
        row.addWidget(w)
    mid.addLayout(row)
    mid.addWidget(QLineEdit("Text field — 25 °C → ok…"))
    slider = QSlider(Qt.Orientation.Horizontal)
    slider.setValue(40)
    mid.addWidget(slider)
    prog = QProgressBar()
    prog.setValue(60)
    mid.addWidget(prog)
    mid.addWidget(QLabel('A label with a <a href="x">link</a> in it'))
    grid.addLayout(mid, 0, 1)
    tabs = QTabWidget()
    text = QTextEdit("Lorem ipsum dolor sit amet.\n" * 14)
    tabs.addTab(text, "Text")
    table = QTableWidget(6, 3)
    table.setHorizontalHeaderLabels(["Name", "Size", "Date"])
    for i in range(6):
        for j in range(3):
            table.setItem(i, j, QTableWidgetItem(f"cell {i},{j}"))
    tabs.addTab(table, "Table")
    tabs.addTab(QWidget(), "Third")
    tree = QTreeWidget()
    tree.setHeaderLabels(["Tree", "Kind"])
    for i in range(3):
        item = QTreeWidgetItem([f"Folder {i}", "dir"])
        for j in range(2):
            item.addChild(QTreeWidgetItem([f"File {j}", "txt"]))
        tree.addTopLevelItem(item)
    tree.expandItem(tree.topLevelItem(0))
    tree.setCurrentItem(tree.topLevelItem(0).child(1))
    lst = QListWidget()
    lst.addItems([f"Row {i}" for i in range(20)])
    lst.setCurrentRow(2)
    grid.addWidget(tree, 1, 0)
    grid.addWidget(tabs, 1, 1)
    second = QTabWidget()
    second.addTab(QTableWidget(3, 3), "One")
    win.setCentralWidget(body)
    win.statusBar().showMessage("Ready")
    win.resize(760, 560)
    win.show()
    ok.setFocus()
    app.processEvents()
    menu = QMenu(win)
    for name, key in (("Open...", "Ctrl+O"), ("Save", "Ctrl+S")):
        menu.addAction(name).setShortcut(key)
    menu.addSeparator()
    a = menu.addAction("Show grid")
    a.setCheckable(True)
    a.setChecked(True)
    menu.addMenu("Recent")
    menu.popup(QPoint(0, 0))
    menu.setActiveAction(menu.actions()[1])
    app.processEvents()
    sheet = QPixmap(win.width() + menu.width() + 30, win.height())
    sheet.fill(Qt.GlobalColor.darkGray)
    p = QPainter(sheet)
    p.drawPixmap(0, 0, win.grab())
    p.drawPixmap(win.width() + 15, 40, menu.grab())
    p.drawPixmap(win.width() + 15, 260, lst.grab().copy(0, 0, menu.width(), 200))
    p.end()
    sheet.save(out)


def main() -> None:
    theme_id, out = sys.argv[1:3]
    if os.environ.get("RETHEME_GALLERY"):
        show(theme_id, out)
        return
    with tempfile.TemporaryDirectory(prefix="retheme-") as tmp:
        home = Path(tmp)
        os.environ["REAL_HOME"] = os.environ["HOME"]
        prepare(theme_id, home)
        env = {"HOME": tmp, "PATH": os.environ["PATH"], "QT_QPA_PLATFORM": "offscreen",
               "RETHEME_GALLERY": "1", "LANG": "C.UTF-8",
               "PYTHONPATH": os.pathsep.join(str(Path(p).resolve()) for p in sys.path if p)}  # fmt: skip
        subprocess.run([sys.executable, __file__, theme_id, str(Path(out).resolve())], env=env,
                       check=True, timeout=50)  # fmt: skip


if __name__ == "__main__":
    main()
