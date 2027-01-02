"""SVG sheets for Kvantum, Plasma and Aurorae: named elements and nine-part frames.

Those engines render each named element into a rectangle on its own, so every element here
is drawn on whole pixels in a cell of its own, with an invisible rectangle that fixes its
bounds. Coordinates are absolute: Qt's element bounds do not follow transforms reliably.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace

from default_themes.colour import mix

SIDES = ("top", "bottom", "left", "right", "topleft", "topright", "bottomleft", "bottomright")
EDGE = 16  # length of a frame's edge pieces and centre


def _n(v: float) -> str:
    return f"{v:.3f}".rstrip("0").rstrip(".")


class Canvas:
    """Draws one element; (0, 0) is the element's top left corner."""

    def __init__(self, sheet: Sheet, ox: float, oy: float) -> None:
        self._sheet, self.ox, self.oy = sheet, ox, oy
        self.shapes: list[str] = []

    def moved(self, dx: float, dy: float) -> Canvas:
        """The same drawing with its origin elsewhere."""
        other = Canvas(self._sheet, self.ox + dx, self.oy + dy)
        other.shapes = self.shapes
        return other

    def _style(self, fill: str, opacity: float) -> str:
        return f'fill="{fill}"' + (f' fill-opacity="{_n(opacity)}"' if opacity < 1 else "")

    def rect(
        self, x: float, y: float, w: float, h: float, fill: str, opacity: float = 1.0
    ) -> None:
        if w > 0 and h > 0:
            self.shapes.append(
                f'<rect x="{_n(self.ox + x)}" y="{_n(self.oy + y)}" width="{_n(w)}" '
                f'height="{_n(h)}" {self._style(fill, opacity)}/>'
            )

    def path(self, commands: list[tuple], fill: str, opacity: float = 1.0) -> None:
        """``commands``: ("M", x, y), ("L", x, y), ("A", radius, sweep, x, y), ("Z",)."""
        out = []
        for c in commands:
            if c[0] == "A":
                _, r, sweep, x, y = c
                out.append(f"A{_n(r)} {_n(r)} 0 0 {sweep} {_n(self.ox + x)} {_n(self.oy + y)}")
            elif c[0] == "Z":
                out.append("Z")
            else:
                out.append(f"{c[0]}{_n(self.ox + c[1])} {_n(self.oy + c[2])}")
        self.shapes.append(f'<path d="{" ".join(out)}" {self._style(fill, opacity)}/>')

    def polygon(self, points: list[tuple[float, float]], fill: str, opacity: float = 1.0) -> None:
        self.path([("M", *points[0]), *(("L", *p) for p in points[1:]), ("Z",)], fill, opacity)

    def circle(self, cx: float, cy: float, r: float, fill: str, opacity: float = 1.0) -> None:
        self.shapes.append(
            f'<circle cx="{_n(self.ox + cx)}" cy="{_n(self.oy + cy)}" r="{_n(r)}" '
            f"{self._style(fill, opacity)}/>"
        )

    def rounded(self, x: float, y: float, w: float, h: float, r: float, fill: str) -> None:
        r = min(r, w / 2, h / 2)
        self.shapes.append(
            f'<rect x="{_n(self.ox + x)}" y="{_n(self.oy + y)}" width="{_n(w)}" height="{_n(h)}" '
            f'rx="{_n(r)}" fill="{fill}"/>'
        )

    def bitmap(self, rows: tuple[str, ...], x: int, y: int, fill: str) -> None:
        """Pixel art: ``#`` is a pixel. All in one path: rectangles side by side have gaps between them on a screen that
        is scaled by 120 %."""
        runs = []
        for j, row in enumerate(rows):
            start = None
            for i, ch in enumerate(row + " "):
                if ch == "#" and start is None:
                    start = i
                elif ch != "#" and start is not None:
                    runs.append(f"M{_n(self.ox + x + start)} {_n(self.oy + y + j)}h{i - start}v1h{start - i}z")
                    start = None
        if runs:
            self.shapes.append(f'<path d="{"".join(runs)}" fill="{fill}"/>')

    def text(self, x: float, y: float, text: str, size: float, family: str, fill: str, *,
             bold: bool = False, italic: bool = False, middle: bool = False) -> None:  # fmt: skip
        """Text on the line at ``y``, from ``x`` or around it, for letters without pixels."""
        style = ' font-weight="bold"' * bold + ' font-style="italic"' * italic
        style += ' text-anchor="middle"' * middle
        self.shapes.append(
            f'<text x="{_n(self.ox + x)}" y="{_n(self.oy + y)}" font-family="{family}" '
            f'font-size="{_n(size)}"{style} fill="{fill}">{text}</text>'
        )

    def linear(
        self, x1: float, y1: float, x2: float, y2: float, stops: list[tuple[float, str, float]]
    ) -> str:
        """A gradient fill; ``stops``: (offset, colour, opacity)."""
        ends = f'x1="{_n(self.ox + x1)}" y1="{_n(self.oy + y1)}" x2="{_n(self.ox + x2)}" '
        return self._sheet.gradient("linear", ends + f'y2="{_n(self.oy + y2)}"', stops)

    def radial(self, cx: float, cy: float, r: float, stops: list[tuple[float, str, float]]) -> str:
        at = f'cx="{_n(self.ox + cx)}" cy="{_n(self.oy + cy)}" r="{_n(r)}"'
        return self._sheet.gradient("radial", at, stops)


