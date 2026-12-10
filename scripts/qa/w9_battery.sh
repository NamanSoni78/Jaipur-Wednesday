#!/usr/bin/env bash
# w9_battery.sh — W9 BEFORE/AFTER screenshot battery (area a9, Galtaji & Eastern Edge).
# Usage: scripts/qa/w9_battery.sh <before|after> [base_url]
# Shots land in research/qa/areas/w9-<phase>-<name>.png
set -u
PHASE="${1:?usage: w9_battery.sh before|after}"
BASE="${2:-http://localhost:3000}"
OUTDIR="research/qa/areas"
mkdir -p "$OUTDIR"

# Camera notes (terrain values from heightmap, alt = WORLD Y = terrain + AGL):
#  galtaji gorge plateau ~90m; NE rim ~133m; camera W of temple looking E (heading 90)
#  puts the 17:30 sun BEHIND the camera, light on the pavilions (BUG-0017 discipline).
POSITIONS=(
  "galta_gorge|?auto=1&t=17.5&pos=3700,1380&alt=105&heading=90&rd=1200&fog=0.35&pr=0.5&ao=0&bloom=0"
  "galta_kund|?auto=1&t=10&pos=3785,1370&alt=96&heading=95&rd=1000&fog=0.4&pr=0.5&ao=0&bloom=0"
  "galta_approach|?auto=1&t=16.8&pos=3690,1330&alt=97&heading=70&rd=1000&fog=0.35&pr=0.5&ao=0&bloom=0"
  "galta_night|?auto=1&t=22&pos=3780,1380&alt=100&heading=90&rd=600&fog=0.3&pr=0.5"
  "village_lane|?auto=1&t=12&pos=2870,1540&alt=82&heading=30&rd=900&fog=0.4&pr=0.5&ao=0&bloom=0"
  "village_night|?auto=1&t=2&pos=2870,1540&alt=85&heading=30&rd=900&fog=0.5&pr=0.5"
  "border_fade|?auto=1&t=10&pos=3700,1500&alt=390&heading=90&rd=2000&fog=0.35&pr=0.5&ao=0&bloom=0"
  "mandir_vinayak|?auto=1&t=12&pos=2851,1350&alt=85&heading=180&rd=900&fog=0.4&pr=0.5&ao=0&bloom=0"
  "school_hera|?auto=1&t=12&pos=3208,1400&alt=95&heading=180&rd=900&fog=0.4&pr=0.5&ao=0&bloom=0"
)

for entry in "${POSITIONS[@]}"; do
  name="${entry%%|*}"; query="${entry#*|}"
  url="${BASE}/${query}"
  echo "== $name"
  agent-browser open "$url" >/dev/null 2>&1
  ok=0
  for i in $(seq 1 45); do
    r="$(agent-browser eval "document.body.innerText.includes('UP / 0 Q')" 2>/dev/null)"
    if echo "$r" | grep -q "true"; then ok=1; break; fi
    sleep 2
  done
  [ "$ok" -eq 0 ] && echo "  WARN: stream not idle (continuing)"
  sleep 20   # settle frames (SWGL ~0.2-1 fps, need a few presents)
  agent-browser screenshot "$OUTDIR/w9-${PHASE}-${name}.png" >/dev/null 2>&1
  echo "  -> $OUTDIR/w9-${PHASE}-${name}.png ($(du -h "$OUTDIR/w9-${PHASE}-${name}.png" 2>/dev/null | cut -f1))"
done
echo "BATTERY ${PHASE} DONE"
