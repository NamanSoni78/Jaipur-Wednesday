#!/usr/bin/env bash
# W2 AFTER QA battery — same cameras/times as the BEFORE shots (table in
# fleet/reports/w2-analysis.md §QA) + 4 closeups (Jaivana plaza, godowns,
# west-shore ghats, bight north-shore ghats).
# Shots land in research/qa/areas/w2-after-*.png (committed evidence).
set -u
BASE="${1:-http://localhost:3000}"
OUT="$(dirname "$0")"
mkdir -p "$OUT"

POSITIONS=(
  "w2-after-jaigarh_wall|?auto=1&t=17.5&pos=1200,-3500&alt=180&heading=303&fog=0.35&pr=0.5&ao=0&bloom=0"
  "w2-after-kanak|?auto=1&t=10&pos=1678,-3366&alt=90&heading=175&fog=0.35&pr=0.5&ao=0&bloom=0"
  "w2-after-jalmahal_dawn|?auto=1&t=6.5&pos=1900,-2300&alt=25&heading=90&fog=0.35&pr=0.5&ao=0&bloom=0"
  "w2-after-village_night|?auto=1&t=2&pos=3820,-2700&alt=35&heading=185&fog=0.5&pr=0.5"
  "w2-after-jaivana_plaza|?auto=1&t=9.0&pos=565,-3905&alt=225&heading=318&fog=0.35&pr=0.5&ao=0&bloom=0"
  "w2-after-godowns|?auto=1&t=9.5&pos=540,-3720&alt=200&heading=146&fog=0.35&pr=0.5&ao=0&bloom=0"
  "w2-after-ghats_west|?auto=1&t=8.5&pos=1750,-2600&alt=35&heading=270&fog=0.3&pr=0.5&ao=0&bloom=0"
  "w2-after-ghats_bight|?auto=1&t=8.7&pos=1900,-3105&alt=30&heading=195&fog=0.3&pr=0.5&ao=0&bloom=0"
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
  agent-browser screenshot "$OUT/${name}.png" >/dev/null 2>&1
  echo "  -> $OUT/${name}.png ($(du -h "$OUT/${name}.png" 2>/dev/null | cut -f1))"
done
echo "W2 AFTER BATTERY DONE"
