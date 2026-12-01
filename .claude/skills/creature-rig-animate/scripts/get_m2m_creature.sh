#!/usr/bin/env bash
# Fetch Mesh2Motion's CC0 rig, model, body variations and animation GLBs for one creature type.
# Usage: bash get_m2m_creature.sh <horse|fox|dragon|bird|shark|snake|spider|kaiju|human> [out_dir]
# Tested 2026-12-01 against github.com/Mesh2Motion/mesh2motion-app (main).
set -euo pipefail
T="${1:?creature type}"; OUT="${2:-/tmp/m2m-$T}"
W=$(mktemp -d)
git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/Mesh2Motion/mesh2motion-app.git "$W/r"
cd "$W/r"
git ls-tree -d --name-only HEAD:static/assets | grep -qx "$T" || { echo "unknown type; have: $(git ls-tree -d --name-only HEAD:static/assets | tr '\n' ' ')"; exit 1; }
git checkout -q HEAD -- "static/assets/$T" LICENSE-CC0.MD
mkdir -p "$OUT" && cp -r "static/assets/$T/." "$OUT/" && cp LICENSE-CC0.MD "$OUT/"
rm -rf "$W"
echo "Saved to $OUT:"; ls -R "$OUT" | head -60
