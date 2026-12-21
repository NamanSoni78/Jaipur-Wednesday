"""Measure vertical contrast at the Ramganj kerb and adjoining slab seam."""
from io import BytesIO
from pathlib import Path
import hashlib
import json
import statistics
import subprocess

from PIL import Image

root = Path("research/qa/part6-w6/streetlife")
ledger = Path("tools/qa/ledger-v023/ledger.jsonl")
hashes = {(r["run"], Path(r["path"]).name): r["sha256"]
          for r in map(json.loads, ledger.read_text().splitlines())}


def contrast(source, box):
    # Median peak vertical brightness step across columns. This measures
    # visibility of the edge, not a change in physical height.
    l, t, r, b = box
    y8 = source.convert("L").load()
    return statistics.median(max(abs(y8[x, y+1] - y8[x, y]) for y in range(t, b-1))
                             for x in range(l, r))


for slot in ("day", "golden"):
    path = root / f"ramganj__lane_east__high__{slot}.png"
    for run in ("pass12", "pass14"):
        data = (subprocess.check_output(["git", "show", f"90990ac7:{path}"])
                if run == "pass12" else path.read_bytes())
        assert hashlib.sha256(data).hexdigest() == hashes[run, path.name]
        with Image.open(BytesIO(data)) as frame:
            assert frame.size == (1280, 800)
            print(slot, run, "kerb", contrast(frame, (765, 495, 820, 518)),
                  "seam", contrast(frame, (630, 515, 740, 542)))
