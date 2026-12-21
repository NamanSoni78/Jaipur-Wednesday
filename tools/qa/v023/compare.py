"""Produce an offline six-location comparison from committed native captures."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
parser.add_argument("--junction-only", action="store_true", help="Only the daylight and golden-hour views of the Ramganj turn")
args = parser.parse_args()

proof = Path("research/qa/part6-w6")
ledger = Path("tools/qa/ledger-v023/ledger.jsonl")
rows = [json.loads(line) for line in ledger.read_text().splitlines()]
lookup = {(row["run"], Path(row["path"]).name): row for row in rows}
shots = []
for path in sorted(proof.glob("*/*.png"), key=lambda p: ("lane_east__high__day" not in p.name, p.parent.name != "streetlife", p.name)):
    if args.junction_only and not path.name.startswith("ramganj__lane_east__"):
        continue
    before = lookup["pass12", path.name]
    after = lookup["pass14", path.name]
    for key in ("camera", "slot", "preset", "size", "location", "pose"):
        assert before[key] == after[key], (path.name, key)
    for key in ("rd", "pr", "ticks", "warmup"):
        assert before["telemetry"][key] == after["telemetry"][key]
    images = []
    original = subprocess.check_output(["git", "show", f"90990ac7:{path.as_posix()}"])
    for png, row in [(original, before), (path.read_bytes(), after)]:
        assert hashlib.sha256(png).hexdigest() == row["sha256"]
        images.append("data:image/png;base64," + base64.b64encode(png).decode())
    label = " · ".join(after[k].replace("_", " ").title() for k in ("location", "pose", "slot"))
    shots.append([label, *images])

assert len(shots) == (2 if args.junction_only else 32)
template = Path(__file__).with_name("compare.html").read_text()
args.output.write_text(template.replace("/*SHOTS*/ []", json.dumps(shots)))
