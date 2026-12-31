// Replay the exact near-ring 8 m grid, including its triangle diagonal.
// Count soil that pierces a cap across the whole surface, not just at
// the bottom centre of the stairs.
import assert from "node:assert/strict";
import * as T from "three";
import { gradeSteps, retainingEdges, stepAprons } from "../../../src/engine/gradeSteps.ts";
export function nearGround(x, z, grade) {
  const positions = [],
    normals = [],
    uv = [],
    colors = [],
    index = [];
  for (let j = 0; j < 50; j++)
    for (let i = 0; i < 50; i++) {
      const first = positions.length / 3;
      for (const [u, v] of [
        [0, 0],
        [1, 0],
        [0, 1],
        [1, 1],
      ]) {
        const px = x + 8 * (i + u),
          pz = z + 8 * (j + v);
        positions.push(px, grade(px, pz), pz);
        normals.push(0, 1, 0);
        uv.push(u, v);
        colors.push(0.53, 0.4, 0.34);
      }
      index.push(first, first + 2, first + 1, first + 1, first + 2, first + 3);
    }
  const geometry = new T.BufferGeometry();
  for (const [key, arr, n] of [
    ["position", positions, 3],
    ["normal", normals, 3],
    ["color", colors, 3],
    ["uv", uv, 2],
  ])
    geometry.setAttribute(key, new T.Float32BufferAttribute(arr, n));
  geometry.setIndex(index);
  return geometry;
}
export function sampling(g, baseX, baseZ, grade) {
  const cells = new Map();
  const { position: p } = g.attributes;
  let footprint = 0,
    flips = 0,
    flat = 0,
    edgeError = 0;
  const id = (x, z) => Math.floor(x / 8) * 4096 + Math.floor(z / 8);
  for (let i = 0; i < g.index.count; i += 3) {
    const [a, b, c] = [0, 1, 2].map((j) => new T.Vector3().fromBufferAttribute(p, g.index.getX(i + j)));
    const area = (b.z - a.z) * (c.x - a.x) - (b.x - a.x) * (c.z - a.z);
    if (area < 0) flips++;
    if (!area) flat++;
    footprint += area * 0.5;
    for (const q of [a, b, c])
      if (q.x === baseX || q.x === baseX + 400 || q.z === baseZ || q.z === baseZ + 400)
        edgeError = Math.max(edgeError, Math.abs(q.y - grade(q.x, q.z)));
    if (area <= 0) continue;
    const extent = new T.Box3().setFromPoints([a, b, c]);
    for (let x = Math.floor(extent.min.x / 8); x <= Math.floor(extent.max.x / 8); x++)
      for (let z = Math.floor(extent.min.z / 8); z <= Math.floor(extent.max.z / 8); z++) {
        const key = id(x * 8, z * 8);
        if (!cells.has(key)) cells.set(key, []);
        cells.get(key).push({ a, b, c, area });
      }
  }
  const heightAt = (x, z) => {
    if (x < baseX || z < baseZ || x > baseX + 400 || z > baseZ + 400) return grade(x, z);
    let height = -Infinity;
    for (const { a, b, c, area } of cells.get(id(x, z)) ?? []) {
      const u = ((z - a.z) * (c.x - a.x) - (x - a.x) * (c.z - a.z)) / area;
      const v = ((b.z - a.z) * (x - a.x) - (b.x - a.x) * (z - a.z)) / area;
      if (Math.min(u, v, 1 - u - v) >= -1e-6)
        height = Math.max(height, a.y + u * (b.y - a.y) + v * (c.y - a.y));
    }
    assert.ok(Number.isFinite(height), "missing ground triangle at " + x + ", " + z);
    return height;
  };
  return { heightAt, flips, flat, edgeError, areaError: Math.abs(160000 - footprint) };
}
export function stairReport() {
  return {
    tiles: 0,
    entrances: 0,
    treads: 0,
    samples: 0,
    soilThroughBefore: 0,
    soilThroughAfter: 0,
    peakBefore: 0,
    peakAfter: 0,
    addedFaces: 0,
    stoneFaces: 0,
    flips: 0,
    flat: 0,
    edgeError: 0,
    maxAreaError: 0,
    worstDrop: 0,
    remaining: [],
  };
}
export function inspectSteps(chunk, grade, report) {
  if (!chunk.terraces?.size) return;
  const patches = stepAprons(chunk.terraces.values());
  if (!patches.length) return;
  const [, i, j] = chunk.key.match(/^c(\d+)_(\d+)$/);
  const x = i * 400 - 4000,
    z = j * 400 - 4000;
  const original = nearGround(x, z, grade);
  const result = gradeSteps(original, patches, { x, z, size: 400 }) ?? original;
  const walls = [];
  retainingEdges(patches, grade, walls);
  report.stoneFaces += 12 * walls.length;
  report.tiles++;
  report.entrances += patches.length;
  report.addedFaces += (result.index.count - original.index.count) / 3;
  const { heightAt, flips, flat, edgeError, areaError } = sampling(result, x, z, grade);
  report.flips += flips;
  report.flat += flat;
  report.edgeError = Math.max(edgeError, report.edgeError);
  report.maxAreaError = Math.max(areaError, report.maxAreaError);
  for (const patch of patches) {
    for (const cap of patch.caps) {
      report.treads++;
      let before = 0,
        after = 0;
      const top = cap.y + 0.5 * cap.h;
      for (let i = 0; i <= 10; i++)
        for (let j = 0; j <= 4; j++) {
          const u = cap.w * (0.1 * i - 0.5),
            v = cap.d * (0.25 * j - 0.5);
          const px = cap.x + u * cap.c + v * cap.s,
            pz = cap.z - u * cap.s + v * cap.c;
          report.samples++;
          before = Math.max(before, grade(px, pz) - top);
          after = Math.max(after, heightAt(px, pz) - top);
        }
      if (before > 0.001) report.soilThroughBefore++;
      if (after > 0.001) {
        report.soilThroughAfter++;
        report.remaining.push([chunk.key, cap.x, cap.z, after]);
      }
      report.peakBefore = Math.max(report.peakBefore, before);
      report.peakAfter = Math.max(report.peakAfter, after);
    }
    const last = patch.caps.at(-1);
    const deck = heightAt(last.x + (last.s * last.d) / 2, last.z + (last.c * last.d) / 2);
    report.worstDrop = Math.max(report.worstDrop, last.y + 0.5 * last.h - deck);
  }
}
