"""The themes: the palettes in ``data/themes.json`` plus what KDE needs on top (``Recipe``)."""

from __future__ import annotations

import functools
import json
from dataclasses import dataclass, field, replace
from importlib import resources

from default_themes import icons
from default_themes.colour import BLACK, WHITE, contrast, is_dark, legible, luminance, mix
from retheme.paths import VERSION


@dataclass(frozen=True)
class Font:
    """A font as KDE stores it. ``pixels`` (at 96 DPI) for pixel fonts, else ``points``."""

    family: str
    points: float = 11
    weight: int = 400
    pixels: int | None = None

    def kde(self, grey: bool = False) -> str:
        """``QFont::toString()`` of Qt 6. Pixel fonts, and others if ``grey``, carry QFont::NoSubpixelAntialias, no
        smoothing in colour; the rest is up to the rules in ``build.fontconfig``."""
        size = self.pixels * 72 / 96 if self.pixels else self.points
        strategy = 1 | (0x800 if self.pixels or grey else 0)
        return f"{self.family},{size:g},-1,5,{self.weight},0,0,0,0,0,0,0,0,0,0,{strategy}"


@dataclass(frozen=True)
class Recipe:
    """What a palette does not say: relief, fonts, terminal, icons.

    Attributes:
        name: Shown in System Settings. "-inspired" after other people's trademarks.
        relief: The widget family (``build.skins.FAMILIES``).
        ui, title, mono: Interface, title bar and terminal fonts.
        icons: One of our icon sets (``icons.sets``), or the icon theme of others with that name.
        cursors: The theme of the pointer.
        terminal: Terminal (background, text); from the palette if unset.
        ansi: The eight normal and eight bright terminal colours; derived if unset.
        tooltip: Tooltip (background, text).
        fonts: Font files to install, from ``data/fonts``.
        needs: Font families that ``extras.py`` puts into the pack.
        refer: Palette entries the palette leaves out, by the name of the one to use.
        shell: Palette entries for Plasma's own background and text, where panels had a colour
            of their own; unset: the palette's.
        buttons: Title bar buttons left and right (M menu, I minimize, A maximize, X close).
        menu: The font of menus, if not the interface's.
        paper: What documents are written on, if not on the same as lists.
    """

    name: str
    relief: str
    ui: Font
    title: Font
    mono: Font
    icons: str = "breeze"
    cursors: str = "breeze_cursors"
    terminal: tuple[str, str] | None = None
    ansi: tuple[str, ...] | None = None
    tooltip: tuple[str, str] | None = None
    fonts: tuple[str, ...] = ()
    needs: tuple[str, ...] = ()
    refer: dict[str, str] = field(default_factory=dict)
    shell: tuple[str, str] | None = None
    buttons: tuple[str, str] = ("M", "IAX")
    menu: Font | None = None
    paper: str = ""


@dataclass(frozen=True)
class Theme:
    id: str
    group: str
    recipe: Recipe
    palette: dict[str, str]
    colours: dict[str, str]  # shades derived from the palette, by ImGui name
    roles: dict[str, str]
    states: dict[str, str]
    mono: bool
    rounding: float
    window_border: float
    source_title: str = ""
    extra: dict = field(default_factory=dict)

    @property
    def name(self) -> str:
        return self.recipe.name

    @property
    def asset(self) -> str:
        """Name of the theme's Kvantum, Aurorae, Plasma and wallpaper parts. ``VERSION`` is
        replaced once the version is known, which is made from all of them."""
        return f"{self.terminal}-{VERSION}"

    @property
    def terminal(self) -> str:
        """Name of its Konsole profile: the same in every version, as open windows only know
        the profiles that were there when they started."""
        return f"Retheme-{self.id}"

    @property
    def icons(self) -> str:
        """The folder of its icon theme."""
        return icons.folder(self.recipe.icons)

    @property
    def dolphin(self) -> str:
        """Name of the Kvantum theme's variant for Dolphin."""
        return f"{self.asset}-dolphin"

    @property
    def editor(self) -> str:
        """The Kvantum theme of the programs in ``package.EDITORS``."""
        return f"{self.asset}-editor"

    @property
    def settings(self) -> str:
        """The Kvantum theme of the programs in ``package.SETTINGS``."""
        return f"{self.asset}-settings"

    @property
    def families(self) -> list[str]:
        """The fonts it uses, each once."""
        r = self.recipe
        return list(dict.fromkeys(f.family for f in (r.ui, r.title, r.menu, r.mono) if f))

    @property
    def scheme(self) -> str:
        return f"{self.plain_scheme}-{VERSION}"

    @property
    def plain_scheme(self) -> str:
        return "Retheme" + "".join(w.capitalize() for w in self.id.split("_"))

    @property
    def package(self) -> str:
        """The Global Theme's package name."""
        return f"org.retheme.{self.id}-{VERSION}"

    @property
    def dark(self) -> bool:
        return is_dark(self.bg)

    @property
    def least(self) -> float:
        """The least contrast that any text may have."""
        return 7 if self.recipe.relief == "contrast" else 4.5

    def __getattr__(self, key: str) -> str:
        # palette entries by name, and the derived colour where the palette leaves one out
        if key.startswith("_") or key not in _FALLBACK:
            raise AttributeError(key)
        if key in self.palette:
            return self.palette[key]
        return self.colours[_FALLBACK[key]][:7]

    # text and background pairs KDE separates
    @property
    def view(self) -> str:
        """Lists and trees, and where files are."""
        return self.palette.get("lists") or self.bg

    @property
    def paper(self) -> str:
        """Documents in editors."""
        return self.recipe.paper or (self.frame if self.recipe.relief == "next" else self.view)

    @property
    def title_text(self) -> str:
        p = self.palette
        return p.get("title_text") or p.get("caption_text") or self.text

    @property
    def caption_text(self) -> str:
        p = self.palette
        return p.get("caption_text") or legible(mix(self.text, self.caption, 0.35), self.caption, 3)

    @property
    def section(self) -> str:
        """Tool bars and group headings, where they have a colour of their own."""
        return self.palette.get("section") or self.bar

    @property
    def highlight(self) -> str:
        return self.roles["highlight"]

    @property
    def highlight_text(self) -> str:
        return self.roles["highlight_text"]

    @property
    def heading_text(self) -> str:
        return self.roles["heading_text"]


