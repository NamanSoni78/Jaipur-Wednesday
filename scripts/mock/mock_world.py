#!/usr/bin/env python3
"""Mock world generator for JAIPUR WEDNESDAY (V0.1 dev placeholder).
Produces the full public/world/ layout per docs/SPEC-WORLD-DATA.md + docs/SPEC-TEXTURES.md
with FAKE data. The real pipeline (scripts/pipeline) overwrites all of it.
Deterministic: seed everything. Run: tools/venv-mock/bin/python scripts/mock/mock_world.py
"""
import gzip, json, math, os, random, struct

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WORLD = os.path.join(ROOT, "public", "world")
GRID_N, CHUNK, SIZE, RES = 20, 400, 8000, 1024
RNG = random.Random(4242)

os.makedirs(os.path.join(WORLD, "chunks"), exist_ok=True)
os.makedirs(os.path.join(WORLD, "atlas"), exist_ok=True)

# ---------- heightmap (uint16 cm, north row 0) ----------
xs = np.linspace(-SIZE / 2, SIZE / 2, RES)
Zg, Xg = np.meshgrid(xs, xs, indexing="ij")  # Zg row (north->south), Xg col
ridge = 170 * np.exp(-(((Xg + 1400) ** 2) / 2200.0**2 + ((Zg + 2100) ** 2) / 1600.0**2))
hills = 60 * np.exp(-(((Xg - 2200) ** 2) / 1300.0**2 + ((Zg + 1500) ** 2) / 1500.0**2))
noise = 6 * np.sin(Xg / 90.0) * np.cos(Zg / 70.0)
elev_m = np.clip(ridge + hills + noise + 3.0, 0, 400)
h_cm = np.round(elev_m * 100).astype(np.uint16)
h_cm.tofile(os.path.join(WORLD, "heightmap.bin"))
H_MIN_ABS, H_MAX_REL = 411.2, float(h_cm.max()) / 100.0

