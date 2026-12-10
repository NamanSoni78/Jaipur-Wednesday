#!/usr/bin/env bash
# W7 QA gate: run the BUG-0011 UV harness across ALL 400 chunks (ring 1).
# The harness itself tests one chunk per invocation (args: i j ring).
# Usage: bash scripts/pipeline/areas/a7_uv_all.sh  ->  /tmp/a7-uv-all.log
set -u
cd "$(dirname "$0")/../../.." || exit 1
LOG=/tmp/a7-uv-all.log
: > "$LOG"
pass=0; fail=0
for i in $(seq 0 19); do
  for j in $(seq 0 19); do
    out="$(node scripts/qa/test_worker_uvs.js "$i" "$j" 1 2>&1)"
    if echo "$out" | tail -1 | grep -q "PASS"; then
      pass=$((pass+1))
    else
      fail=$((fail+1))
      echo "FAIL c${i}_${j}" >> "$LOG"
      echo "$out" | tail -5 >> "$LOG"
    fi
  done
done
echo "UV ALL-CHUNKS: $pass PASS / $fail FAIL (of 400)" | tee -a "$LOG"
