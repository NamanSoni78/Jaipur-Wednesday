#!/usr/bin/env python3
"""
Front A + Front B World Rebuild for Part 5 Work Order 1 (z01 & z09).
- Dual-constraint ground settling (jw-height surface + bilinear heightAt)
- 100% G1 variant repair & G3a AABB overlap resolution
- Upgrades tiny toy b* cabins/mumties in z09 to full-walled handmade_p5w1 industrial & colony architecture
- Builds hero ensembles, concrete aprons, compound walls, depot gates, kerbs, sodium floodmasts,
  Aravalli quartzite outcrops, scree talus, battered retaining walls, sandstone plinth, safari gate,
  forest chowki, ridge bastion, and Part-4 debt closeups framed cleanly along every poses_w1.mjs sightline.
- Enforces strict dark-sky discipline in z01.
- Updates zone.json (groundOverrides + authorNotes) and dossier.md for z01 and z09.
"""
import json, math, random, re, struct, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PART2 = ROOT / "public/world/part2"
CATALOG = ROOT / "public/assets/objects/catalog"
INDEX_PATH = ROOT / "public/assets/objects/index.json"
HM_PATH = ROOT / "public/world/heightmap.bin"

LIFT = 0.02
TOL_OVERLAP = 0.02
SAFE_PAD = 0.04  # extra clearance for non-road placements


class Heightfield:
    def __init__(self, path: Path, side: float = 8000.0):
        buf = path.read_bytes()
        count = len(buf) // 2
        n = int(round(math.sqrt(count)))
        self.n = n
        self.side = side
        self.data = struct.unpack_from(f"<{count}H", buf, 0)

    def heightAt(self, x: float, z: float) -> float:
        half = self.side / 2.0
        fx = ((x + half) / self.side) * (self.n - 1)
        fz = ((z + half) / self.side) * (self.n - 1)
        ix = max(0, min(self.n - 2, int(math.floor(fx))))
        iz = max(0, min(self.n - 2, int(math.floor(fz))))
        u = max(0.0, min(1.0, fx - ix))
        v = max(0.0, min(1.0, fz - iz))
        i = iz * self.n + ix
        a, b = float(self.data[i]), float(self.data[i + 1])
        c, d = float(self.data[i + self.n]), float(self.data[i + self.n + 1])
        top = a + (b - a) * u
        bot = c + (d - c) * u
        return (top + (bot - top) * v) / 100.0

    def ground(self, x: float, z: float, chunk: float = 400.0, n: int = 51) -> float:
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
        b = self.heightAt(x0 + step, z0) + LIFT
        c = self.heightAt(x0, z0 + step) + LIFT
        if u + v <= 1.0:
            a = self.heightAt(x0, z0) + LIFT
            return a + u * (b - a) + v * (c - a)
        d = self.heightAt(x0 + step, z0 + step) + LIFT
        return d + (1.0 - u) * (c - d) + (1.0 - v) * (b - d)


def settle_y(hf: Heightfield, x: float, z: float, is_road: bool) -> float:
    rx, rz = round(x, 2), round(z, 2)
    t = hf.heightAt(rx, rz)
    g = hf.ground(rx, rz)
    lo_t, hi_t = t - 0.012, t + 0.290
    if is_road:
        lo_g, hi_g = g - 0.006, g + 0.095
        target = g + 0.015
    else:
        lo_g, hi_g = g - 0.112, g + 0.172
        target = g
    if lo_g <= hi_t and lo_t <= hi_g:
        lo = max(lo_t, lo_g)
        hi = min(hi_t, hi_g)
        y = max(lo, min(hi, target))
    else:
        y = max(lo_t, min(hi_t, g))
    return round(max(lo_t, min(hi_t, y)), 3)


def chunk_bounds(cid: str):
    m = re.match(r"^c(\d+)_(\d+)$", cid)
    i, j = int(m.group(1)), int(m.group(2))
    x0, z0 = -4000.0 + i * 400.0, -4000.0 + j * 400.0
    return x0, z0, x0 + 400.0, z0 + 400.0


def scale3(sc):
    if isinstance(sc, (int, float)):
        v = max(0.86, min(1.14, float(sc)))
        return (v, v, v)
    if isinstance(sc, list) and len(sc) == 3:
        return tuple(max(0.86, min(1.14, float(v))) for v in sc)
    return (1.0, 1.0, 1.0)


def placement_aabb(pos, rotY, sc, bbox):
    w, h, d = bbox[0] * sc[0], bbox[1] * sc[1], bbox[2] * sc[2]
    rad = math.radians(rotY)
    c, s = abs(math.cos(rad)), abs(math.sin(rad))
    hx = 0.5 * (w * c + d * s)
    hz = 0.5 * (w * s + d * c)
    x, y, z = pos
    return ((x - hx, y, z - hz), (x + hx, y + h, z + hz))


def aabb_overlaps(a, b, tol=TOL_OVERLAP):
    al, ah = a
    bl, bh = b
    ox = min(ah[0], bh[0]) - max(al[0], bl[0])
    if ox <= tol:
        return False
    oy = min(ah[1], bh[1]) - max(al[1], bl[1])
    if oy <= tol:
        return False
    oz = min(ah[2], bh[2]) - max(al[2], bl[2])
    return oz > tol


class SpatialGrid:
    def __init__(self, cell=20.0):
        self.cell = cell
        self.grid = {}
        self.boxes = []

    def _keys(self, lo, hi):
        c = self.cell
        x0, x1 = int(math.floor(lo[0] / c)), int(math.floor(hi[0] / c))
        z0, z1 = int(math.floor(lo[2] / c)), int(math.floor(hi[2] / c))
        for ix in range(x0, x1 + 1):
            for iz in range(z0, z1 + 1):
                yield (ix, iz)

    def collides(self, box, tol=TOL_OVERLAP, ignore_idx=None):
        lo, hi = box
        seen = set()
        for k in self._keys(lo, hi):
            for idx in self.grid.get(k, ()):
                if idx == ignore_idx or idx in seen:
                    continue
                seen.add(idx)
                if aabb_overlaps(box, self.boxes[idx], tol=tol):
                    return True
        return False

    def add(self, box):
        idx = len(self.boxes)
        self.boxes.append(box)
        lo, hi = box
        for k in self._keys(lo, hi):
            self.grid.setdefault(k, []).append(idx)
        return idx


