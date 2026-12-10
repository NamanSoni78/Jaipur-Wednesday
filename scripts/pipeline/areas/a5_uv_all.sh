#!/usr/bin/env bash
# w5 QA: run the UV harness on ALL 400 chunks (SHARED_RULES gate: 400/400 PASS).
# Default harness tests one chunk; this loops i=0..19 j=0..19 ring 1.
set -u
cd "$(dirname "$0")/../../.." 2>/dev/null || cd "$(git rev-parse --show-toplevel)"
pass=0; fail=0; failed=""
for i in $(seq 0 19); do
  for j in $(seq 0 19); do
    out=$(node scripts/qa/test_worker_uvs.js "$i" "$j" 1 2>&1 | tail -1)
    if echo "$out" | grep -q "UV QA: PASS"; then
      pass=$((pass+1))
    else
      fail=$((fail+1)); failed="$failed c${i}_${j}:$out"
    fi
  done
  echo "row i=$i done (pass=$pass fail=$fail)"
done
echo "UV QA ALL: $pass PASS / $fail FAIL"
[ "$fail" -eq 0 ] || { echo "FAILURES:$failed"; exit 1; }
