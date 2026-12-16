#!/usr/bin/env bash
set -u
export PATH="/tmp/node22/bin:$PATH"
cd /working_dir/c_b311ba7dcaecc080/Jaipur-Wednesday

ensure_server() {
  if ! curl -s -o /dev/null http://127.0.0.2:3011/; then
    nohup npx next start -H 127.0.0.2 -p 3011 >/tmp/next_w9.log 2>&1 </dev/null &
    for i in $(seq 1 30); do
      curl -s -o /dev/null http://127.0.0.2:3011/ && break
      sleep 0.5
    done
  fi
}

run_set() {
  local setname="$1"
  local waitms="${2:-75000}"
  echo "=== START SET: $setname ($(date -u +%H:%M:%S)) ==="
  for attempt in $(seq 1 30); do
    ensure_server
    W9_URL=http://127.0.0.2:3011 node research/qa/part5-w9/capture_w9.mjs \
      --set "$setname" --out research/qa/part5-w9/final --skip-existing --wait "$waitms"
    rc=$?
    if [ "$rc" -eq 0 ]; then
      echo "=== COMPLETE SET: $setname ($(date -u +%H:%M:%S)) ==="
      return 0
    fi
    echo "Retry $attempt for $setname (rc=$rc)..."
    sleep 3
  done
}

run_set grid_day 75000
run_set closeups 75000
run_set skylines 85000
run_set debt 75000
run_set grid_golden 75000
run_set grid_night 75000
echo "=== ALL_173_CAPTURES_DONE ($(date -u +%H:%M:%S)) ==="
