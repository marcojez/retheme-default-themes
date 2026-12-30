# Adding a theme

1. Add a `Recipe` to `RECIPES` in `src/default_themes/theme.py`, under the theme's name in
   `data/themes.json`: display name ("-inspired" after a trademark), relief, fonts, icons and pointer.
2. If no relief fits, write one and add it to `FAMILIES`: widgets and panel in
   `draw/skins_bevel.py`, `skins_flat.py` or `skins_glossy.py`, the title bar in
   `draw/titlebars.py` (give its `Frame` `Lines` if they should stop at the title). Wallpapers
   go by theme (`DRAWN` in `draw/wallpaper.py`; a plain colour otherwise).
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
   ```

7. `tools/record_versions.py`, to note the new version's hash; then `python3 -m pytest`. Every theme is checked for readable text, missing shapes and holes.

## Live tests

`tools/nested.sh WORKDIR SCRIPT`, in retheme's repository, runs a script in a Plasma session of its own, off-screen,
with its own home. Use it for anything that switches looks; the real desktop is not touched.