@dataclass(frozen=True)
class Box:
    """A widget background: a fill inside one-pixel rings.

    ``rings`` go from the outside in, each a (top and left, bottom and right) colour pair:
    different colours make a bevel, equal ones an outline. ``size`` is the thickness of the
    frame pieces, at least the rings and the corner ``radius``. ``inset`` leaves that many
    pixels free around it all.

    ``shade`` is a gradient from top to bottom, (offset, colour) pairs; ``fill`` then stands
    for it where one colour is needed. ``shadow`` is a (colour, depth) hard shadow to the
    right and below, inside the box's own space; with ``pushed`` the box sits on it instead.

    ``high``: lines are twice as thick above and below as at the sides, as where dots were twice as high as wide.
    ``snip``: the outer line leaves out the corners.

    For scroll bars, as they stand: ``aside`` leaves (left, right) pixels free at the sides only, ``beside`` draws the
    rings at the sides only, and ``across`` turns the shade, from left to right.
    """

    fill: str
    rings: tuple[tuple[str, str], ...] = ()
    size: int = 0
    radius: int = 0
    opacity: float = 1.0
    inset: int = 0
    shade: tuple[tuple[float, str], ...] = ()
    shadow: tuple[str, int] | None = None
    pushed: bool = False
    high: bool = False
    snip: bool = False
    aside: tuple[int, int] = (0, 0)
    beside: bool = False
    across: bool = False

    @property
    def thickness(self) -> int:
        depth = self.shadow[1] if self.shadow else 0
        return max(self.size, len(self.rings) * (1 + self.high) + depth, self.radius) + self.inset + max(self.aside)

    @property
    def top(self) -> str:
        return self.shade[0][1] if self.shade else self.fill

    @property
    def bottom(self) -> str:
        return self.shade[-1][1] if self.shade else self.fill

    def paint(self, c: Canvas, height: float, y: float = 0, width: float = 0, x: float = 0) -> str:
        """The fill for a shape of this height (and width, if it is another): the colour, or the whole gradient."""
        if not self.shade:
            return self.fill
        if self.across:
            return c.linear(x, 0, x + (width or height), 0, [(at, colour, 1.0) for at, colour in self.shade])
        return c.linear(0, y, 0, y + height, [(at, colour, 1.0) for at, colour in self.shade])

    def filled(self, fill: str) -> Box:
        return replace(self, fill=fill)


