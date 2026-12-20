import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
const read = (path) => JSON.parse(readFileSync("public/world/part2/" + path, "utf8"));
const zone = read("z_vibes/zone.json");
const owners = new Map(
  read("zones.json")
    .zones.filter((z) => !z.overlay)
    .flatMap((z) => z.chunks.map((c) => [c, z.id])),
);
assert.equal(zone.overlay, true);
assert.equal(zone.replaces.buildings, false);
assert.equal(zone.chunks.length, 0);
const chunks = new Set(zone.overlayChunks);
assert.equal(chunks.size, zone.overlayChunks.length);
let placements = 0,
  conflicts = 0;
for (const id of chunks) {
  assert.match(id, /^c\d+_\d+$/);
  const chunk = read("z_vibes/chunks/" + id + ".json");
  assert.equal(chunk.chunk, id);
  placements += chunk.placements.length;
  if (owners.has(id)) conflicts++;
}
console.log(
  chunks.size,
  "overlay chunks,",
  placements,
  "placements,",
  conflicts,
  "ownership conflicts if promoted",
);
