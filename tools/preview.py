#!/usr/bin/env python3
"""Render previews/themes.png from the converted theme files (needs typst)."""
import json
import re
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parent.parent
themes = []
for f in sorted((root / "gpui-kit-themes" / "themes").glob("*.json")):
    # Winc theme files may hold // comment lines.
    text = re.sub(r"^\s*//.*$", "", f.read_text(), flags=re.M)
    themes.append(json.loads(text))
# Dark themes first, then light, each alphabetical.
themes.sort(key=lambda t: (not t.get("dark", True), t["name"].lower()))

out = root / "previews"
out.mkdir(exist_ok=True)
data = out / ".data.json"
data.write_text(json.dumps(themes))
try:
    subprocess.run(
        ["typst", "compile", "--root", str(root), "--input", "data=/previews/.data.json",
         "--format", "png", "--ppi", "110",
         str(root / "tools" / "preview.typ"), str(out / "themes.png")],
        check=True,
    )
finally:
    data.unlink()
print(f"wrote {out / 'themes.png'} ({len(themes)} themes)")
