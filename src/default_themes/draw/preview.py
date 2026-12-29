"""The Global Theme's pictures for System Settings, from ``data/previews``."""

from __future__ import annotations

import io
from importlib import resources

from PIL import Image

from default_themes.theme import Theme


def build(t: Theme) -> dict[str, bytes]:
    source = resources.files("default_themes").joinpath(f"data/previews/{t.id}.png")
    if not source.is_file():
        return {}
    full = Image.open(io.BytesIO(source.read_bytes())).convert("RGB")
    small = full.resize((600, full.height * 600 // full.width), Image.Resampling.LANCZOS)
    out = {}
    for name, image, kind in (
        ("fullscreenpreview.jpg", full, {"format": "JPEG", "quality": 90}),
        ("preview.png", small, {"format": "PNG"}),
    ):
        buffer = io.BytesIO()
        image.save(buffer, **kind)
        out[f"contents/previews/{name}"] = buffer.getvalue()
    return out
