#!/usr/bin/env python3
"""w6_stats.py — gathers PR-report stats: family counts, tri stats, class mix,
texture counts, variant counts. Prints a markdown-ready summary."""
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

REPO = Path("/home/z/Jaipur-Wednesday")
CAT = REPO / "public/assets/objects/catalog/vegetation"
sys.path.insert(0, str(REPO / "tools/objects"))
import _geom

fams = Counter()
klass = Counter()
lod0, lod1, lod2 = [], [], []
variants_total = 0
tex_refs = Counter()

for f in sorted(CAT.glob("*.json")):
    d = json.loads(f.read_text())
    fams[d["id"].split(".")[1]] += 1
    k = _geom.class_of(d)
    klass[k] += 1
    t0, t1, t2 = _geom.recipe_tri_counts(d)
    lod0.append(t0)
    lod1.append(t1)
    lod2.append(t2)
    variants_total += len(d.get("variants", []))
    for m in d["materials"]:
        if "tex" in m:
            tex_refs[m["tex"]] += 1


def stats(arr):
    return f"avg {sum(arr)/len(arr):.0f} / max {max(arr)}"


print(f"TOTAL OBJECTS: {sum(fams.values())}")
print()
print("| family | count |")
print("|---|---|")
for k, v in sorted(fams.items(), key=lambda x: -x[1]):
    print(f"| {k} | {v} |")
print()
print(f"class mix: {dict(klass)}")
print(f"tris LOD0: {stats(lod0)}")
print(f"tris LOD1: {stats(lod1)}")
print(f"tris LOD2: {stats(lod2)}")
print(f"variants total: {variants_total} (avg {variants_total/sum(fams.values()):.1f}/object)")
print(f"texture usage: {len(tex_refs)} unique textures referenced")
print(f"texture refs: {dict(tex_refs.most_common(12))}")

# texture files
texdir = REPO / "public/assets/objects/tex/vegetation"
all_v = sorted(p.stem for p in texdir.glob("*.png"))
svg = [t for t in all_v if t.endswith("_cutout")]
ai = [t for t in all_v if not t.endswith("_cutout")]
print(f"\ntexture files in vegetation/: {len(all_v)} (SVG-derived cutouts: {len(svg)}, AI-generated: {len(ai)})")
print("unused vegetation textures:", [t for t in all_v if f"vegetation/{t}" not in tex_refs])