def draw_box(c: Canvas, x: float, y: float, w: float, h: float, box: Box) -> None:
    """A box in one piece, for shapes of a fixed size (buttons, marks)."""
    if box.shadow:
        colour, d = box.shadow
        if box.pushed:
            x, y = x + d, y + d
        elif box.opacity == 1:
            c.rect(x + d, y + d, w - d, h - d, colour)  # goes on behind the box, see _edge
        else:
            c.rect(x + w - d, y + d, d, h - d, colour)
            c.rect(x + d, y + h - d, w - 2 * d, d, colour)
        w, h = w - d, h - d
    if box.radius:
        for i, (tl, br) in enumerate(box.rings):
            c.rounded(x + i, y + i, w - 2 * i, h - 2 * i, max(box.radius - i, 0), mix(tl, br, 0.5))
        i = len(box.rings)
        c.rounded(x + i, y + i, w - 2 * i, h - 2 * i, max(box.radius - i, 0),
                  box.paint(c, h - 2 * i, y + i, w - 2 * i, x + i))  # fmt: skip
        return
    c.rect(x, y, w, h, box.paint(c, h, y, w, x), box.opacity)
    if box.beside:
        for i, (tl, br) in enumerate(box.rings):
            c.rect(x + i, y, 1, h, tl)
            c.rect(x + w - 1 - i, y, 1, h, br)
        return
    if box.high:
        for i, (tl, br) in enumerate(box.rings):
            cut = box.snip and not i
            c.rect(x + i + cut, y + 2 * i, w - 2 * (i + cut), 2, tl)
            c.rect(x + i + cut, y + h - 2 - 2 * i, w - 2 * (i + cut), 2, br)
            c.rect(x + i, y + 2 * (i + cut), 1, h - 4 * (i + cut), tl)
            c.rect(x + w - 1 - i, y + 2 * (i + cut), 1, h - 4 * (i + cut), br)
        return
    for i, (tl, br) in enumerate(box.rings):
        c.rect(x + i, y + i, w - 2 * i, 1, tl)
        c.rect(x + i, y + i, 1, h - 2 * i, tl)
        c.rect(x + i, y + h - 1 - i, w - 2 * i, 1, br)
        c.rect(x + w - 1 - i, y + i, 1, h - 2 * i, br)


def card(c: Canvas, x: int, y: int, w: int, h: int, fill: str, cut: int, feet: int | None = None, opacity: float = 1.0) -> None:
    """A surface whose corners are cut off in steps of one dot, the lower ones perhaps in another number of steps (``feet``)."""
    feet = cut if feet is None else feet
    over = int(opacity == 1)  # each step goes on behind the next one, or there are gaps on a screen that is scaled by 120 %
    for i in range(cut):
        c.rect(x + cut - i, y + i, w - 2 * (cut - i), 1 + over, fill, opacity)
    c.rect(x, y + cut, w, h - cut - feet, fill, opacity)
    over = over if feet > 1 else 0  # a single one is all there is of the corner, and nothing of it belongs to the sides
    for i in range(feet):
        c.rect(x + feet - i, y + h - 1 - i - over, w - 2 * (feet - i), 1 + over, fill, opacity)


class Clip(Canvas):
    """A window onto a larger drawing: rectangles are cut to it, other shapes must fit."""

    def __init__(self, base: Canvas, x: float, y: float, w: float, h: float) -> None:
        super().__init__(base._sheet, base.ox - x, base.oy - y)
        self.shapes = base.shapes
        self.box = (x, y, w, h)

    def rect(self, x, y, w, h, fill, opacity=1.0) -> None:
        bx, by, bw, bh = self.box
        x0, y0, x1, y1 = max(x, bx), max(y, by), min(x + w, bx + bw), min(y + h, by + bh)
        super().rect(x0, y0, x1 - x0, y1 - y0, fill, opacity)

    def path(self, commands, fill, opacity=1.0) -> None:
        bx, by, bw, bh = self.box
        pts = [c[-2:] for c in commands if c[0] != "Z"]
        if all(bx <= x <= bx + bw and by <= y <= by + bh for x, y in pts):
            super().path(commands, fill, opacity)


