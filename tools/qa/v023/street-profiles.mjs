// Measure closed doors, shutters and plinths on the source solids. Delivery
// packs strip the parts array, so ship the same tiny measurements on both paths.
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { penetration } from "../../../src/game/objects/frontage.ts";
import { ordinaryBuilding } from "./setbacks.mjs";

const round = x => Math.round(x * 10000) / 10000;
export function profileOf({ id, bbox, materials, parts, tags }) {
  if (!id.startsWith("handmade_") || !bbox ||
      !ordinaryBuilding({ name: id, source: 1, count: 1 }, { tags })) return;
  const profile = {};
  const p = parts[0];
  if (p?.op === "box" && !p.rot && p.size[0] > 1.2 && p.size[2] > 1.2 &&
      p.size[0] > bbox[0] * .55 && p.size[2] > bbox[2] * .55 &&
      Math.abs(p.pos[1] - p.size[1] / 2) < .22)
    profile.base = [p.pos[0], p.pos[2], p.size[0], p.size[2]];
  const residential = /house|mohalla|haveli|bungalow|apartment|residential|kothi|villa|gali|\.res\./.test(id) &&
      !/shop|lodge|hotel|bazaar|office|factory|store|market|commercial|arcade|retail/.test(id);
  const fronts = new Set(), panels = [];
  for (const panel of parts) {
    if (panel.op !== "box" || panel.rot) continue;
    const [x, y, z] = panel.pos;
    const [w, h, d] = panel.size;
    const tex = materials[panel.mat].tex ?? "";
    if (Math.abs(z) < bbox[2] * .3 || w < .74 || w > 5 ||
        y - h / 2 > .95 || y - h / 2 < -.1 || h < 1.8 || h > 3.5 || d > .54 ||
        !/wood|teak|door|shutter/.test(tex)) continue;
    fronts.add(Math.sign(z));
    if (residential && !/shutter/.test(tex) && h <= 2.85 && w <= 2.35)
      panels.push([x, round(y - h / 2), round(z + Math.sign(z) * d / 2), w, h]);
  }
  if (fronts.size === 1) {
    profile.front = [...fronts][0];
    // Do not guess which of several panels leads to a residence.
    if (profile.base && panels.length === 1) profile.door = panels[0];
  }
  // Two Z18 shells have a continuous stair window or a blank central
  // ground-floor bay. The renderer supplies a covered double entrance
  // inside the measured balcony envelope on these kits (and only these).
  const porch = /^handmade_z18\.res\.colony_apt_([34])f\.a$/.exec(id);
  if (porch && profile.base && !fronts.size) {
    profile.front = 1;
    profile.porch = Number(porch[1]);
    profile.door = profile.porch === 3 ? [0, .21, 5.51, 1.84, 2.72] : [0, .21, 5.98, 2.24, 2.72];
    if (profile.door[2] + .6 > bbox[2] / 2 ||
        profile.door[2] <= p.pos[2] + p.size[2] / 2) throw Error("Review stairwell dimensions " + id);
  }
  if (profile.base) {
    for (const b of parts) {
      if (b.op !== "box" || b.rot) continue;
      const [x, y, z] = b.pos, [w, h, d] = b.size;
      const tex = materials[b.mat].tex ?? "";
      // Only thin metal screens out on the balcony edge. Never perforate
      // the surrounding plaster, masonry parapets or opaque shop shutters.
      if (y > 2.8 && z > bbox[2]*.31 && w > 1.6 && w < 9 && h >= .55 && h <= 1.15 &&
          d <= .16 && /metal_wrought_iron|metal_rust_stage1|metal_ss_brushed/.test(tex))
        (profile.rails ??= []).push([...b.pos, ...b.size, b.mat]);
      if (z > bbox[2]*.3 && w >= .65 && h >= .75 && h < 2.1 &&
          d <= .16 && /stone_slate_dark/.test(tex))
        (profile.panes ??= []).push([...b.pos, ...b.size, b.mat]);
      if (!profile.door || profile.porch) continue;
      const [u, v, plane, width, height] = profile.door;
      if (Math.abs(x-u) > (w+width)/2 || z+d/2 < plane+.01 ||
          y+h/2 <= v+.35 || y-h/2 >= v+height-.07) continue;
      if (z-plane > .6 && w < .55 && d < .55 && h > 1.9 && Math.abs(x-u)<.05)
        profile.pier = [...b.pos, ...b.size, b.mat];
      // A painted strip intersecting a closed door needs a forward
      // reveal. Keep all other parts at their authored depth.
      else if (z+d/2-plane < .18)
        profile.facing = round(Math.max(profile.facing ?? 0, z+d/2-plane+.018));
      else throw Error("Unreviewed obstruction " + id);
    }
    if (profile.door && !profile.porch) {
      const light = materials.findIndex((m,i) => i>0 && !m.transparent && !m.emissive &&
        /chuna|cream|plaster_lime/.test(m.tex ?? ""));
      const stone = materials.findIndex((m,i) => i>0 && !m.transparent && !m.emissive &&
        /sandstone|_stone/.test(m.tex ?? ""));
      profile.frame = light >= 0 ? light : Math.max(stone,0);
    }
  }
  if (profile.front || profile.base) return profile;
}