#: Palette entries, and the derived colour to use when a palette omits them.
_FALLBACK = {
    "bg": "window_bg",
    "bar": "menu_bar_bg",
    "frame": "frame_bg",
    "text": "text",
    "dim": "text_disabled",
    "accent": "tab_selected_overline",
    "accent2": "drag_drop_target",
    "border": "border",
    "button": "button",
    "popup": "popup_bg",
    "desktop": "docking_empty_bg",
    "title": "title_bg_active",
    "caption": "title_bg",
    "heading": "table_header_bg",
    "hover": "button_hovered",
}

#: Iosevka Term, cut down to 450 kB a file; ``extras.py`` packs it
IOSEVKA = "Retheme Iosevka 2"
#: Helvetica as it was on the screens of about 1990; in the pack for the same reason
WIDE_SLAB, KODE, ARCHIVO = "Retheme Wide Slab 4", "Kode Mono", "Archivo Narrow"
PLEX_SERIF, PLEX_MONO = "IBM Plex Serif", "IBM Plex Mono"
VDU = "Retheme Vdu 3"  # RISC OS's
SYSTEM = "Retheme System 3"  # Windows 3.1's
#: IBM's first graphics card, and MSX
CGA, MSX = "Retheme CGA", "Retheme MSX 2"
#: Text modes of PCs, as high as they were on their screens: 8 by 19 pixels
VGA_TALL, MDA_TALL = "Retheme VGA Tall", "Retheme MDA Tall"
MERLIN, SCREEN, SANS_BOLD = "Retheme Merlin 3", "Retheme Screen 3", "Retheme Sans 2 Bold"
#: With a number since they changed: a font that is on a computer already is never replaced
SWISS, SLANTED = "Retheme Swiss 4", "Retheme Swiss Slanted 3"
OPERATOR, OPERATOR_MONO = "Retheme Operator 2", "Retheme Operator Mono 2"
#: The letters of GEOS: thin and bold ones and those for terminals on PCs, and as they were on the C64 and the Apple II
CAMPUS, BAY, PRAIRIE = "Retheme Campus", "Retheme Bay", "Retheme Prairie"
CAMPUS_QUAD, CAMPUS_SLIM = "Retheme Campus Quad", "Retheme Campus Slim"
#: Strokes as on vector displays, drawn for retheme: ``tools/fonts/beams.txt``
BEAM = "Retheme Beam"
#: The letters of television sets, in the public domain
BEDSTEAD = "Retheme Bedstead"
#: For modern themes; Open Font License
PLEX = "IBM Plex Sans"
PLEX_NARROW = "IBM Plex Sans Condensed"
#: Made by the Braille Institute so that no letter is taken for another; Open Font License
ATKINSON, ATKINSON_MONO = "Atkinson Hyperlegible Next", "Atkinson Hyperlegible Mono"
_W95 = "Retheme W95FA"
_VGA = Font("Retheme VGA", pixels=16)  # as Windows showed it, whose dots were square
_TEXT = Font(VGA_TALL, pixels=16)
_VGA_COLOURS = (
    "#000000", "#aa0000", "#00aa00", "#aa5500", "#0000aa", "#aa00aa", "#00aaaa", "#aaaaaa",
    "#555555", "#ff5555", "#55ff55", "#ffff55", "#5555ff", "#ff55ff", "#55ffff", "#ffffff",
)  # fmt: skip

def _pixel(name: str, size: int = 16, weight: int = 400) -> Font:
    return Font(f"Retheme {name}", pixels=size, weight=weight)


IBM3270 = "Retheme 3270"
#: The lines, lamps and numbers on the displays in WarGames
_WAR_ROOM = (
    "#1a2340", "#ff5a46", "#52e981", "#fadb70", "#639cf5", "#c79af8", "#4ad2fe", "#c4c8e4",
    "#7c8cba", "#ff8a78", "#8cf5ae", "#fff0a8", "#94bcff", "#dfc0ff", "#98e6ff", "#ffffff",
)  # fmt: skip
GATE = "Retheme Gate Sans"  # Veranda's
GATE_MONO = "Retheme Gate Mono"
APPLE = "Retheme Apple 2"  # drawn for retheme: ``tools/fonts/apple2.txt``
_APPLE_II = Font(APPLE, pixels=16)


def _files(*names: str) -> tuple[str, ...]:
    return tuple(f"Retheme-{n}.ttf" for n in names)


_CONSOLE = Font(IOSEVKA, 12)
_TYPEWRITER = Font("DejaVu Sans Mono", 11)
#: next to letters of 9 pixels
_SMALL_TYPEWRITER = Font("DejaVu Sans Mono", 10)
#: The Commodore's colours in a terminal's order, lightened where its blue would hide them
_C64_COLOURS = tuple(legible(c, "#40318d", 4.5) if i % 8 else c for i, c in enumerate((
    "#352879", "#c46c71", "#a9ff9f", "#edf171", "#7869c4", "#c879d4", "#75cec8", "#b2b2b2",
    "#8a8a8a", "#e08a8f", "#c6ffbe", "#fbffa6", "#a79bee", "#e6a4ee", "#a4f0ea", "#ffffff",
)))  # fmt: skip
#: The Spectrum's, with its two blues lightened: they cannot be read on black
_ZX_COLOURS = (
    "#000000", "#d70000", "#00d700", "#d7d700", legible("#0000d7", BLACK, 3), "#d700d7",
    "#00d7d7", "#d7d7d7", "#4a4a4a", "#ff0000", "#00ff00", "#ffff00",
    legible("#0000ff", BLACK, 4), "#ff00ff", "#00ffff", "#ffffff",
)  # fmt: skip


