#!/usr/bin/env bash
# QA screenshot battery V2 — camera positions via the QA lab URL params.
# Usage: scripts/qa/run_battery_v2.sh [base_url]
# Shots land in /tmp/qa/<name>.png. Polls the HUD STREAM line until the
# chunk queue drains ("UP / 0 Q") or timeout, then settles and screenshots.
set -u
BASE="${1:-http://localhost:3000}"
OUT=/tmp/qa
mkdir -p "$OUT"

# morning sun (east) behind west-looking cameras; night shots after 21:00.
# pr=0.5 halves GPU cost on software GL; fog ~0.35 keeps facades readable.
# NOTE: alt is WORLD Y (0 = lowest terrain), NOT meters-above-ground.
# alt values = ground elevation at the camera XZ + desired AGL (BUG-0017 fix).
POSITIONS=(
  "hawa_aerial|?auto=1&t=8.5&pos=1420,1477&alt=91&heading=258&fog=0.35&pr=0.5&ao=0&bloom=0"
  "hawa_hero|?auto=1&t=8.6&pos=1408,1477&alt=65&heading=270&rd=900&fog=0.4&pr=0.5&ao=0&bloom=0"
  "hawa_street|?auto=1&t=8.7&pos=1432,1477&alt=64&heading=268&rd=1200&fog=0.45&pr=0.5&ao=0&bloom=0"
  "badi_chaupar|?auto=1&t=9.0&pos=1620,1420&alt=80&heading=288&fog=0.35&pr=0.5&ao=0&bloom=0"
  "man_sagar|?auto=1&t=9.2&pos=2110,-2300&alt=61&heading=265&fog=0.35&pr=0.5&ao=0&bloom=0"
  "nahargarh|?auto=1&t=9.5&pos=-60,300&alt=255&heading=35&fog=0.35&pr=0.5&ao=0&bloom=0"
  "fort_walls|?auto=1&t=9.3&pos=-180,560&alt=228&heading=10&rd=1100&fog=0.35&pr=0.5&ao=0&bloom=0"
  "johari_night|?auto=1&t=21.2&pos=1260,1560&alt=61&heading=48&rd=1200&fog=0.5&pr=0.5"
  "miroad_night|?auto=1&t=21.5&pos=1310,2350&alt=69&heading=350&rd=1400&fog=0.5&pr=0.5"
)

for entry in "${POSITIONS[@]}"; do
  name="${entry%%|*}"; query="${entry#*|}"
  url="${BASE}/${query}"
  echo "== $name"
  agent-browser open "$url" >/dev/null 2>&1
  ok=0
  for i in $(seq 1 30); do
    r="$(agent-browser eval "document.body.innerText.includes('UP / 0 Q')" 2>/dev/null)"
    if echo "$r" | grep -q "true"; then ok=1; break; fi
    sleep 2
  done
  [ "$ok" -eq 0 ] && echo "  WARN: stream not idle (continuing)"
  sleep 18   # settle frames (SWGL ~0.2-1 fps, need a few presents)
  agent-browser screenshot "$OUT/${name}.png" >/dev/null 2>&1
  echo "  -> $OUT/${name}.png ($(du -h "$OUT/${name}.png" 2>/dev/null | cut -f1))"
done
echo "BATTERY DONE"
