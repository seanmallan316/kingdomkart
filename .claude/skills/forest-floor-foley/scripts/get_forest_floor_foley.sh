#!/bin/bash
# Download Forest Floor Foley Vol. 1 (benjaminkirk.itch.io, free, 200 WAVs, 128 MB) into OUT_DIR.
# Usage: bash get_forest_floor_foley.sh [OUT_DIR]   (default /tmp/forest-floor-foley)
# Licence: free for commercial/non-commercial games and videos. Never commit or re-share the WAVs/zip
# (no redistribution), never use them to train/test AI. Credit "Sounds by Benjamin Kirk" is appreciated.
# Needs allowed hosts: itch.io, benjaminkirk.itch.io, itchio-mirror.cb031a832f44726753d6267436f3b414.r2.cloudflarestorage.com
set -euo pipefail
OUT="${1:-/tmp/forest-floor-foley}"
G=https://benjaminkirk.itch.io/forest-floor-foley-vol-1
UPLOAD_ID=21066945
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
if [ -d "$OUT/Forest Floor Foley Vol. 1" ]; then echo "already here: $OUT/Forest Floor Foley Vol. 1"; exit 0; fi
# itch.io sits behind Cloudflare and sometimes answers 522: retry
fetch() { local i c; for i in 1 2 3 4 5 6; do c=$(curl -sS -b "$W/ck" -c "$W/ck" -A "Mozilla/5.0" -w "%{http_code}" "$@" || true); [ "${c: -3}" = 200 ] && return 0; sleep 10 2>/dev/null || timeout 10 tail -f /dev/null || true; done; return 1; }
csrf() { grep -oE 'csrf_token[^>]*content="[^"]+"|name="csrf_token" value="[^"]+"' "$1" | head -1 | grep -oE '"[^"]+"$' | tr -d '"'; }
fetch -o "$W/p.html" "$G/purchase"                      # free / name-your-own-price page
fetch -o "$W/r.json" -X POST --data-urlencode "csrf_token=$(csrf "$W/p.html")" "$G/download_url"
DL=$(python3 -I -c "import json,sys;print(json.load(open(sys.argv[1]))['url'])" "$W/r.json")
fetch -o "$W/d.html" "$DL"                              # the "No thanks, just take me to the downloads" page
UP=$(grep -oE 'data-upload_id="[0-9]+"' "$W/d.html" | head -1 | grep -oE '[0-9]+' || echo $UPLOAD_ID)
T=$(csrf "$W/d.html")
for i in 1 2 3 4; do  # the file link lives 60 s: ask, then download at once
  fetch -o "$W/f.json" -X POST --data-urlencode "csrf_token=$T" "$G/file/$UP?source=game_download" || true
  URL=$(python3 -I -c "import json,sys;print(json.load(open(sys.argv[1])).get('url',''))" "$W/f.json" 2>/dev/null || true)
  [ -n "$URL" ] && curl -sS -f -o "$W/pack.zip" "$URL" && break
  echo "retrying ($i)..." >&2
done
[ -s "$W/pack.zip" ] || { echo "download failed (check allowed hosts above; the storage host may have changed: it is in f.json)" >&2; exit 1; }
mkdir -p "$OUT"; unzip -q -o "$W/pack.zip" -d "$OUT"
echo "ok: $(find "$OUT" -name '*.wav' | wc -l) WAVs in $OUT/Forest Floor Foley Vol. 1"
