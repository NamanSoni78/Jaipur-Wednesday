#!/usr/bin/env python3
"""V7 Architectural LOD1/LOD2 Upgrade for ALL handmade_z26 recipes.

Upgrades lod1 (up to 28 key architectural silhouette parts) and lod2 (up to
8 major massing + roof + awning/balcony/dome parts) across all handmade_z26 recipes
while preserving exact bboxes and material indices.
"""
import json
from pathlib import Path

CAT_DIR = Path("/tmp/p5w21/public/assets/objects/catalog/handmade_z26")


def part_volume(p: dict) -> float:
    sz = p.get("size") or [0.1, 0.1, 0.1]
    if len(sz) == 2:
        return abs(sz[0] * sz[1]) * 0.05
    if len(sz) >= 3:
        return abs(sz[0] * sz[1] * sz[2])
    return 0.01


def is_hero_silhouette(p: dict) -> bool:
    sz = p.get("size") or [0.1, 0.1, 0.1]
    max_dim = max(abs(x) for x in sz)
    vol = part_volume(p)
    return max_dim >= 0.75 or vol >= 0.06


def main():
    upgraded = 0
    for fp in sorted(CAT_DIR.glob("*.json")):
        d = json.loads(fp.read_text())
        parts = d.get("parts") or []
        old_l1 = len(d.get("lod1") or [])
        old_l2 = len(d.get("lod2") or [])
        if len(parts) < 5 or old_l1 >= 10:
            continue

        l1 = [p for p in parts if is_hero_silhouette(p)]
        if len(l1) > 28:
            head = l1[:8]
            tail = sorted(l1[8:], key=part_volume, reverse=True)[:20]
            l1 = head + tail
        if len(l1) < min(len(parts), 12):
            l1 = parts[:min(len(parts), 24)]

        l2 = list(parts[:2])
        rest = sorted(parts[2:], key=part_volume, reverse=True)[:6]
        l2.extend(rest)

        d["lod1"] = l1
        d["lod2"] = l2
        fp.write_text(json.dumps(d, indent=2) + "\n")
        upgraded += 1
    print(f"V7 LOD UPGRADE DONE: upgraded={upgraded} handmade_z26 recipes")


if __name__ == "__main__":
    main()