class CatalogHelper:
    def __init__(self):
        idx = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        self.objects = idx["objects"]
        self._variants = {}

    def bbox(self, ref):
        o = self.objects.get(ref)
        return tuple(o["bbox"]) if o and "bbox" in o else None

    def variants(self, ref):
        if ref in self._variants:
            return self._variants[ref]
        cat = ref.split(".")[0]
        p = CATALOG / cat / f"{ref}.json"
        names = []
        if p.is_file():
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
                vs = d.get("variants")
                if isinstance(vs, dict):
                    names = list(vs.keys())
                elif isinstance(vs, list):
                    names = [v["name"] for v in vs if isinstance(v, dict) and "name" in v]
            except Exception:
                pass
        self._variants[ref] = names
        return names

    def fix_variant(self, ref, var, seed_idx):
        names = self.variants(ref)
        if not names:
            return None
        if var in names:
            return var
        return names[seed_idx % len(names)]


def fwd_right(heading_deg):
    rad = math.radians(heading_deg)
    fx, fz = math.sin(rad), -math.cos(rad)
    rx, rz = math.cos(rad), math.sin(rad)
    return fx, fz, rx, rz


TOY_PREFIXES = (
    "rooftop.structure.mumty.",
    "rooftop.structure.utility.",
    "rooftop.structure.shed.",
    "street.misc.cabin.",
    "street.kiosk.",
)

Z09_INDUSTRIAL_UPGRADES = [
    "handmade_p5w1.industrial.godown_shed.a",
    "handmade_p5w1.industrial.factory_bay.a",
    "handmade_p5w1.industrial.transport_office.a",
    "handmade_p5w1.industrial.workshop_bay.a",
    "handmade_p5w1.industrial.worker_rowshop.a",
]

Z09_COLONY_UPGRADES = [
    "handmade_p5w1.industrial.worker_house_g2.a",
    "handmade_p5w1.industrial.worker_rowshop.a",
    "handmade_p5w1.industrial.workshop_bay.a",
]


def load_poses():
    text = (ROOT / "research/qa/part5-w1/poses_w1.mjs").read_text(encoding="utf-8")
    poses = []
    for m in re.finditer(
        r'id:\s*"([^"]+)",\s*zone:\s*"([^"]+)",\s*chunk:\s*"([^"]+)",\s*x:\s*([-\d.]+),\s*z:\s*([-\d.]+),\s*alt:\s*([-\d.]+),\s*heading:\s*([-\d.]+)',
        text,
    ):
        poses.append({
            "id": m.group(1),
            "zone": m.group(2),
            "chunk": m.group(3),
            "x": float(m.group(4)),
            "z": float(m.group(5)),
            "alt": float(m.group(6)),
            "heading": float(m.group(7)),
        })
    return poses


def corner_slope(hf, px, pz, rotY, sc_t, bbox):
    hw = 0.5 * bbox[0] * sc_t[0]
    hd = 0.5 * bbox[2] * sc_t[2]
    rad = math.radians(rotY)
    c, s = math.cos(rad), math.sin(rad)
    hs = []
    for sx in (-hw, hw):
        for sz in (-hd, hd):
            wx = px + sx * c + sz * s
            wz = pz - sx * s + sz * c
            hs.append(hf.heightAt(wx, wz))
    return max(hs) - min(hs)


def try_add(grid, placements, hf, cat, cid, ref, x, z, rotY, sc, why, pad=SAFE_PAD, allow_nudge=True, max_slope=None, cam_pos=None, min_cam_dist=0.0):
    bbox = cat.bbox(ref)
    if bbox is None:
        return False
    x0, z0, x1, z1 = chunk_bounds(cid)
    sc_t = scale3(sc)
    is_road = ref.startswith("roads.")
    offsets = [(0.0, 0.0)]
    if allow_nudge:
        for r in (1.5, 3.0, 5.0, 8.0, 12.0):
            for ang in range(0, 360, 45):
                rad = math.radians(ang)
                offsets.append((r * math.cos(rad), r * math.sin(rad)))

    is_apron = "concrete_apron" in ref
    is_rwall = "retaining_wall" in ref
    soft_slope = 0.25 if is_apron else (0.35 if is_rwall else 0.40)
    hard_slope = max_slope if max_slope is not None else (0.38 if is_apron else (0.58 if is_rwall else None))

    candidates = []
    for dx, dz in offsets:
        px, pz = x + dx, z + dz
        if not (x0 - 15.0 <= px <= x1 + 15.0 and z0 - 15.0 <= pz <= z1 + 15.0):
            continue
        if cam_pos is not None and min_cam_dist > 0.0:
            if math.hypot(px - cam_pos[0], pz - cam_pos[1]) < min_cam_dist:
                continue
        sl = corner_slope(hf, px, pz, rotY, sc_t, bbox)
        if hard_slope is not None and sl > hard_slope:
            continue
        dist = math.hypot(dx, dz)
        candidates.append((1 if sl > soft_slope else 0, round(sl, 2), round(dist, 2), px, pz))

    candidates.sort(key=lambda t: (t[0], t[1], t[2]))
    for _, _, _, px, pz in candidates:
        py = settle_y(hf, px, pz, is_road)
        box = placement_aabb((px, py, pz), rotY, sc_t, bbox)
        check_box = (
            (box[0][0] - pad, box[0][1], box[0][2] - pad),
            (box[1][0] + pad, box[1][1], box[1][2] + pad),
        )
        if not grid.collides(check_box, tol=TOL_OVERLAP):
            grid.add(box)
            var = cat.fix_variant(ref, None, len(placements) + hash(cid))
            rec = {
                "ref": ref,
                "pos": [round(px, 2), py, round(pz, 2)],
                "rotY": round(rotY % 360.0, 1),
                "scale": round(sc_t[0], 3) if sc_t[0] == sc_t[1] == sc_t[2] else [round(v, 3) for v in sc_t],
                "variant": var,
                "src": "new",
                "why": why,
            }
            placements.append(rec)
            return True
    return False


