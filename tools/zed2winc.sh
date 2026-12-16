#!/usr/bin/env bash
# Convert Zed theme files into a Winc theme plugin in one step.
# Needs python3 and Winc (the `winc` command) on PATH.
#
#   tools/zed2winc.sh <theme.json | folder> [-o out-dir] [--name slug]
#                     [--display "Display Name"] [--publisher you]
#                     [--version 1.0.0] [--license SPDX-id]
#
# The input is one Zed theme file or a folder of them (the JSON files with a
# top-level "themes" list, as Zed extensions ship them). Every theme variant in
# them ends up in a single plugin. Defaults come from the first file's "name"
# and "author". The plugin folder is written to ./<name> unless -o is given,
# with an installable <out>-<version>.zip next to it.
set -euo pipefail

usage() { sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'; exit "${1:-0}"; }

here="$(cd "$(dirname "$0")" && pwd)"
src="" out="" name="" display="" publisher="" version="1.0.0" license=""

while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage ;;
    -o|--out) out="$2"; shift 2 ;;
    --name) name="$2"; shift 2 ;;
    --display) display="$2"; shift 2 ;;
    --publisher) publisher="$2"; shift 2 ;;
    --version) version="$2"; shift 2 ;;
    --license) license="$2"; shift 2 ;;
    -*) echo "unknown option: $1" >&2; usage 2 ;;
    *) [ -z "$src" ] || { echo "only one input allowed" >&2; usage 2; }
       src="$1"; shift ;;
  esac
done
[ -n "$src" ] || usage 2
[ -e "$src" ] || { echo "not found: $src" >&2; exit 1; }
command -v winc >/dev/null || { echo "winc is not on PATH" >&2; exit 1; }

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir "$work/in"

# convert.py reads a folder; copy the input (file or folder) into one.
if [ -d "$src" ]; then
  cp "$src"/*.json "$work/in/" 2>/dev/null || { echo "no .json files in $src" >&2; exit 1; }
  [ -f "$src/LICENSE" ] && cp "$src/LICENSE" "$work/in/"
else
  cp "$src" "$work/in/"
fi

# Check the files are Zed themes and read defaults from the first one.
meta="$(python3 -I - "$work/in" <<'PY'
import json, sys
from pathlib import Path
files = sorted(Path(sys.argv[1]).glob("*.json"))
first = None
for f in files:
    try:
        d = json.loads(f.read_text())
    except ValueError as e:
        sys.exit(f"{f.name}: not valid JSON ({e})")
    themes = d.get("themes") if isinstance(d, dict) else None
    if not themes or not all(isinstance(t, dict) and "style" in t for t in themes):
        sys.exit(f'{f.name}: not a Zed theme file (needs a "themes" list whose entries have "style")')
    schema = d.get("$schema", "")
    if schema and "v0.1.0" not in schema and "v0.2.0" not in schema:
        print(f"warning: {f.name} uses {schema}; tested with v0.1.0 and v0.2.0", file=sys.stderr)
    first = first or d
print((first.get("name") or files[0].stem).replace("\n", " "))
print((first.get("author") or "").replace("\n", " "))
PY
)"
fam_name="$(sed -n 1p <<<"$meta")"
fam_author="$(sed -n 2p <<<"$meta")"

slugify() { printf '%s' "$1" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+|-+$//g'; }
[ -n "$name" ] || name="$(slugify "$fam_name")"
[ -n "$display" ] || display="$fam_name"
[ -n "$publisher" ] || publisher="$(slugify "${fam_author:-local}")"
[ -n "$publisher" ] || publisher="local"
[ -n "$out" ] || out="$name"
# Only replace an existing folder if it is a plugin folder (from an earlier run).
if [ -e "$out" ] && [ ! -f "$out/plugin.json" ]; then
  echo "$out exists and is not a plugin folder; pick another -o" >&2; exit 1
fi

python3 -I "$here/convert.py" "$work/in" "$work/vscode-ext" \
  --name "$name" --display "$display" --publisher "$publisher" \
  --version "$version" --license "$license" --source "from the Zed theme $fam_name"

winc plugin import-vscode "$work/vscode-ext" -o "$work/plugin" \
  | grep -v 'Skipped .* rules or styles' || true

rm -rf "$out"
cp -r "$work/plugin" "$out"
[ -f "$work/in/LICENSE" ] && cp "$work/in/LICENSE" "$out/LICENSE"
winc plugin check "$out"

zipfile="${out%/}-$version.zip"
winc plugin pack "$out" -o "$zipfile"

echo "Plugin folder: $out"
echo "Install it in Winc: Settings > Plugins > Add plugin > Choose ZIP Archive > $zipfile"
echo "Check the original theme's license before you publish this conversion."
