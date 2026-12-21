#!/bin/bash
# Run against production builds on the same host with other workloads idle.
set -eu
export BENCH=1 TICKS=4 SLOT=day LOC=ramganj SHOT='^(establishing|shop_ne|lane_cross)$'
for PRESET in potato high; do
  export PRESET
  BASE="${BEFORE:-http://127.0.0.1:3155}" OUT="${ROOT:-tools/qa/ledger-v023/frames}/warm_before" MODE=baseline_v0234 node tools/qa/v023/capture.mjs
  BASE="${AFTER:-http://127.0.0.1:3158}" OUT="${ROOT:-tools/qa/ledger-v023/frames}/warm_after" MODE=iter12 node tools/qa/v023/capture.mjs
done