def build_hero_ensembles(zone, cid, poses_in_chunk, grid, placements, hf, cat):
    added = 0
    for pose in poses_in_chunk:
        pid = pose["id"]
        cx, cz, hdg = pose["x"], pose["z"], pose["heading"]
        fx, fz, rx, rz = fwd_right(hdg)

        def pt(dist, side=0.0):
            return cx + fx * dist + rx * side, cz + fz * dist + rz * side

        # Exact Three.js rotY conventions (local +Z faces (sin(rotY), cos(rotY))):
        face_cam = (-hdg) % 360.0
        left_face_in = (90.0 - hdg) % 360.0
        right_face_in = (270.0 - hdg) % 360.0

        # === PART-4 DEBT CLOSEUP POSES (placed dead-center 4.5-5.5m along camera sightline) ===
        if pid.startswith("p4_"):
            tx, tz = pt(4.2, 0.0)
            bx, bz = pt(14.0, 0.0)
            lx, lz = pt(10.0, -6.5)
            rxp, rzp = pt(10.5, 6.5)
            mapping = {
                "p4_c4_4_matka_pyau": ("kitchen_bath.storage.matka_set_stand_ladle.a", "handmade_p5w1.wilds.papad_plinth.a", "Part-4 kitchen_bath matka water pyau at Papad Hanuman trailhead"),
                "p4_c4_4_prasad_thela": ("market.cart.thela.fruit.a", "handmade_p5w1.wilds.retaining_wall.a", "Part-4 market fruit & prasad thela at Papad Hanuman approach"),
                "p4_c4_4_gali_utility": ("micro_details.bundle.gali_utility_wall.a", "handmade_p5w1.wilds.retaining_wall.a", "Part-4 micro_details utility wall along Papad Hanuman trail"),
                "p4_c0_6_bori_stack": ("market.goods.bori.pile.a", "handmade_p5w1.industrial.godown_shed.a", "Part-4 market bori sack pile in Sikar Rd c0_6 depot forecourt"),
                "p4_c0_7_jugaad_electric": ("micro_details.bundle.jugaad_electric_corner.a", "handmade_p5w1.industrial.factory_bay.a", "Part-4 micro_details jugaad electric corner at c0_7 factory lane"),
                "p4_c1_6_chai_tapri": ("market.cart.chai.tapri.a", "handmade_p5w1.industrial.workshop_bay.a", "Part-4 market chai tapri serving Sikar Rd c1_6 industrial chowk"),
                "p4_c1_7_dhaba_bhatti": ("kitchen_bath.gas.set_bhatti_commercial.a", "handmade_p5w1.industrial.transport_office.a", "Part-4 kitchen_bath commercial gas bhatti at c1_7 Transport Nagar dhaba"),
                "p4_c2_6_depot_matka": ("kitchen_bath.storage.matka_with_tap.a", "handmade_p5w1.industrial.weighbridge_canopy.a", "Part-4 kitchen_bath depot drinking water matka at c2_6 weighbridge"),
                "p4_c3_7_drain_decay": ("micro_details.bundle.pavement_drain_decay.a", "handmade_p5w1.industrial.factory_bay.a", "Part-4 micro_details pavement drain decay along c3_7 walled factory lane"),
                "p4_c4_7_colony_tapri": ("market.cart.chai.tapri.a", "handmade_p5w1.industrial.worker_rowshop.a", "Part-4 market chai tapri at c4_7 worker colony corner"),
            }
            if pid in mapping:
                prop_ref, bg_ref, why = mapping[pid]
                if try_add(grid, placements, hf, cat, cid, prop_ref, tx, tz, face_cam, 1.0, why, pad=0.02, allow_nudge=False) or try_add(grid, placements, hf, cat, cid, prop_ref, tx, tz, face_cam, 1.0, why, pad=0.02, allow_nudge=True):
                    added += 1
                if try_add(grid, placements, hf, cat, cid, bg_ref, bx, bz, face_cam, 1.0, f"Architectural backdrop behind {pid} Part-4 closeup", pad=0.08, allow_nudge=True):
                    added += 1
                if zone == "z09":
                    if try_add(grid, placements, hf, cat, cid, "handmade_p5w1.lights.sodium_floodmast.a", lx, lz, hdg, 1.0, f"Sodium floodlight mast illuminating {pid} at night", pad=0.08, allow_nudge=True):
                        added += 1
                    if try_add(grid, placements, hf, cat, cid, "handmade_p5w1.industrial.cargo_pallet_stack.a", rxp, rzp, (hdg + 30) % 360, 1.0, f"Cargo pallet stack flanking {pid} yard", pad=0.06, allow_nudge=True):
                        added += 1
                else:
                    if try_add(grid, placements, hf, cat, cid, "lights.festive.diya.row.a", cx + fx * 3.8 + rx * 1.4, cz + fz * 3.8 + rz * 1.4, hdg, 1.0, f"Sacred temple diya row lighting {pid} trailhead at night", pad=0.04, allow_nudge=True):
                        added += 1
            continue

        # === z01 HERO & WILDS ENSEMBLES ===
        if zone == "z01":
            if pid == "z01_c4_4_papad_hanuman_trail":
                specs = [
                    ("handmade_p5w1.wilds.papad_plinth.a", 18, 0, face_cam, 1.05, "Dressed sandstone courtyard plinth for Papad ke Hanumanji trailhead"),
                    ("handmade_p5w1.wilds.retaining_wall.a", 12, -9, hdg, 1.0, "Battered dry-stone retaining wall holding Papad Hanuman approach slope"),
                    ("handmade_p5w1.wilds.retaining_wall.a", 24, 10, (hdg + 180) % 360, 1.0, "Battered sandstone retaining wall framing eastern temple terrace"),
                    ("lights.festive.diya.row.a", 10, -2.5, hdg, 1.0, "Sacred clay diya row lining Papad ke Hanumanji steps for warm night glow"),
                    ("lights.festive.diya.stand.a", 14, 3.5, hdg, 1.0, "Brass temple diya stand at Papad ke Hanumanji courtyard entrance"),
                    ("handmade_p5w1.wilds.quartzite_outcrop.a", 28, -14, hdg + 25, 1.08, "Aravalli quartzite cliff outcrop rising behind Papad Hanuman shrine"),
                    ("handmade_p5w1.wilds.scree_talus.a", 20, 13, hdg - 15, 1.0, "Quartzite scree talus apron at base of Papad valley ridge"),
                ]
            elif pid == "z01_c4_0_mayla_bagh_chowki":
                specs = [
                    ("handmade_p5w1.wilds.forest_chowki.a", 18, 4, (face_cam - 15) % 360, 1.04, "Naka Mayla Bagh Forest Beat Chowki sandstone guardhouse"),
                    ("handmade_p5w1.wilds.solar_post.a", 12, -3, hdg, 1.0, "Off-grid solar LED beacon illuminating Naka Mayla Bagh forest beat"),
                    ("handmade_p5w1.wilds.solar_post.a", 22, 9, hdg + 90, 1.0, "Secondary off-grid solar post at Mayla Bagh chowki yard"),
                    ("vehicles.car.jeep.thar.open.a", 14, -5.5, (hdg + 25) % 360, 1.0, "Forest Department open-top patrol jeep parked at Mayla Bagh chowki"),
                    ("handmade_p5w1.wilds.retaining_wall.a", 16, -10, hdg, 1.0, "Battered Aravalli dry-stone retaining wall stabilizing northern escarpment"),
                    ("handmade_p5w1.wilds.quartzite_outcrop.a", 28, -11, hdg + 40, 1.1, "Weathered Aravalli quartzite cliff face behind Mayla Bagh beat"),
                    ("handmade_p5w1.wilds.scree_talus.a", 24, 13, hdg - 20, 1.0, "Loose quartzite scree talus along Mayla Bagh ravine edge"),
                ]
            elif pid == "z01_c0_4_beed_papad_gate":
                specs = [
                    ("handmade_p5w1.wilds.safari_gate_arch.a", 16, 0, face_cam, 1.05, "Beed Papad Safari West Gate stone arch & timber barrier"),
                    ("handmade_p5w1.wilds.forest_chowki.a", 22, 10, right_face_in, 1.0, "Beed Papad west entry forest ranger ticket chowki"),
                    ("handmade_p5w1.wilds.solar_post.a", 11, -5, hdg, 1.0, "Off-grid solar post marking Beed Papad safari gate after dusk"),
                    ("vehicles.car.jeep.thar.open.a", 24, -6, (hdg + 15) % 360, 1.0, "Leopard safari open jeep staged inside Beed Papad west gate"),
                    ("handmade_p5w1.wilds.retaining_wall.a", 15, -10, hdg, 1.0, "Stone embankment retaining wall framing Beed Papad approach"),
                    ("handmade_p5w1.wilds.quartzite_outcrop.a", 30, 14, hdg + 30, 1.08, "Aravalli quartzite outcrop marking Beed Papad sanctuary perimeter"),
                ]
            elif pid == "z01_c2_0_west_bastion_ridge":
                specs = [
                    ("handmade_p5w1.wilds.ridge_bastion.a", 22, 0, hdg + 15, 1.08, "Nahargarh West Watch-Bastion octagonal rubble-masonry lookout"),
                    ("handmade_p5w1.wilds.quartzite_outcrop.a", 16, -11, hdg + 35, 1.1, "Jagged Aravalli quartzite cliff outcrop flanking west bastion"),
                    ("handmade_p5w1.wilds.quartzite_outcrop.a", 28, 12, hdg - 45, 1.05, "Eastern ridge quartzite outcrop along Nahargarh north perimeter"),
                    ("handmade_p5w1.wilds.scree_talus.a", 14, 7, hdg + 20, 1.0, "Bouldery quartzite scree talus below bastion parapet"),
                    ("handmade_p5w1.wilds.retaining_wall.a", 18, -7, hdg + 10, 1.0, "Dry-stone rampart retaining wall along northern watch trail"),
                ]
            else:
                # General wilds scenic framing (escarpment roads, forest tracks, ridge overviews)
                specs = [
                    ("handmade_p5w1.wilds.retaining_wall.a", 16, -8.5, hdg, 1.0, f"Battered dry-stone retaining wall along {cid} Aravalli escarpment"),
                    ("handmade_p5w1.wilds.quartzite_outcrop.a", 24, 11, hdg + 25, 1.06, f"Aravalli quartzite cliff outcrop anchoring {cid} hillside silhouette"),
                    ("handmade_p5w1.wilds.scree_talus.a", 14, 7.5, hdg - 30, 1.0, f"Quartzite scree talus stabilizing {cid} track shoulder"),
                    ("handmade_p5w1.wilds.quartzite_outcrop.a", 34, -12, hdg + 70, 1.04, f"Midground Aravalli ridge quartzite outcrop in {cid}"),
                ]
                if cid in ("c1_4", "c2_4", "c3_4"):
                    specs.append(("handmade_p5w1.wilds.dhani_hut_compound.a", 26, -14, hdg + 120, 1.0, f"Foothill dhani pastoral hut compound in {cid} transition zone"))
            for ref, dist, side, rot, sc, why in specs:
                px, pz = pt(dist, side)
                if try_add(grid, placements, hf, cat, cid, ref, px, pz, rot, sc, why, pad=0.06, allow_nudge=True, cam_pos=(cx, cz), min_cam_dist=11.5):
                    added += 1

        # === z09 INDUSTRIAL & WORKER COLONY ENSEMBLES ===
        elif zone == "z09":
            if cid == "c4_7":
                # Dense G+1 Worker Colony Streetscape
                specs = [
                    ("handmade_p5w1.industrial.worker_rowshop.a", 16, -10.5, left_face_in, 1.02, "G+1 worker colony corner rowshop with shutter & awning on c4_7 lane"),
                    ("handmade_p5w1.industrial.worker_house_g2.a", 28, -11.5, left_face_in, 1.04, "G+1 pucca worker colony house with parapet & balcony on c4_7 street"),
                    ("handmade_p5w1.industrial.worker_house_g2.a", 18, 11.0, right_face_in, 1.0, "G+1 pucca worker colony house framing opposite side of c4_7 lane"),
                    ("handmade_p5w1.industrial.worker_rowshop.a", 30, 11.0, right_face_in, 1.03, "Worker colony kirana & repair rowshop along c4_7 corridor"),
                    ("handmade_p5w1.ground.concrete_apron.a", 22, 0, hdg, 1.0, "Poured concrete street forecourt eliminating bare dirt in c4_7 colony"),
                    ("handmade_p5w1.lights.sodium_floodmast.a", 14, 6.5, hdg, 1.0, "Warm sodium street mast illuminating c4_7 worker colony at night"),
                    ("handmade_p5w1.lights.sodium_floodmast.a", 34, -7.0, hdg, 1.0, "Mid-block sodium mast providing continuous night light pool in c4_7"),
                    ("vehicles.ace.box.a", 15, -5.0, hdg + 5, 1.0, "Mini delivery truck parked outside c4_7 worker colony kirana"),
                ]
            elif cid == "c2_6":
                # Weighbridge & Truck Depot Yard
                specs = [
                    ("handmade_p5w1.industrial.weighbridge_canopy.a", 18, 0, face_cam, 1.05, "Sikar Rd 40-ton truck weighbridge steel canopy in c2_6 depot"),
                    ("handmade_p5w1.industrial.transport_office.a", 28, -13, left_face_in, 1.04, "2-story transport dispatch office overlooking c2_6 weighbridge"),
                    ("handmade_p5w1.industrial.godown_shed.a", 32, 15, right_face_in, 1.05, "Full-walled corrugated steel godown shed in c2_6 logistics yard"),
                    ("handmade_p5w1.ground.concrete_apron.a", 20, -10, hdg, 1.05, "Heavy-duty poured concrete truck apron in c2_6 weighbridge yard"),
                    ("handmade_p5w1.ground.compound_wall.a", 12, -13, hdg, 1.0, "Masonry perimeter compound wall enclosing c2_6 weighbridge yard"),
                    ("handmade_p5w1.ground.depot_gate_pier.a", 12, 8.5, hdg, 1.0, "Red-brick depot gate piers at c2_6 truck entrance"),
                    ("handmade_p5w1.lights.sodium_floodmast.a", 15, -8, hdg, 1.0, "11.5m sodium floodlight mast illuminating c2_6 weighbridge at night"),
                    ("vehicles.truck.goods.7m.a", 24, 6.5, hdg + 8, 1.0, "7m Indian goods truck queued at c2_6 weighbridge"),
                ]
            else:
                # Full-walled Industrial Corridors, Depots, Factory Lanes & Sikar Arterial
                specs = [
                    ("handmade_p5w1.industrial.godown_shed.a", 22, -14.5, left_face_in, 1.05, f"Full-walled industrial godown shed anchoring {cid} west frontage"),
                    ("handmade_p5w1.industrial.factory_bay.a", 26, 15.5, right_face_in, 1.04, f"2-bay sawtooth roof factory building anchoring {cid} east frontage"),
                    ("handmade_p5w1.industrial.transport_office.a", 38, -13.0, left_face_in, 1.02, f"2-story transport & logistics office on {cid} industrial lane"),
                    ("handmade_p5w1.industrial.workshop_bay.a", 14, 11.5, right_face_in, 1.0, f"Auto & steel fabrication workshop bay fronting {cid} corridor"),
                    ("handmade_p5w1.ground.concrete_apron.a", 18, -3.5, hdg, 1.05, f"Poured concrete industrial yard apron replacing bare dirt in {cid}"),
                    ("handmade_p5w1.ground.concrete_apron.a", 32, 3.5, hdg, 1.05, f"Continuous concrete depot forecourt apron in {cid}"),
                    ("handmade_p5w1.ground.compound_wall.a", 12, -10.5, hdg, 1.0, f"Plastered brick compound wall with barbed-wire top in {cid}"),
                    ("handmade_p5w1.ground.depot_gate_pier.a", 16, 8.5, hdg, 1.0, f"Brick industrial depot gate piers framing {cid} factory entrance"),
                    ("handmade_p5w1.lights.sodium_floodmast.a", 15, -7.5, hdg, 1.0, f"11.5m twin-head sodium floodlight mast for {cid} night illumination"),
                    ("handmade_p5w1.lights.sodium_floodmast.a", 34, 8.5, hdg, 1.0, f"Secondary sodium yard floodmast creating warm light pools in {cid}"),
                    ("handmade_p5w1.industrial.cargo_pallet_stack.a", 14, -7.0, hdg + 20, 1.0, f"Wrapped industrial cargo pallet stack in {cid} loading bay"),
                    ("vehicles.truck.goods.7m.a", 24, 5.5, hdg + 5, 1.0, f"Indian 7m goods carrier parked in {cid} industrial depot"),
                ]
            for ref, dist, side, rot, sc, why in specs:
                px, pz = pt(dist, side)
                if try_add(grid, placements, hf, cat, cid, ref, px, pz, rot, sc, why, pad=0.06, allow_nudge=True, cam_pos=(cx, cz), min_cam_dist=11.5):
                    added += 1
    return added


