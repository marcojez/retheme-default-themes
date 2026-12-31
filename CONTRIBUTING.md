# Working on the themes

Wishes and complaints are welcome as
[issues](https://github.com/marcojez/retheme-default-themes/issues). For changes, start with
[how the themes are drawn](docs/drawing.md) and [adding a theme](docs/themes.md).

## Setting up

The programs here use [retheme](https://github.com/marcojez/retheme) for the format of themes and packs. In a
virtual environment:

```sh
pip install -r requirements.txt pytest fonttools PyQt6
python3 -m pytest
python3 tools/build.py macintosh             # draws and packs it: dist/macintosh.tar.gz
retheme install ./dist/macintosh.tar.gz      # to try it yourself
```

With a checkout of retheme, `PYTHONPATH=../retheme/src` does instead of installing it.

## Changes

- `main` always works. Small fixes may go straight to it; anything larger gets a short-lived branch and a
  pull request, merged as one commit.
- **Look at it**, in a session of its own and never on a real desktop: `tools/previews.sh NAME`, which also
  makes the preview picture. GitHub cannot do this.
- The banner and the animation in retheme's README are made of the previews: `tools/pictures.py`. If `macintosh`,
  `winxp` or `lcars` look different now, run `tools/clip.sh` before it.
- Run `tools/record_versions.py` last. It notes the hash of each theme that changed; a test compares them.
- A theme's hash changes if any of its files or settings does. People then get a new version, and keep the
  old one next to it. So collect small changes to the same theme.
- If it corrects something that somebody complained about, it has a row in the log of
  [corrections](docs/corrections.md), so that the next theme gets it right from the start.
- If users will notice it, it has a line in [CHANGELOG.md](CHANGELOG.md), under `## Next` at the top.

## Releases

They are named by date, as `2026.12.30`; a second one on that day is `2026.12.30.2`.

1. `tools/record_versions.py --release NAME`, and turn `## Next` in the changelog into `## NAME`. Merge
   that to `main`, and wait for the tests.
2. `git tag NAME && git push origin NAME`
3. If there are more themes than before, say so in the repository's description too, which is not in any file:
   `gh repo edit --description "…"`. retheme's README has the names of all themes as well, and both READMEs the size of all packs.

GitHub then draws and packs all themes, adds where the older versions are, and publishes them
(`.github/workflows/release.yml`). `retheme install` and `retheme update` use the newest release at once.

- Published files cannot be changed or replaced; mistakes are fixed in the next release.
- Never delete a release: older versions of themes are in it, and saved themes may need them.
- The names `index.json` and `THEME.tar.gz` have to stay, and a published theme is not renamed: people's
  retheme asks for them.
