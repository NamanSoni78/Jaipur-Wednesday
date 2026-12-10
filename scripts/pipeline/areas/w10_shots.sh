#!/usr/bin/env bash
# w10_shots.sh — W10 screenshot battery for area a10 QA.
# Usage: scripts/pipeline/areas/w10_shots.sh before|after
# Shots land in research/qa/areas/w10-<phase>-<name>.png
# Polls the HUD STREAM line until the chunk queue drains ("UP / 0 Q"),
# then settles and captures. SWGL day shots use ao=0&bloom=0 (BUG-0018).
set -u
PHASE="${1:-before}"
BASE="${2:-http://localhost:3000}"
SCRIPTDIR="$(cd "$(dirname "$0")" && pwd)"
OUTDIR="$(cd "$SCRIPTDIR/../../.." && pwd)/research/qa/areas"
mkdir -p "$OUTDIR"

# alt = world-Y = ground elevation (from heightmap) + AGL.
# Ground: (2200,2200)=65.9  (2600,1500)=67.8  (1621,2472)=62.2  (2199,2357)=61.5
#         (2577,2199)=70.0  (1971,2641)=61.0  (2567,1475)=66.2  (2197,1469)=55.2
#         (1800,1522)=59.0  (1867,3712)=61.5  (2558,2642)=67.0  (2694,3914)=68.6
#         (1620,2741)=61.8  (2286,2024)=65.4  (2530,1871)=71.2
if [ "$PHASE" = "before" ]; then
POSITIONS=(
  "market-golden|?auto=1&t=17.5&pos=2200,2200&alt=81&heading=82&rd=900&fog=0.35&pr=0.5&ao=0&bloom=0"
  "slab-aerial|?auto=1&t=10&pos=2600,1500&alt=128&heading=180&rd=1000&fog=0.3&pr=0.5&ao=0&bloom=0"
  "kali-courtyard|?auto=1&t=17.5&pos=1621,2472&alt=84&heading=265&rd=800&fog=0.35&pr=0.5&ao=0&bloom=0"
  "night-market|?auto=1&t=2&pos=2200,2200&alt=81&heading=82&rd=900&fog=0.5&pr=0.5"
  "miroad-golden|?auto=1&t=17.5&pos=2199,2357&alt=77&heading=263&rd=900&fog=0.35&pr=0.5&ao=0&bloom=0"
)
else
POSITIONS=(
  "market-golden|?auto=1&t=17.5&pos=2200,2200&alt=81&heading=82&rd=900&fog=0.35&pr=0.5&ao=0&bloom=0"
  "slab-aerial|?auto=1&t=10&pos=2600,1500&alt=128&heading=180&rd=1000&fog=0.3&pr=0.5&ao=0&bloom=0"
  "kali-courtyard|?auto=1&t=17.5&pos=1621,2472&alt=84&heading=265&rd=800&fog=0.35&pr=0.5&ao=0&bloom=0"
  "night-market|?auto=1&t=2&pos=2200,2200&alt=81&heading=82&rd=900&fog=0.5&pr=0.5"
  "miroad-golden|?auto=1&t=17.5&pos=2199,2357&alt=77&heading=263&rd=900&fog=0.35&pr=0.5&ao=0&bloom=0"
  "s01-metro-lane|?auto=1&t=17.5&pos=2567,1475&alt=81&heading=82&rd=700&fog=0.35&pr=0.5&ao=0&bloom=0"
  "s02-balaji|?auto=1&t=17.5&pos=2577,2199&alt=85&heading=262&rd=700&fog=0.35&pr=0.5&ao=0&bloom=0"
  "s03-metro-1513|?auto=1&t=17.5&pos=2197,1469&alt=70&heading=180&rd=700&fog=0.35&pr=0.5&ao=0&bloom=0"
  "s04-pocket|?auto=1&t=17.5&pos=1800,1522&alt=74&heading=90&rd=700&fog=0.35&pr=0.5&ao=0&bloom=0"
  "s05-temple-st|?auto=1&t=17.5&pos=1971,2641&alt=76&heading=189&rd=700&fog=0.35&pr=0.5&ao=0&bloom=0"
  "s06-behlol|?auto=1&t=17.5&pos=2286,2024&alt=80&heading=200&rd=700&fog=0.35&pr=0.5&ao=0&bloom=0"
  "s07-gulzar|?auto=1&t=17.5&pos=2530,1871&alt=86&heading=180&rd=700&fog=0.35&pr=0.5&ao=0&bloom=0"
  "s08-anandpuri|?auto=1&t=17.5&pos=1867,3712&alt=77&heading=90&rd=700&fog=0.35&pr=0.5&ao=0&bloom=0"
  "s09-sanjay|?auto=1&t=17.5&pos=2558,2642&alt=82&heading=170&rd=700&fog=0.35&pr=0.5&ao=0&bloom=0"
  "s10-bhagsingh|?auto=1&t=17.5&pos=2694,3914&alt=84&heading=180&rd=700&fog=0.35&pr=0.5&ao=0&bloom=0"
)
fi

for entry in "${POSITIONS[@]}"; do
  name="${entry%%|*}"; query="${entry#*|}"
  url="${BASE}/${query}"
  out="${OUTDIR}/w10-${PHASE}-${name}.png"
  echo "== $PHASE/$name"
  agent-browser open "$url" >/dev/null 2>&1
  ok=0
  for i in $(seq 1 40); do
    r="$(agent-browser eval "document.body.innerText.includes('UP / 0 Q')" 2>/dev/null)"
    if echo "$r" | grep -q "true"; then ok=1; break; fi
    sleep 3
  done
  [ "$ok" -eq 0 ] && echo "  WARN: stream not idle (continuing)"
  sleep 18   # settle frames (SWGL ~0.2-1 fps)
  agent-browser screenshot "$out" >/dev/null 2>&1
  echo "  -> $out ($(du -h "$out" 2>/dev/null | cut -f1))"
done
echo "BATTERY [$PHASE] DONE"
