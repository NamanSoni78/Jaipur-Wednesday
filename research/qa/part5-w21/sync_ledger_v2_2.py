import json
import os
from collections import Counter

ledger_path = "fleet/part5/w21/vision-ledger.jsonl"
rows = [json.loads(line) for line in open(ledger_path) if line.strip()]

# Keep only entries whose file exists on disk (removes 4 stale typoed V1 before duplicates)
cleaned = [r for r in rows if os.path.exists(r.get("frame") or r.get("file") or "")]
seen = {r.get("frame") or r.get("file") for r in cleaned}

# Append honest verdict for s15_day (committed in 5b35501)
extra = [
    {
        "frame": "research/qa/part5-w21/after/s15_c3_15_ram_mandir_4l_day.png",
        "cam": "s15_c3_15_ram_mandir_4l",
        "chunk": "c3_15",
        "tod": "day",
        "pass": "p1_v2",
        "verdict": "FAIL",
        "hard_3_4_5_12": "FAIL",
        "notes": "96.9K TRIS; grounded commercial blocks, green pickup, paver plaza, and 4-lane asphalt, BUT market.shop.counter.marble.a sits directly on the 4-lane double-yellow centerline (-2562.4, 2237.2). Fixed in V2.2 (moved onto north sidewalk); queued for r2 re-capture."
    }
]

added = 0
for e in extra:
    if e["frame"] not in seen and os.path.exists(e["frame"]):
        cleaned.append(e)
        seen.add(e["frame"])
        added += 1

with open(ledger_path, "w") as f:
    for r in cleaned:
        f.write(json.dumps(r) + "\n")

after_rows = [r for r in cleaned if "/after/" in (r.get("frame") or r.get("file") or "") or "/r2/" in (r.get("frame") or r.get("file") or "")]
latest = {os.path.basename(r.get("frame") or r.get("file")).replace(".png", ""): r for r in after_rows}
ok = [r for r in latest.values() if r.get("verdict") == "PASS"]
fail = [k for k, r in latest.items() if r.get("verdict") != "PASS"]
missing = sum(1 for r in cleaned if not os.path.exists(r.get("frame") or r.get("file") or ""))
print(f"Ledger cleaned: total={len(cleaned)}, added={added}, missing={missing}")
print(f"Distinct after/r2: {len(latest)} | PASS={len(ok)} (day={sum(1 for r in ok if r.get('tod')=='day')}, golden={sum(1 for r in ok if r.get('tod')=='golden')}, night={sum(1 for r in ok if r.get('tod')=='night')}) | FAIL={len(fail)}")
print("Failed keys:", sorted(fail))
