#!/usr/bin/env python3
"""
Pass-3 GTA-6 Street Life & Landmark Dressing Enhancer for z19 (Part 5 W14).
Idempotently adds collision-free, terrain-snapped RSRTC interstate buses,
landscaped garden lawn beds, roadside chai stalls, festive golden string-light
arches, parked scooters/auto-rickshaws, and cast-iron courtyard benches across
the 5 hero landmark districts and signature avenues of z19.
"""
from __future__ import annotations

import array
import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
CHUNKS_DIR = REPO / "public" / "world" / "part2" / "z19" / "chunks"
INDEX_PATH = REPO / "public" / "assets" / "objects" / "index.json"
HEIGHTMAP = REPO / "public" / "world" / "heightmap.bin"

_raw = HEIGHTMAP.read_bytes()
_hm = array.array("H")
_hm.frombytes(_raw[: 1024 * 1024 * 2])


def elev_bilinear(x: float, z: float) -> float:
    fx = ((x + 4000.0) * 1023.0) / 8000.0
    fz = ((z + 4000.0) * 1023.0) / 8000.0
    i = min(1022, max(0, math.floor(fx)))
    j = min(1022, max(0, math.floor(fz)))
    u = min(1.0, max(0.0, fx - i))
    v = min(1.0, max(0.0, fz - j))
    p00 = _hm[1024 * j + i] * 0.01
    p10 = _hm[1024 * j + i + 1] * 0.01
    p01 = _hm[1024 * (j + 1) + i] * 0.01
    p11 = _hm[1024 * (j + 1) + i + 1] * 0.01
    return ((1.0 - u) * p00 + u * p10) * (1.0 - v) + ((1.0 - u) * p01 + u * p11) * v


def ground_mesh_y(x: float, z: float) -> float:
    # Matches Three.js 500x500 (8m) heightmap triangulation
    gx = (x + 4000.0) / 8.0
    gz = (z + 4000.0) / 8.0
    i0 = min(999, max(0, math.floor(gx)))
    j0 = min(999, max(0, math.floor(gz)))
    fx = min(1.0, max(0.0, gx - i0))
    fz = min(1.0, max(0.0, gz - j0))
    x0, z0 = i0 * 8.0 - 4000.0, j0 * 8.0 - 4000.0
    h00 = elev_bilinear(x0, z0)
    h10 = elev_bilinear(x0 + 8.0, z0)
    h01 = elev_bilinear(x0, z0 + 8.0)
    h11 = elev_bilinear(x0 + 8.0, z0 + 8.0)
    if fx + fz <= 1.0:
        return h00 + fx * (h10 - h00) + fz * (h01 - h00)
    return h11 + (1.0 - fx) * (h01 - h11) + (1.0 - fz) * (h10 - h11)


def chunk_rect(cid: str) -> tuple[float, float, float, float]:
    cx, cz = [int(v) for v in cid[1:].split("_")]
    x0 = (cx - 10) * 400.0
    z0 = (cz - 10) * 400.0
    return x0, x0 + 400.0, z0, z0 + 400.0


def load_bboxes() -> dict[str, list[float]]:
    idx = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    objs = idx.get("objects", idx) if isinstance(idx, dict) else idx
    out = {}
    if isinstance(objs, dict):
        for k, v in objs.items():
            out[k] = v.get("bbox", [1.0, 1.0, 1.0])
    else:
        for o in objs:
            out[o["id"]] = o.get("bbox", [1.0, 1.0, 1.0])
    return out


def aabb2d(x: float, z: float, rot_y: float, bbox: list[float], scale: list[float]) -> tuple[float, float, float, float]:
    w = bbox[0] * scale[0] * 0.5
    d = bbox[2] * scale[2] * 0.5
    r = math.radians(rot_y)
    c, s = abs(math.cos(r)), abs(math.sin(r))
    hw = w * c + d * s
    hd = w * s + d * c
    return x - hw, x + hw, z - hd, z + hd


