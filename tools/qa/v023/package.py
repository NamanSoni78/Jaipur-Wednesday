"""Assemble reviewed captures. Run at repo root with the capture directory as argv[1]."""
import csv
import hashlib
import json
from pathlib import Path
from itertools import accumulate
import shutil
import sys

from PIL import Image

root = Path(sys.argv[1])
proof = Path("research/qa/part6-w6")
ledger = Path("tools/qa/ledger-v023")
review = {}
expected = {}
if len(sys.argv) > 2:
    review = json.loads(Path(sys.argv[2]).read_text())
else:
    for line in (ledger / "ledger.jsonl").read_text().splitlines():
        record = json.loads(line)
        path = Path(record["path"])
        key = record["run"] + "/" + path.stem
        expected[key] = record["sha256"]
        review[key] = [record[k] for k in ("verdict", "score_self", "what_was_wrong", "fix_applied")]
        review[key].append(path.parent.name if proof in path.parents else "")
copies = []
rows = []
source = {}
for directory, phase in (("audit", "baseline_v0234"), ("before", "baseline_v0234"),
                         ("trial", "iter1"), ("after", "iter2"), ("final", "iter3"), ("repair", "iter4"),
                         ("tiles", "iter5"), ("iron", "iter5"),
                         ("warm_before", "baseline_v0234"), ("warm_after", "iter5"),
                         ("refresh", "iter6"), ("textiles", "iter7"),
                         ("latest/warm_before", "baseline_v0234"), ("latest/warm_after", "iter7"),
                         ("closecow", "iter8"), ("roads9", "iter9"), ("roads10", "iter10"),
                         ("roadbench/warm_before", "baseline_v0234"), ("roadbench/warm_after", "iter10"),
                         ("repeat/warm_before", "baseline_v0234"), ("repeat/warm_after", "iter10"),
                         ("pass11", "iter11"), ("pass12", "iter12"),
                         ("bench12/warm_before", "baseline_v0234"), ("bench12/warm_after", "iter12"),
                         ("pass13", "iter13"), ("pass14", "iter14"),
                         ("bench14/warm_before", "baseline_v0234"), ("bench14/warm_after", "iter14")):
    for path in sorted((root/directory).glob("*__*.json")):
        data = json.loads(path.read_text())
        name = path.stem
        key = directory + "/" + name
        src = path.with_suffix(".png")
        assert data["sha256"] == hashlib.sha256(src.read_bytes()).hexdigest(), key
        assert data["size"] == [1280, 800] and data["pageErrors"] == 0
        assert data["pr"] == 1 and data["rd"] == 800
        dst = ledger / "frames" / directory / src.name
        if expected and expected.get(key) != data["sha256"]:
            raise ValueError("Fresh review required for " + key)
        rating = review.get(key)
        if not rating:
            raise ValueError("Unreviewed " + key)
        verdict, score, issue, fix, output = rating
        if output:
            dst = proof / output / src.name
            copies.append((src, dst))
        row = {k: data[k] for k in ("location", "pose", "kind", "slot", "preset", "size", "sha256", "pageErrors")}
        row.update(path=str(dst), phase=phase, run=directory, verdict=verdict, score_self=score,
                   what_was_wrong=issue, fix_applied=fix, life=data.get("life"),
                   camera=[data[k] for k in ("x", "y", "z", "heading", "pitch")],
                   telemetry=dict(rd=800, pr=1, draws=data["drawCalls"], tris=data["triangles"],
                                  ticks=data.get("ticks",1),warmup=data.get("warmup",0),
                                  renderMs=data["renderMsPerFrame"]))
        if directory == "audit" and row["location"] == "jal_mahal":
            row["timing_note"] = "SwiftShader async rAF, excluded from performance"
        rows.append(row)
        source[key] = row
if source.keys() != review.keys() or not rows:
    raise ValueError("Incomplete run set")
for src, dst in copies:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
ledger.mkdir(parents=True, exist_ok=True)
(ledger/"ledger.jsonl").write_text("".join(json.dumps(r, separators=(",", ":"))+"\n" for r in rows))

# Use the same centre crop for every orientation, slot and preset. The four
# shops share a 5.2 m footing but sit on different terrain heights.
def strip(file):
    with Image.open(file) as image:
        hist = image.crop((350, 410, 930, 540)).convert("L").histogram()
    total = sum(hist)
    return hist, sum(hist[:96])*100/total, sum(i*n for i, n in enumerate(hist))/total

with (proof/"pairs.csv").open("w") as out:
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["name","draws_before","draws_after","tris_before","tris_after","ms_before","ms_after",
                     "darkPct_before","darkPct_after","delta_pp","luma_before","luma_after","baseline_median","delta_below_median_pp","after_run"])
    for key, b in source.items():
        if b["run"] != "before":
            continue
        name = key.split("/")[1]
        a = source.get("textiles/"+name) or source.get("final/"+name)
        if not a:
            continue
        for field in ["camera","preset","slot","pose","location"]:
            assert b[field]==a[field], key
        numbers = [v["telemetry"][k] for k in ("draws","tris","renderMs") for v in (b,a)]
        if b["pose"] in ("shop_nw","shop_ne","shop_sw","shop_se"):
            h0,d0,l0=strip(root/"before"/(name+".png"))
            h1,d1,l1=strip(root/"final"/(name+".png"))
            # A second, exposure-relative threshold addresses nightfall saturation.
            m=next(i for i,n in enumerate(accumulate(h0)) if n*2 >= sum(h0))
            delta=100*(sum(h1[:m])-sum(h0[:m]))/sum(h0)
            numbers.extend(round(v,3) for v in (d0,d1,d1-d0,l0,l1,m,delta))
        writer.writerow([name,*numbers,*([""]*(12-len(numbers))),a["run"]])
print(len(rows),"reviewed rows")