#: The video chip's, in a terminal's order, lightened until they can be read on its blue
_MSX_COLOURS = tuple(legible(c, "#4243cc", 4.5) if i % 8 else c for i, c in enumerate((
    "#000000", "#fc5554", "#21c842", "#d4c154", "#7d76fc", "#c95bba", "#42ebf5", "#cccccc",
    "#dcdcfa", "#ff7978", "#5edc78", "#e6ce80", "#a6a2ff", "#e08ad4", "#a8f4fa", "#ffffff",
)))  # fmt: skip
#: The Amstrad's had each of red, green and blue off, half or full
_CPC_COLOURS = (
    "#000000", "#ff7f7f", "#00ff00", "#ffff00", "#7f7fff", "#ff7fff", "#00ffff", "#ffffff",
    "#7f7fff", "#ff7f00", "#7fff7f", "#ffff7f", "#9f9fff", "#ff7fff", "#7fffff", "#ffffff",
)  # fmt: skip


def _screen(name: str, font: Font, icons: str, terminal: tuple[str, str], **more) -> Recipe:
    """A computer whose screen had nothing but text: titles are inverted, as what was chosen there."""
    return Recipe(name, relief="screen", ui=font, title=font, mono=font, icons=icons, terminal=terminal, tooltip=terminal,
                  buttons=("", "IAX"), **more)  # fmt: skip


def _crt(name: str, ui: Font, mono: Font, icons: str = "Terminal", **more) -> Recipe:
    """A terminal with one colour of phosphor."""
    return Recipe(name, relief="outline", ui=ui, title=ui, mono=mono, icons=icons, **more)


def _text_mode(name: str, **more) -> Recipe:
    """A DOS program in text mode."""
    return Recipe(name, relief="dos", ui=_TEXT, title=_TEXT, mono=_TEXT, ansi=_VGA_COLOURS, buttons=("X", "IA"),
                  terminal=("#000000", "#aaaaaa"), needs=(VGA_TALL,), **more)  # fmt: skip


def _cde(name: str) -> Recipe:
    font = Font("Retheme Go", 11)
    return Recipe(name, relief="motif", ui=font, title=font, mono=_TYPEWRITER,
                  icons=name.removesuffix("-inspired"),
                  tooltip=("#ffffe1", "#000000"), fonts=_files("Go"),
                  terminal=("#ffffff", "#000000"), needs=("DejaVu Sans Mono",), buttons=("M", "IA"))  # fmt: skip


def _aero(name: str) -> Recipe:
    font = Font("Retheme Sans 2", 9)  # as Segoe UI in the originals
    return Recipe(name, relief="aero", ui=font, title=font, mono=Font(IOSEVKA, 9.5), icons="Windows 7",
                  cursors="KDE_Classic", terminal=("#0c0c0c", "#cccccc"), fonts=_files("Sans"),
                  tooltip=("#ffffff", "#575757"), needs=(IOSEVKA, SANS_BOLD),
                  shell=("title", "caption_text"))  # fmt: skip


_GRUVBOX_DARK = (
    "#282828", "#cc241d", "#98971a", "#d79921", "#458588", "#b16286", "#689d6a", "#a89984",
    "#928374", "#fb4934", "#b8bb26", "#fabd2f", "#83a598", "#d3869b", "#8ec07c", "#ebdbb2",
)  # fmt: skip
_GRUVBOX_LIGHT = (
    "#fbf1c7", "#cc241d", "#98971a", "#d79921", "#458588", "#b16286", "#689d6a", "#7c6f64",
    "#928374", "#9d0006", "#79740e", "#b57614", "#076678", "#8f3f71", "#427b58", "#3c3836",
)  # fmt: skip


_NORD = (
    "#3b4252", "#bf616a", "#a3be8c", "#ebcb8b", "#81a1c1", "#b48ead", "#88c0d0", "#e5e9f0",
    "#4c566a", "#bf616a", "#a3be8c", "#ebcb8b", "#81a1c1", "#b48ead", "#8fbcbb", "#eceff4",
)  # fmt: skip
#: in the order of its author, but for the ninth of the dark one, which was the background itself
#: The palette has no darker ones for light ground: the same hues, as dark as text has to be
_NORD_LIGHT = tuple(legible(c, "#eceff4", 4.5) for c in (
    "#3b4252", "#bf616a", "#6b8a4f", "#a8781c", "#5e81ac", "#94638c", "#3f8494", "#5b6577",
    "#4c566a", "#bf616a", "#6b8a4f", "#a8781c", "#5e81ac", "#94638c", "#4b8582", "#2e3440",
))  # fmt: skip
_SOLARIZED = (
    "#073642", "#dc322f", "#859900", "#b58900", "#268bd2", "#d33682", "#2aa198", "#eee8d5",
    "#586e75", "#cb4b16", "#586e75", "#657b83", "#839496", "#6c71c4", "#93a1a1", "#fdf6e3",
)  # fmt: skip
_SOLARIZED_LIGHT = (*_SOLARIZED[:8], "#002b36", *_SOLARIZED[9:])
_MOCHA = (
    "#45475a", "#f38ba8", "#a6e3a1", "#f9e2af", "#89b4fa", "#f5c2e7", "#94e2d5", "#a6adc8",
    "#585b70", "#f37799", "#89d88b", "#ebd391", "#74a8fc", "#f2aede", "#6bd7ca", "#bac2de",
)  # fmt: skip
_LATTE = (
    "#5c5f77", "#d20f39", "#40a02b", "#df8e1d", "#1e66f5", "#ea76cb", "#179299", "#acb0be",
    "#6c6f85", "#de293e", "#49af3d", "#eea02d", "#456eff", "#fe85d8", "#2d9fa8", "#bcc0cc",
)  # fmt: skip
#: Palettes that people know: they are shown as they are, also where a colour has little contrast
KNOWN = (_GRUVBOX_DARK, _GRUVBOX_LIGHT, _NORD, _SOLARIZED, _SOLARIZED_LIGHT, _MOCHA, _LATTE)


