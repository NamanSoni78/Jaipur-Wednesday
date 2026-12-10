#!/usr/bin/env bash
# w3 screenshot battery — BEFORE/AFTER pairs at identical camera+time.
# Usage: scripts/qa/w3_battery.sh <tag> <base_url>
# Shots land in research/qa/areas/w3-<tag>-<name>.png
set -u
TAG="${1:-before}"
BASE="${2:-http://localhost:3000}"
OUT="research/qa/areas"
mkdir -p "$OUT"

# Camera set per the W3 work order (work3.md §QA):
#  - hawa_golden: Hawa Mahal from Badi Chaupar pos=1450,1450 alt=30 t=17.5
#  - hawa_morning: same camera t=8 (BUG-0017: aim away from sun)
#  - johari_canyon: pos=1357,1525 alt=15 heading=200 (street canyon)
#  - palace_from_jantar: City Palace from Jantar Mantar pos=1115,1477 alt=35 heading=245
#  - gate_street: Chandpol Gate street level
#  - mi_road: MI Road modern edge
#  - albert: Albert Hall golden hour
#  - night_bazaar: t=2 alt=20 Johari (warm window read)
# alt = WORLD Y. Terrain in the walled city ~435-450 m abs; world Y = abs - 411ish.
# Walled-city ground worldY ~ 25; so alt=30..35 gives AGL ~5-10 m street shots.
POSITIONS=(
  "hawa_golden|?auto=1&t=17.5&pr=0.5&rd=1200&pos=1450,1450&alt=63&heading=270"
  "hawa_morning|?auto=1&t=8&pr=0.5&rd=1200&pos=1450,1450&alt=63&heading=270"
  "johari_canyon|?auto=1&t=17.5&pr=0.5&rd=1200&pos=1357,1525&alt=59&heading=200"
  "palace_from_jantar|?auto=1&t=17.5&pr=0.5&rd=1200&pos=1115,1477&alt=53&heading=245"
  "gate_street|?auto=1&t=17.5&pr=0.5&rd=1200&pos=335,1520&alt=61&heading=0"
  "mi_road|?auto=1&t=17.5&pr=0.5&rd=1200&pos=466,3013&alt=54&heading=180"
  "albert|?auto=1&t=17.5&pr=0.5&rd=1200&pos=1184,2996&alt=63&heading=0"
  "night_bazaar|?auto=1&t=2&pr=0.5&rd=1200&pos=1357,1525&alt=59&heading=200"
)

for entry in "${POSITIONS[@]}"; do
  name="${entry%%|*}"; query="${entry#*|}"
  url="${BASE}/${query}"
  echo "== $name"
  agent-browser open "$url" >/dev/null 2>&1
  ok=0
  for i in $(seq 1 40); do
    r="$(agent-browser eval "document.body.innerText.includes('UP / 0 Q')" 2>/dev/null)"
    if echo "$r" | grep -q "true"; then ok=1; break; fi
    sleep 2
  done
  [ "$ok" -eq 0 ] && echo "  WARN: stream not idle (continuing)"
  sleep 20   # settle frames (SWGL ~0.2-1 fps)
  agent-browser screenshot "$OUT/w3-${TAG}-${name}.png" >/dev/null 2>&1
  echo "  -> $OUT/w3-${TAG}-${name}.png ($(du -h "$OUT/w3-${TAG}-${name}.png" 2>/dev/null | cut -f1))"
done
echo "BATTERY DONE [$TAG]"
