# Sources of the fonts

`tools/build_fonts.py` makes the bundled fonts from these; nothing else is needed.

| File | Original | What was done to it | Licence |
|---|---|---|---|
| `W95FA-Pixel.ttf` | [W95FA](https://fontsarena.com/w95fa-by-alina-sava/) by Alina Sava | redrawn | [OFL 1.1](LICENSE-OFL-1.1.txt) |
| `W95FA-Bold-Pixel.ttf` | the same | redrawn, made bold | [OFL 1.1](LICENSE-OFL-1.1.txt) |
| `Workbench-Pixel.ttf` | [Workbench](https://github.com/jenskutilek/homecomputer-fonts) by Jens Kutilek | redrawn | [OFL 1.1](LICENSE-OFL-1.1.txt) |
| `Sixtyfour-Pixel.ttf` | [Sixtyfour](https://github.com/jenskutilek/homecomputer-fonts) by Jens Kutilek | redrawn | [OFL 1.1](LICENSE-OFL-1.1.txt) |
| `Zeddy.ttf` | [Zeddy](https://github.com/KILOZED/zeddy-font) by Code Surfer LLC, commit `ca379c4` | nothing | [OFL 1.1](LICENSE-OFL-1.1.txt) |
| `Antonio-Medium.ttf` | [Antonio](https://github.com/googlefonts/antonioFont) by Vernon Adams | subset | [OFL 1.1](LICENSE-OFL-1.1.txt) |
| `VT323-Regular.ttf` | [VT323](https://github.com/google/fonts/tree/main/ofl/vt323) by Peter Hull | subset | [OFL 1.1](LICENSE-OFL-1.1.txt) |
| `Selawik.ttf` | [Selawik 1.01](https://github.com/microsoft/Selawik) by Microsoft | nothing: a changed copy may not use its name | [OFL 1.1](LICENSE-OFL-1.1.txt) |
| `Selawik-Bold.ttf` | the same, `selawkb.ttf` | the same | the same |
| `PxPlus_IBM_VGA_9x16.ttf` | [The Ultimate Oldschool PC Font Pack](https://int10h.org/oldschool-pc-fonts/) 2.2 by VileR | nothing | [CC BY-SA 4.0](LICENSE-CC-BY-SA-4.0.txt) |
| `PxPlus_IBM_CGA.ttf`, `PxPlus_IBM_VGA_8x16.ttf`, `PxPlus_IBM_EGA_8x14.ttf` | the same | the same | the same |
| `cbios-8.hex` | the 256 characters in `cbios_main_msx1_eu.rom` of [C-BIOS](http://cbios.sourceforge.net/) 0.29a | written as Unscii's format, with the codes of Unicode; `’` and `”` upright, 16 capitals with accents added | [BSD 2-clause](LICENSE-C-BIOS.txt) |
| `Atarist-Pixel.ttf` | [Atarist](https://github.com/ntwk/atarist-font), copyright 2015 ntwk | redrawn | [BSD 3-clause](LICENSE-Atarist.txt) |
| `Go-Regular.ttf` | [Go](https://go.dev/blog/go-fonts) by Bigelow & Holmes | subset, with Cyrillic | [BSD 3-clause](LICENSE-Go-fonts.txt) |
| `ChicagoFLF-Pixel.ttf` | [ChicagoFLF](https://fontlibrary.org/en/font/chicagoflf) by Robin Casady | redrawn | [public domain](LICENSE-ChicagoFLF.txt) |
| `ZXSpectrum.ttf` | [ZX Spectrum](https://github.com/jfsebastian/zx-spectrum-unicode-font) by Jorge Ferrer, commit `67e9c4d` | nothing | [public domain](LICENSE-Unlicense.txt) |
| `unscii-8.hex`, `unscii-16.hex` | [Unscii](https://github.com/viznut/unscii) by viznut, commit `257b4df` | nothing | [public domain](README-Unscii.md) |
| `PixelOperator*.ttf` | [Pixel Operator](https://fontlibrary.org/en/font/pixel-operator) 2018.10.04-1 by Jayvee Enaguas | nothing | [public domain (CC0)](LICENSE-CC0-PixelOperator.txt) |
| `Universi.fnt`, `Berkeley.fnt`, `Bison.fnt` | University, Berkeley and Bison by Berkeley Softworks, GeoWorks and Breadbox, `FontData` of [PC/GEOS](https://github.com/bluewaysw/pcgeos) at commit 83f288f | nothing | [Apache 2.0](LICENSE-Apache-2.0.txt) |
| `helvR12.bdf`, `helvB12.bdf` | [font-adobe-75dpi](https://gitlab.freedesktop.org/xorg/font/adobe-75dpi) 1.0.4 by Adobe and Digital Equipment, from X.org | nothing | [their own](LICENSE-Adobe-screen-fonts.txt), like MIT |
| `helvO12.bdf`, `helvBO12.bdf` | the same, slanted | nothing | the same |
| `Scr15.bdf`, `ScrB14.bdf` | Screen by Silicon Graphics, from [sgi-fonts](https://build.opensuse.org/package/show/openSUSE:Factory/sgi-bitmap-fonts) of its ProPack for Linux | nothing | [MIT](LICENSE-SGI-screen-fonts.txt) |
| `gate-sans.txt`, `gate-mono.txt` | the letters of [Veranda](https://github.com/veranda-x16/veranda) 1.1.1 by Marcin Spoczynski, `tools/mkfont.py` and `tools/latin10.py` at commit d658bdf | written down as text, `¦` added | [MIT](LICENSE-Veranda.txt) |
| `VduFontL1.txt` | RISC OS's system font, `s/vdu/vdufontl1` of its [Kernel](https://gitlab.riscosopen.org/RiscOS/Sources/Kernel) at commit 9769c7a, by Acorn | the name of the file | [Apache 2.0](LICENSE-Apache-2.0.txt) |
| `WineSystem.ttf` | System by Huw D M Davies and Dmitry Timoshkov, `fonts/system.ttf` of [Wine](https://github.com/wine-mirror/wine/tree/master/fonts) at commit ecc050b; its source is `system.sfd` there | the name of the file | [LGPL 2.1](LICENSE-LGPL-2.1.txt) or later |
| `KellySlab-Regular.ttf` | [Kelly Slab](https://github.com/google/fonts/tree/3b3849b44a947a1e30359f254abd983e3cdc6a10/ofl/kellyslab) by Denis Masharov | none | [OFL 1.1](LICENSE-OFL-1.1.txt) |
| `wpsu-15.bdf`, `wpsub-15.bdf` | [Workplace Sans](https://altsan.org/creative/fonts/workplace/) 1.04 by Alexander Taylor, from `wpsu_src_104.zip` | nothing | [OFL 1.1](LICENSE-OFL-1.1.txt) |
| `3270-Regular.ttf` | [3270font](https://github.com/rbanffy/3270font) 3.0.1 by Ricardo Banffy and others | subset, still hinted | [BSD 3-clause and others](LICENSE-IBM-3270.txt), [OFL 1.1](LICENSE-OFL-1.1.txt) |
| `unscii-more.txt` | our own drawing of letters that Unscii lacks | – | [MIT](../../LICENSE) |
| `apple2.txt` | our own drawing of the Apple IIe's characters, with accents | – | [MIT](../../LICENSE) |
| `bedstead.otf` | [Bedstead](https://bjh21.me.uk/bedstead/) 3.261 by Ben Harris | nothing | [public domain (CC0)](../../src/default_themes/data/bedstead/LICENSE.txt) |

*Redrawn*: every pixel became a square of its own, for the same characters as in a *subset*:
Latin, Greek, punctuation, arrows, maths and boxes. Subsets also lost their hinting.

Do not take Unscii's `unscii-16-full`: that one contains parts of Unifont, which is under the GPL.
