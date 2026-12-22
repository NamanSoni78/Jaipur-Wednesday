#!/usr/bin/env bash
set -euo pipefail
REPO_DIR="${REPO_DIR:-$(pwd)}"
cd "$REPO_DIR"
export PATH="$HOME/.local/node22/bin:$PATH"
PORT=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.2",0)); print(s.getsockname()[1]); s.close()')
npx next start -H 127.0.0.2 -p "$PORT" >/tmp/n07_srv_"$PORT".log 2>&1 &
SRV=$!
trap 'kill "$SRV" 2>/dev/null || true' EXIT
for _ in $(seq 1 40); do
  if curl -sf "http://127.0.0.2:$PORT/jw/manifest" >/dev/null; then
    break
  fi
  sleep 0.5
done
NODE_PATH="$HOME/.local/pw/node_modules" \
  BASE="http://127.0.0.2:$PORT" \
  BENCH=1 TICKS=2 MESA=1 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 \
  xvfb-run -a -s "-screen 0 1280x800x24" \
  node --experimental-strip-types "${CAPTURE_SCRIPT:-tools/qa/v023/capture.mjs}"
