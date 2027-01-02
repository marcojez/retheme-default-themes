# How the themes are drawn

All of it is in `src/default_themes`; `make.py` puts a theme together. What a theme consists of is in
[retheme's documentation](https://github.com/marcojez/retheme/blob/main/docs/layers.md).

`data/themes.json` holds the palettes, and the shades derived from them. A `Recipe` in
`theme.py` adds what a palette does not say. `draw/skins.py` turns both into boxes with
bevels, and the other modules in `draw/` draw those for Kvantum (widgets), Aurorae (title
bars) and Plasma (panels, popups).
`draw/heights.py` says how high widgets were in the original systems; their frames and margins follow from that.

Aurorae has one picture for the whole title bar and writes the title on it, so it cannot stop
lines at the text. Themes whose title bar has `Lines` (`macintosh`, `macos9`, `amiga`, `atari_st`) therefore
use a KWin decoration in QML instead (`draw/decoration.py`, `data/decoration`), which shows the
same pictures and adds the lines or dots and a box for the title. `nextstep` uses it for the notches in the bar below
its windows, which stay 30 pixels from the corners, and `smalltalk` for its titles in tabs, beside which the desktop
shows (`tab.qml` in place of `main.qml`). `xerox_star` has its titles in a box with round corners (`pill`), and in the low
bars of `veranda` they are above the middle (`raised`). Their Aurorae themes are still installed,
as "(old)": looks saved earlier refer to them.

`draw/panels.py` has the panels, `draw/start.py` the pictures on start buttons, `draw/editors.py` the
colours for Kate and VS Code, and `draw/package.py` every setting, by file and key. All themes set the
same keys; there is a test for it.

`icons/` makes the [icon sets](icons.md), and `extras.py` adds what others made: pointers, complete fonts and
some icons. All those are not part of a theme's version, but our icon sets have one of their own in their name.

## Seen while testing (Plasma 6.7)

- System Settings writes rules for every font into `~/.config/fontconfig/fonts.conf`, which is
  read after `conf.d`, so a rule there loses. Fontconfig reads a file only once, though: our
  `99-retheme.conf` includes `fonts.conf` first and so has the last word on our fonts.
- Pixel fonts are not smoothed at the sizes that fit their grid, and are smoothed in grey at
  others: programs make headings larger by odd factors, where unsmoothed strokes are uneven.
- With slight or no hinting Qt starts letters at fractions of a pixel, which smears them, each
  differently. Medium hinting keeps them on whole pixels. FreeType's automatic hinter makes
  bold headings crisp, but leaves stray dots in regular ones, so only bold uses it.
- Qt has FreeType thicken thin strokes, which `build_fonts.py` prevents. Qt 6.11 draws fonts
  with embedded bitmaps in the wrong size, so there are none.
- The pixel fonts in `tools/fonts` draw each row of a letter separately. Hinting tore them apart at
  sizes off the 16-pixel grid and moved the accents even on it; see `tools/build_fonts.py`.
- Dolphin writes selected names in the usual text colour, never the selected one, so inverse
  selections hide them. Each theme therefore has a second Kvantum theme, `Retheme-…-dolphin`,
  with a softer selection (`skins.for_dolphin`); `[Applications]` in `kvantum.kvconfig` gives it
  to Dolphin alone. Other file lists do use the selected colour.
- The buttons in Kate's status bar are as high as a line and twice the margin of list rows, whatever frame buttons have. A third
  Kvantum theme, `Retheme-…-editor`, has a margin that is large enough, for the programs in `package.EDITORS`.
- The pages of System Settings are not made of Qt's widgets. A number field there is as high as a text field of Qt's, keeps 12 pixels of
  that free, and cuts off the digits that do not fit into the rest. A fourth Kvantum theme, `Retheme-…-settings`, has higher fields for the
  programs in `package.SETTINGS`; `tools/number_fields.py --check` measures them. Up to version 1.1.9, Kvantum also lets the number begin at
  the field's very edge, which no theme can change.
- Dolphin's small status bar leaves room for its text only if splitters are about 1 px wide; Qt
  gives those a 5 px grab area by itself.
- Aurorae repeats the middle piece of a title bar: an upright line or a corner that reaches into
  it shows up every few pixels.
- In QML decorations, KWin's own `DecorationButton` still acts if the pointer is dragged off it
  before the mouse button is released, so ours is another. If the screen's scale changes, KSvg
  pictures of windows that are already open are enlarged, not drawn again: `smooth: false` keeps
  them sharp.
- KDE draws the window buttons of GTK programs from the decoration in use. For QML ones, its own
  Plastik included, the pictures come out empty.
- Dolphin's size for icons is only in `kdedefaults/dolphinrc`, so that a size chosen in Dolphin wins.
- Task buttons and icons-only task managers show icons of 16, 22, 32 or 48 pixels, whichever fits into the bar
  without the button's margins. Long titles wrap if there is room for two lines, unless `maxTextLines` is 1.
- Kvantum wants the handle of a slider drawn as for an upright one (`Skin.handle_upright`), and turns it for
  others. Drawn the other way, it is stretched.
- Plasma's menu button only takes a picture that is not square as a plain path, not as `file://`. It
  keeps 4 px free around it.
