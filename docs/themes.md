# Adding a theme

1. Give it a palette: add its twenty colours to `PALETTES` in `tools/palette.py` and run that. It works out the shades
   and writes both to `data/themes.json`. Then add a `Recipe` to `RECIPES` in `src/default_themes/theme.py`, under the theme's name in
   `data/themes.json`: display name ("-inspired" after a trademark), relief, fonts, icons and pointer.
2. If no relief fits, write one and add it to `FAMILIES`: widgets and panel in
   `draw/skins_bevel.py`, `skins_flat.py` or `skins_glossy.py`, the title bar in
   `draw/titlebars.py` (give its `Frame` `Lines` if they should stop at the title; `own=True` is for what Aurorae cannot do:
   a box with the window's menu, a tab, buttons that hang from the edge, a shadow, round corners). Wallpapers
   go by theme (`DRAWN` in `draw/wallpaper.py`; a plain colour otherwise). A finished picture goes into `data/wallpapers`
   (`FINISHED`), with a note on where it comes from, and a second one to choose from into `MORE`. The lock
   screen shows the wallpaper, too, with light letters on it. A test says if these are hard to read there; then the theme gets a darker
   picture (`LOCKED`, with nothing in the upper 28 %, where the clock is). It can also have a start screen of its own (`SPLASHES` in
   `draw/package.py`, and its QML in `data/splash`).
3. Its panels are in `draw/panels.py`, by theme or relief; a picture for the start button goes into
   `draw/start.py`.
4. For a font that is not bundled yet, add it to `tools/build_fonts.py`, run that, and read
   [fonts.md](fonts.md) first, for what licences allow. Pixel fonts also go into `PIXEL_FONTS`
   in `draw/fontconfig.py`.
5. For its icons see [icons.md](icons.md). Pointers and complete fonts by others go into `extras.py`: where to
   get them, pinned by commit or checksum, and their licence. Check that it allows passing them on.
6. Look at it:

   ```sh
   python3 tools/gallery.py NAME out.png     # widgets, 2 s
   tools/previews.sh NAME                    # a whole session, also the preview picture
   tools/looks.sh NAME out.png               # what usually goes wrong: see below
   ```

7. Hold it against pictures of the original, with the next section and the log of [corrections](corrections.md) at hand.
8. Put it into a category in the README's table, and at the same place in the [gallery](gallery.md), with its picture. Its tables are HTML with
   three columns of `width="33%"`: in a Markdown table GitHub makes a column, and the pictures in it, as wide as its longest name. An old system is under "graphical desktop" only if it had windows of its own to compare the theme with.
9. `tools/record_versions.py`, to note the new version's hash; then `python3 -m pytest`. Every theme is checked for readable text, missing shapes and holes.

## Sizes

What had to be corrected in the first themes; everything else that was is in the log of
[corrections](corrections.md). Letters are the measure for everything, by the height of their capitals:
fonts of the same nominal size differ too much.

| | In the originals | Here |
|---|---|---|
| Capitals | 9 or 10 pixels | the same; pixel fonts only at the size of their grid |
| Files and folders | mostly 32 pixels, but with capitals of 7 to 13: a folder is 2.5 to 4.5 times as high as a capital (GEOS for PCs, BeOS and IRIX 4.3, Mac OS 9 3.9, Windows 3.1 3.3, 95 3.0; NeXTSTEP 5.1). Measure the folder, not the square it is in | the same ratio, a tenth less at most if the picture allows it (`FOLDERS` in `package.py`, `grown` in `sets.py`); modern themes 64, which is what Dolphin has by itself |
| Titles | as large as other text, at times bold | the same font and size, up to a tenth more |
| Terminal | strokes as thin and capitals as high as in the interface; cells of 8 by 15 or 16 | the same; look for a screenshot with a terminal |
| Lists | 16 pixels | 16, or 22 in modern themes and Windows from XP on |
| Title bars | two to three times the capitals: 18 to 23 pixels, 30 in Windows XP and Vista | the original's height, frame included; capitals in the middle of what one sees of the bar. Modern themes: 36, as KDE's own with letters of 11 points |
| Buttons, text fields, drop-down lists | 20 to 23 pixels with capitals of 9; 26 to 32 with letters of double height | the same, in `draw/heights.py`. A line of text has to fit between the lines of the frame |
| Tabs, heads of columns, menu bars | 19 to 22, 16 to 21 and 18 to 24 pixels; CDE's menu bar 27 | the same, there as well |
| Scroll bars | 13 to 18 pixels with their lines (CDE 13, GEOS for PCs and OS/2 14); 19 to 22 in NeXTSTEP, GEM, RISC OS and MouseDesk. The slider fills the bar, or leaves 1 to 3 pixels free at its sides | the same (`scroll_width`, and `aside` or `inset` of the `thumb`) |
| Check boxes | 12 to 15 pixels; 22 in RISC OS | the same (`check_size`) |
| Task bars | 28 to 30 pixels with icons of 16; Windows 7: 40 with 32 | 26 at least (`LOWEST` in `panels.py`); a little higher than the original's, as Plasma keeps 4 pixels free around everything. Modern themes: 40 (`MODERN`), or more |
| Icons in a bar | 0.55 to 0.65 of its height, up to 0.8 without titles | 22 in bars of 26 to 39 pixels, which are pictures of 20 in most sets; 32 from 40 on. A bar with larger icons than the original's is higher in proportion. Plasma takes the largest of 16, 22, 32 and 48 that fits between the margins of a task's button, so bars that are just high enough for a size have narrower ones (`beside_icons`) |

- Pictures made of pixels are drawn at 16, 32 and 64. At 48 they show the one of 32 with space around it, which is
  too small for a list of files: `large` in `sets.py` gives a set pictures for that size, as for NeXTSTEP.
- **Look at screenshots of the original before you draw, and put the theme's preview next to them at the end.** Compare
  the size of files' pictures and the colour of each area: what is behind files, lists, documents, text fields and
  chosen things need not be white. winworldpc.com has many at their original size (one page at a time), digibarn.com
  those of Xerox. guidebookgallery.org asks some automatic programs to stay away: look there in a browser, not with a script.
- **Compare like with like:** the same widget in the same arrangement, such as a text with the slider in the middle of its
  scroll bar, next to each other and enlarged without smoothing. A whole dialog next to another kind of window hides
  what is different. Read small things out dot by dot: grips, arrows, the lines of a slot.
- **All sizes are the original's, by one factor for the whole theme:** letters, bars, title bars and their buttons, icons, scroll
  bars, check boxes. First decide on the letters: the original's own pixels are 1:1, a font that is larger sets the factor for all
  else. What looks wrong next to each other is mostly one thing that was enlarged and another that was not. That goes before
  the smallest sizes in the table above: `veranda` has a menu bar of 16 pixels (`EXACT` in `panels.py`), with symbols for the system
  tray at that size (`tray.py`), and a clock that may fill it. `tools/sizes.py NAME` prints how large Qt draws the
  widgets; look for a screenshot of a dialog with tabs, buttons, fields and a scroll bar to compare with.
- Measure in screenshots at their original size. Many on the web are scaled down: there, only proportions count.
  Projects that rebuild a system often have the exact numbers in their source (GNUstep and Window Maker for NeXTSTEP),
  and some systems were published themselves (Smalltalk-80: its image and sources are on wolczko.com).
- Do not fetch pictures from Wikipedia by script; it asks not to.
- Sizes of icons are only defaults (`kdedefaults`).

Things that looked right at first and were not. `tools/looks.sh` shows most of them in one picture:

- a title too long for its task button, or for its title bar (`_wider` in `decoration.py`: KWin gets it wrong if the
  title's font is the wider one);
- white icons on something bright: a button under the mouse, the chosen tab;
- Dolphin's three views, each with and without previews: they have six sizes of their own;
- the handles of sliders, upright and lying;
- a window that is maximised, and one that is not active;
- lists, menus and text fields with something selected: white on white, or grey on grey;
- the menu's button enlarged four times, next to the menus: one blurred pixel means that Plasma stretches the picture;
- pictures of dots in turns, yellow and white for example, scaled down by a third: some turn white, some yellow. Take two
  close shades of the same average;
- title bars with an upright line in the piece that is repeated: small ticks along the edge;
- tooltips: those of the panel and those inside of popups, as in the start menu, are not the same and have different
  colours for their text;
- the screen for logging out, which is black in every theme;
- everything at 120 % (`kscreen-doctor output.1.scale.1.2` in the session): fine stripes there are shapes that only touch;
- the number, order, shape and height of the buttons in title bars, next to a screenshot; and as much room above the title's
  capitals as below;
- the corners of a shadow, enlarged and on a light wallpaper;
- the window's icon on a coloured title bar: small signs in the text's colour vanish there. Give the bar no icon then;
- text that is disabled, in System Settings;
- Kate, if documents have another colour than lists (`paper` and `view`): it looks for a theme with the desktop's colours
  and quietly takes Breeze's if there is none, as in `nextstep`, `irix` and `riscos`;
- in a panel at the side, the clock and the menu's button: both grow with the panel unless told not to.

## For good reading

`high_contrast` and its light brother have rules of their own (`test_high_contrast`): 7 to 1 for all text, also what is
disabled; a line of two pixels around what can be used, and three in the accent where the keyboard is; no meaning by
colour alone. The accent says "here" and nothing else, so folders have another colour. `Theme.least` is the contrast that
text has to have, for whatever derives colours.

## Live tests

`tools/nested.sh WORKDIR SCRIPT`, in retheme's repository, runs a script in a Plasma session of its own, off-screen,
with its own home. Use it for anything that switches looks; the real desktop is not touched.
