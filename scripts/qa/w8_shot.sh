#!/usr/bin/env bash
# w8_shot.sh — capture one QA screenshot from the Jaipur Wednesday lab.
# Usage: w8_shot.sh <name> <query> [outsubdir]
# Polls HUD until "UP / 0 Q" (queue drained) then settles for software-GL presents.
set -u
NAME="$1"; QUERY="$2"; SUB="${3:-w8}"
BASE="http://localhost:3000"
OUT="/home/z/my-project/Jaipur-Wednesday/research/qa/areas/$SUB"
mkdir -p "$OUT"
URL="$BASE/$QUERY"
echo "== $NAME -> $OUT/$NAME.png"
agent-browser open "$URL" >/dev/null 2>&1
ok=0
for i in $(seq 1 40); do
  r="$(agent-browser eval "document.body.innerText.includes('UP / 0 Q')" 2>/dev/null)"
  if echo "$r" | grep -q "true"; then ok=1; break; fi
  sleep 2
done
[ "$ok" -eq 0 ] && echo "  WARN: stream not idle (continuing)"
sleep 20   # settle: SWGL ~0.2-1 fps needs several presents
agent-browser screenshot "$OUT/$NAME.png" >/dev/null 2>&1
ls -la "$OUT/$NAME.png" 2>/dev/null || echo "  FAIL: no screenshot"