def height_at(wx, wz):  # bilinear, meters, for mock only
    fx = (wx + SIZE / 2) / SIZE * (RES - 1)
    fz = (wz + SIZE / 2) / SIZE * (RES - 1)
    x0, z0 = int(fx), int(fz)
    x1, z1 = min(x0 + 1, RES - 1), min(z0 + 1, RES - 1)
    tx, tz = fx - x0, fz - z0
    a = h_cm[z0, x0] / 100.0; b = h_cm[z0, x1] / 100.0
    c = h_cm[z1, x0] / 100.0; d = h_cm[z1, x1] / 100.0
    return (a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz

# ---------- manifest ----------
manifest = {
    "version": "0.1.0-mock", "worldName": "Jaipur (MOCK)",
    "centerLatLon": [26.94077825, 75.8193355], "rotationDeg": -21.36,
    "sizeM": SIZE, "chunkSizeM": CHUNK, "gridN": GRID_N,
    "heightmap": {"file": "heightmap.bin", "res": RES, "hMinAbsM": H_MIN_ABS,
                  "hMaxRelM": H_MAX_REL, "unit": "cm", "row0": "north"},
    "minimap": "minimap.png", "atlas": "atlas/atlas.json", "landmarks": "landmarks.json",
    "roadClasses": ["motorway", "trunk", "primary", "secondary", "tertiary",
                    "residential", "unclassified", "service", "track", "pedestrian"],
    "roadWidthsM": [20, 16, 14, 11, 8.5, 6, 5, 3.5, 3.5, 4],
    "roles": ["residential", "commercial", "shop", "civic", "religious", "industrial", "monument"],
    "roofStyles": ["flat", "parapet", "gabled"],
    "zoneTypes": ["park", "forest", "scrub", "farmland", "barren", "water", "urban"],
    "treeKinds": ["broadleaf", "palm", "scrub", "pine"],
    "stats": {"buildings": 0, "roads": 0, "waterPolys": 0, "trees": 0,
              "streetlights": 0, "heightCoveragePct": 0},
    "sources": [{"name": "MOCK DATA (dev placeholder)", "url": "", "license": ""}],
}
json.dump(manifest, open(os.path.join(WORLD, "manifest.json"), "w"), separators=(",", ":"))

# ---------- landmarks (approx local coords; real pipeline replaces) ----------
def ll_to_xz(lat, lon):
    de = (lon - 75.8193355) * 111320.0 * math.cos(math.radians(26.94077825))
    dn = (lat - 26.94077825) * 111320.0
    a = math.radians(21.36)
    x = de * math.cos(a) - dn * math.sin(a)
    z = -(de * math.sin(a) + dn * math.cos(a))
    return x, z

LANDS = [("Hawa Mahal", "monument", 26.9239, 75.8267), ("Jal Mahal", "monument", 26.9534, 75.8463),
         ("Nahargarh Fort", "fort", 26.9375, 75.8158), ("Jaigarh Fort", "fort", 26.9453, 75.8433),
         ("Albert Hall Museum", "museum", 26.9117, 75.8195), ("City Palace", "palace", 26.9258, 75.8265),
         ("Jantar Mantar", "monument", 26.9247, 75.8244), ("MI Road", "market", 26.9139, 75.8127),
         ("Bapu Bazaar", "market", 26.9193, 75.8200), ("Statue Circle", "civic", 26.9097, 75.8065)]
items = []
for n, tag, lat, lon in LANDS:
    x, z = ll_to_xz(lat, lon)
    items.append({"n": n, "tag": tag, "lat": lat, "lon": lon,
                  "x": round(x, 1), "z": round(z, 1), "hoverM": 60})
json.dump({"v": 1, "items": items}, open(os.path.join(WORLD, "landmarks.json"), "w"), separators=(",", ":"))

# ---------- chunks ----------
PINK = [(216, 156, 146), (212, 144, 132), (222, 165, 154), (207, 136, 120)]
CREAM = [(232, 220, 196), (221, 210, 184), (230, 207, 168), (217, 201, 168)]
ROOFS = [(138, 133, 128), (207, 160, 144), (184, 131, 106), (154, 164, 172)]
stats = {"buildings": 0, "roads": 0, "waterPolys": 0, "trees": 0, "streetlights": 0}

for i in range(GRID_N):
    for j in range(GRID_N):
        ch = {"v": 1, "i": i, "j": j, "b": [], "rd": [], "wa": [], "zn": [], "tr": [], "sl": [], "tk": []}
        rng = random.Random(10000 + i * 100 + j)
        # dense fake city in a band south of the ridge, sparse elsewhere
        density = 1.0 if (4 <= i <= 15 and 8 <= j <= 17) else (0.25 if 2 <= i <= 17 and 6 <= j <= 18 else 0.0)
        if density > 0:
            n = int(rng.randint(30, 90) * density)
            for _ in range(n):
                lx = rng.randint(2, CHUNK - 2) * 100  # cm
                lz = rng.randint(2, CHUNK - 2) * 100
                w = rng.randint(500, 2600); d = rng.randint(500, 2600)
                if lx + w > 39900 or lz + d > 39900:
                    continue
                pts, forr = [], 4 if rng.random() < 0.7 else 6
                for k in range(forr):
                    ang = 2 * math.pi * k / forr
                    px = int(lx + w / 2 + math.cos(ang) * w / 2 * rng.uniform(0.75, 1))
                    pz = int(lz + d / 2 + math.sin(ang) * d / 2 * rng.uniform(0.75, 1))
                    pts += [max(0, min(39900, px)), max(0, min(39990, pz))]
                h = rng.randint(400, 1500)
                role = rng.choices([0, 1, 2, 5], [70, 12, 12, 6])[0]
                col = rng.choice(PINK if density >= 1 else CREAM)
                rc = rng.choice(ROOFS)
                ch["b"].append({"p": pts, "h": h, "f": max(1, h // 320), "mh": 0,
                                "c": col, "rc": rc, "r": role, "rf": 0})
                stats["buildings"] += 1
            # roads: 2 straight lines
            for _ in range(2):
                y = rng.randint(3, CHUNK - 3) * 100
                ch["rd"].append({"pts": [0, y, 39990, y + rng.randint(-3000, 3000)],
                                 "w": rng.choice([600, 1100, 1400]), "cl": rng.choice([2, 4]), "ow": 0})
                stats["roads"] += 1
            # trees / lights / tanks
            for _ in range(int(40 * density)):
                ch["tr"].append([rng.randint(1, 39900), rng.randint(1, 39900),
                                 rng.randint(80, 130), rng.choices([0, 1, 2], [70, 10, 20])[0]])
                stats["trees"] += 1
            for _ in range(int(20 * density)):
                ch["sl"].append([rng.randint(1, 39900), rng.randint(1, 39900)])
                stats["streetlights"] += 1
            for b in ch["b"][: int(len(ch["b"]) * 0.3)]:
                ch["tk"].append([b["p"][0] + rng.randint(-100, 100), b["p"][1] + rng.randint(-100, 100), b["h"]])
            # zones
            ch["zn"].append({"p": [rng.randint(0, 20000), rng.randint(0, 20000),
                                   rng.randint(20000, 39900), rng.randint(0, 20000),
                                   rng.randint(20000, 39900), rng.randint(20000, 39900),
                                   rng.randint(0, 20000), rng.randint(20000, 39900)],
                             "t": rng.choice([0, 1, 3, 6])})
            # water in one specific chunk (mock lake)
            if (i, j) == (13, 4):
                lvl = int(height_at(-4000 + i * CHUNK + 200, -4000 + j * CHUNK + 200) * 100)
                ch["wa"].append({"p": [6000, 6000, 30000, 8000, 32000, 26000, 14000, 32000, 5000, 20000],
                                 "lvl": lvl})
                stats["waterPolys"] += 1
        blob = json.dumps(ch, separators=(",", ":")).encode()
        with gzip.open(os.path.join(WORLD, "chunks", "c%d_%d.json.gz" % (i, j)), "wb", compresslevel=9) as f:
            f.write(blob)

manifest["stats"].update(stats)
json.dump(manifest, open(os.path.join(WORLD, "manifest.json"), "w"), separators=(",", ":"))

# ---------- minimap ----------
mm = np.zeros((RES, RES, 3), dtype=np.uint8)
shade = np.clip(elev_m / 200.0, 0, 1) * 0.5 + 0.5
for c in range(3):
    mm[:, :, c] = (shade * [110, 98, 84][c]).astype(np.uint8)
img = Image.fromarray(mm)
d = ImageDraw.Draw(img)
for it in items:
    px = (it["x"] + SIZE / 2) / SIZE * RES
    py = (it["z"] + SIZE / 2) / SIZE * RES
    d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 200, 90))
