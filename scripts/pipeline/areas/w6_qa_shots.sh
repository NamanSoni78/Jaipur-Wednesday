#!/usr/bin/env bash
# w6_qa_shots.sh — W6 before/after screenshot battery.
# usage: w6_qa_shots.sh <port> <tag> [outdir]
#   port 3000 = AFTER (fleet/w6), 3001 = BEFORE (main worktree)
# Day shots use ao=0&bloom=0 (BUG-0018 SWGL day white-out workaround);
# night shots keep the full look per the QA convention.
set -u
PORT="${1:?port}"
TAG="${2:?tag}"
OUT="${3:-research/qa/areas}"
mkdir -p "$OUT"

shot() {  # name  url
  local name="$1"; local url="$2"
  agent-browser open "$url" >/dev/null 2>&1
  local r=""
  for i in $(seq 1 100); do
    r="$(agent-browser eval "document.body && document.body.innerText ? document.body.innerText.includes('UP / 0 Q') : false" 2>/dev/null)"
    [ "$r" = "true" ] && break
    sleep 2
  done
  sleep 75   # settle frames (SWGL ~0.2-1 fps)
  agent-browser screenshot "$OUT/${TAG}-${name}.png" >/dev/null 2>&1
  echo "shot: ${TAG}-${name}.png (streamed=${r})"
}

B="http://localhost:${PORT}"

# 1. Jaipur Junction facade from the forecourt (golden hour, straight-on)
shot station-facade "$B/?t=17.5&pr=0.5&rd=1200&ao=0&bloom=0&pos=-2122,3100&alt=70&heading=180&auto=1"
# 2. same, night (full postfx)
shot station-night "$B/?t=2&pr=0.5&rd=1200&pos=-2122,3100&alt=70&heading=180&auto=1"
# 3. Civil Lines bungalow lane under trees
shot civil-lines "$B/?t=17.5&pr=0.5&rd=1200&ao=0&bloom=0&pos=-1830,2700&alt=78&heading=330&auto=1"
# 4. Ajmer Road strip
shot ajmer-road "$B/?t=17.5&pr=0.5&rd=1200&ao=0&bloom=0&pos=-790,3085&alt=56&heading=122&auto=1"
# 5. Bani Park lane
shot bani-park "$B/?t=17.5&pr=0.5&rd=1200&ao=0&bloom=0&pos=-2050,1900&alt=75&heading=100&auto=1"
# 6. rail corridor godowns (from above)
shot rail-corridor "$B/?t=17.5&pr=0.5&rd=1200&ao=0&bloom=0&pos=-3230,2760&alt=72&heading=137&auto=1"
# 7. platforms from the throat
shot platforms "$B/?t=17.5&pr=0.5&rd=1200&ao=0&bloom=0&pos=-2540,3135&alt=66&heading=140&auto=1"
echo "done: $TAG"
