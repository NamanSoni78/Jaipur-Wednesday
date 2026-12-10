#!/usr/bin/env python3
"""a4_validate.py — post-pass sanity checks for all 25 a4 chunks.
Checks: local coords in range, array caps (tr<=400, sl<=120, tk<=80),
override stats, platform records present, no leftover issues."""
import gzip
import json
import os

ROOT = "/home/z/my-project/Jaipur-Wednesday"
CH = os.path.join(ROOT, "public", "world", "chunks")
CHUNKS = [f"c{i}_{j}" for i in range(10, 15) for j in range(8, 13)]
AREAS = json.load(open(os.path.join(ROOT, "public", "world", "areas.json")))
a4 = [a for a in AREAS["areas"] if a["id"] == "a4"][0]
assert set(CHUNKS) == set(a4["chunks"]), "chunk list mismatch"

fails = []
tot = {"b": 0, "tr": 0, "sl": 0, "tk": 0, "ov": 0, "up": 0, "w4p": 0}
for cid in CHUNKS:
    ch = json.load(gzip.open(os.path.join(CH, f"{cid}.json.gz"), "rt"))
    b = ch.get("b", [])
    tr, sl, tk = ch.get("tr", []), ch.get("sl", []), ch.get("tk", [])
    tot["b"] += len(b); tot["tr"] += len(tr); tot["sl"] += len(sl); tot["tk"] += len(tk)
    if len(tr) > 400: fails.append(f"{cid}: tr {len(tr)} > 400")
    if len(sl) > 120: fails.append(f"{cid}: sl {len(sl)} > 120")
    if len(tk) > 80: fails.append(f"{cid}: tk {len(tk)} > 80")
    for rec in b:
        tot["ov"] += 1 if rec.get("ov") else 0
        tot["up"] += 1 if rec.get("up") else 0
        tot["w4p"] += 1 if rec.get("w4p") else 0
        p = rec.get("p", [])
        for v in p:
            if not (0 <= v <= 40000):
                fails.append(f"{cid}: building local coord {v} out of range")
                break
        h = rec.get("h", 0)
        if h < 100:
            fails.append(f"{cid}: building h={h} < 100cm")
    for arr, cap, name in ((tr, 400, "tr"), (sl, 120, "sl"), (tk, 80, "tk")):
        for t in arr:
            for v in t[:2]:
                if not (0 <= v <= 40000):
                    fails.append(f"{cid}: {name} local coord {v} out of range")
                    break
    # tk third value must match SOME building height in the chunk (tank on a roof)
    hs = {rec.get("h") for rec in b}
    for t in tk:
        if t[2] not in hs:
            fails.append(f"{cid}: tk height {t[2]} matches no building (orphan tank)")
            break

# hero manifest + GLB files
heroes = os.path.join(ROOT, "public", "world", "heroes")
man = json.load(open(os.path.join(heroes, "a4.json")))
for it in man["items"]:
    if not os.path.exists(os.path.join(heroes, it["file"])):
        fails.append(f"manifest references missing GLB {it['file']}")

print(f"chunks: {len(CHUNKS)}  buildings: {tot['b']}  (was 10,706; suppressed 5 + "
      f"4 platforms - net {tot['b'] - 10706:+d})")
print(f"trees: {tot['tr']} (was 2,785)  lights: {tot['sl']}  tanks: {tot['tk']}")
print(f"rule-marked (ov): {tot['ov']}  up-marked: {tot['up']}  platform records: {tot['w4p']}")
print(f"hero manifest items: {len(man['items'])}")
if fails:
    print("FAILURES:")
    for f in fails[:30]:
        print("  -", f)
    raise SystemExit(1)
print("ALL SANITY CHECKS PASS")
