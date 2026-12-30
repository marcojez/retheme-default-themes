"""Make the README's pictures (docs/images) from the themes' previews, and from the pictures in
docs/images/clip, which tools/clip.sh takes.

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

CLIP = OUT / "clip"

#: What is typed in the animation, the picture it leads to, and how long that stays.
STEPS = (
    ("retheme macintosh", "macintosh", 1500),
    ("retheme amiga", "amiga", 1500),
    ("retheme win95", "win95", 1500),
    ("retheme macintosh winxp:wallpaper", CLIP / "mix.png", 1900),
    ("# add a dock by hand", CLIP / "dock.png", 1700),
    ("retheme save mine", CLIP / "dock.png", 2000),
    ("retheme lcars", "lcars", 1500),
    ("retheme mine", CLIP / "mine.png", 2000),
    ("retheme undo", "lcars", 1500),
)
SIZE = (820, 480)
STRIP = 76


def preview(name: str | Path) -> Image.Image:
    return Image.open(name if isinstance(name, Path) else PREVIEWS / f"{name}.png").convert("RGB")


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
    font, small = (ImageFont.truetype(str(FONT), size) for size in (32, 27))
    frames: list[Image.Image] = []
    times: list[int] = []

    def frame(desktop: Image.Image, text: str, ms: int, *, colours: Image.Image | None, answer: str = "") -> None:
        im = Image.new("RGB", (SIZE[0], SIZE[1] + STRIP), "#16161d")
        im.paste(desktop, (0, STRIP))
        draw = ImageDraw.Draw(im)
        draw.text((14, 5), "$", font=font, fill="#7ec699")
        draw.text((40, 5), text, font=font, fill="#8a8a99" if text.startswith("#") else "#f0f0f0")
        if answer:
            draw.text((40, 39), answer, font=small, fill="#9ecbff")
        else:
            x = 42 + draw.textlength(text, font=font)
            draw.rectangle((x, 10, x + 11, 34), fill="#f0f0f0")
        frames.append(im.quantize(256, palette=colours, dither=Image.Dither.NONE))
        times.append(ms)

    pictures = {p: preview(p).resize(SIZE, Image.Resampling.LANCZOS) for _, p, _ in STEPS}
    before = pictures[STEPS[-1][1]]
    # while typing, the colours stay the same, so that only the changed strip is stored
    colours = None
    for line, picture, ms in STEPS:
        for n in range(2 if line.startswith("#") else len("retheme "), len(line) + 1):
            frame(before, line[:n], 70 if len(line) < 22 else 50, colours=colours)
            colours = colours or frames[-1]
        times[-1] = 350
        answer = (CLIP / "saved.txt").read_text().strip() if " save " in line else ""
        before = pictures[picture]
        frame(before, line, ms, colours=None, answer=answer)
        colours = frames[-1]
    return frames, times


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    banner().save(OUT / "banner.png", optimize=True)
    frames, times = animation()
    frames[0].save(OUT / "switching.gif", save_all=True, append_images=frames[1:], duration=times,
                   loop=0, optimize=False)  # fmt: skip
    for file in sorted(OUT.glob("*.*")):
        print(f"{file.relative_to(ROOT)}: {file.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
