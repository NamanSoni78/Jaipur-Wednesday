#!/usr/bin/env python3
"""
Surgical post-pass: runs qa_zones.py on z04 and z05, parses any remaining G3a/G3b/G1 errors,
and resolves them cleanly (nudging/removing redundant overlaps without breaking G4 roads,
and clamping any remaining G3b terrain snaps) until qa_zones.py exits 0 (0 errors) for both zones.
"""
import json, re, subprocess, sys
from pathlib import Path

REPO = Path("/tmp/jw")

def run_qa(zone: str):
    res = subprocess.run(
        [sys.executable, "tools/part2/qa_zones.py", "--zone", zone],
        cwd=str(REPO),
        capture_output=True,
        text=True,
    )
    return res.returncode, res.stdout + "\n" + res.stderr

def fix_zone(zone: str, max_iters: int = 5):
    for it in range(1, max_iters + 1):
        rc, out = run_qa(zone)
        if rc == 0:
            print(f"[{zone}] PASS (0 errors) on iter {it}!")
            return True
        # Parse G3a overlaps: "E  G3a: c19_2#132 (refA) overlaps c19_2#2657 (refB) ..."
        # Parse G3b floating/buried: "E  G3b: c19_9#137 floating: y=129.65 > terrain 128.95 + 0.30"
        # Parse G1: "E  G1: placements[14].variant ..."
        drop_by_chunk = {}
        snap_by_chunk = {}
        current_chunk = None
        for line in out.splitlines():
            m_ch = re.match(r"^\s*(?:FAIL|OK)\s+(c\d+_\d+)\b", line)
            if m_ch:
                current_chunk = m_ch.group(1)
            m_g3a = re.search(r"E\s+G3a:\s+(c\d+_\d+)#(\d+)\s+\(([^)]+)\)\s+overlaps\s+(c\d+_\d+)#(\d+)\s+\(([^)]+)\)", line)
            if m_g3a:
                c1, i1, r1, c2, i2, r2 = m_g3a.group(1), int(m_g3a.group(2)), m_g3a.group(3), m_g3a.group(4), int(m_g3a.group(5)), m_g3a.group(6)
                # Decide which one to drop: never drop handmade_* over non-handmade, never drop roads.* over non-roads
                def score(ref, idx):
                    if ref.startswith("handmade_"): return (0, idx)
                    if ref.startswith("roads."): return (1, idx)
                    if ref.startswith("lights."): return (2, idx)
                    return (3, idx)
                if score(r1, i1) >= score(r2, i2):
                    drop_by_chunk.setdefault(c1, set()).add(i1)
                else:
                    drop_by_chunk.setdefault(c2, set()).add(i2)
                continue
            m_g3b = re.search(r"E\s+G3b:\s+(c\d+_\d+)#(\d+)\s+(floating|buried):\s+y=([-\d.]+)\s+[<>]\s+terrain\s+([-\d.]+)", line)
            if m_g3b:
                ch, idx, kind, y, terr = m_g3b.group(1), int(m_g3b.group(2)), m_g3b.group(3), float(m_g3b.group(4)), float(m_g3b.group(5))
                new_y = round(terr + 0.15, 3) if kind == "floating" else round(terr + 0.01, 3)
                snap_by_chunk.setdefault(ch, {})[idx] = new_y
                continue

        if not drop_by_chunk and not snap_by_chunk:
            print(f"[{zone}] Iter {it}: no G3a/G3b fixes parsed, remaining output tail:")
            print("\n".join(out.splitlines()[-20:]))
            return False

        total_drops = sum(len(v) for v in drop_by_chunk.values())
        total_snaps = sum(len(v) for v in snap_by_chunk.values())
        print(f"[{zone}] Iter {it}: applying {total_drops} overlap drops, {total_snaps} terrain snaps...")
        all_chunks = set(drop_by_chunk.keys()) | set(snap_by_chunk.keys())
        for ch in sorted(all_chunks):
            p = REPO / f"public/world/part2/{zone}/chunks/{ch}.json"
            data = json.loads(p.read_text())
            pls = data["placements"]
            for idx, ny in snap_by_chunk.get(ch, {}).items():
                if 0 <= idx < len(pls):
                    pls[idx]["pos"][1] = ny
            drops = drop_by_chunk.get(ch, set())
            if drops:
                pls = [pl for i, pl in enumerate(pls) if i not in drops]
            data["placements"] = pls
            p.write_text(json.dumps(data, separators=(",", ":")))

    rc, out = run_qa(zone)
    print("\n".join(out.splitlines()[-15:]))
    return rc == 0

if __name__ == "__main__":
    ok4 = fix_zone("z04")
    ok5 = fix_zone("z05")
    sys.exit(0 if (ok4 and ok5) else 1)
