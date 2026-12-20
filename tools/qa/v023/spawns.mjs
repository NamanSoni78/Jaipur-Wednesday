// Independent schedule audit from authored road slabs at each wide camera.
// Runtime can differ at the streaming boundary or after a grade rejection.
import { readFileSync, existsSync } from "node:fs";
import { population, caps } from "../../../src/game/life/routes.ts";
import { buildGrid } from "./poses.mjs";
import { elev } from "../v022/poses.mjs";

const read = (p) => JSON.parse(readFileSync(p, "utf8"));
const root = "public/world/part2/";
const zones = read(root + "zones.json").zones;
const recipes = new Map();
const records = [];
for (const job of buildGrid({ presetFilter: "high", slotFilter: "golden" })) {
  const { x, z } = job.shots.find((s) => s.kind === "wide");
  const roads = [];
  for (const zone of zones)
    for (const chunk of zone.chunks) {
      const [i, j] = chunk.substring(1).split("_").map(Number);
      if (Math.abs(i * 400 - 3800 - x) > 370 || Math.abs(j * 400 - 3800 - z) > 370) continue;
      for (const p of read(root + zone.id + "/chunks/" + chunk + ".json").placements) {
        if (!p.ref.startsWith("roads.seg.")) continue;
        const [cx, cy, cz] = p.pos;
        if (Math.hypot(cx - x, cz - z) > 170 || Math.abs(cy - elev(cx, cz)) > 1.25) continue;
        const path = "public/assets/objects/catalog/roads/" + p.ref + ".json";
        if (!recipes.has(p.ref) && existsSync(path)) recipes.set(p.ref, read(path));
        const base = recipes.get(p.ref)?.parts[0];
        if (base?.op !== "box") continue;
        const scale = p.scale ?? 1;
        const yaw = ((p.rotY || 0) * Math.PI) / 180;
        roads.push({
          x: cx,
          z: cz,
          c: Math.cos(yaw),
          s: Math.sin(yaw),
          width: base.size[0] * (scale[0] ?? scale),
          length: base.size[2] * (scale[2] ?? scale),
          lift: (base.pos[1] + base.size[1] * 0.5) * (scale[1] ?? scale),
        });
      }
    }
  for (const tier of ["potato", "low", "high"]) {
    const cast = population([...roads], x, z, caps[tier]);
    const counts = { walker: 0, cycle: 0, auto: 0, cow: 0 };
    for (const a of cast) counts[a.kind]++;
    records.push({ location: job.location, tier, ...counts, total: cast.length });
  }
}
console.log(JSON.stringify(records, null, 2));
