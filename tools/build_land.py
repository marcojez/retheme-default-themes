#!/usr/bin/env python3
"""Make ``src/default_themes/data/land.txt``: the outlines of the world as the war room's displays in WarGames showed them.

    python3 tools/build_land.py [FOLDER]     # with the two files below, or where to put them; needs shapely

The film has three kinds of land: the United States, the Soviet Union, and the coasts of everybody else. The shapes are those of
Natural Earth, which are in the public domain (https://www.naturalearthdata.com/about/terms-of-use/).
"""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import urllib.request
from pathlib import Path

FROM = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/"
FILES = {
    "ne_110m_admin_0_countries.geojson": "6866c877d39cba9c357620878839b336d569f8c662d3cfab4cb1dbe2d39c977f",
    "ne_110m_populated_places_simple.geojson": "0dbd25c9ad8bd797ddf164b067f563be5c16be2c002254eb594862377963f9dc",
}
OUT = Path(__file__).parents[1] / "src/default_themes/data/land.txt"
#: as it was in 1983
UNION = "RUS UKR BLR EST LVA LTU MDA GEO ARM AZE KAZ UZB TKM KGZ TJK".split()


def load(folder: Path, name: str) -> list[dict]:
    file = folder / name
    if not file.exists():
        with urllib.request.urlopen(FROM + name) as answer:  # noqa: S310
            file.write_bytes(answer.read())
    data = file.read_bytes()
    if hashlib.sha256(data).hexdigest() != FILES[name]:
        sys.exit(f"{file} is not the file this was made for")
    return json.loads(data)["features"]


def main(folder: Path) -> None:
    from shapely import line_merge, make_valid
    from shapely.geometry import shape
    from shapely.ops import unary_union

    lands, places = (load(folder, name) for name in FILES)
    shapes = {f["properties"]["ADM0_A3"]: make_valid(shape(f["geometry"])) for f in lands}

    def whole(names: list[str]):
        return unary_union([shapes[n].buffer(0.02) for n in names]).buffer(-0.02)  # neighbours do not touch everywhere

    states, union = whole(["USA"]), whole(UNION)
    others = whole([n for n in shapes if n not in (*UNION, "USA", "ATA")])
    lines = []
    for kind, land, without in (("o", others, unary_union([states, union]).buffer(0.15)), ("s", states, None), ("u", union, None)):
        edge = land.simplify(0.12).boundary
        edge = line_merge(edge.difference(without)) if without else edge
        for part in getattr(edge, "geoms", [edge]):
            points = [(x, y) for x, y in part.coords]
            if part.length < 1.2:
                continue
            piece: list[tuple[float, float]] = []
            for x, y in points:
                if abs(x) > 179.8:  # the map's own edge is no coast
                    if len(piece) > 1:
                        lines.append((kind, piece))
                    piece = []
                else:
                    piece.append((x, y))
            if len(piece) > 1:
                lines.append((kind, piece))
    towns = sorted({(round(f["properties"]["longitude"], 1), round(f["properties"]["latitude"], 1)) for f in places})
    text = ["# Made by tools/build_land.py from Natural Earth, which is in the public domain. Longitude and latitude.",
            "# s: the United States, u: the Soviet Union, o: other coasts, t: towns"]  # fmt: skip
    text += [f"{kind} " + " ".join(f"{x:.1f},{y:.1f}" for x, y in points) for kind, points in lines]
    text.append("t " + " ".join(f"{x:g},{y:g}" for x, y in towns))
    OUT.write_text("\n".join(text) + "\n", encoding="utf-8")
    print(f"{len(lines)} lines, {sum(len(p) for _, p in lines)} points, {len(towns)} towns, {OUT.stat().st_size} bytes")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp()))