def _cut(c: Canvas, box: Box, side: str) -> None:
    """One piece of a box whose sides differ, cut out of the whole."""
    s = box.thickness
    whole = 2 * s + EDGE
    x = 0 if "left" in side else s + EDGE if "right" in side else s
    y = 0 if "top" in side else s + EDGE if "bottom" in side else s
    w = s if "left" in side or "right" in side else EDGE
    h = s if "top" in side or "bottom" in side else EDGE
    left, right = box.aside
    draw_box(Clip(c, x, y, w, h), left, 0, whole - left - right, whole, box)


def _corner(c: Canvas, box: Box, side: str) -> None:
    s = box.thickness
    top, left = side.startswith("top"), side.endswith("left")
    fill = box.top if (left if box.across else top) else box.bottom
    if box.radius:
        def point(x: float, y: float) -> tuple[float, float]:
            return (x if left else s - x, y if top else s - y)

        sweep = 1 if top == left else 0
        for i, (tl, br) in enumerate((*box.rings, (fill, fill))):
            q = max(box.radius - i, 0)
            colour = tl if top and left else br if not top and not left else mix(tl, br, 0.5)
            cmds: list[tuple] = [("M", *point(s, i)), ("L", *point(s, s)), ("L", *point(i, s))]
            cmds.append(("L", *point(i, i + q)))
            if q:
                cmds.append(("A", q, sweep, *point(i + q, i)))
            cmds.append(("Z",))
            c.path(cmds, colour, box.opacity if i == len(box.rings) else 1.0)
        return
    c.rect(0, 0, s, s, fill, box.opacity)
    if box.high:
        for i, (tl, br) in enumerate(box.rings):
            cut = box.snip and not i
            c.rect(i + cut if left else 0, 2 * i if top else s - 2 - 2 * i, s - i - cut, 2, tl if top else br)
            c.rect(i if left else s - 1 - i, 2 * (i + cut) if top else 0, 1, s - 2 * (i + cut), tl if left else br)
        return
    # the dark side is drawn last: it takes the two pixels where light and dark meet, as
    # Windows and Motif do
    for i, (tl, br) in enumerate(box.rings):
        across = (i if left else 0, i if top else s - 1 - i, s - i, 1, tl if top else br)
        down = (i if left else s - 1 - i, i if top else 0, 1, s - i, tl if left else br)
        for piece in (across, down) if top else (down, across):
            c.rect(*piece)


def _edge(c: Canvas, box: Box, side: str) -> None:
    vertical = side in ("left", "right")
    line = 1 if vertical or not box.high else 2
    s, k = box.thickness, len(box.rings) * line
    near = side in ("top", "left")  # the outside comes first

    def band(at: int, width: int, fill: str, opacity: float = 1.0) -> None:
        pos = at if near else s - at - width
        if vertical:
            c.rect(pos, 0, width, EDGE, fill, opacity)
        else:
            c.rect(0, pos, EDGE, width, fill, opacity)

    fill = box.paint(c, EDGE) if vertical != box.across else box.top if near else box.bottom
    # Each lies on the one before, and the fill under them all unless it can be seen through: side by side they would
    # have gaps between them on a screen that is scaled by 120 %.
    under = 0 if box.opacity == 1 else k
    band(under, s - under, fill, box.opacity)
    for i, (tl, br) in enumerate(box.rings):
        band(i * line, k - i * line, tl if near else br)