#: The same in all its colour schemes
_IRIX_COLOURS = (
    "#1c1c7e", "#c47777", "#4cad66", "#e8bb54", "#4a88e4", "#b36bcb", "#34adbb", "#cacad8",
    "#6868a5", "#d9a7a7", "#8bca9c", "#f0d390", "#89b2ed", "#ce9fdd", "#7bcad3", "#f2f2f2",
)


def _irix(name: str, icons: str = "IRIX", paper: str = "") -> Recipe:
    slanted = Font(SLANTED, weight=700, pixels=16)
    return Recipe(name, relief="indigo", ui=Font(SWISS, pixels=16), title=slanted, menu=slanted, mono=Font(SCREEN, pixels=15),
                  icons=icons, paper=paper, terminal=("#000070", "#e6e6e6"), ansi=_IRIX_COLOURS, tooltip=("#ffffbf", "#000000"),
                  needs=(SWISS, SLANTED, SCREEN), buttons=("M", "IA"))  # fmt: skip


def _known(name: str, terminal: tuple[str, str], ansi: tuple[str, ...]) -> Recipe:
    """The terminal's sixteen colours are the palette's own, as its users expect. A window's title is on the same surface
    as the tool bar below it."""
    letters = Font(PLEX_NARROW, 11, 450)  # its weight for text, a little stronger than the regular one
    return Recipe(name, relief="flat", ui=letters, title=letters, mono=Font(IOSEVKA, 12), icons=name,
                  terminal=terminal, ansi=ansi, needs=(PLEX_NARROW, IOSEVKA),
                  refer={"title": "bar", "caption": "bar", "title_text": "text", "caption_text": "dim"})  # fmt: skip


def _neon(name: str, back: str, text: str) -> Recipe:
    return Recipe(name, relief="outline", ui=Font(PLEX, 10), title=Font(PLEX, 10), mono=Font(IOSEVKA, 10), icons=name.replace(",", "").title(),
                  terminal=(back, text), needs=(PLEX, IOSEVKA))  # fmt: skip


#: cyan, magenta, white and black, and the darker ones that can be read on it
_CGA = (
    "#000000", "#ff55ff", "#55ffff", "#ffffff", "#00aaaa", "#ff55ff", "#55ffff", "#aaaaaa",
    "#aaaaaa", "#ff55ff", "#55ffff", "#ffffff", "#55ffff", "#ff55ff", "#55ffff", "#ffffff",
)  # fmt: skip


def _pc_geos() -> Recipe:
    bold = Font(BAY, pixels=16)
    return Recipe("GEOS-inspired, PC of 1990", relief="ensemble", ui=Font(CAMPUS, pixels=16), title=bold, menu=bold, mono=Font(PRAIRIE, pixels=16),
                  icons="GeoWorks", terminal=("#000000", "#c0c0c0"), ansi=_VGA_COLOURS, tooltip=("#ffff55", "#000000"),
                  needs=(BAY, CAMPUS, PRAIRIE), buttons=("M", "IA"))  # fmt: skip


def _geos(name: str, letters: str, own: Font, buttons: tuple[str, str], terminal: tuple[str, str]) -> Recipe:
    """``own``: the letters of the computer itself, for terminals."""
    font = Font(letters, pixels=16)
    more = {"needs": (letters, own.family)} if own == _APPLE_II else {"needs": (letters,), "fonts": _files("C64-Narrow")}
    return Recipe(name, relief="geos", ui=font, title=font, mono=own, icons="GEOS", terminal=terminal, tooltip=terminal, buttons=buttons, **more)


def _mousedesk(name: str, icons: str = "MouseDesk") -> Recipe:
    return Recipe(name, relief="mousedesk", ui=_APPLE_II, title=_APPLE_II, mono=_APPLE_II, icons=icons, needs=(APPLE,), buttons=("X", "IA"))


#: each at least 7 to 1 on the background, but for the first, which is like it
_CLEAR_DARK = (
    "#000000", "#ff8a80", "#5ff58a", "#ffd700", "#8ab8ff", "#ff9cf5", "#6ff0ff", "#e0e0e0",
    "#a8a8a8", "#ffb8b2", "#b0ffc6", "#fff0a0", "#bdd6ff", "#ffcefb", "#c4f8ff", "#ffffff",
)  # fmt: skip
_CLEAR_LIGHT = (
    "#ffffff", "#8c0000", "#004d1a", "#5c3c00", "#002b87", "#6a006a", "#004650", "#333333",
    "#545454", "#a80000", "#005a1e", "#6b4600", "#0033a0", "#7f0a7f", "#00525c", "#000000",
)  # fmt: skip


def _clear(name: str, terminal: tuple[str, str], ansi: tuple[str, ...], **more) -> Recipe:
    """Larger letters than elsewhere. Titles are not bold, or KWin would cut long ones off (``decoration.py``), and have
    no icon, which would be white on yellow."""
    return Recipe(name, relief="contrast", ui=Font(ATKINSON, 12), title=Font(ATKINSON, 12), buttons=("", "IAX"), mono=Font(ATKINSON_MONO, 12.5),
                  icons=name.replace(",", ""), terminal=terminal, ansi=ansi, needs=(ATKINSON, ATKINSON_MONO), **more)  # fmt: skip


