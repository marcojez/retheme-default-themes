"""The themes' colours for Kate and VS Code."""

import json
import re

import pytest

from default_themes.colour import contrast
from default_themes.draw import editors
from default_themes.theme import themes

THEMES = list(themes().values())
each = pytest.mark.parametrize("t", THEMES, ids=lambda t: t.id)


@each
def test_code_is_readable(t):
    ink = editors.syntax(t)
    for name, i in ink.items():
        assert contrast(i.colour, t.paper) >= 4.5, name
    data = json.loads(editors.kate(t))
    back, over = editors.selection(t)
    assert contrast(over, back) >= 4.5
    colours = data["editor-colors"]
    assert (colours["BackgroundColor"], colours["TextSelection"]) == (t.paper, t.highlight)
    # how Kate finds it by itself: the desktop's own two colours. NeXTSTEP, IRIX and RISC OS have other ones for lists
    assert t.paper == t.view or t.id in ("nextstep", "irix", "riscos")
    assert contrast(colours["LineNumbers"], t.paper) >= 3
    assert len(data["text-styles"]) == 31 and data["metadata"]["name"] == t.asset
    for text in re.findall(r'"#[^"]*"', editors.kate(t)):
        assert re.fullmatch(r'"#[0-9a-f]{6}"', text)


@each
def test_vs_code_is_readable(t):
    settings = {k: json.loads(v) for k, v in editors.code(t).items()}
    (name, ui), = settings["workbench.colorCustomizations"].items()
    assert name == f"[{settings['workbench.colorTheme']}]"
    for key, value in ui.items():
        assert re.fullmatch(r"#[0-9a-f]{6}([0-9a-f]{2})?", value), key
        front = next((key.replace(b, f) for b, f in (
            ("Background", "Foreground"), ("background", "foreground")) if b in key), None)
        if front in ui and len(value) == 7:
            assert contrast(ui[front], value) >= 3, key
    rules, = settings["editor.tokenColorCustomizations"].values()
    scopes = [s for r in rules["textMateRules"] for s in r["scope"]]
    assert len(set(scopes)) == len(scopes)