def overlaps(a, b, pad: float = 0.25) -> bool:
    return not (a[1] + pad < b[0] or b[1] + pad < a[0] or a[3] + pad < b[2] or b[3] + pad < a[2])


# Curated Pass-3 additions per chunk: (ref, x, z, rotY, variant, allow_on_road, why)
PASS3_PLAN: dict[str, list[tuple]] = {
    "c8_13": [
        # 4 Authentic RSRTC Interstate Buses parked cleanly in Sindhi Camp bus bays!
        ("handmade_p5w14.vehicle.rsrtc_bus.a", -618.0, 1396.0, 180, "rsrtc_express", False, "RSRTC Jaipur-Delhi Express bus parked at Sindhi Camp Bay 1"),
        ("handmade_p5w14.vehicle.rsrtc_bus.a", -606.0, 1396.0, 180, "rsrtc_deluxe_blue", False, "RSRTC Deluxe interstate bus boarding at Sindhi Camp Bay 2"),
        ("handmade_p5w14.vehicle.rsrtc_bus.a", -594.0, 1396.0, 180, "rsrtc_volvo_gold", False, "RSRTC Goldline Volvo bus parked at Sindhi Camp Bay 3"),
        ("handmade_p5w14.vehicle.rsrtc_bus.a", -582.0, 1396.0, 180, "rsrtc_express", False, "RSRTC Rajasthan Roadways bus parked at Sindhi Camp Bay 4"),
        # Bustling auto-rickshaw stand & parked scooters along Sindhi Camp forecourt
        ("samples.vehicle.auto.rickshaw.a", -632.0, 1394.0, 45, None, False, "Jaipur green-yellow auto-rickshaw waiting at Sindhi Camp stand"),
        ("samples.vehicle.auto.rickshaw.a", -629.5, 1391.5, 35, None, False, "Auto-rickshaw queued for Sindhi Camp arrivals"),
        ("vehicles.scooter.activa.a", -626.0, 1412.0, 95, None, False, "Commuter scooter parked outside Sindhi Camp concourse"),
        ("vehicles.scooter.chetak.vintage.a", -624.5, 1413.5, 105, None, False, "Classic Jaipur scooter parked at Sindhi Camp"),
        # Chai & namkeen stalls + festive golden arch framing Sindhi Camp approach
        ("handmade_p5w14.prop.bazaar_chai_stall.a", -633.5, 1408.0, 90, None, False, "Sindhi Camp roadside chai & samosa stall serving bus passengers"),
        ("handmade_p5w14.prop.bazaar_chai_stall.a", -573.0, 1408.0, 270, None, False, "East bay tea & snack stall at Sindhi Camp"),
        ("handmade_p5w14.prop.festive_string_arch.a", -600.7, 1388.0, 0, None, True, "Illuminated festive welcome arch framing Sindhi Camp entrance"),
        ("handmade_p5w14.prop.garden_lawn_bed.a", -636.0, 1416.0, 0, None, False, "Landscaped marigold planter flanking Sindhi Camp west plaza"),
        ("handmade_p5w14.prop.garden_lawn_bed.a", -566.0, 1416.0, 0, None, False, "Landscaped marigold planter flanking Sindhi Camp east plaza"),
        ("furniture.bench.courtyard_castiron", -628.0, 1407.0, 0, None, False, "Cast-iron passenger waiting bench at Sindhi Camp"),
        ("furniture.bench.courtyard_castiron", -576.0, 1407.0, 0, None, False, "Cast-iron passenger waiting bench at east concourse"),
    ],
    "c5_13": [
        # Colonial Church landscaped garden beds, benches, scooters & festive gate arch
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1870.5, 1395.0, 90, None, False, "Manicured church lawn & bougainvillea planter east of nave"),
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1893.0, 1395.0, 90, None, False, "Manicured church lawn & marigold planter west of nave"),
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1867.0, 1382.0, 0, None, False, "Colonial Church front garden bed on Shyam Marg"),
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1896.0, 1382.0, 0, None, False, "Colonial Church west front garden bed"),
        ("handmade_p5w14.prop.festive_string_arch.a", -1881.8, 1382.0, 0, None, False, "Warm golden arch welcoming visitors to Colonial Church"),
        ("furniture.bench.courtyard_castiron", -1873.5, 1384.0, 180, None, False, "Heritage cast-iron bench in Colonial Church garden"),
        ("furniture.bench.courtyard_castiron", -1889.5, 1384.0, 180, None, False, "Heritage cast-iron bench west of Colonial Church entry"),
        ("vehicles.scooter.activa.a", -1862.5, 1385.5, 220, None, False, "Visitor scooter parked near parish hall"),
        ("samples.vehicle.auto.rickshaw.a", -1948.0, 1554.0, 80, None, False, "Auto-rickshaw along Meera Marg colonial boulevard"),
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1946.0, 1568.0, 75, None, False, "Meera Marg boulevard median garden planter"),
    ],
    "c6_12": [
        # Headgevar Circle landscaped radial garden beds, benches, chai stall, autos & festive arches
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1518.0, 813.2, 90, None, False, "Headgevar Circle east radial flowerbed"),
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1542.5, 813.2, 90, None, False, "Headgevar Circle west radial flowerbed"),
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1530.3, 825.5, 0, None, False, "Headgevar Circle south radial flowerbed"),
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1530.3, 801.0, 0, None, False, "Headgevar Circle north radial flowerbed"),
        ("furniture.bench.courtyard_castiron", -1521.5, 820.5, 315, None, False, "Park bench overlooking Headgevar Circle chhatri pavilion"),
        ("furniture.bench.courtyard_castiron", -1539.0, 820.5, 45, None, False, "Park bench on west promenade of Headgevar Circle"),
        ("furniture.bench.courtyard_castiron", -1521.5, 806.0, 225, None, False, "Park bench on NE quadrant of Headgevar Circle"),
        ("handmade_p5w14.prop.bazaar_chai_stall.a", -1515.0, 828.0, 310, None, False, "Evening chai & kulfi stall on Headgevar Circle promenade"),
        ("market.cart.chaat.golgappa.a", -1544.0, 826.0, 40, None, False, "Golgappa chaat cart popular with Headgevar Park walkers"),
        ("vehicles.scooter.activa.a", -1508.0, 825.0, 270, None, False, "Parked scooter along Headgevar Circle outer ring"),
        ("samples.vehicle.auto.rickshaw.a", -1555.0, 912.0, 70, None, False, "Auto-rickshaw at Powerhouse Road junction"),
    ],
    "c7_13": [
        # SSG Pareek PG College campus forecourt gardens, benches, student chai stall & scooters
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1046.0, 1489.0, 0, None, False, "SSG Pareek College east forecourt garden bed"),
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1070.0, 1489.0, 0, None, False, "SSG Pareek College west forecourt garden bed"),
        ("handmade_p5w14.prop.festive_string_arch.a", -1058.0, 1485.0, 0, None, False, "Festive welcome arch at SSG Pareek PG College main gate"),
        ("handmade_p5w14.prop.bazaar_chai_stall.a", -1040.5, 1486.0, 270, None, False, "Student chai & samosa tapri outside Pareek College gate"),
        ("vehicles.scooter.activa.a", -1072.5, 1484.0, 160, None, False, "Student scooter parked outside Pareek College"),
        ("vehicles.scooter.activa.basket.a", -1074.0, 1484.5, 165, None, False, "Student scooter parked in Pareek College row"),
        ("vehicles.scooter.chetak.vintage.a", -1075.5, 1485.0, 170, None, False, "Faculty vintage scooter at Pareek College"),
        ("furniture.bench.courtyard_castiron", -1050.5, 1488.0, 180, None, False, "Campus courtyard bench at Pareek College"),
        ("furniture.bench.courtyard_castiron", -1065.5, 1488.0, 180, None, False, "Campus courtyard bench at Pareek College"),
    ],
    "c9_13": [
        # Shri Radha Gopinath Ji Mandir chowk: flower/prasad stall, festive arch, scooters & autos
        ("handmade_p5w14.prop.bazaar_chai_stall.a", -33.5, 1384.0, 90, None, False, "Prasad, marigold garland & tea stall at Gopinath Mandir chowk"),
        ("handmade_p5w14.prop.festive_string_arch.a", -32.0, 1391.2, 90, None, False, "Golden festive torana arch lighting Gopinath Mandir approach"),
        ("vehicles.scooter.activa.a", -38.0, 1386.0, 80, None, False, "Devotee scooter parked at Gopinath Mandir chowk"),
        ("vehicles.scooter.chetak.vintage.a", -38.5, 1388.0, 95, None, False, "Purani Basti resident scooter near Gopinath Mandir"),
        ("market.cart.bicycle.fruit.a", -240.0, 1495.0, 10, None, False, "Fruit vendor cart along Vishnu Marg Purani Basti"),
        ("samples.vehicle.auto.rickshaw.a", -232.0, 1497.0, 95, None, False, "Auto-rickshaw along Vishnu Marg walled-city rasta"),
    ],
    "c6_13": [
        # Bani Park leafy kothi avenues: garden beds & parked scooters/autos
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1525.0, 1318.0, 0, None, False, "Bani Park Ram Marg colonial kothi front lawn"),
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1512.0, 1333.0, 0, None, False, "Bani Park Ram Marg garden planter bed"),
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1322.0, 1358.0, 45, None, False, "Bani Park leafy garden bed"),
        ("vehicles.scooter.activa.a", -1528.0, 1321.5, 90, None, False, "Resident scooter parked along Ram Marg"),
        ("samples.vehicle.auto.rickshaw.a", -1398.0, 1452.0, 45, None, False, "Auto-rickshaw on Bani Park avenue"),
    ],
    "c5_12": [
        # Subhash Nagar / Nand Rd street life
        ("handmade_p5w14.prop.bazaar_chai_stall.a", -1804.0, 1098.0, 240, None, False, "Nand Road neighborhood chai stall"),
        ("vehicles.scooter.activa.a", -1808.0, 1096.0, 60, None, False, "Shopper scooter parked on Nand Road"),
        ("handmade_p5w14.prop.garden_lawn_bed.a", -1716.0, 986.0, 140, None, False, "Subhash Nagar market planter bed"),
    ],
    "c8_12": [
        # Nahargarh foothill mohalla street life
        ("vehicles.scooter.activa.a", -672.0, 899.0, 40, None, False, "Resident scooter parked on Nahargarh foothill lane"),
        ("handmade_p5w14.prop.bazaar_chai_stall.a", -706.0, 1148.0, 20, None, False, "Foothill mohalla evening tea stall"),
    ],
    "c9_12": [
        # Purani Basti rasta street life
        ("vehicles.scooter.chetak.vintage.a", -191.0, 888.0, 120, None, False, "Classic scooter parked along Uniyaron Ka Rasta"),
        ("market.cart.chaat.golgappa.a", -270.0, 1034.0, 70, None, False, "Purani Basti chaat cart on stepped haveli lane"),
    ],
    "c7_12": [
        ("handmade_p5w14.prop.bazaar_chai_stall.a", -886.0, 884.0, 95, None, False, "Powerhouse Road mohalla chai tapri"),
        ("vehicles.scooter.activa.a", -889.0, 885.5, 95, None, False, "Parked scooter along Powerhouse Road lane"),
    ],
}


