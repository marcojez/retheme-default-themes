"""KDE colour scheme (``.colors``), which also ends up in ``kdeglobals`` when applied."""

from __future__ import annotations

from default_themes.colour import BLACK, WHITE, contrast, is_dark, legible, luminance, mix, rgb, triple
from default_themes.theme import Theme, tooltip_colours

#: The screen for logging out: black, with a white window shining through
DIMMED = "#262626"
EFFECTS = {
    "ColorEffects:Disabled": {
        "Color": "56,56,56", "ColorAmount": "0", "ColorEffect": "0", "ContrastAmount": "0.65",
        "ContrastEffect": "1", "IntensityAmount": "0.1", "IntensityEffect": "0",
    },
    "ColorEffects:Inactive": {
        "ChangeSelectionColor": "true", "Color": "112,111,110", "ColorAmount": "0.025",
        "ColorEffect": "2", "ContrastAmount": "0.1", "ContrastEffect": "2", "Enable": "false",
        "IntensityAmount": "0", "IntensityEffect": "0",
    },
}  # fmt: skip


def _group(t: Theme, back: str, text: str, alternate: str | None = None) -> dict[str, str]:
    """One background and everything drawn on it, each colour readable there."""

    def on(colour: str, need: float = t.least) -> str:
        return triple(legible(colour, back, need))

    link = t.colours["text_link"]
    return {
        "BackgroundAlternate": triple(alternate or mix(back, text, 0.045)),
        "BackgroundNormal": triple(back),
        "DecorationFocus": on(t.accent, 1.8),
        "DecorationHover": on(t.accent, 1.8),
        "ForegroundActive": on(t.accent),
        "ForegroundInactive": on(mix(text, back, 0.35), 7 if t.least == 7 else 3.5),
        "ForegroundLink": on(link),
        "ForegroundNegative": on(t.states["bad"]),
        "ForegroundNeutral": on(t.states["warn"]),
        "ForegroundNormal": triple(text),
        "ForegroundPositive": on(t.states["good"]),
        "ForegroundVisited": on(mix(link, t.dim, 0.5)),
    }


def veiled(t: Theme) -> tuple[str, str]:
    """Background and text over dimmed screens: locked, logging out, on-screen display. The one for logging out is black
    whatever this says, so it is dark in every theme, and its text light."""
    veil = t.bg if is_dark(t.bg) else mix(t.title, BLACK, 0.35 if luminance(t.title) > 0.02 else 0)
    # with one channel above the middle, as in navy blue, the lock screen takes it for a light colour
    while contrast(veil, WHITE) < 7 or max(rgb(veil)) > 127:
        veil = mix(veil, BLACK, 0.03 if contrast(veil, WHITE) >= 7 else 0.15)
    return veil, legible(legible(t.text if is_dark(t.bg) else t.bg, veil, 7), DIMMED, 7)


def groups(t: Theme) -> dict[str, dict[str, str]]:
    """The scheme's colour groups, in KDE's order."""
    from default_themes.draw.skins import skin_for

    skin = skin_for(t)
    face, face_text = skin.boxes["button"]["normal"].fill, skin.text["PanelButtonCommand"]["normal"]
    tip, tip_text = tooltip_colours(t)
    veil, light = veiled(t)
    effects = EFFECTS
    if t.least > 4.5:  # what is disabled is still to be read
        effects = EFFECTS | {"ColorEffects:Disabled": EFFECTS["ColorEffects:Disabled"] | {"ContrastAmount": "0.3"}}
    return {
        **effects,
        "Colors:Button": _group(t, face, face_text, mix(face, t.accent, 0.3)),
        "Colors:Complementary": _group(t, veil, light),
        "Colors:Header": _group(t, t.bar, t.text),
        "Colors:Header][Inactive": _group(t, t.bar, t.text),
        "Colors:Selection": _group(t, t.highlight, t.highlight_text, t.highlight),
        "Colors:Tooltip": _group(t, tip, tip_text),
        "Colors:View": _group(t, t.view, t.text),
        "Colors:Window": _group(t, t.bg, t.text),
        "KDE": {"contrast": "4"},
        "WM": {
            "activeBackground": triple(t.title), "activeBlend": triple(t.title_text),
            "activeForeground": triple(t.title_text), "inactiveBackground": triple(t.caption),
            "inactiveBlend": triple(t.caption_text), "inactiveForeground": triple(t.caption_text),
        },
    }  # fmt: skip


def text(t: Theme) -> str:
    # (its hash is in the settings, so the version cannot be mentioned here)
    head = {"ColorScheme": t.plain_scheme, "Name": t.name, "shadeSortColumn": "true"}
    parts = groups(t)
    parts = {**{k: v for k, v in parts.items() if k.startswith("Color")}, "General": head,
             "KDE": parts["KDE"], "WM": parts["WM"]}  # fmt: skip
    return "\n".join(
        f"[{name}]\n" + "".join(f"{k}={v}\n" for k, v in keys.items())
        for name, keys in parts.items()
    )
