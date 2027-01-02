"""Add a theme's palette to ``data/themes.json``, with the shades that follow from it.

    python3 tools/palette.py            # adds those below that are not there yet

Only for new themes: what is in the file is never changed. The names of the shades are ImGui's, as the first
palettes came from a program that uses it.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT.parent / "retheme/src")]

from default_themes.colour import BLACK, WHITE, is_dark, mix  # noqa: E402

FILE = ROOT / "src/default_themes/data/themes.json"

#: id -> title, group, the theme it comes after, and its colours. ``select`` is how strong a selection is.
PALETTES: dict[str, dict] = {
    "nextstep": {
        "title": "NeXTSTEP-inspired", "group": "Retro", "after": "cde_grass", "rounding": 0.0,
        # four greys were all there was; the desktop's colour is Window Maker's
        "palette": {
            "bg": "#aaaaaa", "bar": "#aaaaaa", "frame": "#ffffff", "text": "#000000", "dim": "#555555",
            "accent": "#555555", "border": "#555555", "button": "#aaaaaa", "popup": "#aaaaaa",
            "desktop": "#505075", "title": "#000000", "select": 0.3, "caption": "#aaaaaa",
            "caption_text": "#000000", "highlight": "#555555", "highlight_text": "#ffffff", "lists": "#aaaaaa",
            "section": "#aaaaaa", "hover": "#c6c6c6", "title_text": "#ffffff",
        },
        "states": {"good": "#1e5a27", "warn": "#6a4408", "bad": "#8a1c14", "info": "#24407e"},
    },
    "smalltalk": {
        "title": "Smalltalk-80-inspired", "group": "Retro", "after": "nextstep", "rounding": 0.0,
        "palette": {
            "bg": "#ffffff", "bar": "#ffffff", "frame": "#ffffff", "text": "#000000", "dim": "#6e6e6e",
            "accent": "#000000", "border": "#000000", "button": "#ffffff", "popup": "#ffffff", "desktop": "#b0b0b0",
            "title": "#000000", "select": 0.2, "caption": "#ffffff", "caption_text": "#000000",
            "highlight": "#000000", "highlight_text": "#ffffff", "lists": "#ffffff", "section": "#ffffff",
            "hover": "#e4e4e4", "title_text": "#ffffff",
        },
        "states": {"good": "#2e6e37", "warn": "#7a5a12", "bad": "#b03930", "info": "#3355aa"},
    },
    "teletext": {
        "title": "Teletext-inspired", "group": "Retro", "after": "ibm3270", "rounding": 0.0,
        # the eight colours there were; only what is disabled has a ninth
        "palette": {
            "bg": "#000000", "bar": "#000000", "frame": "#000000", "text": "#ffffff", "dim": "#9a9a9a",
            "accent": "#00ffff", "border": "#0000ff", "button": "#0000ff", "popup": "#000000", "desktop": "#000000",
            "title": "#0000ff", "select": 0.3, "caption": "#000000", "caption_text": "#ffffff",
            "highlight": "#ffff00", "highlight_text": "#000000", "lists": "#000000", "section": "#000000",
            "hover": "#0000ff", "title_text": "#ffff00",
        },
        "states": {"good": "#00ff00", "warn": "#ffff00", "bad": "#ff0000", "info": "#00ffff"},
    },
    # Pavel Pertsev's colours (MIT licence), by the names in his gruvbox.vim
    "xerox_star": {
        "title": "Xerox Star-inspired", "group": "Retro", "after": "smalltalk", "rounding": 3.0,
        # black and white; greys stand for every other pixel, or every fourth on the desktop
        "palette": {
            "bg": "#ffffff", "bar": "#ffffff", "frame": "#ffffff", "text": "#000000", "dim": "#6e6e6e",
            "accent": "#000000", "border": "#000000", "button": "#ffffff", "popup": "#ffffff", "desktop": "#e4e4e4",
            "title": "#ffffff", "select": 0.2, "caption": "#ffffff", "caption_text": "#6e6e6e",
            "highlight": "#000000", "highlight_text": "#ffffff", "lists": "#ffffff", "section": "#c4c4c4",
            "hover": "#e4e4e4", "title_text": "#000000",
        },
        "states": {"good": "#2e6e37", "warn": "#7a5a12", "bad": "#b03930", "info": "#3355aa"},
    },
    "os2_warp": {
        "title": "OS/2 Warp-inspired", "group": "Retro", "after": "win95", "rounding": 0.0,
        # measured in screenshots of Warp 4; what is chosen is a little darker, as its white text was hard to read
        "palette": {
            "bg": "#cccccc", "bar": "#cccccc", "frame": "#ffffff", "text": "#000000", "dim": "#4d4d4d",
            "accent": "#0000aa", "border": "#808080", "button": "#cccccc", "popup": "#cccccc", "desktop": "#0000a0",
            "title": "#2800aa", "select": 0.4, "caption": "#808080", "caption_text": "#e6e6e6",
            "highlight": "#707070", "highlight_text": "#ffffff", "lists": "#ffffff", "section": "#cccccc",
            "hover": "#dcdcdc", "title_text": "#ffffff",
        },
        "states": {"good": "#006400", "warn": "#6b4a00", "bad": "#a00000", "info": "#0000aa"},
    },
    "riscos": {
        "title": "RISC OS-inspired", "group": "Retro", "after": "beos", "rounding": 0.0,
        # its sixteen colours, measured in screenshots of 3.5
        "palette": {
            "bg": "#d0d0d0", "bar": "#d0d0d0", "frame": "#f0f0f0", "text": "#000000", "dim": "#505050",
            "accent": "#004090", "border": "#707070", "button": "#d0d0d0", "popup": "#f0f0f0", "desktop": "#909090",
            "title": "#e0e0b0", "select": 0.4, "caption": "#d0d0d0", "caption_text": "#000000",
            "highlight": "#000000", "highlight_text": "#f0f0f0", "lists": "#d0d0d0", "section": "#d0d0d0",
            "hover": "#e0e0b0", "title_text": "#000000",
        },
        "states": {"good": "#2f5500", "warn": "#6b4a00", "bad": "#a00000", "info": "#004090"},
    },
    "irix": {
        "title": "IRIX-inspired", "group": "Retro", "after": "nextstep", "rounding": 0.0,
        # measured in screenshots of IRIX 6.5
        "palette": {
            "bg": "#c1c1c1", "bar": "#c1c1c1", "frame": "#b98e8e", "text": "#000000", "dim": "#404040",
            "accent": "#4c719e", "border": "#5f5f5f", "button": "#c1c1c1", "popup": "#c1c1c1", "desktop": "#4c719e",
            "title": "#a59f80", "select": 0.4, "caption": "#999999", "caption_text": "#303030",
            "highlight": "#ffffbf", "highlight_text": "#000000", "lists": "#729c9c", "section": "#c1c1c1",
            "hover": "#d6d6d6", "title_text": "#000000",
        },
        "states": {"good": "#1f5f2f", "warn": "#6b4a00", "bad": "#9c1c1c", "info": "#1f3f78"},
    },
    "irix_lavender": {
        "title": "IRIX-inspired, lavender", "group": "Retro", "after": "irix", "rounding": 0.0,
        # four of its colour schemes, measured in screenshots
        "palette": {
            "bg": "#95a5bd", "bar": "#95a5bd", "frame": "#aebfd7", "text": "#000000", "dim": "#2c3440", "accent":
            "#41548c", "border": "#414852", "button": "#95a5bd", "popup": "#95a5bd", "desktop": "#6477a6", "title":
            "#b0bad7", "select": 0.4, "caption": "#959fbd", "caption_text": "#000000", "highlight": "#ffffbf",
            "highlight_text": "#000000", "lists": "#86b0c9", "section": "#95a5bd", "hover": "#aab7ca", "title_text":
            "#000000",
        },
        "states": {"good": "#0c4420", "warn": "#4d3400", "bad": "#7a0c0c", "info": "#14306b"},
    },
    "irix_teal": {
        "title": "IRIX-inspired, teal", "group": "Retro", "after": "irix_lavender", "rounding": 0.0,
        # dark blue green, files on blue
        "palette": {
            "bg": "#396375", "bar": "#396375", "frame": "#006480", "text": "#ffffff", "dim": "#c3d0d6", "accent":
            "#7fd0e8", "border": "#192a34", "button": "#396375", "popup": "#396375", "desktop": "#0f4e8b", "title":
            "#0f7698", "select": 0.4, "caption": "#43748a", "caption_text": "#ffffff", "highlight": "#0f7698",
            "highlight_text": "#ffffff", "lists": "#344e86", "section": "#396375", "hover": "#2e5363", "title_text":
            "#ffffff",
        },
        "states": {"good": "#b8ffb8", "warn": "#fff0a0", "bad": "#ffd6d6", "info": "#d6ecff"},
    },
    "irix_green": {
        "title": "IRIX-inspired, green", "group": "Retro", "after": "irix_teal", "rounding": 0.0,
        # grey green, files on violet
        "palette": {
            "bg": "#5f7a80", "bar": "#5f7a80", "frame": "#326167", "text": "#ffffff", "dim": "#dfe5e6", "accent":
            "#a6e6d4", "border": "#2a3637", "button": "#5f7a80", "popup": "#5f7a80", "desktop": "#397b74", "title":
            "#44848c", "select": 0.4, "caption": "#718c91", "caption_text": "#ffffff", "highlight": "#2a5157",
            "highlight_text": "#ffffff", "lists": "#636386", "section": "#5f7a80", "hover": "#50696e", "title_text":
            "#ffffff",
        },
        "states": {"good": "#b8ffb8", "warn": "#fff0a0", "bad": "#ffd6d6", "info": "#d6ecff"},
    },
    "irix_plum": {
        "title": "IRIX-inspired, plum", "group": "Retro", "after": "irix_green", "rounding": 0.0,
        # plum, files on slate
        "palette": {
            "bg": "#8c697e", "bar": "#8c697e", "frame": "#865271", "text": "#ffffff", "dim": "#ece4e9", "accent":
            "#ffc4e4", "border": "#3e2e37", "button": "#8c697e", "popup": "#8c697e", "desktop": "#919191", "title":
            "#925279", "select": 0.4, "caption": "#8c697e", "caption_text": "#ffffff", "highlight": "#70445f",
            "highlight_text": "#ffffff", "lists": "#637586", "section": "#8c697e", "hover": "#785a6c", "title_text":
            "#ffffff",
        },
        "states": {"good": "#b8ffb8", "warn": "#fff0a0", "bad": "#ffd6d6", "info": "#d6ecff"},
    },
    "mother": {
        "title": "Mother (Alien-inspired)", "group": "Film", "after": "grid", "rounding": 0.0,
        # measured in stills: the green of the computer's answers, the blue of the instruments, and their pale bars
        "palette": {
            "bg": "#030a07", "bar": "#04100c", "frame": "#06160f", "text": "#5fe39c", "dim": "#33a468",
            "accent": "#a4f0c6", "accent2": "#ffb84a", "border": "#2b7391", "button": "#08201a", "popup": "#040d0a", "desktop": "#010302",
            "title": "#c4d6a6", "select": 0.35, "caption": "#06160f", "caption_text": "#3bb270",
            "highlight": "#53d08c", "highlight_text": "#02100a", "lists": "#030a07", "section": "#06160f",
            "hover": "#0f3a30", "title_text": "#04120c",
        },
        "states": {"good": "#6fe2a5", "warn": "#ffb84a", "bad": "#ff7a5e", "info": "#7cc4e8"},
    },
    "magi": {
        "title": "Magi (Evangelion-inspired)", "group": "Film", "after": "mother", "rounding": 4.0,
        # measured in a still of the three computers' display
        "palette": {
            "bg": "#0e0d0a", "bar": "#0a0907", "frame": "#17130d", "text": "#ffa24a", "dim": "#c4703c",
            "accent": "#ff7a30", "accent2": "#5aa548", "border": "#8a4524", "button": "#1f130a", "popup": "#0e0b08", "desktop": "#070705",
            "title": "#e04430", "select": 0.45, "caption": "#120e0a", "caption_text": "#c4703c",
            "highlight": "#e8502f", "highlight_text": "#120200", "lists": "#0e0d0a", "section": "#1a110a",
            "hover": "#4a1c0e", "title_text": "#120200",
        },
        "states": {"good": "#7cc45e", "warn": "#ffd04a", "bad": "#ff6a50", "info": "#8fd0c4"},
    },
    "wopr": {
        "title": "WOPR (WarGames-inspired)", "group": "Film", "after": "magi", "rounding": 0.0,
        # measured in stills: pale lavender letters and frames with a blue glow around them, blue lines, yellow headings,
        # and the green, amber and red of the maps
        "palette": {
            "bg": "#05070f", "bar": "#03050b", "frame": "#090e1e", "text": "#d9d9ed", "dim": "#8da3d6",
            "accent": "#4ad2fe", "accent2": "#ffa040", "border": "#2f66c4", "button": "#0b1430", "popup": "#070b17", "desktop": "#05070f",
            "title": "#0c1736", "select": 0.35, "caption": "#05070f", "caption_text": "#8da3d6",
            "highlight": "#1f5cc0", "highlight_text": "#ffffff", "lists": "#05070f", "section": "#0a1128",
            "hover": "#14295a", "title_text": "#f6eaa8", "heading_text": "#f6eaa8",
        },
        "states": {"good": "#52e981", "warn": "#fadb70", "bad": "#ff5a46", "info": "#4ad2fe"},
    },
    "wopr_light": {
        "title": "WOPR light (WarGames-inspired)", "group": "Film", "after": "wopr", "rounding": 3.0,
        # measured in a photo of a model of the computer: grey sheet metal before a bright wall, lamps in red and yellow. What
        # is not metal has the beige of the computers of those years
        "palette": {
            "bg": "#ddd8cb", "bar": "#d3cdbf", "frame": "#f4f1e8", "text": "#25282a", "dim": "#5a574e",
            "accent": "#4f5c65", "accent2": "#a8271c", "border": "#a09a8b", "button": "#e6e1d5", "popup": "#e9e5da", "desktop": "#dcd6c8",
            "title": "#62686c", "select": 0.35, "caption": "#cbc5b7", "caption_text": "#55524a",
            "highlight": "#5a646b", "highlight_text": "#ffffff", "lists": "#efebe1", "section": "#d3cdbf",
            "hover": "#ece8dd", "title_text": "#f8f5ec",
        },
        "states": {"good": "#2c6e36", "warn": "#7a5200", "bad": "#a8271c", "info": "#2b5c80"},
    },
    "gruvbox": {
        "title": "Gruvbox dark", "group": "Modern", "after": "smalltalk", "rounding": 4.0,
        "palette": {
            "bg": "#282828", "bar": "#1d2021", "frame": "#1d2021", "text": "#ebdbb2", "dim": "#a89984",
            "accent": "#fabd2f", "border": "#504945", "button": "#3c3836", "popup": "#32302f", "desktop": "#1d2021",
            "title": "#3c3836", "select": 0.3, "caption": "#282828", "caption_text": "#a89984",
            "highlight": "#d79921", "highlight_text": "#1d2021", "lists": "#282828", "section": "#3c3836",
            "hover": "#504945", "title_text": "#fbf1c7",
        },
        "states": {"good": "#b8bb26", "warn": "#fabd2f", "bad": "#fb4934", "info": "#83a598"},
    },
    "gruvbox_light": {
        "title": "Gruvbox light", "group": "Modern", "after": "gruvbox", "rounding": 4.0,
        "palette": {
            "bg": "#fbf1c7", "bar": "#f2e5bc", "frame": "#f9f5d7", "text": "#3c3836", "dim": "#665c54",
            "accent": "#af3a03", "border": "#bdae93", "button": "#ebdbb2", "popup": "#f9f5d7", "desktop": "#f2e5bc",
            "title": "#d5c4a1", "select": 0.3, "caption": "#ebdbb2", "caption_text": "#665c54",
            "highlight": "#d79921", "highlight_text": "#1d2021", "lists": "#f9f5d7", "section": "#ebdbb2",
            "hover": "#d5c4a1", "title_text": "#282828",
        },
        "states": {"good": "#79740e", "warn": "#b57614", "bad": "#9d0006", "info": "#076678"},
    },
    # made for reading: every text at least 7 to 1. Yellow, or blue on white, is only where one is: the active
    # window, what is chosen, what has the focus
    # Sven Greb's colours (MIT licence); what is dim is between nord3 and nord4
    "nord": {
        "title": "Nord", "group": "Modern", "after": "gruvbox_light", "rounding": 3.0,
        "palette": {
            "bg": "#2e3440", "bar": "#2e3440", "frame": "#3b4252", "text": "#d8dee9", "dim": "#a7b0c0",
            "accent": "#88c0d0", "border": "#4c566a", "button": "#434c5e", "popup": "#3b4252", "desktop": "#2e3440",
            "title": "#434c5e", "select": 0.3, "caption": "#3b4252", "caption_text": "#a7b0c0",
            "highlight": "#88c0d0", "highlight_text": "#2e3440", "lists": "#2e3440", "section": "#3b4252",
            "hover": "#4c566a", "title_text": "#eceff4",
        },
        "states": {"good": "#a3be8c", "warn": "#ebcb8b", "bad": "#bf616a", "info": "#81a1c1"},
    },
    # Ethan Schoonover's colours (MIT licence). Text is between his tones for emphasis and the next ones, base2 and base02:
    # with less contrast, no colour is left for the names of chosen files
    "solarized": {
        "title": "Solarized dark", "group": "Modern", "after": "nord", "rounding": 3.0,
        "palette": {
            "bg": "#002b36", "bar": "#073642", "frame": "#073642", "text": "#b3bab3", "dim": "#93a1a1",
            "accent": "#2aa198", "border": "#2f525c", "button": "#073642", "popup": "#073642", "desktop": "#002b36",
            "title": "#073642", "select": 0.3, "caption": "#002b36", "caption_text": "#93a1a1",
            "highlight": "#2aa198", "highlight_text": "#002b36", "lists": "#002b36", "section": "#073642",
            "hover": "#124350", "title_text": "#eee8d5",
        },
        "states": {"good": "#859900", "warn": "#b58900", "bad": "#dc322f", "info": "#268bd2"},
    },
    "solarized_light": {
        "title": "Solarized light", "group": "Modern", "after": "solarized", "rounding": 3.0,
        "palette": {
            "bg": "#fdf6e3", "bar": "#eee8d5", "frame": "#fdf6e3", "text": "#385861", "dim": "#586e75",
            "accent": "#2aa198", "border": "#c5c8bd", "button": "#eee8d5", "popup": "#fdf6e3", "desktop": "#eee8d5",
            "title": "#eee8d5", "select": 0.3, "caption": "#fdf6e3", "caption_text": "#586e75",
            "highlight": "#2aa198", "highlight_text": "#002b36", "lists": "#fdf6e3", "section": "#eee8d5",
            "hover": "#dfdccc", "title_text": "#073642",
        },
        "states": {"good": "#859900", "warn": "#b58900", "bad": "#dc322f", "info": "#268bd2"},
    },
    # Catppuccin's colours (MIT licence), with mauve, its usual accent
    "catppuccin": {
        "title": "Catppuccin Mocha", "group": "Modern", "after": "solarized_light", "rounding": 6.0,
        "palette": {
            "bg": "#1e1e2e", "bar": "#181825", "frame": "#181825", "text": "#cdd6f4", "dim": "#a6adc8",
            "accent": "#cba6f7", "border": "#45475a", "button": "#313244", "popup": "#181825", "desktop": "#11111b",
            "title": "#313244", "select": 0.3, "caption": "#181825", "caption_text": "#a6adc8",
            "highlight": "#cba6f7", "highlight_text": "#11111b", "lists": "#1e1e2e", "section": "#313244",
            "hover": "#45475a", "title_text": "#cdd6f4",
        },
        "states": {"good": "#a6e3a1", "warn": "#f9e2af", "bad": "#f38ba8", "info": "#89b4fa"},
    },
    "catppuccin_latte": {
        "title": "Catppuccin Latte", "group": "Modern", "after": "catppuccin", "rounding": 6.0,
        "palette": {
            "bg": "#eff1f5", "bar": "#dce0e8", "frame": "#e6e9ef", "text": "#4c4f69", "dim": "#5c5f77",
            "accent": "#8839ef", "border": "#bcc0cc", "button": "#dce0e8", "popup": "#e6e9ef", "desktop": "#dce0e8",
            "title": "#ccd0da", "select": 0.3, "caption": "#e6e9ef", "caption_text": "#5c5f77",
            "highlight": "#8839ef", "highlight_text": "#eff1f5", "lists": "#eff1f5", "section": "#dce0e8",
            "hover": "#ccd0da", "title_text": "#4c4f69",
        },
        "states": {"good": "#40a02b", "warn": "#df8e1d", "bad": "#d20f39", "info": "#1e66f5"},
    },
    "synthwave": {
        "title": "Synthwave", "group": "Modern", "after": "catppuccin_latte", "rounding": 3.0,
        "palette": {
            "bg": "#1c1033", "bar": "#140a26", "frame": "#251543", "text": "#f3e3ff", "dim": "#ad93cc",
            "accent": "#ff4fae", "accent2": "#2de2e6", "border": "#b43d9a", "button": "#321c56", "popup": "#170c2b", "desktop": "#120822",
            "title": "#43186a", "select": 0.45, "caption": "#1c1033", "caption_text": "#ad93cc",
            "highlight": "#ff4fae", "highlight_text": "#1a0820", "lists": "#1c1033", "section": "#251543",
            "hover": "#47286f", "title_text": "#ffffff",
        },
        "states": {"good": "#4df0a8", "warn": "#ffd319", "bad": "#ff7070", "info": "#2de2e6"},
    },
    "synthwave_sunset": {
        "title": "Synthwave, sunset", "group": "Modern", "after": "synthwave", "rounding": 3.0,
        "palette": {
            "bg": "#2a1026", "bar": "#1d0a1c", "frame": "#371633", "text": "#ffeede", "dim": "#c79ba6",
            "accent": "#ff7a3c", "accent2": "#ffd166", "border": "#c2476a", "button": "#4a1d3f", "popup": "#230d20", "desktop": "#1a0a24",
            "title": "#7a2348", "select": 0.45, "caption": "#2a1026", "caption_text": "#c79ba6",
            "highlight": "#ff7a3c", "highlight_text": "#1d0a10", "lists": "#2a1026", "section": "#371633",
            "hover": "#63284f", "title_text": "#ffffff",
        },
        "states": {"good": "#8fe388", "warn": "#ffd166", "bad": "#ff7b7b", "info": "#6fd0e8"},
    },
    "synthwave_night": {
        "title": "Synthwave, night", "group": "Modern", "after": "synthwave_sunset", "rounding": 3.0,
        "palette": {
            "bg": "#0e1438", "bar": "#090d28", "frame": "#141c4c", "text": "#e6f0ff", "dim": "#8fa0d6",
            "accent": "#35c8ff", "accent2": "#ff4fd8", "border": "#3a62d8", "button": "#1c2866", "popup": "#0b1030", "desktop": "#0c1236",
            "title": "#1c3a9c", "select": 0.45, "caption": "#0e1438", "caption_text": "#8fa0d6",
            "highlight": "#35c8ff", "highlight_text": "#06122a", "lists": "#0e1438", "section": "#141c4c",
            "hover": "#283a8c", "title_text": "#ffffff",
        },
        "states": {"good": "#4df0a8", "warn": "#ffd319", "bad": "#ff7a8a", "info": "#35c8ff"},
    },
    "synthwave_cga": {
        "title": "Synthwave, CGA", "group": "Modern", "after": "synthwave_night", "rounding": 0.0,
        # the four colours of a graphics card of 1981, and the darker three that it had instead
        "palette": {
            "bg": "#000000", "bar": "#000000", "frame": "#000000", "text": "#ffffff", "dim": "#aaaaaa",
            "accent": "#ff55ff", "accent2": "#55ffff", "border": "#55ffff", "button": "#000000", "popup": "#000000", "desktop": "#000000",
            "title": "#000000", "select": 0.45, "caption": "#000000", "caption_text": "#aaaaaa",
            "highlight": "#ff55ff", "highlight_text": "#000000", "lists": "#000000", "section": "#000000",
            "hover": "#aa00aa", "title_text": "#ffffff",
        },
        "states": {"good": "#55ffff", "warn": "#ffffff", "bad": "#ff55ff", "info": "#55ffff"},
    },
    "vaporwave": {
        "title": "Vaporwave", "group": "Modern", "after": "synthwave_cga", "rounding": 0.0,
        "palette": {
            "bg": "#e4d3f2", "bar": "#e4d3f2", "frame": "#fffaff", "text": "#2b1742", "dim": "#6d588a",
            "accent": "#b43c9c", "accent2": "#157f90", "border": "#8a6bb0", "button": "#e4d3f2", "popup": "#e4d3f2", "desktop": "#f3e4fa",
            "title": "#b43c9c", "select": 0.4, "caption": "#8f7fb4", "caption_text": "#ffffff",
            "highlight": "#b43c9c", "highlight_text": "#ffffff", "lists": "#fffaff", "section": "#e4d3f2",
            "hover": "#f0e2fa", "title_text": "#ffffff",
        },
        "states": {"good": "#1f7a4c", "warn": "#8a5a00", "bad": "#c02a5a", "info": "#157f90"},
    },
    "nord_light": {
        "title": "Nord light", "group": "Modern", "after": "nord", "rounding": 3.0,
        # the palette's snow; its frost and aurora are pale, so text has darker ones
        "palette": {
            "bg": "#eceff4",
            "bar": "#e5e9f0",
            "frame": "#ffffff",
            "text": "#2e3440",
            "dim": "#5b6577",
            "accent": "#46689a",
            "border": "#b8c2d3",
            "button": "#dde3ed",
            "popup": "#f4f6f9",
            "desktop": "#e5e9f0",
            "title": "#d8dee9",
            "select": 0.3,
            "caption": "#e5e9f0",
            "caption_text": "#5b6577",
            "highlight": "#4f729e",
            "highlight_text": "#ffffff",
            "lists": "#eceff4",
            "section": "#e5e9f0",
            "hover": "#d8dee9",
            "title_text": "#2e3440",
        },
        "states": {"good": "#4c6b35", "warn": "#8a5a10", "bad": "#a5404b", "info": "#3f6593"},
    },
    "msdos": {
        "title": "MS-DOS-inspired", "group": "Retro", "after": "symantec", "rounding": 0.0,
        # the grey that text had, the white of what stood out, and black
        "palette": {
            "bg": "#000000",
            "bar": "#000000",
            "frame": "#000000",
            "text": "#b4b4b4",
            "dim": "#868686",
            "accent": "#ffffff",
            "accent2": "#aaaaaa",
            "border": "#aaaaaa",
            "button": "#000000",
            "popup": "#000000",
            "desktop": "#000000",
            "title": "#aaaaaa",
            "select": 0.3,
            "caption": "#000000",
            "caption_text": "#aaaaaa",
            "highlight": "#ffffff",
            "highlight_text": "#000000",
            "lists": "#000000",
            "section": "#000000",
            "hover": "#3a3a3a",
            "title_text": "#000000",
        },
        "states": {"good": "#55ff55", "warn": "#ffff55", "bad": "#ff5555", "info": "#55ffff"},
    },
    "ibm5151": {
        "title": "IBM 5151-inspired", "group": "Retro", "after": "ibm3270", "rounding": 0.0,
        # one phosphor, at the two strengths the monochrome adapter had
        "palette": {
            "bg": "#04120a",
            "bar": "#04120a",
            "frame": "#04120a",
            "text": "#2fd163",
            "dim": "#1f9446",
            "accent": "#6dff98",
            "accent2": "#25a84f",
            "border": "#25a84f",
            "button": "#04120a",
            "popup": "#04120a",
            "desktop": "#04120a",
            "title": "#2fd163",
            "select": 0.3,
            "caption": "#04120a",
            "caption_text": "#25a84f",
            "highlight": "#6dff98",
            "highlight_text": "#04120a",
            "lists": "#04120a",
            "section": "#04120a",
            "hover": "#0f3d1f",
            "title_text": "#04120a",
        },
        "states": {"good": "#4dff7c", "warn": "#4dff7c", "bad": "#4dff7c", "info": "#4dff7c"},
    },
    "msx": {
        "title": "MSX-inspired", "group": "Retro", "after": "c64", "rounding": 0.0,
        # of the video chip's fifteen: dark blue, a little darker here so that text is easier to read, cyan and white
        "palette": {
            "bg": "#4243cc",
            "bar": "#4243cc",
            "frame": "#4243cc",
            "text": "#ffffff",
            "dim": "#c9c9f7",
            "accent": "#42ebf5",
            "accent2": "#ffffff",
            "border": "#ffffff",
            "button": "#4243cc",
            "popup": "#4243cc",
            "desktop": "#4243cc",
            "title": "#42ebf5",
            "select": 0.3,
            "caption": "#4243cc",
            "caption_text": "#dcdcfa",
            "highlight": "#42ebf5",
            "highlight_text": "#000000",
            "lists": "#4243cc",
            "section": "#4243cc",
            "hover": "#2c2da2",
            "title_text": "#000000",
        },
        "states": {"good": "#b8f5c4", "warn": "#f0e08c", "bad": "#ffc4c2", "info": "#a8f4fa"},
    },
    "amstrad_cpc": {
        "title": "Amstrad CPC-inspired", "group": "Retro", "after": "msx", "rounding": 0.0,
        # three strengths of red, green and blue; at the start it was bright yellow on blue
        "palette": {
            "bg": "#00007f",
            "bar": "#00007f",
            "frame": "#00007f",
            "text": "#ffff00",
            "dim": "#b4b45a",
            "accent": "#00ffff",
            "accent2": "#ffff00",
            "border": "#ffff00",
            "button": "#00007f",
            "popup": "#00007f",
            "desktop": "#00007f",
            "title": "#ffff00",
            "select": 0.3,
            "caption": "#00007f",
            "caption_text": "#d8d84a",
            "highlight": "#00ffff",
            "highlight_text": "#00007f",
            "lists": "#00007f",
            "section": "#00007f",
            "hover": "#0000ff",
            "title_text": "#00007f",
        },
        "states": {"good": "#00ff00", "warn": "#ff7f00", "bad": "#ff7f7f", "info": "#00ffff"},
    },
    "minitel": {
        "title": "Minitel-inspired", "group": "Retro", "after": "teletext", "rounding": 0.0,
        # teletext's eight colours, as the terminal without colour showed them: eight greys
        "palette": {
            "bg": "#000000",
            "bar": "#000000",
            "frame": "#000000",
            "text": "#ffffff",
            "dim": "#999999",
            "accent": "#cccccc",
            "border": "#808080",
            "button": "#4d4d4d",
            "popup": "#000000",
            "desktop": "#000000",
            "title": "#666666",
            "select": 0.3,
            "caption": "#000000",
            "caption_text": "#cccccc",
            "highlight": "#e6e6e6",
            "highlight_text": "#000000",
            "lists": "#000000",
            "section": "#000000",
            "hover": "#4d4d4d",
            "title_text": "#ffffff",
        },
        "states": {"good": "#b3b3b3", "warn": "#e6e6e6", "bad": "#999999", "info": "#cccccc"},
    },
    "c64_geos": {
        "title": "GEOS-inspired, Commodore 64", "group": "Retro", "after": "c64", "rounding": 0.0,
        # two of the C64's sixteen colours; the darker grey is a little darker here, to be read more easily
        "palette": {
            "bg": "#c0c0c0", "bar": "#c0c0c0", "frame": "#c0c0c0", "text": "#484848", "dim": "#686868",
            "accent": "#484848", "border": "#484848", "button": "#c0c0c0", "popup": "#c0c0c0", "desktop": "#c0c0c0",
            "title": "#c0c0c0", "select": 0.2, "caption": "#c0c0c0", "caption_text": "#4c4c4c",
            "highlight": "#484848", "highlight_text": "#c0c0c0", "lists": "#c0c0c0", "section": "#c0c0c0",
            "hover": "#b0b0b0", "title_text": "#484848",
        },
        "states": {"good": "#1c5a26", "warn": "#6a4400", "bad": "#8c1c14", "info": "#2c2ca8"},
    },
    "apple2_geos": {
        "title": "GEOS-inspired, Apple II", "group": "Retro", "after": "apple2_amber", "rounding": 0.0,
        "palette": {
            "bg": "#ffffff", "bar": "#ffffff", "frame": "#ffffff", "text": "#000000", "dim": "#6e6e6e",
            "accent": "#000000", "border": "#000000", "button": "#ffffff", "popup": "#ffffff", "desktop": "#ffffff",
            "title": "#ffffff", "select": 0.2, "caption": "#ffffff", "caption_text": "#6e6e6e",
            "highlight": "#000000", "highlight_text": "#ffffff", "lists": "#ffffff", "section": "#ffffff",
            "hover": "#e4e4e4", "title_text": "#000000",
        },
        "states": {"good": "#2e6e37", "warn": "#7a5a12", "bad": "#b03930", "info": "#3355aa"},
    },
    # some of EGA's sixteen colours, measured in screenshots of GeoWorks Ensemble 1.2
    "pc_geos": {
        "title": "GEOS-inspired, PC of 1990", "group": "Retro", "after": "apple2_geos", "rounding": 0.0,
        "palette": {
            "bg": "#aaaaaa", "bar": "#aaaaaa", "frame": "#ffffff", "text": "#000000", "dim": "#3c3c3c",
            "accent": "#0000aa", "border": "#555555", "button": "#aaaaaa", "popup": "#aaaaaa", "desktop": "#0000aa",
            "title": "#555555", "select": 0.4, "caption": "#555555", "caption_text": "#c0c0c0",
            "highlight": "#000000", "highlight_text": "#ffffff", "lists": "#ffffff", "section": "#aaaaaa",
            "hover": "#c4c4c4", "title_text": "#ffffff",
        },
        "states": {"good": "#003c00", "warn": "#442c00", "bad": "#7a0000", "info": "#0000aa"},
    },
    # the colours of the Apple II's themes, and nothing in between
    # dark on a lit screen, as it was; the light is a little weaker than that of single letters, as on a real tube
    "apple2_mousedesk": {
        "title": "MouseDesk-inspired", "group": "Retro", "after": "apple2_geos", "rounding": 0.0, "mono": True,
        "palette": {
            "bg": "#3ddc3d", "bar": "#3ddc3d", "frame": "#3ddc3d", "text": "#001400", "dim": "#0b560b",
            "accent": "#001400", "border": "#001400", "button": "#3ddc3d", "popup": "#3ddc3d", "desktop": "#1c701c",
            "title": "#3ddc3d", "select": 0.3, "caption": "#3ddc3d", "caption_text": "#001400",
            "highlight": "#001400", "highlight_text": "#3ddc3d", "lists": "#3ddc3d", "section": "#35c835",
            "hover": "#2fb82f", "title_text": "#001400",
        },
        "states": {"good": "#0a4d0a", "warn": "#4a4000", "bad": "#6e1400", "info": "#0a4a4a"},
    },
    "apple2_mousedesk_amber": {
        "title": "MouseDesk-inspired, amber", "group": "Retro", "after": "apple2_mousedesk", "rounding": 0.0, "mono": True,
        "palette": {
            "bg": "#f2a516", "bar": "#f2a516", "frame": "#f2a516", "text": "#1c0f00", "dim": "#694200",
            "accent": "#1c0f00", "border": "#1c0f00", "button": "#f2a516", "popup": "#f2a516", "desktop": "#7a5208",
            "title": "#f2a516", "select": 0.3, "caption": "#f2a516", "caption_text": "#1c0f00",
            "highlight": "#1c0f00", "highlight_text": "#f2a516", "lists": "#f2a516", "section": "#e09812",
            "hover": "#cc8a10", "title_text": "#1c0f00",
        },
        "states": {"good": "#3a4a00", "warn": "#6a3000", "bad": "#7a0000", "info": "#2f3f4a"},
    },
    "apple2_mousedesk_inv": {
        "title": "MouseDesk-inspired, inverted", "group": "Retro", "after": "apple2_mousedesk_amber", "rounding": 0.0, "mono": True,
        "palette": {
            "bg": "#000000", "bar": "#000000", "frame": "#000000", "text": "#33ff33", "dim": "#1e9a1e",
            "accent": "#33ff33", "border": "#33ff33", "button": "#000000", "popup": "#000000", "desktop": "#062306",
            "title": "#000000", "select": 0.3, "caption": "#000000", "caption_text": "#33ff33",
            "highlight": "#33ff33", "highlight_text": "#000000", "lists": "#000000", "section": "#041404",
            "hover": "#0c3f0c", "title_text": "#33ff33",
        },
        "states": {"good": "#15a315", "warn": "#c2c80f", "bad": "#ffb000", "info": "#67c367"},
    },
    "apple2_mousedesk_amber_inv": {
        "title": "MouseDesk-inspired, amber, inverted", "group": "Retro", "after": "apple2_mousedesk_inv", "rounding": 0.0, "mono": True,
        "palette": {
            "bg": "#000000", "bar": "#000000", "frame": "#000000", "text": "#ffb000", "dim": "#a06e00",
            "accent": "#ffb000", "border": "#ffb000", "button": "#000000", "popup": "#000000", "desktop": "#231800",
            "title": "#000000", "select": 0.3, "caption": "#000000", "caption_text": "#ffb000",
            "highlight": "#ffb000", "highlight_text": "#000000", "lists": "#000000", "section": "#140d00",
            "hover": "#402c00", "title_text": "#ffb000",
        },
        "states": {"good": "#c27c00", "warn": "#70e724", "bad": "#33ff33", "info": "#d7aa59"},
    },
    "epaper": {
        "title": "Electronic paper", "group": "Modern", "after": "synthwave", "rounding": 2.0,
        # greys as on a reader for books; only errors and the like have a little colour
        "palette": {
            "bg": "#f0efe9", "bar": "#f0efe9", "frame": "#f8f7f2", "text": "#1e1e1c", "dim": "#5a5a56",
            "accent": "#1e1e1c", "border": "#a3a29b", "button": "#e6e5de", "popup": "#f8f7f2", "desktop": "#e6e5de",
            "title": "#f0efe9", "select": 0.2, "caption": "#f0efe9", "caption_text": "#6e6d67",
            "highlight": "#2c2c2a", "highlight_text": "#f8f7f2", "lists": "#f0efe9", "section": "#e6e5de",
            "hover": "#d9d8d0", "title_text": "#1e1e1c",
        },
        "states": {"good": "#35583a", "warn": "#6b5118", "bad": "#7c2f2a", "info": "#2f4f6e"},
    },
    "veranda": {
        # its own colours: paper, ink, chrome, mist, and the blue of what is chosen
        "title": "Veranda-inspired", "group": "Retro", "after": "pc_geos", "rounding": 3.0,
        "palette": {
            "bg": "#eeeeff", "bar": "#ddddee", "frame": "#ffffff", "text": "#222233", "dim": "#5f5f78",
            "accent": "#3366aa", "border": "#222233", "button": "#ffffff", "popup": "#ffffff", "desktop": "#77aa88",
            "title": "#eeeeff", "select": 0.4, "caption": "#eeeeff", "caption_text": "#5f5f78",
            "highlight": "#aaccee", "highlight_text": "#222233", "lists": "#ffffff", "section": "#ddddee",
            "hover": "#d3e2f6", "title_text": "#222233",
        },
        "states": {"good": "#1f6b35", "warn": "#7a4d00", "bad": "#b02a2a", "info": "#2a5590"},
    },
    "veranda_dark": {
        "title": "Veranda dark-inspired", "group": "Retro", "after": "veranda", "rounding": 3.0,
        "palette": {
            "bg": "#222233", "bar": "#222233", "frame": "#333344", "text": "#eeeeff", "dim": "#a3a3bb",
            "accent": "#88bbee", "border": "#eeeeff", "button": "#333344", "popup": "#333344", "desktop": "#334433",
            "title": "#222233", "select": 0.4, "caption": "#222233", "caption_text": "#a3a3bb",
            "highlight": "#335577", "highlight_text": "#eeeeff", "lists": "#333344", "section": "#2b2b3c",
            "hover": "#3c4a66", "title_text": "#eeeeff",
        },
        "states": {"good": "#88dd99", "warn": "#ffdd55", "bad": "#ff8877", "info": "#66ccee"},
    },
    "high_contrast": {
        "title": "High contrast", "group": "Modern", "after": "gruvbox_light", "rounding": 3.0,
        "palette": {
            "bg": "#000000", "bar": "#000000", "frame": "#000000", "text": "#ffffff", "dim": "#a8a8a8",
            "accent": "#ffd700", "border": "#ffffff", "button": "#000000", "popup": "#000000", "desktop": "#000000",
            "title": "#ffd700", "select": 0.4, "caption": "#000000", "caption_text": "#ffffff",
            "highlight": "#ffd700", "highlight_text": "#000000", "lists": "#000000", "section": "#000000",
            "hover": "#383838", "title_text": "#000000",
        },
        "states": {"good": "#5ff58a", "warn": "#ffd700", "bad": "#ff9a91", "info": "#8ac6ff"},
    },
    "high_contrast_light": {
        "title": "High contrast, light", "group": "Modern", "after": "high_contrast", "rounding": 3.0,
        "palette": {
            "bg": "#ffffff", "bar": "#ffffff", "frame": "#ffffff", "text": "#000000", "dim": "#545454",
            "accent": "#0033a0", "border": "#000000", "button": "#ffffff", "popup": "#ffffff", "desktop": "#0b1f4a",
            "title": "#0033a0", "select": 0.25, "caption": "#ffffff", "caption_text": "#000000",
            "highlight": "#0033a0", "highlight_text": "#ffffff", "lists": "#ffffff", "section": "#ffffff",
            "hover": "#dbe6ff", "title_text": "#ffffff",
        },
        "states": {"good": "#005a1e", "warn": "#6b4600", "bad": "#a00000", "info": "#0033a0"},
    },
}  # fmt: skip


def shades(p: dict) -> dict[str, str]:
    """All that ``theme.py`` may ask for, from the colours of a palette with dark text or light."""
    ink, back = p["text"], p["bg"]
    a, border, section, hover = (p[k] for k in ("accent", "border", "section", "hover"))
    lit = mix(ink, a, 0.6)
    return {
        "text": ink, "text_disabled": p["dim"], "window_bg": back, "child_bg": back + "00", "popup_bg": p["popup"],
        "border": border, "border_shadow": BLACK + "00", "frame_bg": p["frame"],
        "frame_bg_hovered": mix(p["frame"], hover, 0.5), "frame_bg_active": mix(p["frame"], back, 0.15),
        "title_bg": p["caption"], "title_bg_active": p["title"], "title_bg_collapsed": p["caption"],
        "menu_bar_bg": p["bar"], "scrollbar_bg": back, "scrollbar_grab": mix(ink, back, 0.75),
        "scrollbar_grab_hovered": mix(ink, back, 0.6), "scrollbar_grab_active": mix(ink, a, 0.65),
        "check_mark": mix(ink, a, 0.65), "checkbox_selected_bg": mix(p["frame"], a, 0.3),
        "slider_grab": mix(ink, a, 0.85), "slider_grab_active": mix(ink, a, 0.65), "button": p["button"],
        "button_hovered": hover, "button_active": mix(ink, back, 0.85), "header": section, "header_hovered": hover,
        "header_active": mix(p["frame"], section, 0.7), "separator": border, "separator_hovered": mix(a, border, 0.4),
        "separator_active": a, "resize_grip": a + "33", "resize_grip_hovered": a + "99", "resize_grip_active": a + "e6",
        "input_text_cursor": ink, "tab": section, "tab_hovered": hover, "tab_selected": back,
        "tab_selected_overline": a, "tab_dimmed": section, "tab_dimmed_selected": back,
        "tab_dimmed_selected_overline": mix(a, border, 0.5), "docking_preview": a + "73",
        "docking_empty_bg": p["desktop"], "plot_lines": mix(ink, a, 0.5), "plot_lines_hovered": lit,
        "plot_histogram": mix(ink, a, 0.85), "plot_histogram_hovered": lit, "table_header_bg": back,
        "table_border_strong": border, "table_border_light": mix(back, border, 0.55), "table_row_bg": back + "00",
        "table_row_bg_alt": ink + "0b", "text_link": mix(ink, a, 0.7), "text_selected_bg": a + "66", "tree_lines": border,
        "drag_drop_target": lit, "drag_drop_target_bg": lit + "26", "unsaved_marker": lit, "nav_cursor": a,
        "nav_windowing_highlight": "#ffffffb2", "nav_windowing_dim_bg": "#cccccc33", "modal_window_dim_bg": "#00000073",
    }  # fmt: skip


def entry(name: str, about: dict, font: dict) -> dict:
    p = about["palette"]
    h, towards = p["highlight"], p["highlight_text"]
    return {
        "id": name, "title": about["title"], "group": about["group"], "dark": is_dark(p["bg"]), "mono": about.get("mono", False),
        "rounding": about["rounding"], "frame_border": 1.0, "window_border": 1.0, "font": font, "palette": p,
        "colours": shades(p),
        "roles": {
            "caption_text": p["caption_text"], "highlight": h, "highlight_hovered": mix(h, WHITE, 0.12),
            "highlight_active": mix(h, WHITE, 0.22), "highlight_text": towards, "highlight_dim": mix(h, p["lists"], 0.6),
            "heading": p["bg"], "heading_hovered": p["hover"], "heading_active": mix(p["frame"], p["section"], 0.7),
            "heading_text": p.get("heading_text", p["text"]), "list_bg": p["lists"],
        },
        "states": about["states"],
    }  # fmt: skip


def main() -> None:
    raw = FILE.read_text()
    known = json.loads(raw)
    if json.dumps(known, indent=1, ensure_ascii=False) + "\n" != raw:
        raise SystemExit(f"{FILE} is written in another way")
    like = next(t for t in known if t["id"] == "win95")
    for name, about in PALETTES.items():
        if any(t["id"] == name for t in known):
            continue
        new = entry(name, about, like["font"])
        for part in (None, "colours", "roles", "states"):
            one, other = (new, like) if part is None else (new[part], like[part])
            assert set(one) == set(other), (name, part, set(one) ^ set(other))
        known.insert([t["id"] for t in known].index(about["after"]) + 1, new)
        print(f"added {name}")
    FILE.write_text(json.dumps(known, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