img.save(os.path.join(WORLD, "minimap.png"))

# ---------- atlas placeholders ----------
A = os.path.join(WORLD, "atlas")
FCOL = {"pink_plain": (203, 128, 112), "pink_jharokha": (196, 116, 98), "plaster_cream": (222, 208, 178),
        "plaster_pastel": (186, 200, 198), "shopfront": (200, 160, 120), "commercial": (172, 170, 164),
        "office_glass": (140, 160, 172), "red_sandstone": (176, 108, 84), "industrial_brick": (150, 96, 80),
        "ochre_residential": (206, 172, 120), "weathered_white": (214, 210, 198), "tin_shed": (160, 158, 150),
        "pink_plain_v2": (208, 136, 120), "shopfront_v2": (196, 150, 110), "glass_v2": (130, 150, 164),
        "brick_v2": (158, 104, 88)}
grid = Image.new("RGB", (2048, 2048), (60, 58, 55))
emis = Image.new("RGB", (2048, 2048), (0, 0, 0))
de = ImageDraw.Draw(emis)
for name, (tx, ty) in {**{k: (v % 4, v // 4) for k, v in
                          zip(FCOL, range(16))}}.items():
    x0, y0 = tx * 512, ty * 512
    col = FCOL[name]
    d2 = ImageDraw.Draw(grid)
    for fl in range(2):  # 2 floors per tile
        fy = y0 + fl * 256
        d2.rectangle([x0, fy, x0 + 511, fy + 255], fill=col)
        for w in range(6):  # windows
            wx = x0 + 40 + w * 76
            wy = fy + 70
            d2.rectangle([wx, wy, wx + 44, wy + 64], fill=(50, 54, 62))
            if (tx * 7 + ty * 3 + w + fl) % 3 == 0:
                de.rectangle([wx, wy, wx + 44, wy + 64], fill=(255, 194, 122))
        d2.rectangle([x0, fy + 200, x0 + 511, fy + 255], fill=tuple(max(0, c - 26) for c in col))
grid.save(os.path.join(A, "facade_albedo.png"))
emis.save(os.path.join(A, "facade_emissive.png"))
def flat_normal(w, h, path):
    Image.new("RGB", (w, h), (128, 128, 255)).save(path)
flat_normal(2048, 2048, os.path.join(A, "facade_normal.png"))
Image.fromarray(np.full((2048, 2048, 3), [255, 210, 0], dtype=np.uint8)).save(os.path.join(A, "facade_rough.png"))

def simple_atlas(path, cols):
    im = Image.new("RGB", (1024, 1024))
    dd = ImageDraw.Draw(im)
    for idx, col in enumerate(cols):
        tx, ty = idx % 2, idx // 2
        for px in range(0, 512, 16):
            for py in range(0, 512, 16):
                c = tuple(max(0, min(255, v + RNG.randint(-12, 12))) for v in col)
                dd.rectangle([tx * 512 + px, ty * 512 + py, tx * 512 + px + 16, ty * 512 + py + 16], fill=c)
    im.save(path)
simple_atlas(os.path.join(A, "roof_atlas.png"), [(138, 133, 128), (207, 160, 144), (184, 131, 106), (154, 164, 172)])
simple_atlas(os.path.join(A, "road_atlas.png"), [(52, 54, 58), (52, 54, 58), (140, 138, 132), (122, 100, 74)])
simple_atlas(os.path.join(A, "ground_atlas.png"), [(122, 128, 78), (168, 142, 100), (140, 130, 118), (86, 96, 62)])
flat_normal(1024, 1024, os.path.join(A, "roof_normal.png"))
flat_normal(1024, 1024, os.path.join(A, "road_normal.png"))
flat_normal(1024, 1024, os.path.join(A, "ground_normal.png"))

wn = np.zeros((512, 512, 3), dtype=np.uint8)
yy, xx = np.mgrid[0:512, 0:512]
wn[:, :, 0] = (128 + 40 * np.sin(xx / 24.0) * np.cos(yy / 31.0)).clip(0, 255)
wn[:, :, 1] = (128 + 40 * np.cos(xx / 29.0) * np.sin(yy / 22.0)).clip(0, 255)
wn[:, :, 2] = 255
Image.fromarray(wn).save(os.path.join(A, "water_normal.png"))
Image.fromarray((np.random.RandomState(7).rand(512, 512) * 255).astype(np.uint8)).save(os.path.join(A, "noise_detail.png"))

atlas_json = {
    "v": 1, "gridPx": 2048, "tilePx": 512,
    "facades": {"images": {"albedo": "facade_albedo.png", "normal": "facade_normal.png",
                           "rough": "facade_rough.png", "emissive": "facade_emissive.png"},
                "tiles": {k: {"x": v % 4, "y": v // 4} for k, v in zip(FCOL, range(16))}},
    "roofs": {"images": {"albedo": "roof_atlas.png", "normal": "roof_normal.png"}, "gridPx": 1024,
              "tiles": {"gravel_flat": {"x": 0, "y": 0}, "pink_plaster": {"x": 1, "y": 0},
                        "sandstone_slab": {"x": 0, "y": 1}, "tin_rusted": {"x": 1, "y": 1}}},
    "roads": {"images": {"albedo": "road_atlas.png", "normal": "road_normal.png"}, "gridPx": 1024,
              "tiles": {"asphalt_plain": {"x": 0, "y": 0}, "asphalt_marked": {"x": 1, "y": 0},
                        "concrete_road": {"x": 0, "y": 1}, "dirt_track": {"x": 1, "y": 1}}},
    "ground": {"images": {"albedo": "ground_atlas.png", "normal": "ground_normal.png"}, "gridPx": 1024,
               "tiles": {"dry_grass": {"x": 0, "y": 0}, "sand_dirt": {"x": 1, "y": 0},
                         "rock_gravel": {"x": 0, "y": 1}, "forest_floor": {"x": 1, "y": 1}}},
    "water": {"normal": "water_normal.png"}, "noise": {"file": "noise_detail.png"},
    "params": {"floorsPerTile": 2, "floorM": 3.2, "facadeTileWorldWidthM": 4.0},
    "sources": [{"asset": "MOCK", "url": "", "license": ""}],
}
json.dump(atlas_json, open(os.path.join(A, "atlas.json"), "w"), separators=(",", ":"))

total = sum(os.path.getsize(os.path.join(WORLD, "chunks", f)) for f in os.listdir(os.path.join(WORLD, "chunks")))
print("MOCK WORLD OK: %d chunks (%.1f MB), heightmap %.1f m relief, %d landmarks"
      % (GRID_N * GRID_N, total / 1e6, H_MAX_REL, len(items)))