def _veranda(name: str, icons: str, **more) -> Recipe:
    """Veranda for the Commander X16: letters, icons and colours are its own."""
    return Recipe(name, relief="veranda", ui=Font(GATE, pixels=15), title=Font(GATE, pixels=15, weight=700),
                  mono=Font(GATE_MONO, pixels=14), icons=icons,
                  needs=(GATE, GATE_MONO), buttons=("", "IAX"), **more)  # fmt: skip


RECIPES: dict[str, Recipe] = {
    "grid": Recipe(
        "Grid",
        relief="outline",
        ui=Font(IOSEVKA, 11.5, 300),
        title=Font(IOSEVKA, 11.5, 400),
        mono=Font(IOSEVKA, 12, 300),
        icons="Grid",
        needs=(IOSEVKA,),
    ),
    "lcars": Recipe(
        "Starship console",
        relief="lcars",
        ui=Font("Retheme Antonio", 12, 500),
        title=Font("Retheme Antonio", 13, 500),
        mono=Font(IOSEVKA, 12, 400),
        icons="Starship",
        # the console's own pastels, in the terminal's order
        ansi=(
            "#1c1426", "#dd6666", "#99cc99", "#ffcc66", "#8899ff", "#cc99cc", "#99ccff", "#ffcc99",
            "#7a6a80", "#ff8866", "#bbeebb", "#ffdd99", "#aabbff", "#eebbee", "#bbddff", "#ffeedd",
        ),  # fmt: skip
        fonts=("Retheme-Antonio.ttf",),
        needs=(IOSEVKA,),
        buttons=("", "IAX"),
    ),
    "win95": Recipe(
        "Windows 95-inspired",
        relief="win95",
        ui=Font(_W95, pixels=16),
        title=Font(_W95, pixels=16, weight=700),
        mono=_VGA,
        icons="Windows 95",
        cursors="KDE_Classic",
        terminal=("#000000", "#c0c0c0"),
        ansi=_VGA_COLOURS,
        tooltip=("#ffffe1", "#000000"),
        fonts=("Retheme-W95FA.ttf", "Retheme-W95FA-Bold.ttf", "Retheme-VGA.ttf"),
    ),
    # ---- film
    "digital_rain": _crt("Digital rain", Font(IOSEVKA, 11.5), _CONSOLE, needs=(IOSEVKA,)),
    # ---- terminals
    "amber": _crt("Amber terminal", Font("Retheme VT323", 15), Font("Retheme VT323", 15),
                  fonts=_files("VT323")),
    "ibm3270": _crt("Green screen", Font(IBM3270, 13), Font(IBM3270, 13), needs=(IBM3270,)),
    "apple2": _crt("Apple II-inspired", _APPLE_II, _APPLE_II, "Apple II", needs=(APPLE,)),
    "apple2_amber": _crt("Apple II-inspired, amber", _APPLE_II, _APPLE_II, "Apple II",
                         needs=(APPLE,)),
    "teletext": Recipe(
        # in the terminal it is 15 pixels high, which makes its characters a whole number of them wide
        "Teletext-inspired", relief="teletext", ui=Font(BEDSTEAD, 10.5), title=Font(BEDSTEAD, 10.5), mono=Font(BEDSTEAD, 11.25),
        icons="Teletext", terminal=("#000000", "#ffffff"), tooltip=("#ffffff", "#000000"), needs=(BEDSTEAD,),
        ansi=("#000000", "#ff0000", "#00ff00", "#ffff00", "#6e6eff", "#ff00ff", "#00ffff", "#ffffff",
              "#9a9a9a", "#ff0000", "#00ff00", "#ffff00", "#6e6eff", "#ff00ff", "#00ffff", "#ffffff"),
    ),
    # ---- home computers
    "apple2_mousedesk": _mousedesk("MouseDesk-inspired"),
    "apple2_mousedesk_amber": _mousedesk("MouseDesk-inspired, amber"),
    "apple2_mousedesk_inv": _mousedesk("MouseDesk-inspired, inverted", "MouseDesk inverted"),
    "apple2_mousedesk_amber_inv": _mousedesk("MouseDesk-inspired, amber, inverted", "MouseDesk inverted"),
    "c64_geos": _geos("GEOS-inspired, Commodore 64", CAMPUS_QUAD, _pixel("C64 Narrow"), ("", "IAX"), ("#c0c0c0", "#303030")),
    "apple2_geos": _geos("GEOS-inspired, Apple II", CAMPUS_SLIM, _APPLE_II, ("A", "IX"), ("#ffffff", "#000000")),
    "pc_geos": _pc_geos(),
    "c64": Recipe(
        "Commodore 64-inspired", relief="outline", ui=_pixel("C64 Narrow"), title=_pixel("C64"),
        mono=_pixel("C64"), icons="Commodore 64", ansi=_C64_COLOURS,
        fonts=_files("C64", "C64-Narrow"),
    ),
    "zx81": Recipe(
        "ZX81-inspired", relief="zx81", ui=_pixel("ZX81 Narrow"), title=_pixel("ZX81"),
        mono=_APPLE_II, icons="ZX81", fonts=_files("ZX81", "ZX81-Narrow"), needs=(APPLE,),
    ),
    "zx_spectrum": Recipe(
        "ZX Spectrum-inspired", relief="spectrum", ui=_pixel("Spectrum Narrow"),
        title=_pixel("Spectrum"), mono=_pixel("Spectrum"), icons="ZX Spectrum", ansi=_ZX_COLOURS,
        terminal=("#000000", "#d7d7d7"), refer={"title_text": "caption_text"}, fonts=_files("Spectrum", "Spectrum-Narrow"),
    ),
    "amiga": Recipe(
        "Workbench 1.3-inspired", relief="workbench", ui=_pixel("Topaz"), title=_pixel("Topaz"),
        mono=_pixel("Topaz"), icons="Workbench", fonts=_files("Topaz"),
        # a white bar with blue text, as on the original; the palette has no title colour
        refer={"title": "text", "title_text": "bg", "caption": "bg", "caption_text": "text"},
        buttons=("X", "IA"),
    ),
    "atari_st": Recipe(
        "GEM-inspired", relief="gem", ui=_pixel("Atari"), title=_pixel("Atari"), mono=_pixel("Atari"),
        icons="GEM", fonts=_files("Atari"), buttons=("X", "IA"),
    ),
    "macintosh": Recipe(
        "System 7-inspired", relief="mac", ui=_pixel("Chicago", 14), title=_pixel("Chicago", 14),
        mono=_VGA, icons="Macintosh", tooltip=("#ffffff", "#000000"), fonts=_files("Chicago", "VGA"),
        buttons=("X", "IA"),
    ),
    "macos9": Recipe(
        # Apple's Charcoal is not free; Chicago was the other font one could choose for the system
        "Mac OS 9-inspired", relief="platinum", ui=_pixel("Chicago", 14), title=_pixel("Chicago", 14),
        mono=_SMALL_TYPEWRITER, icons="Mac OS 9", tooltip=("#ffffcc", "#000000"), terminal=("#ffffff", "#000000"),
        fonts=_files("Chicago"), needs=("DejaVu Sans Mono",), buttons=("X", "AI"),
    ),
    # ---- new systems for new computers of the old kind
    "veranda": _veranda("Veranda-inspired", "Veranda", tooltip=("#ffffff", "#222233"), terminal=("#ffffff", "#222233")),
    "veranda_dark": _veranda("Veranda dark-inspired", "Veranda dark", tooltip=("#333344", "#eeeeff"), terminal=("#222233", "#eeeeff")),
    # ---- DOS programs
    "dosshell": _text_mode("DOS Shell-inspired", icons="DOS Shell", refer={"desktop": "button"}),
    "msdos": _screen("MS-DOS-inspired", _TEXT, "DOS", ("#000000", "#aaaaaa"), ansi=_VGA_COLOURS, needs=(VGA_TALL,)),
    "ibm5151": _screen("IBM 5151-inspired", Font(MDA_TALL, pixels=16), "Terminal", ("#04120a", "#2fd163"), needs=(MDA_TALL,),
                       ansi=("#04120a", "#25a84f", "#2fd163", "#3fe676", "#2bbd59", "#35dc6b", "#4cf083", "#2fd163",
                             "#1f9446", "#35dc6b", "#4cf083", "#6dff98", "#3fe676", "#5cf78c", "#7dffa4", "#a8ffc2")),
    "msx": _screen("MSX-inspired", Font(MSX, pixels=16), "MSX", ("#4243cc", "#ffffff"), ansi=_MSX_COLOURS, needs=(MSX,)),
    "amstrad_cpc": _screen("Amstrad CPC-inspired", Font(CGA, pixels=16), "Amstrad CPC", ("#00007f", "#ffff00"), ansi=_CPC_COLOURS, needs=(CGA,)),
    "minitel": Recipe(
        "Minitel-inspired", relief="teletext", ui=Font(BEDSTEAD, 10.5), title=Font(BEDSTEAD, 10.5), mono=Font(BEDSTEAD, 11.25),
        icons="Minitel", terminal=("#000000", "#ffffff"), tooltip=("#ffffff", "#000000"), needs=(BEDSTEAD,), buttons=("", "IAX"),
        ansi=("#000000", "#808080", "#b3b3b3", "#e6e6e6", "#808080", "#999999", "#cccccc", "#ffffff",
              "#808080", "#999999", "#b3b3b3", "#e6e6e6", "#999999", "#b3b3b3", "#cccccc", "#ffffff"),
    ),
    "norton": _text_mode("Norton Commander-inspired", icons="DOS"),
    "turbo_pascal": _text_mode("Turbo Pascal-inspired", icons="DOS"),
    "symantec": _text_mode("Norton Utilities-inspired", icons="DOS"),
    # ---- desktops
    "beos": Recipe(
        "BeOS-inspired", relief="beos", ui=Font("DejaVu Sans", 10),
        title=Font("DejaVu Sans", 10, 700), mono=_TYPEWRITER, icons="BeOS", terminal=("#ffffff", "#000000"),
        tooltip=("#ffffe1", "#000000"), needs=("DejaVu Sans", "DejaVu Sans Mono"), refer={"lists": "frame"},
        buttons=("X", "IA"),
    ),
    "win31": Recipe(
        "Windows 3.1-inspired", relief="win31", ui=_pixel("W95FA", weight=700),
        title=Font(SYSTEM, pixels=16), menu=Font(SYSTEM, pixels=16), mono=_VGA, icons="Windows 3.1", cursors="KDE_Classic",
        terminal=("#000000", "#c0c0c0"), ansi=_VGA_COLOURS, tooltip=("#ffffe1", "#000000"),
        fonts=_files("W95FA", "W95FA-Bold", "VGA"), needs=(SYSTEM,), buttons=("M", "IA"),
    ),
    "winxp": Recipe(
        "Windows XP-inspired", relief="luna", ui=Font("DejaVu Sans Condensed", 9),  # 12 pixels: as wide as 13 of Tahoma
        title=Font("DejaVu Sans Condensed", 11.25, 700), mono=_VGA, icons="Windows XP",
        cursors="KDE_Classic", terminal=("#000000", "#c0c0c0"), ansi=_VGA_COLOURS,
        tooltip=("#ffffe1", "#000000"), fonts=_files("VGA"), needs=("DejaVu Sans Condensed",),
        shell=("desktop", "caption_text"),
    ),
    "winvista": _aero("Windows Vista-inspired"),
    "win7": _aero("Windows 7-inspired"),
    "cde_solaris": _cde("CDE Solaris-inspired"),
    "cde_broica": _cde("CDE Broica-inspired"),
    "cde_savannah": _cde("CDE Savannah-inspired"),
    "cde_desert": _cde("CDE Desert-inspired"),
    "cde_orchid": _cde("CDE Orchid-inspired"),
    "cde_grass": _cde("CDE Grass-inspired"),
    "nextstep": Recipe(
        "NeXTSTEP-inspired", relief="next", ui=Font(SWISS, pixels=16), title=Font(SWISS, pixels=16, weight=700),
        mono=_SMALL_TYPEWRITER, icons="NeXTSTEP", terminal=("#ffffff", "#000000"), tooltip=("#ffffff", "#000000"),
        needs=(SWISS, "DejaVu Sans Mono"), buttons=("I", "AX"),
    ),
    # its first text style was a Helvetica, too, with capitals a pixel lower
    "smalltalk": Recipe(
        "Smalltalk-80-inspired", relief="tab", ui=Font(SWISS, pixels=16), title=Font(SWISS, pixels=16),
        mono=_SMALL_TYPEWRITER, icons="Smalltalk", terminal=("#ffffff", "#000000"), tooltip=("#ffffff", "#000000"),
        needs=(SWISS, "DejaVu Sans Mono"), buttons=("X", "IA"),
    ),
    "os2_warp": Recipe(
        "OS/2 Warp-inspired", relief="presenter", ui=Font(MERLIN, pixels=15), title=Font(MERLIN, weight=700, pixels=15),
        menu=Font(MERLIN, weight=700, pixels=15), mono=_VGA, icons="OS2 Warp", cursors="KDE_Classic",
        terminal=("#000000", "#c0c0c0"), ansi=_VGA_COLOURS, tooltip=("#ffff80", "#000000"), fonts=_files("VGA"),
        needs=(MERLIN,), buttons=("M", "XIA"),
    ),
    "riscos": Recipe(
        "RISC OS-inspired", relief="slab", ui=Font(VDU, pixels=16), title=Font(VDU, pixels=16), mono=Font(VDU, pixels=16),
        icons="RISC OS", paper="#f0f0f0", terminal=("#f0f0f0", "#000000"), tooltip=("#e0e0b0", "#000000"), needs=(VDU,),
        buttons=("IX", "A"),
    ),
    "irix": _irix("IRIX-inspired", paper="#ffffe7"),
    # ... and in four of its colour schemes, which did not change the terminal
    "irix_lavender": _irix("IRIX-inspired, lavender"),
    "irix_teal": _irix("IRIX-inspired, teal", icons="IRIX dark"),
    "irix_green": _irix("IRIX-inspired, green", icons="IRIX dark"),
    "irix_plum": _irix("IRIX-inspired, plum", icons="IRIX dark"),
    "xerox_star": Recipe(
        "Xerox Star-inspired", relief="star", ui=Font(OPERATOR, pixels=16), title=Font(OPERATOR, pixels=16),
        mono=Font(OPERATOR_MONO, pixels=16), icons="Xerox Star", terminal=("#ffffff", "#000000"),
        tooltip=("#ffffff", "#000000"), needs=(OPERATOR, OPERATOR_MONO), buttons=("X", "IA"),
    ),
    # ---- modern
    "mother": Recipe("Mother", relief="instrument", ui=Font(WIDE_SLAB, 9.5), title=Font(WIDE_SLAB, 9.5), mono=Font(KODE, 10),
                     icons="Mother", buttons=("", "IAX"), terminal=("#010302", "#5fe39c"), needs=(WIDE_SLAB, KODE)),
    "magi": Recipe("Magi", relief="cells", ui=Font(ARCHIVO, 10.5, 500), title=Font(ARCHIVO, 10.5, 500), mono=Font(IOSEVKA, 10),
                   icons="Magi", buttons=("", "IAX"), terminal=("#070705", "#ffa24a"), needs=(ARCHIVO, IOSEVKA)),
    "wopr": Recipe("WOPR", relief="warroom", ui=Font(BEAM, 12), title=Font(BEAM, 12), mono=Font(BEAM, 12), icons="WOPR", buttons=("", "IAX"),
                   terminal=("#05070f", "#d9d9ed"), ansi=_WAR_ROOM, needs=(BEAM,)),
    "wopr_light": Recipe("WOPR light", relief="housing", ui=Font(BEAM, 12), title=Font(BEAM, 12), mono=Font(BEAM, 12), icons="WOPR light",
                         buttons=("M", "IAX"), terminal=("#171615", "#f2e6c6"), shell=("title", "title_text"), needs=(BEAM,)),
    "gruvbox": _known("Gruvbox dark", ("#282828", "#ebdbb2"), _GRUVBOX_DARK),
    "gruvbox_light": _known("Gruvbox light", ("#fbf1c7", "#3c3836"), _GRUVBOX_LIGHT),
    "nord": _known("Nord", ("#2e3440", "#d8dee9"), _NORD),
    "nord_light": _known("Nord light", ("#eceff4", "#2e3440"), _NORD_LIGHT),
    "solarized": _known("Solarized dark", ("#002b36", "#93a1a1"), _SOLARIZED),
    "solarized_light": _known("Solarized light", ("#fdf6e3", "#586e75"), _SOLARIZED_LIGHT),
    "catppuccin": _known("Catppuccin Mocha", ("#1e1e2e", "#cdd6f4"), _MOCHA),
    "catppuccin_latte": _known("Catppuccin Latte", ("#eff1f5", "#4c4f69"), _LATTE),
    "synthwave": Recipe("Synthwave", relief="outline", ui=Font(PLEX, 10), title=Font(PLEX, 10), mono=Font(IOSEVKA, 10),
                        icons="Synthwave", terminal=("#140a26", "#f3e3ff"), needs=(PLEX, IOSEVKA)),
    "synthwave_sunset": _neon("Synthwave, sunset", "#1d0a1c", "#ffeede"),
    "synthwave_night": _neon("Synthwave, night", "#090d28", "#e6f0ff"),
    "synthwave_cga": Recipe("Synthwave, CGA", relief="cga", ui=_TEXT, title=_TEXT, mono=_TEXT, icons="CGA", terminal=("#000000", "#ffffff"),
                            ansi=_CGA, tooltip=("#000000", "#ffffff"), needs=(VGA_TALL,)),
    # windows as on the covers of that music
    "vaporwave": Recipe("Vaporwave", relief="win95", ui=_pixel("W95FA"), title=_pixel("W95FA", weight=700), mono=_VGA, icons="Windows 95",
                        cursors="KDE_Classic", terminal=("#2b1742", "#fbe9ff"), tooltip=("#fff6d8", "#2b1742"), fonts=_files("W95FA", "W95FA-Bold", "VGA")),
    "epaper": Recipe("Electronic paper", relief="paper", ui=Font(PLEX_SERIF, 10), title=Font(PLEX_SERIF, 10), mono=Font(PLEX_MONO, 10),
                     icons="Electronic paper", terminal=("#f8f7f2", "#1e1e1c"), needs=(PLEX_SERIF, PLEX_MONO)),
    "high_contrast": _clear("High contrast", ("#000000", "#ffffff"), _CLEAR_DARK, tooltip=("#000000", "#ffffff"),
                            cursors="Breeze_Light"),
    "high_contrast_light": _clear("High contrast, light", ("#ffffff", "#000000"), _CLEAR_LIGHT, tooltip=("#ffffff", "#000000")),
}  # fmt: skip


