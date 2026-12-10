#!/usr/bin/env python3
"""a4_explore3.py — roads near Subhash Chowk, Govind Dev Ji hall footprint
detail, Amer Road geometry (for streetlights), tank/tree cap check."""
import gzip, json, math, os

ROOT = "/home/z/my-project/Jaipur-Wednesday"
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
CS, WORLD = 400.0, 8000.0

def load(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)

def world_pts(cid, pts_cm):
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
    return [(x0 + pts_cm[k] / 100.0, z0 + pts_cm[k + 1] / 100.0) for k in range(0, len(pts_cm), 2)]

print("ROADS within 120 m of Subhash Chowk (1617.5,750.4):")
for cid in ["c14_11", "c13_11", "c14_10", "c14_12"]:
    ch = load(cid)
    for ri, rd in enumerate(ch.get("rd", [])):
        pts = world_pts(cid, rd["pts"])
        dmin = min(math.hypot(px - 1617.5, pz - 750.4) for px, pz in pts)
        if dmin < 120:
            L = sum(math.hypot(pts[k+1][0]-pts[k][0], pts[k+1][1]-pts[k][1]) for k in range(len(pts)-1))
            print(f"  {cid} rd{ri}: cl={rd.get('cl')} w={rd.get('w',0)/100:.1f}m L={L:.0f}m dmin={dmin:.0f} "
                  f"nm={rd.get('nm','')!r} start=({pts[0][0]:.0f},{pts[0][1]:.0f}) end=({pts[-1][0]:.0f},{pts[-1][1]:.0f}) npts={len(pts)}")

print("\nGovind Dev Ji main hall footprint (c12_12 idx 29):")
ch = load("c12_12")
b = ch["b"][29]
pts = world_pts("c12_12", b["p"])
xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
print(f"  h={b.get('h')} f={b.get('f')} r={b.get('r')} c={b.get('c')} rc={b.get('rc')} npts={len(pts)}")
print(f"  bbox x [{min(xs):.1f}, {max(xs):.1f}] z [{min(zs):.1f}, {max(zs):.1f}]")
print("  ring:", [(round(x,1), round(z,1)) for x, z in pts][:20])

print("\nGovind Dev Ji ancillary (idx 25,30,31,32,33,34):")
for bi in (25, 30, 31, 32, 33, 34):
    b = ch["b"][bi]
    pts = world_pts("c12_12", b["p"])
    cx = sum(p[0] for p in pts)/len(pts); cz = sum(p[1] for p in pts)/len(pts)
    print(f"  idx={bi} center=({cx:.1f},{cz:.1f}) h={b.get('h')} f={b.get('f')} npts={len(pts)}")

print("\nShiva Temple footprint (c11_11 idx 117):")
ch2 = load("c11_11")
b = ch2["b"][117]
pts = world_pts("c11_11", b["p"])
xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
print(f"  h={b.get('h')} f={b.get('f')} r={b.get('r')} rf={b.get('rf')} bbox x [{min(xs):.1f},{max(xs):.1f}] z [{min(zs):.1f},{max(zs):.1f}] npts={len(pts)}")

print("\nAmer Road full geometry (for streetlight placement):")
for cid in ["c13_8", "c13_9", "c13_10", "c13_11", "c13_12"]:
    chx = load(cid)
    for ri, rd in enumerate(chx.get("rd", [])):
        if rd.get("nm") == "Amer Road":
            pts = world_pts(cid, rd["pts"])
            L = sum(math.hypot(pts[k+1][0]-pts[k][0], pts[k+1][1]-pts[k][1]) for k in range(len(pts)-1))
            print(f"  {cid} rd{ri}: w={rd.get('w',0)/100:.1f}m L={L:.0f}m "
                  f"({pts[0][0]:.0f},{pts[0][1]:.0f})->({pts[-1][0]:.0f},{pts[-1][1]:.0f}) npts={len(pts)}")

print("\nCaps check: current tr/sl/tk max per chunk in a4:")
for cid in ["c10_10", "c10_11", "c13_11", "c14_11", "c14_12", "c12_9"]:
    chx = load(cid)
    print(f"  {cid}: tr={len(chx.get('tr',[]))} sl={len(chx.get('sl',[]))} tk={len(chx.get('tk',[]))}")
