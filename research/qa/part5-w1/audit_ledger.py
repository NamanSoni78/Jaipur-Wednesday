#!/usr/bin/env python3
"""Audit fleet/part5/w1/vision-ledger.jsonl and print exact coverage & pass-rate tables."""
import json, glob, os
from collections import Counter

LEDGER = "fleet/part5/w1/vision-ledger.jsonl"
entries = []
seen = set()
dupes = 0
with open(LEDGER) as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        d = json.loads(line)
        if d["frame"] in seen:
            dupes += 1
            continue
        seen.add(d["frame"])
        entries.append(d)

total = len(entries)
passes = sum(1 for e in entries if e["verdict"] == "PASS")
fails = sum(1 for e in entries if e["verdict"] == "FAIL")
by_tod = Counter((e["tod"], e["verdict"]) for e in entries)
by_zone = Counter((e["zone"], e["verdict"]) for e in entries)
p4 = [e for e in entries if os.path.basename(e["frame"]).startswith("p4_")]
p4_pass = sum(1 for e in p4 if e["verdict"] == "PASS")

print(f"Distinct inspected: {total} (dupes={dupes}) | PASS={passes} | FAIL={fails} | Rate={100*passes/max(1,total):.1f}%")
for tod in ("noon", "golden", "night"):
    p = by_tod[(tod, "PASS")]
    fl = by_tod[(tod, "FAIL")]
    print(f"  ToD {tod:6s}: {p+fl:2d} inspected | PASS={p:2d} | FAIL={fl:2d} | Rate={100*p/max(1,p+fl):.1f}%")
for z in ("z01", "z09"):
    p = by_zone[(z, "PASS")]
    fl = by_zone[(z, "FAIL")]
    print(f"  Zone {z:5s}: {p+fl:2d} inspected | PASS={p:2d} | FAIL={fl:2d} | Rate={100*p/max(1,p+fl):.1f}%")
print(f"  Part-4 debt closeups: {len(p4)} inspected | PASS={p4_pass} | FAIL={len(p4)-p4_pass}")

all_after = sorted(glob.glob("research/qa/part5-w1/after/*.jpg"))
unseen = [p for p in all_after if p not in seen]
print(f"Total captured .jpg in after/: {len(all_after)} | Unseen ready: {len(unseen)}")
for p in unseen:
    print("  UNSEEN:", p)