@functools.cache
def themes() -> dict[str, Theme]:
    """The themes with a recipe, by id, in the order of ``themes.json``."""
    text = resources.files("default_themes").joinpath("data/themes.json").read_text()
    out = {}
    for t in json.loads(text):
        recipe = RECIPES.get(t["id"])
        if recipe:
            out[t["id"]] = Theme(
                id=t["id"],
                group=t["group"],
                recipe=recipe,
                palette=t["palette"] | {k: _entry(t, v) for k, v in recipe.refer.items()},
                colours=t["colours"],
                roles=t["roles"],
                states=t["states"],
                mono=t["mono"],
                rounding=t["rounding"],
                window_border=t["window_border"],
                source_title=t["title"],
            )
    return out


def _entry(t: dict, name: str) -> str:
    return t["palette"].get(name) or t["colours"][_FALLBACK[name]][:7]


def shell_theme(t: Theme) -> Theme:
    """The theme as Plasma's panels and popups see it."""
    if not t.recipe.shell:
        return t
    back, text = (_entry({"palette": t.palette, "colours": t.colours}, n) for n in t.recipe.shell)
    deep = mix(back, BLACK if text == WHITE else WHITE, 0.3)
    chosen = mix(back, text, 0.3)
    palette = {
        **t.palette, "bg": back, "bar": back, "popup": back, "text": text,
        "dim": mix(text, back, 0.3), "frame": deep, "lists": deep, "border": mix(back, text, 0.45),
        "button": mix(back, WHITE, 0.15), "heading": back, "hover": mix(back, text, 0.2),
        "title_text": text, "caption_text": text,
    }  # fmt: skip
    roles = {**t.roles, "highlight": chosen, "highlight_text": text, "heading_text": text}
    return replace(t, palette=palette, roles=roles)


