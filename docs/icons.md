# Icons

Each theme names an icon set in its `Recipe`. `src/default_themes/icons` makes them, some from the pictures of
others; `extras.py` fetches those.

| Set | For | Made of |
|---|---|---|
| Macintosh | `macintosh` | our pictures in one colour, some of them only for it |
| Gruvbox dark, Gruvbox light | `gruvbox`; `gruvbox_light` | the line signs on plain folders, pages and tiles in the palette's colours (`vectors.tiles`) |
| Nord, Nord light, Solarized dark, Solarized light, Catppuccin Mocha, Catppuccin Latte | the themes of these names | the same shapes in the colours of these palettes; where a palette is pale, the signs on its tiles are dark |
| Synthwave, Synthwave Sunset, Synthwave Night | the themes of these names | glowing lines as in `grid`, pink, orange or blue for folders and files, another colour for the rest |
| CGA | `synthwave_cga` | our pictures in cyan, magenta and white, folders magenta; lines inside things and signs are black (`_cga` in `sets.py`) |
| Mother | `mother` | the same lines, green for folders and files, pale blue for the rest |
| Magi | `magi` | the plain shapes in black and red, with orange lines around them |
| WOPR | `wopr` | the same lines as in `grid` in the colours of the film's maps: folders blue, pages white, devices amber, warnings red, the rest green |
| WOPR light | `wopr_light` | the plain shapes: folders like brown paper, programs in the grey of sheet metal and in muted colours |
| Electronic paper | `epaper` | the plain shapes in greys, with thin dark lines around them |
| High contrast, High contrast light | `high_contrast`; `high_contrast_light` | the same with a black line around every shape, light tiles or dark ones; the smallest tiles have no line (`edge` in `vectors.tiles`) |
| Teletext, Minitel | `teletext`; `minitel` | our pictures in teletext's eight colours, blue lines or cyan ones; the same as eight greys |
| Xerox Star | `xerox_star` | the line signs in thick black lines around white, as large as the Star's own: 64 pixels (`vectors.star`) |
| Smalltalk | `smalltalk` | our pictures in one colour, with its upright screen; the system itself had no icons |
| Mac OS 9 | `macos9` | our pictures in soft colours, with edges and shadows (`platinum.py`), and its own folders (`macos9.txt`) |
| NeXTSTEP | `nextstep` | our pictures in four greys, with its own folders, Recycler and monitor (`nextstep.txt`). At 48 pixels KDE's Oxygen in the same greys, shaded with every other pixel (`greys.py`) |
| IRIX | `irix` `irix_lavender` | our line signs, tilted by a third, with a side, a shadow and every other pixel grey (`tilted.py`), 48 and 32 pixels large; a bin on wheels instead of the usual one. In lists our usual pictures, with white folders |
| IRIX dark | `irix_teal` `irix_green` `irix_plum` | the same, and white signs in menus and tool bars |
| RISC OS | `riscos` | our usual pictures in its sixteen colours, with its light blue folder (`riscos.txt`) |
| Windows 3.1 | `win31` | our pictures in 16 colours, and the small ones of Microsoft's own File Manager |
| Windows 95 | `win95` `vaporwave` | [Chicago95](https://github.com/grassmunk/Chicago95), without the logos |
| OS2 Warp | `os2_warp` | our usual pictures, with folders at an angle and a shredder of its own (`os2.txt`) |
| CDE … | the six CDE themes | the original icons of CDE in each palette's colours, and NsCDE's for newer things |
| BeOS | `beos` | [Haiku's](https://github.com/darealshinji/haiku-icons), without its trademarks; special folders have a small icon on the plain one |
| GEM | `atari_st` | the icons of EmuTOS's desktop and our pictures in one colour |
| Workbench | `amiga` | our pictures in four colours, with drawers and disks of its own |
| DOS, DOS Shell | `msdos` `norton` `turbo_pascal` `symantec`; `dosshell` | our pictures in 16 colours, on dark or light; on dark, lines with nothing beside them are grey |
| Commodore 64, Apple II, ZX81, Terminal | `c64`; `apple2` `apple2_amber`; `zx81`; `amber` `ibm3270` `ibm5151` `digital_rain` | our pictures in one colour, some with their own computers and drives |
| MSX, Amstrad CPC | `msx`; `amstrad_cpc` | our pictures in colours their screens had, with dark lines on things and bright ones where there are only lines (`_lit` in `sets.py`) |
| MouseDesk, MouseDesk inverted | `apple2_mousedesk` `apple2_mousedesk_amber`; `apple2_mousedesk_inv` `apple2_mousedesk_amber_inv` | our pictures in one colour, on the light of the screen or on black, with folders, disks, computers and a bin whose lines are twice as thick across as down (`mousedesk.txt`) |
| GEOS | `c64_geos` `apple2_geos` | our pictures in one colour, with its folders, disks, printer and waste basket (`geos.txt`). At 48 pixels those of 24, with every dot four times, on white paper with a line around it (`chunky.py`) |
| GeoWorks | `pc_geos` | GEOS's own pictures for PCs, from its source (`geoworks.txt`, `ensemble.py`), without the logos; our pictures in EGA's sixteen colours for the rest |
| Veranda, Veranda dark | `veranda`; `veranda_dark` | [Veranda's own](https://github.com/veranda-x16/veranda) (`veranda.txt`, `veranda.py`), without its V; signs on folders and the rest are ours in its sixteen colours, with its edges and shadows, and smaller than its own, which touched the folder's lines. In the dark each colour has half the light, as there. Symbols of the system tray at 16 pixels, for its low menu bar (`tray.py`) |
| ZX Spectrum | `zx_spectrum` | our pictures, with two colours for each block of 8 by 8 (`spectrum.py`) |
| Grid, Starship | `grid`; `lcars` | our pictures made of lines (`lines.txt`, `vectors.py`): glowing, or on blocks |
| Windows XP, Windows 7 | `winxp`; `winvista` `win7` | KDE's Oxygen, without the logos, and our own folders, drives and bin (`windows.py`) |

All pixel sets have Breeze's line icons, made into pixels, for toolbars, menus and the system tray where there is nothing
better, and fall back to Breeze itself for the rest.

Signs on folders are put on after a folder has been made larger, never before, and keep a dot of room to its lines
(`settled` in `pixels.py`): a sign that has it stays where it was drawn, another one is moved. A folder may have a front without
a handle or the like for that, as `folder-plain`. In `lines.txt` signs for folders (`@name`) stay within 8 to 24 from the left and
14 to 24 from the top. **For folders of 16 and 20 pixels they are in `signs.txt`**, drawn by hand in three sizes: `best` in
`pixels.py` takes the largest that leaves two dots free on all sides, or the smallest if there is less room. On larger folders,
`_AREAS` in `vectors.py` has those that are filled.

**KDE puts previews of what is in a folder on its picture**, from 1/13 to 12/13 of the width and from 30 to 83 % of the height,
each turned by up to 8 degrees. The folder's front has to be there, or they stick out or cover the tab (`_FRONT` in
`vectors.py`). Those of some old systems were narrower, and stay so: `NARROW` in `tests/test_icons.py`.

Other programs keep their own icons, but for some that are on many taskbars. These have signs for what they do, drawn
like the rest of the set. Never draw or copy a logo; CDE, NsCDE and Chicago95 have some among their pictures, which
`_OURS` in `cde.py` and `_LOGOS` in `chicago95.py` keep out.

| Program | Sign |
|---|---|
| Edge | a globe (`browser`) |
| Firefox | a globe with a pointer (`browser-pointer`) |
| Chrome, Chromium | a globe in a window (`browser-window`) |
| VS Code | a window with the brackets of code (`studio`) |
| Discover, Kubuntu's Manage Software, Manjaro's Add/Remove Software (Pamac) | the same for all: `software` |
| LibreOffice | two pages (`office`), or what each program makes: a text, a table, slides, a drawing, a database, an equation |

Kubuntu, Fedora, Manjaro and EndeavourOS each pin some programs to the task bar and the start menu. All of these have signs, and
`PINNED` in `tests/test_icons.py` lists them. To add a distribution, look up its default panel (`launchers`), its
`kicker-extra-favoritesrc`, and the `Icon=` of each program in the version that it ships.

Browsers have three signs so that they can be told apart where there is more than one. A program that names a file instead
of an icon, as Firefox does when it is installed as a snap, keeps that: no icon set is asked for it.

## How they work

- **Pictures** are text, in `data/icons/*.txt`: `.` is nothing, `#` black, `o` white, and letters are the
  other colours of VGA. `pixels.txt` has the usual ones at 16 and 32 pixels, and some at 20; a set can have a file with its own
  versions of some. Change these by hand.
- **Lines** are SVG paths, in `lines.txt`. At odd coordinates they are sharp at 16, 32 and 64 pixels. For 20 pixels
  `fitted` in `vectors.py` moves their points to where they are sharp there.
- **Looks** say what the letters are painted with. `VGA` has the colours; `INK` has only the text's colour and
  what is behind it, which KDE's programs take from the colour scheme, also in selected rows.
- **Names** programs ask for are matched with pictures by the rules in `names.py`.
- **Sizes**: larger ones are whole multiples; Dolphin's usual 64 pixels are exactly twice 32. 48 is the one of 32 with space
  around it. **22 and 24 have a picture of 20**: in panels, Plasma shows nothing between 16 and 22. `larger` in `pixels.py`
  makes it from the one of 16: a few rows and columns are there twice, those where lines and gaps grow least. Round things
  do not stay round that way; they are drawn by hand (`clock 20` in `pixels.txt`), and so is anything that looks wrong.
- **Areas** are filled at all sizes. A tile of 16 pixels has the sign that is otherwise alone: that is easier to read than lines
  without a ground.
- **Versions**: retheme never replaces an icon theme that is there. So a set's folder has a hash of its content in
  its name, from `data/icons/versions.json`, and a changed set is a new version of its themes.
  `tools/record_versions.py` notes both.

`tools/build_icons.py` makes `breeze.txt`, `names.txt`, `windows31.txt`, `gem.txt`, `geoworks.txt` and `veranda.txt`. Breeze's icons are drawn on whole pixels
at 16 and 22, so little is lost; what is faint in them gets every other pixel.

## Adding a set

1. If others drew it: pin it in `extras.py`, check that its licence allows changing it and passing it on, and give
   it credits.
2. Add a function that returns its files to `SETS` in `sets.py`. `Shelf` puts icons from several sources
   together: the first one to bring an icon wins.
3. Name it in the recipes, run `tools/record_versions.py`, and look at it with `tools/previews.sh`.