def main() -> None:
    bboxes = load_bboxes()
    total_added = 0
    total_skipped = 0

    for cid, items in sorted(PASS3_PLAN.items()):
        cpath = CHUNKS_DIR / f"{cid}.json"
        data = json.loads(cpath.read_text(encoding="utf-8"))
        # Strip any prior pass3 entries for clean idempotency
        pls = [p for p in data["placements"] if p.get("src") != "p5w14_pass3" and not str(p.get("why", "")).startswith("[P5W14-P3]")]

        x0, x1, z0, z1 = chunk_rect(cid)
        # Build 2D AABB list for solid obstacles (buildings, landmarks, vehicles, props)
        solid_boxes = []
        road_boxes = []
        for p in pls:
            ref = p["ref"]
            bb = bboxes.get(ref, [1.0, 1.0, 1.0])
            sc = p.get("scale", [1.0, 1.0, 1.0])
            if isinstance(sc, (int, float)): sc = [float(sc), float(sc), float(sc)]
            box2 = aabb2d(p["pos"][0], p["pos"][2], p.get("rotY", 0.0), bb, sc)
            if ref.startswith("roads."):
                road_boxes.append(box2)
            else:
                solid_boxes.append(box2)

        added = 0
        for ref, x, z, rot_y, variant, allow_on_road, why in items:
            if ref not in bboxes:
                print(f"  MISSING REF in index: {ref}")
                total_skipped += 1
                continue
            if not (x0 + 1.5 <= x <= x1 - 1.5 and z0 + 1.5 <= z <= z1 - 1.5):
                print(f"  OOB in {cid}: {ref} ({x},{z})")
                total_skipped += 1
                continue
            bb = bboxes[ref]
            box2 = aabb2d(x, z, rot_y, bb, [1.0, 1.0, 1.0])
            # Check collision with solid objects (unless festive arch spanning open space)
            is_arch = False
            hit = False
            if True:
                for sb in solid_boxes:
                    if overlaps(box2, sb, pad=0.15):
                        hit = True
                        break
                if not hit and not allow_on_road:
                    for rb in road_boxes:
                        if overlaps(box2, rb, pad=0.10):
                            hit = True
                            break
            if hit:
                # Try gentle spiral nudge up to 5m to find clean spot
                placed_ok = False
                for r in (1.5, 2.5, 3.5, 4.5, 5.5):
                    for ang_deg in range(0, 360, 45):
                        nx = round(x + r * math.cos(math.radians(ang_deg)), 2)
                        nz = round(z + r * math.sin(math.radians(ang_deg)), 2)
                        if not (x0 + 1.5 <= nx <= x1 - 1.5 and z0 + 1.5 <= nz <= z1 - 1.5):
                            continue
                        nb = aabb2d(nx, nz, rot_y, bb, [1.0, 1.0, 1.0])
                        if any(overlaps(nb, sb, pad=0.15) for sb in solid_boxes):
                            continue
                        if not allow_on_road and any(overlaps(nb, rb, pad=0.10) for rb in road_boxes):
                            continue
                        x, z, box2 = nx, nz, nb
                        placed_ok = True
                        break
                    if placed_ok:
                        break
                if not placed_ok:
                    print(f"  SKIP (collision) {cid}: {ref} near ({x},{z})")
                    total_skipped += 1
                    continue

            y = round(max(ground_mesh_y(x, z), elev_bilinear(x, z)) , 3)
            rec = {
                "ref": ref,
                "pos": [round(x, 3), y, round(z, 3)],
                "rotY": rot_y,
                "scale": [1, 1, 1],
                "src": "new",
                "why": f"[P5W14-P3] {why}",
            }
            if variant:
                rec["variant"] = variant
            pls.append(rec)
            if not is_arch:
                solid_boxes.append(box2)
            added += 1
            total_added += 1

        data["placements"] = pls
        cpath.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        print(f"{cid}: +{added} Pass-3 placements (total {len(pls)})")

    print(f"Pass-3 done: +{total_added} added, {total_skipped} skipped")


if __name__ == "__main__":
    main()
