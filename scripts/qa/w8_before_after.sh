#!/usr/bin/env bash
# w8_before_after.sh — BEFORE/AFTER QA shot battery for W8 (area a8).
# Usage: w8_before_after.sh before|after [base_url]
# Camera convention: alt = ground(X,Z) + AGL (run_battery_v2 convention; the
# work order's literal alt values are world-Y and put cameras under terrain).
set -u
WHEN="$1"; BASE="${2:-http://localhost:3000}"
OUT="/home/z/my-project/Jaipur-Wednesday/research/qa/areas/$WHEN"
mkdir -p "$OUT"
COMMON="auto=1&pr=0.5&fog=0.35"
SHOTS=(
  "jalmahal_south_gold|t=17.5&rd=1200&pos=2000,-2100&alt=36&heading=0&ao=0&bloom=0"
  "jalmahal_south_dawn|t=6.5&rd=1200&pos=2000,-2100&alt=36&heading=0&ao=0&bloom=0"
  "causeway_drive|t=17.5&rd=1200&pos=1900,-2200&alt=32&heading=180&ao=0&bloom=0"
  "market_street|t=9.5&rd=900&pos=2195,1016&alt=61&heading=4&ao=0&bloom=0"
  "workshop_edge|t=9.5&rd=900&pos=2690,-1380&alt=43&heading=0&ao=0&bloom=0"
  "lake_night|t=2&rd=1200&pos=2050,-2035&alt=42&heading=0&fog=0.5"
  "lake_south_view|t=17.5&rd=2600&pos=2100,-2350&alt=48&heading=165&ao=0&bloom=0"
)
for entry in "${SHOTS[@]}"; do
  name="${entry%%|*}"; query="${entry#*|}"
  url="$BASE/?$COMMON&$query"
  echo "== $name"
  agent-browser open "$url" >/dev/null 2>&1
  ok=0
  for i in $(seq 1 40); do
    r="$(agent-browser eval "document.body.innerText.includes('UP / 0 Q')" 2>/dev/null)"
    if echo "$r" | grep -q "true"; then ok=1; break; fi
    sleep 2
  done
  [ "$ok" -eq 0 ] && echo "  WARN: stream not idle (continuing)"
  sleep 20
  agent-browser screenshot "$OUT/${name}.png" >/dev/null 2>&1
  sz=$(du -h "$OUT/${name}.png" 2>/dev/null | cut -f1)
  echo "  -> $OUT/${name}.png ($sz)"
done
echo "$WHEN BATTERY DONE"