def ansi_colours(t: Theme) -> tuple[str, ...]:
    """Sixteen terminal colours: the recipe's, or the usual hues pulled towards the accent
    (well towards it in one-colour themes) and made legible on the terminal's background."""
    if t.recipe.ansi:
        return t.recipe.ansi
    back, text = terminal_colours(t)
    pull = 0.45 if t.mono else 0.15
    hues = ("#e0483e", "#4cb85c", "#e8b030", "#4a8cf0", "#c060d0", "#30b8c0")
    normal = [legible(mix(h, t.accent, pull), back, 4.5) for h in hues]
    # red and yellow stay apart from the accent: errors and warnings must stand out
    normal[0], normal[2] = legible(t.states["bad"], back), legible(mix(hues[2], text, 0.2), back)
    bright = [legible(mix(c, WHITE, 0.35), back, 6) for c in normal]
    grey = legible(mix(back, text, 0.45), back, 3)
    if not is_dark(back):  # black stays black, and "white" text can still be read
        return (mix(text, back, 0.08), *normal, mix(back, text, 0.25), grey, *bright, text)
    first = mix(back, text, 0.12)
    return (first, *normal, mix(text, back, 0.12), grey, *bright, mix(text, WHITE, 0.5))


def terminal_colours(t: Theme) -> tuple[str, str]:
    return t.recipe.terminal or (t.bg, t.text)


def tooltip_colours(t: Theme) -> tuple[str, str]:
    return t.recipe.tooltip or (t.popup, t.text)


__all__ = [
    "BLACK", "WHITE", "Font", "Recipe", "Theme", "ansi_colours", "contrast", "luminance",
    "shell_theme",
    "terminal_colours", "themes", "tooltip_colours",
]  # fmt: skip
