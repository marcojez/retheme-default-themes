"""How KDE's own number field looks in themes, as in the pages of System Settings: drawn off-screen with Kvantum's theme for those.

    python3 tools/number_fields.py win95 nextstep       # how high it is, and how much of its digits is seen
    python3 tools/number_fields.py --check              # all themes: are the digits complete?
    python3 tools/number_fields.py --usual win95        # with the Kvantum theme of other programs, to compare

Needs Kvantum and KDE's style for Qt Quick (org.kde.desktop).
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
INK = "#ff00ff"  # the digits, so that they can be told from everything else
PAGE = f"""
import QtQuick
import QtQuick.Window
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
Window {{
    width: 240; height: 60; visible: true; color: "#808080"
    QQC2.SpinBox {{ x: 10; y: 10; width: 100; from: -100; to: 100; value: 88; focusPolicy: Qt.NoFocus
                   Kirigami.Theme.inherit: false; Kirigami.Theme.textColor: "{INK}" }}
    QQC2.TextField {{ x: 130; y: 10; width: 100; text: "88"; focusPolicy: Qt.NoFocus; color: "{INK}" }}
}}
"""


def measure(theme_id: str) -> dict[str, list[int]]:
    """Of the number field and of a text field, which has room: height, rows with ink, and free rows above and below."""
    from PyQt6.QtGui import QFont, QFontInfo
    from PyQt6.QtQml import QQmlApplicationEngine
    from PyQt6.QtQuick import QQuickWindow
    from PyQt6.QtWidgets import QApplication

    from default_themes.theme import themes

    app, font = QApplication(["fields"]), QFont()
    app.setStyle("kvantum")
    font.fromString(themes()[theme_id].recipe.ui.kde())
    app.setFont(font)
    if QFontInfo(font).family() != font.family():
        return {}  # one of those that are downloaded when the theme is installed
    engine = QQmlApplicationEngine()
    engine.loadData(PAGE.encode())
    window = engine.rootObjects()[0]
    assert isinstance(window, QQuickWindow)
    for _ in range(30):
        app.processEvents()
    image, found = window.grabWindow(), {}
    for name, item in zip(("number", "text"), sorted(window.contentItem().childItems(), key=lambda i: i.x()), strict=True):
        x, y, high = int(item.x()), int(item.y()), int(item.height())
        colours = ((row, image.pixelColor(x + i, y + row)) for row in range(high) for i in range(70))
        rows = [row for row, c in colours if c.red() - c.green() > 70 and c.blue() - c.green() > 70]
        found[name] = [high, max(rows) - min(rows) + 1, min(rows), high - 1 - max(rows)] if rows else [high, 0, 0, 0]
    return found


def fields(theme_id: str, usual: bool) -> dict[str, list[int]]:
    import gallery
    from default_themes.draw import kvantum
    from default_themes.theme import themes
    from retheme import paths

    t = themes()[theme_id]
    with tempfile.TemporaryDirectory() as home:
        gallery.prepare(theme_id, Path(home))
        if not usual:
            folder = Path(home) / ".config/Kvantum"
            (folder / t.settings).mkdir()
            for name, text in kvantum.build_settings(t).items():
                (folder / t.settings / name).write_text(text)
            (folder / "kvantum.kvconfig").write_text(f"[General]\ntheme={t.settings}\n")
        env = {"HOME": home, "XDG_RUNTIME_DIR": home, "PATH": os.environ["PATH"], "LANG": "C.UTF-8", "QT_QPA_PLATFORM": "offscreen",
               "QT_QUICK_BACKEND": "software", "QT_QUICK_CONTROLS_STYLE": "org.kde.desktop", "XDG_CURRENT_DESKTOP": "KDE",
               "DBUS_SESSION_BUS_ADDRESS": "unix:path=/nonexistent", "PYTHONPATH": str(Path(paths.__file__).parent.parent)}
        got = subprocess.run([sys.executable, __file__, "--measure", theme_id], env=env, capture_output=True, text=True)
    if got.returncode:
        raise SystemExit(f"{theme_id}: {got.stderr[-600:]}")
    return json.loads(got.stdout)


def main(names: list[str]) -> int:
    from default_themes.theme import themes

    usual, names = "--usual" in names, [name for name in names if name != "--usual"]
    if names == ["--check"]:
        names = list(themes())
    with ThreadPoolExecutor(6) as pool:
        found = dict(zip(names, pool.map(lambda name: fields(name, usual), names), strict=True))
    cut = 0
    for name, got in found.items():
        if not got:
            print(name.ljust(27), "not measured: its font is not in this repository")
            continue
        (high, seen, above, below), whole = got["number"], got["text"][1]
        cut += seen < whole
        print(name.ljust(27), f"{high} high, {seen} of {whole} rows of the digits, {above} free above and {below} below",
              "CUT OFF" if seen < whole else "")  # fmt: skip
    print(f"{cut} of {len(names)} cut off")
    return bool(cut)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--measure"]:
        print(json.dumps(measure(sys.argv[2])))
    else:
        raise SystemExit(main(sys.argv[1:]))