export function readProfiles() {
  const root = "public/assets/objects/catalog/";
  const profiles = {};
  for (const file of readdirSync(root, { recursive: true }).sort()) {
    if (!file.startsWith("handmade_") || !file.endsWith(".json")) continue;
    const r = JSON.parse(readFileSync(root + file));
    const profile = profileOf(r);
    if (profile) profiles[r.id] = profile;
  }
  return profiles;
}

// Ray from the central bay to the nearest parallel street edge. Reject
// junctions with two plausible approaches, blind alleys and steep landings.
// The half-turn preserves the oriented rectangle, scale and storey heights.
export function reverseFront(a, p, nearby, ground) {
  if (!p?.front || !p.base || a.fixed || a.count !== 1 || a.source <= 0) return false;
  const nx = -p.front * a.s, nz = -p.front * a.c;
  let distance = Infinity;
  for (const b of nearby) {
    if (a === b) continue;
    if (penetration(a, b, .06)) return false;
    if (!b.road) continue;
    const alignment = nx * b.c - nz * b.s;
    if (Math.abs(alignment) < .92) continue;
    const dx = b.x - a.x, dz = b.z - a.z;
    const approach = (dx * b.c - dz * b.s) / alignment;
    const far = Math.abs(approach) - b.w / Math.abs(alignment) - a.d;
    if (far < .05 || far > 8) continue;
    const along = (dx - approach * nx) * b.s + (dz - approach * nz) * b.c;
    if (Math.abs(along) > b.d + .25) continue;
    if (approach < 0) return false;
    distance = Math.min(distance, far);
  }
  if (!Number.isFinite(distance) || distance > 5.5) return false;
  const walk = {
    x: a.x + nx * (a.d + distance / 2), z: a.z + nz * (a.d + distance / 2),
    c: a.c, s: a.s, w: Math.min(1.65, a.w), d: distance / 2,
  };
  if (nearby.some(b => b !== a && !b.road && penetration(walk, b, .08))) return false;
  const floor = ground(a.x, a.z);
  for (const u of [-1, 0, 1]) {
    const x = a.x + a.c * u + nx * a.d, z = a.z - a.s * u + nz * a.d;
    const height = ground(x, z) - floor;
    // The stepped stairwell has a sunk lower course on the downhill side.
    if (height > .23 || height < (p.porch ? -.45 : -.23) ||
        Math.abs(ground(x + nx * distance, z + nz * distance) - floor) > (p.porch ? .52 : .42)) return false;
  }
  return true;
}

export function compileProfiles(fitted, index, ground, write) {
  const profiles = readProfiles();
  const near = index([...fitted.houses, ...fitted.obstacles]);
  const turns = {};
  let homes = 0, shops = 0;
  for (const a of fitted.houses) {
    const p = profiles[a.name];
    if (!p?.front || !reverseFront(a, p, near(a, 10), ground)) continue;
    (turns[a.chunk] ??= []).push([a.source, round(a.x), round(a.z), round(Math.atan2(a.s, a.c)), a.name]);
    if (p.door) homes++;
    else shops++;
  }
  console.log({ profiles: Object.keys(profiles).length, turnedHomes: homes, otherTurns: shops });
  for (const [name, data] of Object.entries({ streetProfiles:profiles, streetTurns:turns })) {
    const target = "src/game/objects/" + name + ".json";
    const encoded = "{\n" + Object.entries(data).map(([k, v]) =>
      "  " + JSON.stringify(k) + ": " + JSON.stringify(v)).join(",\n") + "\n}\n";
    if (write) writeFileSync(target, encoded);
    else if (readFileSync(target, "utf8") !== encoded) throw Error("Stale " + name);
  }
}
