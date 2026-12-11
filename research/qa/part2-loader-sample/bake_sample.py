#!/usr/bin/env python3
"""Bake the P2-LOADER sample zone (z_test_sample) placements file.

Provenance note (PART2-WORLD-SPEC §2 — handmade law): this script is a BAKE
script, not a generator. Every ref / x / z / rotY / variant / src / why below
is an explicit hand-authored literal; the ONLY computed value is pos.y, baked
from public/world/heightmap.bin with the exact groundMeshHeightAt() semantics
of src/engine/heightfield.ts (51x51 ground mesh, +0.02 m lift). This zone is
a loader end-to-end test authored by the P2-LOADER engineer — not a real
handmade zone — and is removed from public/ after verification (a copy of its
files stays in research/qa/part2-loader-sample/).

Scene: the real "Amer Road" secondary road that crosses chunk c13_13 near
world (1383, 1400) (from the chunk's `rd` polylines, cl=3, w=11 m). A short
shop row fronts it on the east side, a poorer lane row on the west side, six
neems, two street-light posts, street props. Signs are stacked above doors
at the door's declared height (SPEC §4 stacking rule).
"""

import array
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "public" / "world" / "part2" / "z_test_sample" / "chunks" / "c13_13.json"

# --- heightfield sampler: exact mirror of src/engine/heightfield.ts ----------
RES = 1024
SIZE_M = 8000.0
HALF = SIZE_M / 2

_DATA = array.array("H")
_DATA.frombytes((REPO / "public" / "world" / "heightmap.bin").read_bytes())


def height_at(x: float, z: float) -> float:
    fx = ((x + HALF) / SIZE_M) * (RES - 1)
    fz = ((z + HALF) / SIZE_M) * (RES - 1)
    cx = max(0, min(RES - 2, int(fx)))
    cz = max(0, min(RES - 2, int(fz)))
    tx = min(1.0, max(0.0, fx - cx))
    tz = min(1.0, max(0.0, fz - cz))
    i = cz * RES + cx
    a, b, c, d = _DATA[i], _DATA[i + 1], _DATA[i + RES], _DATA[i + RES + 1]
    top = a + (b - a) * tx
    bot = c + (d - c) * tx
    return (top + (bot - top) * tz) / 100.0


