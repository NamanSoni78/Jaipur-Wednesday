#!/usr/bin/env python3
"""a9_glb_preview.py — offline orthographic preview render of the W9 hero GLBs.

Loads each GLB with trimesh (pygltflib-free), renders a simple flat-shaded
view with matplotlib (Agg), saves PNGs to /tmp for visual verification.

Usage: python3 scripts/pipeline/areas/a9_glb_preview.py
"""
import sys

import numpy as np

try:
    import trimesh
except ImportError:
    print("trimesh not available")
    sys.exit(1)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

FILES = {
    "a9_galta_main.glb": (-40, 24, -60),
    "a9_galta_kund.glb": (-30, 18, -40),
    "a9_galta_surya.glb": (-24, 14, -30),
}


def render(path, eye, out_png):
    scene = trimesh.load(path, force="scene")
    fig = plt.figure(figsize=(10, 7), dpi=100)
    ax = fig.add_subplot(111, projection="3d")
    tris = 0
    for name, geom in scene.geometry.items():
        if not hasattr(geom, "faces") or len(geom.faces) == 0:
            continue
        v = geom.vertices[:, [0, 2, 1]]  # Y-up -> Z-up for display
        f = geom.faces
        tris += len(f)
        # face normals for cheap shading (recompute in display axes)
        fn = geom.face_normals[:, [0, 2, 1]]
        light = np.array([0.6, 0.8, 0.45])
        light = light / np.linalg.norm(light)
        shade = np.clip(fn @ light, 0, 1) * 0.75 + 0.25
        base = np.array([0.79, 0.57, 0.44])  # pink sandstone
        cols = np.clip(shade[:, None] * base[None, :], 0, 1)
        pc = Poly3DCollection(v[f], facecolors=cols, edgecolors="none")
        ax.add_collection3d(pc)
    allv = np.concatenate([g.vertices for g in scene.geometry.values()
                           if hasattr(g, "vertices") and len(g.vertices)])
    # GLB is Y-up; matplotlib 3d wants Z-up — map (x, z, y)
    allv = allv[:, [0, 2, 1]]
    mins, maxs = allv.min(0), allv.max(0)
    ctr, span = (mins + maxs) / 2, (maxs - mins).max() * 0.62
    ax.set_xlim(ctr[0] - span, ctr[0] + span)
    ax.set_ylim(ctr[1] - span, ctr[1] + span)
    ax.set_zlim(ctr[2] - span * 0.3, ctr[2] + span * 0.9)
    ax.set_box_aspect((1, 1, 0.8))
    ax.view_init(elev=16, azim=-55)
    ax.set_axis_off()
    ax.set_title(f"{path.split('/')[-1]}  ({tris} tris)")
    fig.savefig(out_png, bbox_inches="tight")
    plt.close(fig)
    print(f"{out_png}: {tris} tris, bbox {mins.round(1)}..{maxs.round(1)}")


for fname, eye in FILES.items():
    render(f"public/world/heroes/{fname}", eye, f"/tmp/preview_{fname}.png")
print("previews done")
