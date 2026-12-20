#!/usr/bin/env python3
"""
Builds the 6 canonical Part-6 W4 waypoint JSON files under research/qa/part6-w4/:
  waypoints-p5w14.json (z19)
  waypoints-p5w15.json (z20)
  waypoints-p5w16.json (z21)
  waypoints-p5w17.json (z22 — rebuilt & verified for MI Road / Ram Niwas East / rooftops)
  waypoints-p5w18.json (z23)
  waypoints-p5w22.json (z27)
"""
import json, math, re, struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parent


class Heightfield:
    def __init__(self):
        m = json.loads((ROOT / "public/world/manifest.json").read_text())
        self.n = int(m["heightmap"]["res"])
        self.side = float(m["sizeM"])
        raw = (ROOT / "public/world/heightmap.bin").read_bytes()
        self.data = struct.unpack(f"<{self.n * self.n}H", raw)

    def elev(self, x: float, z: float) -> float:
        def ax(c):
            f = ((c + self.side / 2.0) / self.side) * (self.n - 1)
            i = max(0, min(int(math.floor(f)), self.n - 2))
            return i, max(0.0, min(1.0, f - i))
        ix, u = ax(x)
        iz, v = ax(z)
        i = iz * self.n + ix
        a, b = self.data[i], self.data[i + 1]
        c, d = self.data[i + self.n], self.data[i + self.n + 1]
        return ((a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v) / 100.0


HF = Heightfield()


def norm_cat(c: str) -> str:
    c = (c or "").lower()
    if any(k in c for k in ("landmark", "hero", "monument", "palace", "gate")):
        return "landmark"
    if any(k in c for k in ("street", "bazaar", "avenue", "road")):
        return "street"
    if any(k in c for k in ("inter", "chaupar", "circle", "crossing")):
        return "intersection"
    if any(k in c for k in ("roof", "terrace", "aerial")):
        return "rooftop"
    if any(k in c for k in ("skyline", "edge")):
        return "skyline"
    if any(k in c for k in ("water", "garden", "yard", "kund", "lawn", "park")):
        return "water_garden"
    return "closeup"


def mk_cam(cid, cat, x, z, dy, heading, pitch, desc="", baseline=False):
    g = HF.elev(x, z)
    return {
        "id": cid,
        "category": norm_cat(cat),
        "x": round(float(x), 1),
        "z": round(float(z), 1),
        "dy": round(float(dy), 2),
        "alt": round(g + float(dy), 2),
        "heading": round(float(heading), 1),
        "pitch": round(float(pitch), 1),
        "desc": desc,
        "baseline": bool(baseline),
    }


def build_p5w14():
    raw = json.loads((ROOT / "research/qa/part5-w14/cameras.json").read_text())
    cams = []
    baseline_ids = {"cam17_c8_13_sindhi_concourse", "cam06_c6_12_headgevar_circle"}
    for grp in ("grid", "closeups", "skylines"):
        for c in raw.get(grp, []):
            cid = c["id"]
            cams.append(mk_cam(
                cid, c.get("kind", grp), c["x"], c["z"], c.get("dy", 3.2),
                c.get("heading", 0), c.get("pitch", -4), c.get("note", ""),
                baseline=(cid in baseline_ids),
            ))
    return {"territory": "p5w14", "zone": "z19", "name": "Civil Lines & Sindhi Camp Approach", "cameras": cams}


def build_p5w15():
    txt = (ROOT / "research/qa/part5-w15/cameras_w15.mjs").read_text()
    pat = re.compile(r'\[\s*"([^"]+)"\s*,\s*"([^"]+)"\s*,\s*"([^"]+)"\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)')
    cams = []
    baseline_ids = {"lm_chandpol_gate_west", "wg_choti_fountain"}
    for m in pat.finditer(txt):
        cid, cat, ck, x, z, dy, hdg, pitch = m.groups()
        cams.append(mk_cam(
            cid, cat, float(x), float(z), float(dy), float(hdg), float(pitch),
            f"{ck} {cat}", baseline=(cid in baseline_ids),
        ))
    return {"territory": "p5w15", "zone": "z20", "name": "Chandpole & West Walled City", "cameras": cams}


def build_p5w16():
    txt = (ROOT / "research/qa/part5-w16/capture_w16.mjs").read_text()
    pat = re.compile(
        r'\[\s*"([^"]+)"\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*"([^"]+)"\s*\]'
    )
    cams = []
    baseline_ids = {"lm_hawa_mahal_east", "lm_city_palace_mubarak"}
    for m in pat.finditer(txt):
        cid, x, z, dy, hdg, pitch, _rd, cat = m.groups()
        cams.append(mk_cam(
            cid, cat, float(x), float(z), float(dy), float(hdg), float(pitch),
            f"z21 {cat}", baseline=(cid in baseline_ids),
        ))
    return {"territory": "p5w16", "zone": "z21", "name": "City Palace, Jantar Mantar & the Palace Quarter", "cameras": cams}


def build_p5w17():
    raw = json.loads((ROOT / "research/qa/part5-w17/cameras.json").read_text())
    cams = []
    seen = set()
    baseline_ids = {"lm07_ram_niwas_gate", "st01_c14_12_miroad_w"}
    for c in raw:
        cid = c["id"]
        if cid in seen:
            continue
        seen.add(cid)
        x, z = float(c["x"]), float(c["z"])
        g = HF.elev(x, z)
        alt = float(c.get("alt", g + 3.0))
        dy = max(1.6, min(42.0, alt - g))
        cams.append(mk_cam(
            cid, c.get("cat", "street"), x, z, dy,
            float(c.get("heading", 90)), float(c.get("pitch", -5)),
            c.get("desc", ""), baseline=(cid in baseline_ids),
        ))
    return {"territory": "p5w17", "zone": "z22", "name": "MI Road & Ram Niwas East", "cameras": cams}


def build_p5w18():
    txt = (ROOT / "research/qa/part5-w18/capture_w18.py").read_text()
    pat = re.compile(
        r'\{\s*"id":\s*"([^"]+)"\s*,\s*"cat":\s*"([^"]+)"\s*,\s*"x":\s*([-\d.]+)\s*,\s*"z":\s*([-\d.]+)\s*,\s*"agl":\s*([-\d.]+)\s*,\s*"heading":\s*([-\d.]+)\s*,\s*"pitch":\s*([-\d.]+)'
    )
    cams = []
    baseline_ids = {"p01_albert_hall", "p04_johari_bazaar"}
    for m in pat.finditer(txt):
        cid, cat, x, z, agl, hdg, pitch = m.groups()
        cams.append(mk_cam(
            cid, cat, float(x), float(z), float(agl), float(hdg), float(pitch),
            f"z23 {cat}", baseline=(cid in baseline_ids),
        ))
    return {"territory": "p5w18", "zone": "z23", "name": "Johari, Bapu & Walled City South", "cameras": cams}


def build_p5w22():
    raw = json.loads((ROOT / "research/qa/part5-w22/cameras_w22.json").read_text())
    cams = []
    baseline_ids = {"hero_01_meera_hospital", "st_07_chandpole_bazaar"}
    for c in raw:
        cid = c["id"]
        pos = c["pos"]
        cams.append(mk_cam(
            cid, c.get("cat", "street"), float(pos[0]), float(pos[1]),
            float(c.get("dy", 3.0)), float(c.get("hdg", 90)), float(c.get("pitch", -4)),
            f"z27 {c.get('cat', '')}", baseline=(cid in baseline_ids),
        ))
    return {"territory": "p5w22", "zone": "z27", "name": "Ganga Jamuna & C-Scheme South", "cameras": cams}


def main():
    builders = [build_p5w14, build_p5w15, build_p5w16, build_p5w17, build_p5w18, build_p5w22]
    total = 0
    for fn in builders:
        data = fn()
        terr = data["territory"]
        out = OUT_DIR / f"waypoints-{terr}.json"
        out.write_text(json.dumps(data, indent=2) + "\n")
        cats = {}
        for c in data["cameras"]:
            cats[c["category"]] = cats.get(c["category"], 0) + 1
        bl = [c["id"] for c in data["cameras"] if c["baseline"]]
        total += len(data["cameras"])
        print(f"{terr} ({data['zone']}): {len(data['cameras']):2d} cameras | baseline={bl} | cats={cats}")
    print(f"TOTAL: {total} verified waypoints across 6 territories")


if __name__ == "__main__":
    main()