def ground_mesh_height_at(x: float, z: float, chunk_m: float = 400.0, grid_n: int = 51) -> float:
    grid_chunks = max(1, round(SIZE_M / chunk_m))
    ci = max(0, min(grid_chunks - 1, int((x + HALF) // chunk_m)))
    cj = max(0, min(grid_chunks - 1, int((z + HALF) // chunk_m)))
    x0, z0 = -HALF + ci * chunk_m, -HALF + cj * chunk_m
    step = chunk_m / (grid_n - 1)
    gx = max(0, min(grid_n - 2, int((x - x0) / step)))
    gz = max(0, min(grid_n - 2, int((z - z0) / step)))
    lx = max(0.0, min(1.0, (x - (x0 + gx * step)) / step))
    lz = max(0.0, min(1.0, (z - (z0 + gz * step)) / step))
    vx0, vz0 = x0 + gx * step, z0 + gz * step
    y00 = height_at(vx0, vz0) + 0.02
    y10 = height_at(vx0 + step, vz0) + 0.02
    y01 = height_at(vx0, vz0 + step) + 0.02
    y11 = height_at(vx0 + step, vz0 + step) + 0.02
    if lx + lz <= 1:
        return y00 + lx * (y10 - y00) + lz * (y01 - y00)
    return y11 + (1 - lx) * (y01 - y11) + (1 - lz) * (y10 - y11)


# --- hand-authored placements (only y is baked) ------------------------------
# (ref, x, z, rotY_deg, variant, why)
PLACEMENTS = [
    # East shop row fronting the real Amer Road segment of c13_13
    ("walls_gates.wall.brick_painted.h220_w3", 1393.3, 1386.4, -82.5, "whitewash_worn",
     "shop-house bay 1 on the Amer Rd east frontage — worn lime wash, oldest layer of the theme dust ladder"),
    ("doors.flush.laminate.chevron_inlay", 1393.7, 1388.9, -83.0, "burma_teak",
     "shop entry set in the gap between bay 1 and bay 2 — burma teak laminate like the hardware shops off Badi Chaupar"),
    ("walls_gates.wall.brick_painted.h220_w3", 1393.4, 1391.0, -84.0, "jaipur_wash",
     "bay 2 in jaipur pink wash — two-tone neighbour of bay 1, the classic old-city alternation"),
    ("samples.window.jaali.a", 1394.1, 1393.7, -83.5, "painted_pink",
     "jaali window in bay 2's south gap, painted pink — ground-floor security grill pattern of old-city shopfronts"),
    ("walls_gates.wall.brick_painted.h250_w3", 1393.9, 1396.4, -81.0, "marigold_wash",
     "bay 3 taller (h250) in marigold wash — the marigold-garland seller's bay, taller for banner clearance"),
    ("doors.flush.laminate.chevron_inlay", 1394.3, 1399.1, -83.5, "walnut_brown",
     "bay 3 entry with chevron inlay — the pricier shop on the row, walnut stain"),
    ("walls_gates.wall.brick_red.h220_w3", 1393.9, 1401.9, -85.0, "dusty_clay",
     "punctuating exposed-brick bay between painted ones — the unplastered gap real streets always have"),
    ("windows.arch.shuttered_closed.a", 1394.2, 1404.6, -84.0, "cream_maroon",
     "arched shuttered window in bay 4, cream+maroon — a residence over the shop line"),
    ("walls_gates.wall.brick_painted.h250_w3", 1393.7, 1407.4, -82.5, "indigo_wash",
     "bay 5 h250 in faded indigo wash — indigo-dyer's shop, taller like bay 3 for street rhythm"),
    ("samples.window.jaali.a", 1394.2, 1410.6, -83.0, "ochre",
     "second jaali window south of bay 5 — ochre this time, no twin runs"),
    ("walls_gates.wall.brick_red.h220_w3", 1393.5, 1413.6, -83.5, "soot_brick",
     "bay 6 back to bare soot-stained brick — the chipped end of the row before the gali turns"),
    ("samples.door.wood.panel.a", 1393.8, 1415.7, -83.0, "indigo",
     "narrow house entry at the row's end — indigo-painted old teak door, the quiet neighbour"),
    ("walls_gates.wall.brick_painted.h220_w3", 1393.5, 1418.0, -82.5, "whitewash_worn",
     "south corner bay in worn whitewash — the row ends quieter, the paint budget ran out"),
    # West row (poorer lane side, facing east toward Amer Road)
    ("walls_gates.wall.brick_red.h220_w3", 1374.6, 1392.6, 96.4, "kiln_red",
     "west-side row starts in bare kiln-red brick — the poorer lane side of Amer Rd"),
    ("windows.jaali.wood.shutter.closed.a", 1374.1, 1395.6, 96.4, "weathered_teak",
     "closed teak shutter in the west row gap — the shuttered house nobody opens before noon"),
    ("walls_gates.wall.brick_painted.h250_w3", 1374.9, 1399.6, 95.0, "jaipur_wash",
     "h250 pink-washed bay opposite the marigold one — cross-street colour echo, jaipur wash"),
    ("samples.door.wood.panel.a", 1374.3, 1402.6, 96.4, "maroon",
     "west-row entry in old maroon paint — the chai stall door"),
    ("walls_gates.wall.brick_red.h250_w3", 1374.7, 1406.2, 97.5, "soot_brick",
     "tall soot-darkened bay at the west row's south end — kitchen-side brick"),
    # Neems — the avenue feel of Amer Road
    ("vegetation.tree.neem.young", 1388.6, 1381.2, 15.0, "dusty_olive",
     "young neem at the row's north end shading the thela spot — dusty olive for late April"),
    ("vegetation.tree.neem.mature", 1397.5, 1418.6, 210.0, "monsoon_deep",
     "mature neem at the south mouth of the lane — deepest green on the street, post-monsoon"),
    ("vegetation.tree.neem.sapling", 1370.5, 1391.0, 45.0, "fresh_green",
     "sapling inside the west row's court, fresh green — someone actually waters this one"),
    ("vegetation.tree.neem.young", 1377.2, 1412.4, 160.0, "pre_monsoon_dry",
     "second young neem off the west curb, pre-monsoon dry — no irrigation here"),
    ("vegetation.tree.neem.mature", 1389.9, 1421.4, 75.0, "dusty_olive",
     "mature neem at the row's south corner — twin of the lane-mouth one in dusty olive, an avenue pair"),
    ("vegetation.tree.neem.sapling", 1371.8, 1400.9, 200.0, "monsoon_deep",
     "sapling by the west row's chai door — deep green against all that brick"),
    # Street lighting — one JMC solar fit-out, one older heritage post
    ("lights.post.solar.park.a", 1387.2, 1377.6, -83.0, "graphite",
     "solar post light at the north corner of the east row — municipal graphite, the new JMC fit-out"),
    ("lights.post.heritage.park.a", 1377.4, 1408.6, 96.0, "jaipur_maroon",
     "heritage acorn post opposite the west row — jaipur maroon, the older street style"),
    # Street life
    ("samples.market.thela.cart.a", 1390.3, 1383.6, -20.0, "maroon",
     "fruit thela parked at the row's north end where the neem shades it — maroon tarp"),
    ("samples.street.dustbin.a", 1395.2, 1391.8, 12.0, "rust_heavy",
     "MCF dustbin at the bay-2 mouth, rust-heavy — the one every chai customer misses"),
    ("vehicles.scooter.chetak.vintage.a", 1395.6, 1397.3, -40.0, "jaipur_pink",
     "parked vintage Chetak half-on the curb by the bay 3 door — pink, of course"),
    ("street.barrier.cementbag.a", 1395.4, 1420.6, -60.0, "jute_burlap",
     "cement-bag barrier where the row meets the unfinished pavement patch — jute burlap, fresh works"),
]

# Signs stacked on their door headers — SPEC §4: stacked pieces use the base
# object's declared height (door bbox h = 2.15 m); we add a small mount gap.
SIGN_STACKS = [
    # (door z to find, sign ref, variant, why)
    (1388.9, "signage.shop.arch.bazaar.a", "johari_terracotta",
     "bazaar arch sign over the bay 1-2 entry — johari terracotta on cream, mounted on the door header (declared stack on door h 2.15)"),
    (1399.1, "samples.sign.shop.board.a", "marigold",
     "painted shop board above the bay 3 entry (stack on door h 2.15) — mustard-yellow like the kachori shops"),
]
SIGN_STACK_Y = 2.3


def bake() -> None:
    placements = []
    for ref, x, z, rot_y, variant, why in PLACEMENTS:
        y = ground_mesh_height_at(x, z)
        placements.append(
            {
                "ref": ref,
                "pos": [round(x, 2), round(y, 2), round(z, 2)],
                "rotY": rot_y,
                "scale": 1.0,
                "variant": variant,
                "src": "new",
                "why": why,
            }
        )
    # insert each stacked sign right after its door (readable file order)
    for door_z, sign_ref, sign_variant, sign_why in SIGN_STACKS:
        door = next(
            p for p in placements
            if abs(p["pos"][2] - door_z) < 0.01 and p["ref"].startswith("doors.")
        )
        sign = {
            "ref": sign_ref,
            "pos": [round(door["pos"][0], 2), round(door["pos"][1] + SIGN_STACK_Y, 2), door_z],
            "rotY": door["rotY"],
            "scale": 1.0,
            "variant": sign_variant,
            "src": "new",
            "why": sign_why,
        }
        placements.insert(placements.index(door) + 1, sign)

    out = {"v": 1, "chunk": "c13_13", "placements": placements}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"baked {len(placements)} placements -> {OUT}")


if __name__ == "__main__":
    bake()
