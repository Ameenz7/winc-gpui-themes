#!/usr/bin/env bash
# Regenerate the gpui-kit-themes plugin from the theme files in sources/gpui-kit.
# Needs python3 and Winc (the `winc` command) on PATH.
#
#   tools/build.sh          rebuild gpui-kit-themes/ in place
#   tools/build.sh --zip    also pack dist/ameenz7.gpui-kit-themes-<version>.zip
set -euo pipefail
cd "$(dirname "$0")/.."

VERSION="1.0.0"
PLUGIN="gpui-kit-themes"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

python3 -I tools/convert.py sources/gpui-kit "$work/vscode-ext" \
  --name gpui-kit-themes --display "gpui-kit Themes" --publisher ameenz7 \
  --version "$VERSION" --license Apache-2.0 --source "from gpui-kit (Longbridge)"

winc plugin import-vscode "$work/vscode-ext" -o "$work/plugin" \
  | grep -v 'Skipped .* rules or styles' || true

# Replace the generated parts; keep OVERVIEW.md and CHANGELOG.md.
rm -rf "$PLUGIN/themes"
cp -r "$work/plugin/themes" "$PLUGIN/themes"
cp "$work/plugin/plugin.json" "$PLUGIN/plugin.json"
cp sources/gpui-kit/LICENSE "$PLUGIN/LICENSE"

winc plugin check "$PLUGIN"

if [ "${1:-}" = "--zip" ]; then
  mkdir -p dist
  winc plugin pack "$PLUGIN" -o "dist/ameenz7.gpui-kit-themes-$VERSION.zip"
fi