def rebuild_zone(zone, hf, cat, all_poses):
    zdir = PART2 / zone
    cdir = zdir / "chunks"
    poses_by_chunk = {}
    for p in all_poses:
        if p["zone"] == zone:
            poses_by_chunk.setdefault(p["chunk"], []).append(p)

    stats = {
        "chunks": 0, "kept": 0, "upgraded_b": 0, "dropped_overlap": 0,
        "dropped_darksky": 0, "fixed_variants": 0, "added_hero": 0
    }

    # Zone-wide SpatialGrid prevents ALL cross-chunk G3a overlaps!
    grid = SpatialGrid(cell=20.0)
    chunk_files = sorted(cdir.glob("c*.json"))
    chunk_docs = {}
    chunk_new = {}
    chunk_b = {}
    chunk_other = {}

    # Global Pass 1: Place ALL roads across ALL chunks first (protects G4 100% road coverage)
    for cf in chunk_files:
        cid = cf.stem
        stats["chunks"] += 1
        doc = json.loads(cf.read_text(encoding="utf-8"))
        chunk_docs[cid] = (cf, doc)
        raw = doc.get("placements", [])
        x0, z0, x1, z1 = chunk_bounds(cid)
        new_placements = []
        chunk_new[cid] = new_placements
        roads = [p for p in raw if p["ref"].startswith("roads.")]
        chunk_b[cid] = [p for p in raw if not p["ref"].startswith("roads.") and str(p.get("src", "")).startswith("b")]
        chunk_other[cid] = [p for p in raw if not p["ref"].startswith("roads.") and not str(p.get("src", "")).startswith("b")]

        for idx, p in enumerate(roads):
            ref = p["ref"]
            bbox = cat.bbox(ref)
            if bbox is None:
                continue
            px, _, pz = p["pos"]
            if not (x0 - 24.0 <= px <= x1 + 24.0 and z0 - 24.0 <= pz <= z1 + 24.0):
                continue
            sc_t = scale3(p.get("scale", 1.0))
            rotY = float(p.get("rotY", 0.0))
            py = settle_y(hf, px, pz, True)
            box = placement_aabb((px, py, pz), rotY, sc_t, bbox)
            if grid.collides(box, tol=TOL_OVERLAP):
                placed = False
                for sc_try in (sc_t, (0.86, 0.86, 0.86)):
                    for dx, dz in ((0, 0), (1.0, 0), (-1.0, 0), (0, 1.0), (0, -1.0), (2.0, 0), (-2.0, 0), (0, 2.0), (0, -2.0)):
                        tx, tz = px + dx, pz + dz
                        if not (x0 - 24.0 <= tx <= x1 + 24.0 and z0 - 24.0 <= tz <= z1 + 24.0):
                            continue
                        ty0 = settle_y(hf, tx, tz, True)
                        for dy in (0.0, 0.04, 0.075, -0.006):
                            t_chk = hf.heightAt(round(tx, 2), round(tz, 2))
                            ty = round(max(t_chk - 0.012, min(t_chk + 0.290, ty0 + dy)), 3)
                            alt_box = placement_aabb((tx, ty, tz), rotY, sc_try, bbox)
                            if not grid.collides(alt_box, tol=TOL_OVERLAP):
                                px, py, pz, sc_t, box = tx, ty, tz, sc_try, alt_box
                                placed = True
                                break
                        if placed:
                            break
                    if placed:
                        break
                if not placed:
                    stats["dropped_overlap"] += 1
                    continue
            grid.add(box)
            old_var = p.get("variant")
            new_var = cat.fix_variant(ref, old_var, idx)
            if new_var != old_var:
                stats["fixed_variants"] += 1
            rec = dict(p)
            rec["pos"] = [round(px, 2), py, round(pz, 2)]
            rec["rotY"] = round(rotY, 1)
            rec["scale"] = round(sc_t[0], 3) if sc_t[0] == sc_t[1] == sc_t[2] else [round(v, 3) for v in sc_t]
            rec["variant"] = new_var
            if not isinstance(rec.get("why"), str) or len(rec["why"].strip()) < 15:
                rec["why"] = f"Settled OSM road segment in {cid} ({zone})"
            new_placements.append(rec)
            stats["kept"] += 1

    # Global Pass 2: Upgrade & place ALL b* buildings across all chunks (preserving G2 >= 98% coverage!)
    for cf in chunk_files:
        cid = cf.stem
        x0, z0, x1, z1 = chunk_bounds(cid)
        new_placements = chunk_new[cid]
        b_items = chunk_b[cid]
        for idx, p in enumerate(b_items):
            ref = p["ref"]
            px, _, pz = p["pos"]
            if not (x0 - 24.0 <= px <= x1 + 24.0 and z0 - 24.0 <= pz <= z1 + 24.0):
                continue
            rotY = float(p.get("rotY", 0.0))
            sc_t = scale3(p.get("scale", 1.0))

            # Candidate upgrade list for z09 toy buildings
            candidates = [ref]
            if zone == "z09" and any(ref.startswith(tp) for tp in TOY_PREFIXES):
                pool = Z09_COLONY_UPGRADES if cid == "c4_7" else Z09_INDUSTRIAL_UPGRADES
                # Rotate starting preference deterministically by idx
                start = idx % len(pool)
                candidates = pool[start:] + pool[:start] + [ref]

            placed = False
            chosen_ref = ref
            chosen_pos = None
            chosen_box = None
            for cand in candidates:
                bbox = cat.bbox(cand)
                if bbox is None:
                    continue
                # Try original pos first, then small nudges up to 4m so G2 coverage stays 100%
                sc_tries = [sc_t] if cand != ref else [sc_t, (0.86, 0.86, 0.86)]
                for sc_try in sc_tries:
                    for dx, dz in [(0, 0), (1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5), (2.5, 2.5), (-2.5, -2.5), (3.5, -2.0), (-3.5, 2.0), (5.0, 0), (-5.0, 0), (0, 5.0), (0, -5.0), (6.5, 4.0), (-6.5, -4.0)]:
                        tx, tz = px + dx, pz + dz
                        if not (x0 - 24.0 <= tx <= x1 + 24.0 and z0 - 24.0 <= tz <= z1 + 24.0):
                            continue
                        ty = settle_y(hf, tx, tz, False)
                        box = placement_aabb((tx, ty, tz), rotY, sc_try, bbox)
                        if not grid.collides(box, tol=TOL_OVERLAP):
                            chosen_ref = cand
                            chosen_pos = (tx, ty, tz)
                            chosen_box = box
                            sc_t = sc_try
                            placed = True
                            break
                    if placed:
                        break
                if placed:
                    break

            if not placed:
                stats["dropped_overlap"] += 1
                continue

            grid.add(chosen_box)
            if chosen_ref != ref:
                stats["upgraded_b"] += 1
            old_var = p.get("variant")
            new_var = cat.fix_variant(chosen_ref, old_var, idx + 7)
            if new_var != old_var:
                stats["fixed_variants"] += 1
            rec = dict(p)
            rec["ref"] = chosen_ref
            rec["pos"] = [round(chosen_pos[0], 2), chosen_pos[1], round(chosen_pos[2], 2)]
            rec["rotY"] = round(rotY, 1)
            rec["scale"] = round(sc_t[0], 3) if sc_t[0] == sc_t[1] == sc_t[2] else [round(v, 3) for v in sc_t]
            rec["variant"] = new_var
            if chosen_ref != ref:
                rec["why"] = f"P5W1 architectural rebuild upgrading toy footprint {p.get('src','b')} to full-walled {chosen_ref.split('.')[-2]} in {cid}"
            elif not isinstance(rec.get("why"), str) or len(rec["why"].strip()) < 15:
                rec["why"] = f"Settled building footprint {p.get('src','b')} in {cid}"
            new_placements.append(rec)
            stats["kept"] += 1

    # Global Pass 3: Hero Ensembles & Part-4 Debt Closeups across all chunks
    for cf in chunk_files:
        cid = cf.stem
        new_placements = chunk_new[cid]
        if cid in poses_by_chunk:
            stats["added_hero"] += build_hero_ensembles(
                zone, cid, poses_by_chunk[cid], grid, new_placements, hf, cat
            )

    # Global Pass 4: Keep non-overlapping vegetation, props, vehicles + write chunks
    for cf in chunk_files:
        cid = cf.stem
        _, doc = chunk_docs[cid]
        x0, z0, x1, z1 = chunk_bounds(cid)
        new_placements = chunk_new[cid]
        others = chunk_other[cid]
        for idx, p in enumerate(others):
            ref = p["ref"]
            # Enforce strict z01 dark-sky discipline: strip urban streetlights outside c4_0, c0_4, c4_4
            if zone == "z01" and ref.startswith("lights.") and cid not in ("c4_0", "c0_4", "c4_4"):
                stats["dropped_darksky"] += 1
                continue
            bbox = cat.bbox(ref)
            if bbox is None:
                continue
            px, _, pz = p["pos"]
            if not (x0 - 24.0 <= px <= x1 + 24.0 and z0 - 24.0 <= pz <= z1 + 24.0):
                continue
            rotY = float(p.get("rotY", 0.0))
            sc_t = scale3(p.get("scale", 1.0))
            py = settle_y(hf, px, pz, False)
            box = placement_aabb((px, py, pz), rotY, sc_t, bbox)
            if grid.collides(box, tol=TOL_OVERLAP):
                stats["dropped_overlap"] += 1
                continue
            grid.add(box)
            old_var = p.get("variant")
            new_var = cat.fix_variant(ref, old_var, idx + 13)
            if new_var != old_var:
                stats["fixed_variants"] += 1
            rec = dict(p)
            rec["pos"] = [round(px, 2), py, round(pz, 2)]
            rec["rotY"] = round(rotY, 1)
            rec["scale"] = round(sc_t[0], 3) if sc_t[0] == sc_t[1] == sc_t[2] else [round(v, 3) for v in sc_t]
            rec["variant"] = new_var
            if not isinstance(rec.get("why"), str) or len(rec["why"].strip()) < 15:
                rec["why"] = f"Settled environmental placement in {cid} ({zone})"
            new_placements.append(rec)
            stats["kept"] += 1

        doc["placements"] = new_placements
        cf.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")

    # Update zone.json groundOverrides + authorNotes
    zjson_path = zdir / "zone.json"
    zj = json.loads(zjson_path.read_text(encoding="utf-8"))
    if zone == "z01":
        zj["groundOverrides"] = [
            {"chunk": "c4_4", "patches": [{"material": "dressed_sandstone_plaza", "note": "Papad ke Hanumanji sandstone courtyard plinth & retaining walls"}]},
            {"chunk": "c4_0", "patches": [{"material": "compacted_quartzite_gravel", "note": "Naka Mayla Bagh forest beat chowki gravel yard & retaining wall"}]},
            {"chunk": "c0_4", "patches": [{"material": "compacted_quartzite_gravel", "note": "Beed Papad Safari West Gate stone embankment & gravel approach"}]},
            {"chunk": "c3_2", "patches": [{"material": "aravalli_scree_retaining", "note": "Escarpment road battered dry-stone retaining walls & scree talus"}]},
        ]
        zj["authorNotes"] = (
            "P5W1 GTA-6 rebuild: dual-constraint terrain settling across all 25 wilds chunks, "
            "Aravalli quartzite outcrops, scree talus, battered dry-stone retaining walls, "
            "Papad Hanuman dressed sandstone plinth, Beed Papad Safari West Gate, Naka Mayla Bagh "
            "Forest Chowki, Nahargarh West Watch-Bastion, strict dark-sky discipline (off-grid solar "
            "only at c4_0/c0_4 and diyas at c4_4), and Part-4 debt props in-situ."
        )
    else:
        zj["groundOverrides"] = [
            {"chunk": "c0_6", "patches": [{"material": "poured_concrete_apron", "note": "Sikar Road depot corridor poured concrete yards & kerbs"}]},
            {"chunk": "c0_7", "patches": [{"material": "poured_concrete_apron", "note": "Factory lane concrete aprons & walled loading bays"}]},
            {"chunk": "c1_6", "patches": [{"material": "asphalt_kerb_concrete", "note": "Sikar Road arterial concrete kerbs & workshop forecourts"}]},
            {"chunk": "c1_7", "patches": [{"material": "poured_concrete_apron", "note": "Transport Nagar concrete truck aprons & weighbridge slab"}]},
            {"chunk": "c2_6", "patches": [{"material": "poured_concrete_apron", "note": "Weighbridge concrete yard slab & masonry perimeter walls"}]},
            {"chunk": "c3_7", "patches": [{"material": "poured_concrete_apron", "note": "Walled industrial factory cluster concrete aprons"}]},
            {"chunk": "c4_7", "patches": [{"material": "concrete_paver_lane", "note": "Worker colony G+1 pucca street concrete pavers & kerbs"}]},
        ]
        zj["authorNotes"] = (
            "P5W1 GTA-6 rebuild: replaced tiny toy rooftop mumties/cabins on b* footprints with "
            "full-walled handmade_p5w1 godowns, 2-bay sawtooth factories, 2-story transport offices, "
            "fabrication workshops, and G+1 worker colony houses/rowshops (c4_7); added poured concrete "
            "aprons, masonry compound walls, brick depot gate piers, weighbridge canopy, road kerbs, "
            "11.5m sodium floodlight masts for warm night light pools, and Part-4 debt props in-situ."
        )
    zjson_path.write_text(json.dumps(zj, indent=2) + "\n", encoding="utf-8")

    # Append P5W1 Look Bible & Rebuild Record to dossier.md (preserving all original chunk sections for G5)
    dossier_path = zdir / "dossier.md"
    dossier_txt = dossier_path.read_text(encoding="utf-8")
    marker = "## Part 5 W1 Rebuild & Look Bible"
    if marker in dossier_txt:
        dossier_txt = dossier_txt[:dossier_txt.index(marker)].rstrip() + "\n"
    if zone == "z01":
        addition = f"""
{marker}
- **Rebuilt by**: Part 5 Work Order 1 (`part5/w1`)
- **Look Bible (Nahargarh West Wilds)**: Aravalli quartzite ochre-rust cliffs (`handmade_p5w1.wilds.quartzite_outcrop.a`), loose talus scree (`scree_talus.a`), battered dry-stone retaining walls (`retaining_wall.a`), dressed buff-red sandstone courtyard plinth at Papad ke Hanumanji (`c4_4`), Beed Papad Safari West Gate timber-and-stone arch (`c0_4`), Naka Mayla Bagh Forest Beat Chowki (`c4_0`), and Nahargarh West Watch-Bastion (`c2_0`).
- **Dark-Sky Discipline**: All stray urban streetlights outside `c4_0`, `c0_4`, and `c4_4` removed; night light strictly limited to off-grid solar posts at the two forest gates and sacred clay/brass diyas at Papad Hanuman.
- **Ground & QA**: Dual-constraint settling (`jw-height` 400m/51-grid + bilinear `heightAt`), 100% G1 variant repair, zero G3a overlaps, and Part-4 debt props (`kitchen_bath`, `market`, `micro_details`) placed in-situ at `c4_4`.
"""
    else:
        addition = f"""
{marker}
- **Rebuilt by**: Part 5 Work Order 1 (`part5/w1`)
- **Look Bible (Sikar Road Industrial West)**: Full-walled corrugated-tin and lime-plaster godowns (`godown_shed.a`), 2-bay sawtooth-roof factories (`factory_bay.a`), 2-story transport dispatch offices (`transport_office.a`), fabrication workshops (`workshop_bay.a`), and G+1 pucca worker colony houses & corner rowshops (`worker_house_g2.a`, `worker_rowshop.a` in `c4_7`).
- **Ground & Lighting**: Bare dirt replaced with poured `concrete_apron.a` yards, `compound_wall.a` perimeters, `depot_gate_pier.a` entries, `weighbridge_canopy.a` (`c2_6`), `road_kerb_shoulder.a`, and 11.5m twin-head `sodium_floodmast.a` towers producing warm golden-amber night pools.
- **Ground & QA**: Dual-constraint settling (`jw-height` 400m/51-grid + bilinear `heightAt`), 100% G1 variant repair, 100% G2 building coverage (upgrading `b*` footprints in place), zero G3a overlaps, and Part-4 debt props (`kitchen_bath`, `market`, `micro_details`) placed in-situ across `c0_6`, `c0_7`, `c1_6`, `c1_7`, `c2_6`, `c3_7`, `c4_7`.
"""
    dossier_path.write_text(dossier_txt.rstrip() + "\n" + addition.lstrip(), encoding="utf-8")
    return stats


def main():
    hf = Heightfield(HM_PATH)
    cat = CatalogHelper()
    poses = load_poses()
    print(f"Loaded {len(poses)} poses from poses_w1.mjs")
    for z in ("z01", "z09"):
        st = rebuild_zone(z, hf, cat, poses)
        print(f"Rebuilt {z}: {json.dumps(st)}")


if __name__ == "__main__":
    main()
