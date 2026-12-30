"""Print the notes of a release: its entry in CHANGELOG.md, and how to get the themes."""

import sys
from pathlib import Path

lines = (Path(__file__).parent.parent / "CHANGELOG.md").read_text(encoding="utf-8").splitlines()
heading = f"## {sys.argv[1]}"
if heading not in lines:
    raise SystemExit(f"CHANGELOG.md has no “{heading}”")
rest = lines[lines.index(heading) + 1 :]
end = next((i for i, line in enumerate(rest) if line.startswith("## ")), len(rest))
print("\n".join(rest[:end]).strip())
print("\nWith [retheme](https://github.com/marcojez/retheme) 0.4 or newer: `retheme install --all` for all "
      "of them, `retheme install NAME` for one, `retheme update` for newer versions.")
