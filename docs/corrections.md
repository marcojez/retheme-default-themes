# Corrections

What people had to complain about, newest first, so that the next theme does not have it as well. Read this before
you draw one, and **add to it with every correction**, in the same commit: what was seen, why it was so, the rule for
other themes, and what checks it now. Best is a test for all themes; next comes a picture that shows it.

| Release | What was wrong | Why | Rule | Checked by |
|---|---|---|---|---|
| 2026.12.30.13 | `nextstep`: files were shown too small, and on white | Taken over from the other old systems, and not compared with a screenshot: NeXTSTEP had pictures of 48 pixels, on the grey of its windows. Only documents and what is chosen are white | Put the preview next to a real screenshot, and compare sizes and the colour of each area: files, lists, documents, text fields, what is chosen | `test_nextstep_has_files_on_grey_and_documents_on_white`, `test_nextstep_has_large_pictures_for_all_names` |
| 2026.12.30.11 | `teletext`: tooltips in the start menu were black on black; in other themes they had the wrong shape | Plasma takes those inside of popups from `solid/widgets/tooltip`. Without it one gets Breeze's shape in the colour of windows, with the text of tooltips | A Plasma style has everything that Plasma's QML asks for, also in `solid/`, and an empty `shadow` where it wants one | `test_tooltips_in_popups` |
| 2026.12.30.11 | `teletext`: titles were half as large again as all other text | They had the terminal's size, at which the font's dots are whole pixels | Titles have the size of the other text, up to a tenth more, and the bar follows from that | `test_titles_are_as_large_as_other_text` |
| retheme 0.7.1 | `teletext`, `nextstep`: titles were in another, taller font until the next login | KWin looks only once which fonts there are, at its start, and the theme had brought new ones. retheme has to tell it | Try a theme with new fonts also in a session that ran before it was installed: ours have the fonts from the start, so they do not show this | retheme's `tests/test_fonts.py` |
| 2026.12.30.11 | `gruvbox`: round windows had a shadow with square corners, and light corners between the two | The shadow was made of frames, one around the other | A shadow or glow has the window's outline: `_soft` in `titlebars.py` | `test_shadows_follow_round_corners` |
| 2026.12.30.11 | The icons of Edge, VS Code and Kubuntu's software manager stood out in every theme | Only programs of KDE had icons of ours | What is on most taskbars gets a sign for what it does, in the set's own style, and never a copy of the logo: `APPS` in `names.py` | `test_programs_find_what_they_ask_for` |
| 2026.12.30.9 | `c64`, `win95`, `zx81`, `zx_spectrum`: long titles ran under the buttons | KWin measures titles in the desktop's font, which is narrower there | If the title's font is the wider one, use the other decoration (`_wider` in `decoration.py`) | `tools/looks.sh` |
| 2026.12.30.6 | Dolphin's lists had icons of 48 pixels next to small letters | Each of its three views has two sizes of its own, with and without previews | Set all six | `test_folders_are_not_too_large_for_the_letters` |
| 2026.12.30.5 | Folders were too large for the letters, most of all in the old systems | 64 pixels everywhere | 32, or 48 from about 2001 on; see [Sizes](themes.md#sizes) | the same test |
| 2026.12.30.5 | `winxp`: two lines of text for each task | Plasma wraps titles when the bar is high enough | One line, in every theme with titles in the bar | `tools/looks.sh` |
| 2026.12.30.5 | `win95`, `winxp`, `winvista`: icons too large for the task bar, and the bar too high | Not measured in the original | Icons have 0.55 to 0.65 of the bar's height | [Sizes](themes.md#sizes) |
| 2026.12.30.5 | `macintosh`, `macos9`: title bars too high; `winxp`: letters in them too large | Not measured in the original | The original's height, frame included | `test_title_bars_leave_room_around_the_text` |
| 2026.12.30.5 | `win95` and the CDE themes: handles of sliders were distorted | Drawn for sliders that lie, and used for upright ones too | Look at both | `tools/gallery.py` |
