<h1 align="center">Themes for retheme</h1>

<p align="center">
  <b>75 looks for KDE Plasma 6: old systems, films, and modern palettes.</b>
</p>

<p align="center">
  <img alt="One desktop cut into eight slices, each in a different theme" src="docs/images/banner.png">
</p>

<p align="center">
  <b><a href="https://marcojez.github.io/retheme-website/">Try them in your browser</a></b>
</p>

These are the default themes of [retheme](https://github.com/marcojez/retheme), which installs and switches
them:

```sh
retheme install --all        # all of them, 190 MB
retheme install macintosh    # or just one
retheme macintosh            # switch to it
retheme undo                 # and back
```

Each brings all it needs: colours, widgets, title bars, panels, wallpaper, icons and fonts, and matching
colours for Konsole, Kate and VS Code. Only the Kvantum widget style has to come from your system's packages.

> [!IMPORTANT]
> **The themes are tributes, not replicas.** They borrow colours, lettering and mood from old systems and
> films. An AI wrote the code that draws them, from a human's wishes and complaints. They come as they are,
> without any promises.

<table>
  <tr>
    <td align="center" width="33%"><img alt="Starship console" src="src/default_themes/data/previews/lcars.png"><br><code>lcars</code></td>
    <td align="center" width="33%"><img alt="Workbench 1.3-inspired" src="src/default_themes/data/previews/amiga.png"><br><code>amiga</code></td>
    <td align="center" width="33%"><img alt="Windows XP-inspired" src="src/default_themes/data/previews/winxp.png"><br><code>winxp</code></td>
  </tr>
  <tr>
    <td align="center" width="33%"><img alt="Grid" src="src/default_themes/data/previews/grid.png"><br><code>grid</code></td>
    <td align="center" width="33%"><img alt="System 7-inspired" src="src/default_themes/data/previews/macintosh.png"><br><code>macintosh</code></td>
    <td align="center" width="33%"><img alt="Commodore 64-inspired" src="src/default_themes/data/previews/c64.png"><br><code>c64</code></td>
  </tr>
</table>

**[See all 75 in the gallery →](docs/gallery.md)**, or [pick one to try in your browser](https://marcojez.github.io/retheme-website/themes.html)

| Inspired by | Themes |
|---|---|
| Films and series | `grid` `digital_rain` `lcars` `mother` `magi` `wopr` `wopr_light` |
| Modern | `gruvbox` `gruvbox_light` `nord` `nord_light` `solarized` `solarized_light` `catppuccin` `catppuccin_latte` `epaper` `high_contrast` `high_contrast_light` |
| Synthwave | `synthwave` `synthwave_sunset` `synthwave_night` `synthwave_cga` `vaporwave` |
| Retro systems with a graphical desktop | Macintosh, Apple II, Amiga and Atari ST: `macintosh` `macos9` `apple2_mousedesk` `apple2_mousedesk_amber` `apple2_mousedesk_inv` `apple2_mousedesk_amber_inv` `amiga` `atari_st`<br>GEOS: `c64_geos` `apple2_geos` `pc_geos`<br>Windows, OS/2 and BeOS: `win31` `win95` `winxp` `winvista` `win7` `os2_warp` `beos`<br>Workstations: `xerox_star` `smalltalk` `nextstep` `riscos`<br>IRIX: `irix` `irix_lavender` `irix_teal` `irix_green` `irix_plum`<br>CDE: `cde_solaris` `cde_broica` `cde_savannah` `cde_desert` `cde_orchid` `cde_grass`<br>New computers of the old kind: `veranda` `veranda_dark` |
| Retro systems with text only | Home computers: `c64` `zx81` `zx_spectrum` `msx` `amstrad_cpc` `apple2` `apple2_amber`<br>DOS and its programs: `msdos` `ibm5151` `dosshell` `norton` `symantec` `turbo_pascal`<br>Terminals and television: `amber` `ibm3270` `teletext` `minitel` |

## What is here

- **The themes, ready to install**, are the files of each
  [release](https://github.com/marcojez/retheme-default-themes/releases). `index.json` lists them with their
  versions and checksums. [How packs work](https://github.com/marcojez/retheme/blob/main/docs/packs.md)
- **The programs that draw them**: every picture, colour and setting is made from a palette and a short
  recipe. [How they are drawn](docs/drawing.md), [adding a theme](docs/themes.md), [the fonts](docs/fonts.md)
- **How changes and releases are made**: [CONTRIBUTING.md](CONTRIBUTING.md); what changed:
  [CHANGELOG.md](CHANGELOG.md)

GitHub makes the packs from this repository, and the same sources always make the same files.

## Licences and sharing

**The themes, their wallpapers and the code are [MIT](LICENSE):** use, change, share or sell them, as long as
you keep the licence notice. **Fonts, icons and pointers belong to their authors** and keep their own
licences:

| What | In | Licence | Share | Change | Sell |
|---|---|---|:---:|:---:|:---:|
| Fonts W95FA, Topaz, C64, ZX81, Antonio, VT323, Sans | most themes | OFL 1.1 ([1](src/default_themes/data/fonts/LICENSE-OFL-1.1.txt), [2](src/default_themes/data/sans/LICENSE.txt)) | ✅ | ✅ under the same licence | only together with software |
| Font Iosevka | `grid` `digital_rain` `lcars` `win7` `winvista` `gruvbox` `gruvbox_light` `nord` `nord_light` `solarized` `solarized_light` `catppuccin` `catppuccin_latte` `synthwave` `synthwave_sunset` `synthwave_night` `magi` | [OFL 1.1](src/default_themes/data/iosevka/LICENSE.txt) | ✅ | ✅ under the same licence | only together with software |
| Font VGA | Windows themes, `macintosh` `macos9` `os2_warp` and `vaporwave` | [CC BY-SA 4.0](src/default_themes/data/fonts/LICENSE-CC-BY-SA-4.0.txt) | ✅ | ✅ under the same licence | ✅ |
| Fonts CGA, VGA Tall and MDA Tall, from [The Ultimate Oldschool PC Font Pack](https://int10h.org/oldschool-pc-fonts/) | `amstrad_cpc`; `msdos` `dosshell` `norton` `symantec` `turbo_pascal` `synthwave_cga`; `ibm5151` | CC BY-SA 4.0 ([1](src/default_themes/data/cga/LICENSE.txt), [2](src/default_themes/data/tall/LICENSE.txt)) | ✅ | ✅ under the same licence | ✅ |
| Font MSX, from [C-BIOS](http://cbios.sourceforge.net/) | `msx` | [BSD 2-clause](src/default_themes/data/msx/LICENSE.txt) | ✅ | ✅ | ✅ |
| Fonts Atari, Go | `atari_st`, CDE | BSD 3-clause ([1](src/default_themes/data/fonts/LICENSE-Atarist.txt), [2](src/default_themes/data/fonts/LICENSE-Go-fonts.txt)) | ✅ | ✅ | ✅ |
| Fonts Spectrum, Chicago | `zx_spectrum`, `macintosh` `macos9` | public domain ([1](src/default_themes/data/fonts/LICENSE-Unlicense.txt), [2](src/default_themes/data/fonts/LICENSE-ChicagoFLF.txt)) | ✅ | ✅ | ✅ |
| Font Apple, drawn for retheme | `apple2` `apple2_amber` `apple2_geos` `apple2_mousedesk` `apple2_mousedesk_amber` `apple2_mousedesk_inv` `apple2_mousedesk_amber_inv` `zx81` | [MIT](src/default_themes/data/apple/LICENSE.txt) | ✅ | ✅ | ✅ |
| Font Beam, drawn for retheme | `wopr` `wopr_light` | [MIT](src/default_themes/data/beam/LICENSE.txt) | ✅ | ✅ | ✅ |
| Font 3270, from [3270font](https://github.com/rbanffy/3270font) | `ibm3270` | [BSD 3-clause and OFL 1.1](src/default_themes/data/ibm3270/LICENSE.txt) | ✅ | ✅ | ✅ |
| Font [Bedstead](https://bjh21.me.uk/bedstead/) | `teletext` `minitel` | [public domain (CC0)](src/default_themes/data/bedstead/LICENSE.txt) | ✅ | ✅ | ✅ |
| Fonts [IBM Plex](https://github.com/IBM/plex) Sans, Sans Condensed, Serif and Mono | `gruvbox` `gruvbox_light` `nord` `nord_light` `solarized` `solarized_light` `catppuccin` `catppuccin_latte` `synthwave` `synthwave_sunset` `synthwave_night`, Serif and Mono: `epaper` | OFL 1.1, in the pack | ✅ | ✅ under another name | only together with software |
| Fonts [Atkinson Hyperlegible](https://github.com/googlefonts/atkinson-hyperlegible-next) Next and Mono | `high_contrast` `high_contrast_light` | OFL 1.1, in the pack | ✅ | ✅ under the same licence | only together with software |
| Font Operator, from [Pixel Operator](https://fontlibrary.org/en/font/pixel-operator) | `xerox_star` | [public domain (CC0)](src/default_themes/data/operator/LICENSE.txt) | ✅ | ✅ | ✅ |
| Fonts Campus, Bay and Prairie, from [PC/GEOS](https://github.com/bluewaysw/pcgeos) | `c64_geos` `apple2_geos` `pc_geos` | [Apache 2.0](src/default_themes/data/campus/LICENSE.txt), by Berkeley Softworks, GeoWorks and Breadbox | ✅ | ✅ saying what was changed | ✅ |
| Fonts Gate, icons and the drawings behind the wallpapers, from [Veranda](https://github.com/veranda-x16/veranda) | `veranda` `veranda_dark` | [MIT](src/default_themes/data/gate/LICENSE.txt), by Marcin Spoczynski | ✅ | ✅ | ✅ |
| Font Swiss, also slanted | `nextstep` `smalltalk`, IRIX | [Adobe's and DEC's own](src/default_themes/data/swiss/LICENSE.txt), like MIT | ✅ | ✅ | ✅ |
| Font Screen, by [SGI](https://build.opensuse.org/package/show/openSUSE:Factory/sgi-bitmap-fonts) | IRIX | [MIT](src/default_themes/data/screen/LICENSE.txt) | ✅ | ✅ | ✅ |
| Font Vdu, from [RISC OS](https://gitlab.riscosopen.org/RiscOS/Sources/Kernel) | `riscos` | [Apache 2.0](src/default_themes/data/vdu/LICENSE.txt), by Acorn | ✅ | ✅ saying what was changed | ✅ |
| Font System, from [Wine](https://github.com/wine-mirror/wine/tree/master/fonts) | `win31` | [LGPL 2.1 or later](src/default_themes/data/system/LICENSE.txt) | ✅ | ✅ under the same licence | ✅ |
| Font Wide Slab, from [Kelly Slab](https://github.com/google/fonts/tree/main/ofl/kellyslab) | `mother` | [OFL 1.1](src/default_themes/data/slab/LICENSE.txt) | ✅ | ✅ under the same licence and another name | only together with software |
| Fonts [Kode Mono](https://github.com/isaozler/kode-mono) and [Archivo Narrow](https://github.com/Omnibus-Type/ArchivoNarrow) | `mother`; `magi` | OFL 1.1, in the pack | ✅ | ✅ under the same licence | only together with software |
| Font Merlin, made from [Workplace Sans](https://altsan.org/creative/fonts/workplace/) | `os2_warp` | [OFL 1.1](src/default_themes/data/merlin/LICENSE.txt) | ✅ | ✅ under another name | only together with software |
| Fonts [DejaVu](https://dejavu-fonts.github.io) | `beos` `winxp` `macos9` `nextstep` `smalltalk`, CDE | its own free licence, in the pack | ✅ | ✅ under another name | only together with software |
| Wallpapers of the war room, [made with AI](src/default_themes/data/wallpapers/README.md) | `wopr` `wopr_light` | [MIT](LICENSE) | ✅ | ✅ | ✅ |
| The outlines of the world, from [Natural Earth](https://www.naturalearthdata.com) | `wopr` | public domain | ✅ | ✅ | ✅ |
| Icons drawn for retheme | most themes; in `win95` `vaporwave` `winxp` `winvista` `win7` `atari_st` and CDE only some | [MIT](LICENSE) | ✅ | ✅ | ✅ |
| Icons of [File Manager](https://github.com/microsoft/winfile) | `win31` | MIT, by Microsoft | ✅ | ✅ | ✅ |
| Icons of [PC/GEOS](https://github.com/bluewaysw/pcgeos) | `pc_geos` | Apache 2.0, by GeoWorks and Breadbox; without the logos | ✅ | ✅ saying what was changed | ✅ |
| Icons of [EmuTOS](https://emutos.sourceforge.io) | `atari_st` | GPL 2 or later | ✅ | ✅ under the same licence | ✅ |
| Icons of [Haiku](https://github.com/haiku/haiku/tree/master/data/artwork) | `beos` | MIT, without those with its trademarks | ✅ | ✅ | ✅ |
| Icons of [CDE](https://sourceforge.net/projects/cdesktopenv/) | CDE | CC BY-SA 3.0, by The Open Group | ✅ | ✅ under the same licence | ✅ |
| Icons of [NsCDE](https://github.com/NsCDE/NsCDE) | CDE | GPL 3 | ✅ | ✅ under the same licence | ✅ |
| **Icons of [Chicago95](https://github.com/grassmunk/Chicago95)** | `win95` `vaporwave` | GPL 3 / MIT, as that project states; it does not say where the pictures come from | see left | see left | see left |
| Line icons of [Breeze](https://invent.kde.org/frameworks/breeze-icons), as pixels | all with pixel icons | LGPL 3 | ✅ | ✅ under the same licence | ✅ |
| Icons of [Oxygen](https://github.com/KDE/oxygen-icons) | `winxp` `winvista` `win7` `nextstep` | LGPL 3 | ✅ | ✅ under the same licence | ✅ |
| Pointer [KDE Classic](https://github.com/KDE/oxygen/tree/master/cursors) | Windows themes | LGPL 3 | ✅ | ✅ under the same licence | ✅ |

In practice:

- **Passing a pack on for free?** Go ahead. Just leave the licence and credit files in it.
- **Taking a single font?** Take its licence and [credits](src/default_themes/data/fonts/README.md) along.

This is a summary; the licence texts are what counts.

**Not affiliated.** This project has no connection with, or endorsement from, the companies, films or
series that inspired the themes. Their names are trademarks of their owners and are only used to say
what a theme is a nod to.
