"""Konsole colour scheme and profile."""

from __future__ import annotations

from default_themes.colour import mix, triple
from default_themes.theme import Theme, ansi_colours, terminal_colours


def scheme(t: Theme) -> str:
    back, text = terminal_colours(t)
    colours = ansi_colours(t)
    parts = {
        "Background": back, "BackgroundIntense": back, "BackgroundFaint": back,
        "Foreground": text, "ForegroundIntense": colours[15], "ForegroundFaint": mix(text, back, 0.35),
    }  # fmt: skip
    for i in range(8):
        parts[f"Color{i}"] = colours[i]
        parts[f"Color{i}Intense"] = colours[i + 8]
        parts[f"Color{i}Faint"] = mix(colours[i], back, 0.35)
    body = "\n".join(f"[{k}]\nColor={triple(v)}\n" for k, v in parts.items())
    return f"{body}\n[General]\nDescription={t.name}\nOpacity=1\nWallpaper=\n"


def profile(t: Theme) -> str:
    crisp = t.recipe.mono.pixels is not None
    return (
        f"[Appearance]\nAntiAliasFonts={str(not crisp).lower()}\nColorScheme={t.terminal}\n"
        f"Font={t.recipe.mono.kde()}\n\n"
        f"[General]\nName={t.name}\nParent=FALLBACK/\n"
    )
