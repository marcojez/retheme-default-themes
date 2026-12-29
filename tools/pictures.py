"""Make the README's pictures (docs/images) from the themes' previews.

    python3 tools/pictures.py

All previews show the same windows in the same places, so a slice of each still makes one
desktop.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PREVIEWS = ROOT / "src/default_themes/data/previews"
FONT = ROOT / "src/default_themes/data/fonts/Retheme-VT323.ttf"
OUT = ROOT / "docs/images"

SLICES = ("lcars", "amiga", "macintosh", "zx_spectrum", "cde_savannah", "c64", "grid", "winxp")
SLANT = 150  # how far the cuts lean, in pixels over the whole height

#: What is typed in the animation, and the theme it leads to.
STEPS = (("macintosh", "macintosh"), ("amiga", "amiga"), ("c64", "c64"), ("win95", "win95"),
         ("lcars", "lcars"), ("grid", "grid"), ("undo", "lcars"))  # fmt: skip
SIZE = (820, 480)
STRIP = 44


def preview(name: str) -> Image.Image:
    return Image.open(PREVIEWS / f"{name}.png").convert("RGB")


def banner() -> Image.Image:
    out = preview(SLICES[0])
    w, h = out.size
    big = 4  # masks are drawn larger, for smooth edges
    step = w / len(SLICES)
    for i, name in enumerate(SLICES[1:], 1):
        top, bottom = i * step + SLANT / 2, i * step - SLANT / 2
        for edge, picture in ((-2, Image.new("RGB", (w, h), "white")), (2, preview(name))):
            mask = Image.new("L", (w * big, h * big))
            shape = [(top + edge, 0), (w + SLANT, 0), (w + SLANT, h), (bottom + edge, h)]
            ImageDraw.Draw(mask).polygon([(x * big, y * big) for x, y in shape], fill=255)
            out.paste(picture, mask=mask.resize((w, h), Image.Resampling.LANCZOS))
    return out


def animation() -> tuple[list[Image.Image], list[int]]:
    """A command line above the desktop, and the desktop following it."""
    font = ImageFont.truetype(str(FONT), 32)
    frames: list[Image.Image] = []
    times: list[int] = []

    def frame(desktop: Image.Image, text: str, ms: int, *, colours: Image.Image | None) -> None:
        im = Image.new("RGB", (SIZE[0], SIZE[1] + STRIP), "#16161d")
        im.paste(desktop, (0, STRIP))
        draw = ImageDraw.Draw(im)
        draw.text((14, 5), "$", font=font, fill="#7ec699")
        draw.text((40, 5), text, font=font, fill="#f0f0f0")
        x = 42 + draw.textlength(text, font=font)
        draw.rectangle((x, 10, x + 11, 34), fill="#f0f0f0")
        frames.append(im.quantize(256, palette=colours, dither=Image.Dither.NONE))
        times.append(ms)

    small = {n: preview(n).resize(SIZE, Image.Resampling.LANCZOS) for _, n in STEPS}
    before = small[STEPS[-1][1]]
    # while typing, the colours stay the same, so that only the changed strip is stored
    colours = None
    for word, name in STEPS:
        line = f"retheme {word}"
        for n in range(8, len(line) + 1):
            frame(before, line[:n], 70, colours=colours)
            colours = colours or frames[-1]
        times[-1] = 350
        frame(small[name], line, 1700, colours=None)
        before, colours = small[name], frames[-1]
    return frames, times


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    banner().save(OUT / "banner.png", optimize=True)
    frames, times = animation()
    frames[0].save(OUT / "switching.gif", save_all=True, append_images=frames[1:], duration=times,
                   loop=0, optimize=False)  # fmt: skip
    for file in sorted(OUT.iterdir()):
        print(f"{file.relative_to(ROOT)}: {file.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
