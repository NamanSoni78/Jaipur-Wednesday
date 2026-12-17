#!/usr/bin/env python3
"""Exact jw-height ground grader for W1 (z01 & z09)."""
import json, math, struct, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18


class Heightfield:
    def __init__(self, path: Path, side: float = 8000.0):
        buf = path.read_bytes()
        count = len(buf) // 2
        n = int(round(math.sqrt(count)))
        assert n * n * 2 == len(buf), f"unexpected heightmap size {len(buf)}"
        self.n = n
        self.side = side
        self.data = struct.unpack_from(f"<{count}H", buf, 0)

    def height(self, x: float, z: float) -> float:
        half = self.side / 2.0
        fx = ((x + half) / self.side) * (self.n - 1)
        ix = max(0, min(self.n - 2, int(math.floor(fx))))
        u = max(0.0, min(1.0, fx - ix))
        fz = ((z + half) / self.side) * (self.n - 1)
        iz = max(0, min(self.n - 2, int(math.floor(fz))))
        v = max(0.0, min(1.0, fz - iz))
        i = iz * self.n + ix
        a = float(self.data[i])
        b = float(self.data[i + 1])
        c = float(self.data[i + self.n])
        d = float(self.data[i + self.n + 1])
        top = a + (b - a) * u
        bottom = c + (d - c) * u
        return (top + (bottom - top) * v) / 100.0

    def surface(self, x: float, z: float, chunk: float = 400.0, n: int = 51) -> float:
        half = self.side / 2.0
        count = max(1.0, round(self.side / chunk))
        step = chunk / (n - 1)

        def axis(val):
            idx = max(0.0, min(count - 1.0, math.floor((val + half) / chunk)))
            start = -half + idx * chunk
            cell = max(0.0, min(float(n - 2), math.floor((val - start) / step)))
            p = start + cell * step
            return p, max(0.0, min(1.0, (val - p) / step))

        x0, u = axis(x)
        z0, v = axis(z)
        b = self.height(x0 + step, z0) + LIFT
        c = self.height(x0, z0 + step) + LIFT
        if u + v <= 1.0:
            a = self.height(x0, z0) + LIFT
            return a + u * (b - a) + v * (c - a)
        d = self.height(x0 + step, z0 + step) + LIFT
        return d + (1.0 - u) * (c - d) + (1.0 - v) * (b - d)

    def ground(self, x: float, z: float) -> float:
        return self.surface(x, z, 400.0, 51)


def grade_zone(hf: Heightfield, zone: str) -> dict:
    cdir = ROOT / "public/world/part2" / zone / "chunks"
    total = roads = c_buried = c_float = p_over10 = roots = r_buried = r_float = 0
    for cf in sorted(cdir.glob("c*.json")):
        d = json.loads(cf.read_text())
        for p in d.get("placements", []):
            total += 1
            x, y, z = p["pos"]
            g = hf.ground(x, z)
            dy = y - g
            if p["ref"].startswith("roads."):
                roads += 1
                if dy < ROAD_LOW:
                    c_buried += 1
                elif dy > HIGH:
                    c_float += 1
                if abs(dy) > 0.10:
                    p_over10 += 1
            else:
                roots += 1
                if dy < ROOT_LOW:
                    r_buried += 1
                elif dy > HIGH:
                    r_float += 1
    return {
        "zone": zone,
        "total": total,
        "roads": roads,
        "centerBuried": c_buried,
        "centerBuriedPct": round(100.0 * c_buried / max(1, roads), 2),
        "centerFloat": c_float,
        "centerFloatPct": round(100.0 * c_float / max(1, roads), 2),
        "pivotOver10cm": p_over10,
        "pivotOver10cmPct": round(100.0 * p_over10 / max(1, roads), 2),
        "roots": roots,
        "rootBuried": r_buried,
        "rootBuriedPct": round(100.0 * r_buried / max(1, roots), 2),
        "rootFloat": r_float,
        "rootFloatPct": round(100.0 * r_float / max(1, roots), 2),
    }


def main():
    hf = Heightfield(ROOT / "public/world/heightmap.bin")
    zones = sys.argv[1:] or ["z01", "z09"]
    out = {z: grade_zone(hf, z) for z in zones}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
