"""Colours as ``#rrggbb`` strings: mixing and WCAG contrast."""

from __future__ import annotations

BLACK, WHITE = "#000000", "#ffffff"


def rgb(code: str) -> tuple[int, int, int]:
    code = code.lstrip("#")
    return int(code[0:2], 16), int(code[2:4], 16), int(code[4:6], 16)


def mix(a: str, b: str, t: float) -> str:
    """``a`` moved the fraction ``t`` (0-1) of the way to ``b``."""
    t = min(max(t, 0.0), 1.0)
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(rgb(a), rgb(b)))


def luminance(code: str) -> float:
    def lin(v: float) -> float:
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = (lin(v / 255) for v in rgb(code))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    """WCAG contrast ratio, 1 to 21."""
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def is_dark(code: str) -> bool:
    return luminance(code) < 0.25


def legible(colour: str, background: str, need: float = 4.5) -> str:
    """``colour`` moved just far enough (towards white on dark backgrounds, black on light
    ones, or the other way if that cannot work) to reach the contrast ``need``."""
    if contrast(colour, background) >= need:
        return colour
    first, second = (WHITE, BLACK) if is_dark(background) else (BLACK, WHITE)
    for target in (first, second):
        for step in range(1, 21):
            c = mix(colour, target, step / 20)
            if contrast(c, background) >= need:
                return c
    return max((first, second), key=lambda c: contrast(c, background))


def triple(code: str) -> str:
    """KDE's ``r,g,b``."""
    return ",".join(str(v) for v in rgb(code))
