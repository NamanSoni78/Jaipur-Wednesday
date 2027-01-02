// Offline scan of authored chunks using the runtime solvers. Links are
// proposals before neighbour fringes and the terrain obstacle veto.
import { readFileSync, readdirSync } from "node:fs";
import { Heightfield } from "../../../src/engine/heightfield.ts";
export const hf = new Heightfield(
  Uint8Array.from(readFileSync("public/world/heightmap.bin")).buffer,
  1024,
  8000,
);
const root = "public/assets/objects/catalog/";
const read = (p) => JSON.parse(readFileSync(p, "utf8"));
export const recipes = new Map();
for (const f of readdirSync(root, { recursive: true }).sort()) {
  if (!f.endsWith(".json")) continue;
  const { id, bbox, tags, parts } = read(root + f);
  if (id) recipes.set(id, { id, bbox, tags, slab: id.startsWith("roads.seg.") ? parts[0].size : null });
}
export function bake({ chunk: key, placements }) {
  const groups = [];
  for (const [recipeId, ps] of Map.groupBy(placements, (p) => p.ref)) {
    const count = ps.length,
      matrices = new Float32Array(16 * count),
      sources = new Uint32Array(count);
    ps.forEach(({ pos, rotY = 0, scale = 1, src }, i) => {
      const [x, y, z] = Array.isArray(scale) ? scale : [scale, scale, scale],
        a = (rotY * Math.PI) / 180,
        c = Math.cos(a),
        s = Math.sin(a);
      matrices.set([x * c, 0, -x * s, 0, 0, y, 0, 0, z * s, 0, z * c, 0, ...pos, 1], 16 * i);
      const match = /^(rd|b)(\d+)$/.exec(src);
      if (match) sources[i] = +match[2] + 1 + (match[1] === "rd" ? 0x80000000 : 0);
    });
    groups.push({ recipeId, matrices, sources, count });
  }
  return { key, layers: [{ groups, sphere: [0, 0, 0, 300] }] };
}
