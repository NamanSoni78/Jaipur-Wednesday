#!/usr/bin/env bash
# W7 BEFORE/AFTER screenshot battery — a7 South Jaipur & C-Scheme.
# Usage: scripts/pipeline/areas/a7_battery.sh before|after
# Shots land in research/qa/areas/w7-{before|after}-<name>.png
set -u
STAGE="${1:-before}"
BASE="http://localhost:3000"
OUT="/home/z/my-project/jaipur-wednesday/research/qa/areas"
cd "$(dirname "$0")/../../../.." || exit 1
mkdir -p "$OUT"

# alt = WORLD Y = ground at camera XZ + AGL (BUG-0017 lesson).
# Day shots: morning t=8 (east sun behind west-facing cams), ao=0 bloom=0
# (SWGL white-out workaround, BUG-0018). Night shot keeps full postfx.
# pr=0.5 halves SWGL cost. fog 0.35 day / 0.5 night.
POSITIONS=(
  "statue_circle|?auto=1&t=8.0&pos=52,3923&alt=74&heading=0&pr=0.5&rd=1200&fog=0.35&ao=0&bloom=0"
  "circle_e|?auto=1&t=8.0&pos=170,3925&alt=54&heading=270&pr=0.5&rd=1200&fog=0.35&ao=0&bloom=0"
  "circle_se|?auto=1&t=8.0&pos=150,3820&alt=100&heading=225&pr=0.5&rd=1200&fog=0.35&ao=0&bloom=0"
  "cscheme_lane|?auto=1&t=8.0&pos=-230,3800&alt=72&heading=0&pr=0.5&rd=1200&fog=0.35&ao=0&bloom=0"
  "surya|?auto=1&t=8.0&pos=900,3950&alt=86&heading=10&pr=0.5&rd=1200&fog=0.35&ao=0&bloom=0"
  "sagar|?auto=1&t=8.0&pos=-997,3480&alt=78&heading=180&pr=0.5&rd=1200&fog=0.35&ao=0&bloom=0"
  "park_air|?auto=1&t=8.0&pos=480,3640&alt=170&heading=165&pr=0.5&rd=1200&fog=0.35&ao=0&bloom=0"
  "hospital_night|?auto=1&t=2.0&pos=500,3770&alt=74&heading=85&pr=0.5&rd=1200&fog=0.5"
)

for entry in "${POSITIONS[@]}"; do
  name="${entry%%|*}"; query="${entry#*|}"
  url="${BASE}/${query}"
  out="${OUT}/w7-${STAGE}-${name}.png"
  echo "== ${STAGE}/${name}"
  agent-browser open "$url" >/dev/null 2>&1
  ok=0
  for i in $(seq 1 50); do
    r="$(agent-browser eval "document.body.innerText.includes('UP / 0 Q')" 2>/dev/null)"
    if echo "$r" | grep -q "true"; then ok=1; break; fi
    sleep 2
  done
  if [ "$ok" -eq 1 ]; then
    sleep 6
    r2="$(agent-browser eval "document.body.innerText.includes('UP / 0 Q')" 2>/dev/null)"
    echo "$r2" | grep -q "true" || echo "  WARN: queue refilled after idle"
  fi
  [ "$ok" -eq 0 ] && echo "  WARN: stream not idle (continuing)"
  sleep 24
  agent-browser screenshot "$out" >/dev/null 2>&1
  echo "  -> $out ($(du -h "$out" 2>/dev/null | cut -f1))"
done
echo "BATTERY ${STAGE} DONE"