class Sheet:
    """An SVG file made of named elements."""

    def __init__(self) -> None:
        self._elements: list[str] = []
        self._defs: list[str] = []
        self._known: dict[str, str] = {}
        self.ids: set[str] = set()
        self._x = self._y = self._row = 4.0
        self._width = 0.0

    def gradient(self, kind: str, geometry: str, stops: list[tuple[float, str, float]]) -> str:
        body = "".join(
            f'<stop offset="{_n(o)}" stop-color="{c}" stop-opacity="{_n(a)}"/>'
            for o, c, a in stops
        )
        text = f'{geometry} gradientUnits="userSpaceOnUse">{body}</{kind}Gradient>'
        if text not in self._known:
            name = f"grad{len(self._defs)}"
            self._defs.append(f'<{kind}Gradient id="{name}" {text}')
            self._known[text] = f"url(#{name})"
        return self._known[text]

    def add(self, name: str, w: float, h: float, draw: Callable[[Canvas], None]) -> None:
        if name in self.ids:
            raise ValueError(f"element {name} drawn twice")
        self.ids.add(name)
        if self._x + w > 1000:
            self._x, self._y, self._row = 4.0, self._row + 4, self._row + 4
        c = Canvas(self, self._x, self._y)
        c.rect(0, 0, w, h, "#000000", 0.0)  # fixes the element's bounds
        draw(c)
        self._elements.append(f'<g id="{name}">{"".join(c.shapes)}</g>')
        self._width = max(self._width, self._x + w)
        self._row = max(self._row, self._y + h)
        self._x += w + 4

    def frame(self, name: str, box: Box, *, centre: str | None = None, only: str = "") -> None:
        """A frame's nine pieces, ``name-top``... and its centre.

        ``centre``: the centre's own name (Kvantum's is ``name``, Plasma's ``name-center``).
        ``only``: draw just the "frame" or the "centre".
        """
        s = box.thickness
        if only != "frame":
            self.add(
                centre or name, EDGE, EDGE,
                lambda c: c.rect(0, 0, EDGE, EDGE, box.paint(c, EDGE), box.opacity),
            )  # fmt: skip
        if not s or only == "centre":
            return
        prefix = f"{name}-" if name else ""
        for side in SIDES:
            corner = len(side) > 6
            w = s if corner or side in ("left", "right") else EDGE
            h = s if corner or side in ("top", "bottom") else EDGE
            draw = _cut if box.shadow or box.beside or any(box.aside) else _corner if corner else _edge
            whole = replace(box, inset=0)
            dx, dy = (box.inset * (word in side) for word in ("left", "top"))
            self.add(
                prefix + side, w, h,
                lambda c, d=draw, k=side, dx=dx, dy=dy: d(c.moved(dx, dy), whole, k),
            )  # fmt: skip

    def pieces(self, name: str, sides: tuple[int, int, int, int], draw: Callable[[Canvas, int, int], None]) -> None:
        """A frame's nine pieces cut from one drawing, whose sides (left, top, right, bottom) are this thick. ``draw`` gets its width
        and height."""
        left, top, right, bottom = sides
        w, h = left + EDGE + right, top + EDGE + bottom
        across = {"left": (0, left), "": (left, EDGE), "right": (left + EDGE, right)}
        down = {"top": (0, top), "": (top, EDGE), "bottom": (top + EDGE, bottom)}
        for row, (y, high) in down.items():
            for column, (x, wide) in across.items():
                self.add(f"{name}-{row + column or 'center'}", wide, high,
                         lambda c, x=x, y=y, wide=wide, high=high: draw(Clip(c, x, y, wide, high), w, h))  # fmt: skip

    def single(self, w: float, h: float, draw: Callable[[Canvas], None]) -> str:
        """The file as one picture of this size; four times as large, as some programs scale the
        pixels they made of it."""
        c = Canvas(self, 0, 0)
        draw(c)
        return self._file(_n(w), _n(h), "".join(c.shapes), 4)

    def text(self) -> str:
        return self._file(_n(self._width + 4), _n(self._row + 4), "\n".join(self._elements))

    def _file(self, w: str, h: str, body: str, scale: int = 1) -> str:
        width, height = (_n(float(x) * scale) for x in (w, h))
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {w} {h}"><defs>{"".join(self._defs)}</defs>\n{body}\n</svg>\n'
        )
