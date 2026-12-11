#!/usr/bin/env python3
"""W32 Per-District Palette Audit & Enforcement (Theme Bible §3).

Audits all merged Part-2 zones against the 5 Jaipur Wednesday districts
(fleet/reports/part1-w22-THEME.md) and optionally remaps off-bible primary
wall variants to valid, in-recipe district-canonical variants.
"""
import argparse, glob, hashlib, json, os
from collections import Counter

ZONE_DISTRICT = {
    "z01": 5, "z02": 5, "z03": 5, "z04": 5, "z05": 5, "z06": 5, "z07": 5, "z08": 5,
    "z09": 4, "z10": 4, "z11": 5, "z12": 3, "z13": 4, "z14": 5, "z15": 1, "z16": 3,
    "z17": 2, "z18": 4, "z19": 3, "z20": 2, "z21": 1, "z22": 2, "z23": 1, "z24": 3,
    "z25": 2, "z26": 4, "z27": 3, "z28": 4, "z29": 4, "z30": 3,
}

OFF_BIBLE_WALL_VARIANTS = {
    "indigo_wash", "peeling_teal", "jaipur_blue", "forest_green",
    "green_amber_mix", "heritage_green", "marigold_wash", "teal_trim",
    "cobalt_blue", "rani_magenta",
}

DISTRICT_PREFERRED = {
    1: ["jaipur_pink", "faded_jaipur", "peeling_pink", "dusty_rose", "chuna_white", "red_sandstone", "buff_sandstone", "dholpur_pink"],
    2: ["jaipur_pink", "faded_jaipur", "dusty_rose", "chuna_white", "warm_cream", "buff_sandstone", "ochre_sand"],
    3: ["chuna_white", "warm_cream", "warm_ivory", "pale_ochre", "soft_jaipur", "whitewash_worn", "buff_sandstone", "jodhpur_buff", "faded_jaipur", "dusty_rose"],
    4: ["raw_concrete", "grey_patch", "chuna_white", "warm_cream", "dusty_rust", "soot_brick", "weathered_brick", "buff_sandstone", "ochre_sand", "whitewash_worn", "kiln_red", "warm_ivory", "weathered_stone"],
    5: ["aravalli_buff", "buff_sandstone", "weathered_stone", "warm_ochre_stone", "chuna_white", "aged_ochre", "red_sandstone", "dusty_rose", "karauli_red", "jodhpur_buff", "soot_brick", "warm_cream"],
}

WALL_CATS = {"walls_gates", "heritage", "interior_arch", "stairs_balconies"}


def load_recipes():
    recipes = {}
    for p in glob.glob("public/assets/objects/catalog/*/*.json"):
        with open(p) as f:
            r = json.load(f)
        recipes[r["id"]] = r
    return recipes


def pick_replacement(recipe, district, pos):
    vnames = [v["name"] for v in (recipe.get("variants") or []) if isinstance(v, dict) and v.get("name")]
    # Prefer district-canonical variants present in this recipe
    cands = [v for v in DISTRICT_PREFERRED[district] if v in vnames]
    if not cands:
        # Fallback: any non-off-bible variant in this recipe
        cands = [v for v in vnames if v not in OFF_BIBLE_WALL_VARIANTS]
    if not cands:
        return None
    # Take up to 4 top canonical variants and rotate deterministically by position
    pool = cands[:4]
    h = int(hashlib.md5(f"{pos[0]:.2f},{pos[2]:.2f}".encode()).hexdigest()[:8], 16)
    return pool[h % len(pool)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix-zones", nargs="*", default=[], help="Zone IDs to enforce (e.g. z05 z09 z10 z12 z26)")
    args = ap.parse_args()
    fix_set = set(args.fix_zones)

    recipes = load_recipes()
    summary = {}
    for zdir in sorted(glob.glob("public/world/part2/z[0-9][0-9]")):
        zid = os.path.basename(zdir)
        dist = ZONE_DISTRICT[zid]
        before_off = Counter()
        after_off = Counter()
        changed = 0
        total_walls = 0

        for cf in sorted(glob.glob(os.path.join(zdir, "chunks", "*.json"))):
            with open(cf) as f:
                data = json.load(f)
            dirty = False
            for pl in data.get("placements", []):
                ref = pl.get("ref", "")
                var = pl.get("variant")
                r = recipes.get(ref)
                if not r:
                    continue
                cat = r.get("category", "")
                if not (cat in WALL_CATS or cat.startswith("handmade_")):
                    continue
                total_walls += 1
                if isinstance(var, str) and var in OFF_BIBLE_WALL_VARIANTS:
                    before_off[var] += 1
                    if zid in fix_set:
                        repl = pick_replacement(r, dist, pl.get("pos", [0, 0, 0]))
                        if repl and repl != var:
                            pl["variant"] = repl
                            dirty = True
                            changed += 1
                        else:
                            after_off[var] += 1
                    else:
                        after_off[var] += 1
            if dirty:
                with open(cf, "w") as f:
                    json.dump(data, f, indent=2)
                    f.write("\n")

        b_tot = sum(before_off.values())
        a_tot = sum(after_off.values())
        summary[zid] = {
            "district": dist,
            "total_walls": total_walls,
            "before_off": b_tot,
            "before_pct": round(100.0 * b_tot / max(1, total_walls), 2),
            "after_off": a_tot,
            "after_pct": round(100.0 * a_tot / max(1, total_walls), 2),
            "changed": changed,
        }
        if zid in fix_set or b_tot / max(1, total_walls) >= 0.08:
            print(f"{zid} (D{dist}) walls={total_walls:5d} | before={b_tot:4d} ({summary[zid]['before_pct']:5.1f}%) -> after={a_tot:4d} ({summary[zid]['after_pct']:5.1f}%) | changed={changed}")

    os.makedirs("research/qa/part2-w32", exist_ok=True)
    with open("research/qa/part2-w32/district-palette-audit.json", "w") as f:
        json.dump(summary, f, indent=2)

if __name__ == "__main__":
    main()
