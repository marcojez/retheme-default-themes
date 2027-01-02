# Fonts

`tools/build_fonts.py` makes the bundled fonts from those in `tools/fonts`. Who
made them and their licences are in the [list next to the files](../src/default_themes/data/fonts/README.md).
All are changed, and renamed "Retheme …" so that they never stand in for a complete font
of the same name: pixel fonts get missing characters from a second font, and their rows of
rectangles become outlines that hinting leaves alone.

The fonts of the home computers with 8x8 characters (Commodore 64, ZX Spectrum, ZX81) come twice:
as they were, for title bars and terminals, and at half the width, for menus. The ZX81 had no
small letters, so in its font they look like capitals; its theme's terminal therefore uses
the Apple II's.

Iosevka and [Swiss](../src/default_themes/data/swiss/README.md) (`nextstep`, `smalltalk` and `irix`: X.org's
screen fonts of Helvetica), their [slanted ones](../src/default_themes/data/slanted/README.md) (`irix`: menus and titles),
[Screen](../src/default_themes/data/screen/README.md) (`irix`: its own terminal font, from SGI's ProPack for Linux),
[Vdu](../src/default_themes/data/vdu/README.md) (`riscos`: its system font, from its own source),
[System](../src/default_themes/data/system/README.md) (`win31`: titles and menus, from Wine),
[Wide Slab](../src/default_themes/data/slab/README.md) (`mother`: Kelly Slab, made wider as the film did with another font),
[Merlin](../src/default_themes/data/merlin/README.md) (`os2_warp`: Workplace Sans, drawn after WarpSans by Alexander Taylor),
[Operator](../src/default_themes/data/operator/README.md) (`xerox_star`: thin letters on 16 pixels),
[Campus](../src/default_themes/data/campus/README.md), its [Quad](../src/default_themes/data/quad/README.md) and [Slim](../src/default_themes/data/slim/README.md) shapes,
[Bay](../src/default_themes/data/bay/README.md) and [Prairie](../src/default_themes/data/prairie/README.md) (the themes after GEOS: its own letters, from the source of PC/GEOS),
[CGA](../src/default_themes/data/cga/README.md) (`amstrad_cpc`: IBM's letters are nearly the same as Amstrad's, whose fonts by others name no licence),
[VGA Tall and MDA Tall](../src/default_themes/data/tall/README.md) (DOS programs, `msdos`, `synthwave_cga`; `ibm5151`: text modes, as high as on their screens), [MSX](../src/default_themes/data/msx/README.md) (`msx`: from C-BIOS, a free BIOS for it) and
[Gate Sans and Gate Mono](../src/default_themes/data/gate/README.md) (`veranda`, `veranda_dark`: Veranda's letters, as text in `tools/fonts/gate-sans.txt` and `gate-mono.txt`),
[Apple](../src/default_themes/data/apple/README.md) (`apple2`, and the terminals of `zx81` and `apple2_geos`: drawn by us as text, `tools/fonts/apple2.txt`),
[Beam](../src/default_themes/data/beam/README.md) (`wopr`, `wopr_light`: drawn by us as strokes, `tools/fonts/beams.txt`; only making it needs skia-pathops),
[Bedstead](../src/default_themes/data/bedstead/README.md) (`teletext`, `minitel`: in the public domain, with a few more letters) and
[3270](../src/default_themes/data/ibm3270/README.md) (`ibm3270`: IBM's terminals) are in
[folders of their own](../src/default_themes/data/iosevka/README.md), because all themes carry
the licences of the fonts above: another one there makes a new version of each. The same goes for fonts
that are packed unchanged (DejaVu, IBM Plex Sans and its condensed version, Atkinson Hyperlegible); `extras.py` downloads those.

## Adding or changing one

- **One licence per file.** OFL and CC BY-SA both want the whole font for themselves, so fonts
  under these two can never be mixed. Fill gaps from public domain fonts only: Unscii, or the ZX
  Spectrum's.
- **Reserved names.** Some OFL fonts reserve their name for unchanged copies; ours may then not
  contain it. That is why the font made from Selawik is called "Retheme Sans".
- **A new name for each change.** The fonts in `data/fonts` belong to a theme's version. Those in folders of their own do not: retheme
  leaves them alone where they are installed. When one of them changes, give it another number, as in "Retheme Swiss 4", in
  its file, its family and its folder in `extras.py`.
- **Room above the capitals.** Two rows at least at 16 pixels, or they are cut off where a button is low. Letters that fill
  their 8 rows get them from `room`, without becoming smaller.
- **Letters fit into a line.** Labels are exactly one line high and cut off the rest, such as the ring of Å or the cedilla of ş.
  Letters of pixel fonts that are too high lose rows (`fitted`), as screen fonts have always done it; those of outline fonts are
  made lower down to the limits in `Outlines.fit`. Hinting can move an accent by a pixel, so measure at the theme's own size:
  `test_letters_fit_into_a_line` does, for all of Europe's Latin letters, Greek and Cyrillic.
- **Accents of their own.** Look at an enlarged sheet of all accented letters before you use a font. Redrawn ones had lost some
  (`bare`, `own` and `accented` put them back), and thin ones get what they lack from their own letters (`thin`), as Unscii's
  are bold.
- **Letters that Unscii lacks** (Serbian, Macedonian, Ukrainian and Belarusian ones) are in `tools/fonts/unscii-more.txt`, drawn by us.
- **One rule for all.** How pixel fonts are drawn is in `99-retheme.conf`, of which there is only one on a computer: the theme that was
  installed or updated last puts its own there, also while another is in use. So it is the same in all themes, with every font in
  `PIXEL_FONTS` and `LOOSE`. A new font there makes a new version of each theme; do not leave it out to avoid that.
- **Invisible characters.** Dolphin puts U+200B and U+2060 into names, to say where a line may end. The tool adds them to
  every font: where they are missing, another font steps in and the lines of the name move apart. Fonts that stay as their makers
  published them get the two from [Retheme Blank](../src/default_themes/data/blank/README.md), which has nothing else. List such a
  font in `fontconfig.LOOSE`; a test says when one is missing there.
- **Credits.** Give the font a `Notice` in `build_fonts.py`, and add it to the list above and, if
  it is under the OFL, to the top of `LICENSE-OFL-1.1.txt`. The tests check all three.
- **PR Number 3**, an Apple II font by Kreative Software, was in the themes until 2026.12.31.5. Its licence forbids any change, so
  its faults could not be corrected. Take no such font again: ours has the same dots, as both follow the computer's own characters,
  and its accents are complete.
- **Charcoal**, the system font of Mac OS 9, is Apple's, and Virtue, the usual stand-in, may be used but nobody says that
  it may be passed on. `macos9` therefore has Chicago, which was a choice in that system, too.
- **X.org's bitmap fonts** (Adobe, Bitstream, DEC, public domain ones) may be changed and passed on with their notice.
  They are sharp at one size and look like the workstations of about 1990. `build_fonts.py` reads their `.bdf` files.
- FontStruct's own licence forbids passing a font on: check which one a font there has.
