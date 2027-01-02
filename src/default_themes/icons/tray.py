"""Symbols of the system tray at 16 pixels, for a bar that is so low. Breeze has most of them at 22 only: many of those are
16 pixels wide, with space around them (``pixels.closer``), but not those of wireless networks, so here are others."""

from __future__ import annotations

import functools

from default_themes.icons.pixels import Picture, closer, lines

#: the dot and the three waves of a wireless network, from the weakest signal on
_WAVES = (
    {12: ".......##.......", 13: "......####......", 14: ".......##......."},
    {9: "......####......", 10: ".....##..##....."},
    {5: ".....######.....", 6: "...###....###...", 7: "...#........#..."},
    {1: "....########....", 2: "..###......###..", 3: ".##..........##.", 4: "#..............#"},
)
_BLUETOOTH = (
    ".......##.......", ".......###......", ".......#.##.....", "...##..#..##....", "....##.#..##....", ".....###.##.....", "......####......",
    "##.....##.....##", "##.....##.....##", "......####......", ".....###.##.....", "....##.#..##....", "...##..#..##....", ".......#.##.....",
    ".......###......", ".......##.......",
)  # fmt: skip
#: what is in the lower right corner
_BADGES = {
    "-locked": (".###..", "#...#.", "#...#.", "######", "######", "######"),
    "-limited": ("##", "##", "##", "##", "..", "##"),
    "-off": ("#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
}
_SIGNALS = {"none": 0, "weak": 25, "ok": 50, "good": 75, "excellent": 100}


def _wireless(level: int) -> Picture:
    """A wave that the signal does not reach has gaps."""
    rows = ["." * 16] * 16
    for i, wave in enumerate(_WAVES):
        for y, row in wave.items():
            rows[y] = row if level > 25 * i else "".join(c if (x + y) % 2 else "." for x, c in enumerate(row))
    return tuple(rows)


def _badged(picture: Picture, badge: str) -> Picture:
    sign = _BADGES[badge]
    x0, y0 = 16 - len(sign[0]), 15 - len(sign)  # not on the bar's line
    return tuple("".join(sign[y - y0][x - x0] if x >= x0 and 0 <= y - y0 < len(sign) else "." if x >= x0 - 1 and y >= y0 - 1 else character
                         for x, character in enumerate(row)) for y, row in enumerate(picture))  # fmt: skip


@functools.cache
def pictures() -> dict[str, Picture]:
    """By kind and name, as status/network-offline: those that have a picture of 22 pixels, and none of 16."""
    drawn, same = lines()
    small = {(kind, name) for kind, size, name in (path.split("/") for path in (*drawn, *same)) if size == "16"}
    ours = {"network-bluetooth-activated": _BLUETOOTH, "network-wireless-bluetooth": _BLUETOOTH,
            "network-wireless-disconnected": _badged(_wireless(0), "-off"), "network-wireless-off": _badged(_wireless(0), "-off"),
            "network-wireless-acquiring": _wireless(50), "network-wireless-available": _wireless(0), "network-wireless-on": _wireless(100)}  # fmt: skip
    for level in range(0, 101, 5):
        for name in (f"network-wireless-{level}", f"network-wireless-connected-{level:02}", f"nm-signal-{level:02}"):
            ours[name] = _wireless(level)
    ours |= {f"network-wireless-signal-{word}": _wireless(level) for word, level in _SIGNALS.items()}

    def near(path: str) -> Picture | None:
        while path in same:
            path = same[path]
        return closer(drawn[path], 16) if path in drawn else None

    found: dict[str, Picture] = {}
    for path in (*drawn, *same):
        kind, size, name = path.split("/")
        if size != "22" or (kind, name) in small:
            continue
        plain = name.removesuffix("-symbolic")
        badge = next((b for b in ("-locked", "-limited") if plain.endswith(b)), "")
        bare = plain.removesuffix(badge)
        whole = ours.get(bare) if kind == "status" else None
        if not whole and (whole := near(path)):  # it has its badge already
            badge = ""
        if whole := whole or near(f"{kind}/22/{bare}"):
            found[f"{kind}/{name}"] = _badged(whole, badge) if badge else whole
    return found
