import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gradeAccess } from "../../../src/engine/gradeSteps.ts";
import { gradeLine } from "./pavement-audit.mjs";
import { nearGround, sampling } from "./apron-audit.mjs";
import { hf } from "./map-input.mjs";
const read = (name) => JSON.parse(readFileSync("src/engine/" + name + ".json"));
const grade = (x, z) => hf.groundMeshHeightAt(x, z);

test("a rolling residential street needs a bounded grade and modest cut", () => {
  const box = { x: 200, z: 200, c: 1, s: 0, w: 2.5, d: 10.96 };
  const tile = { x0: 0, z0: 0 };
  assert.deepEqual(
    gradeLine(box, tile, (_, z) => 10 + 0.02 * (z - 200) + 0.5 * (1 - ((z - 200) / 10) ** 2)),
    [980, 1020, 50],
  );
  assert.equal(
    gradeLine(box, tile, (_, z) => 0.16 * z),
    undefined,
  );
  assert.equal(
    gradeLine(box, tile, (x) => x),
    undefined,
  );
  assert.equal(
    gradeLine({ ...box, w: 3.5 }, tile, () => 0),
    undefined,
  );
});
test("every profiled street has a matching pavement and a continuous camera floor", () => {
  const infill = read("streetInfill"),
    access = read("roadBenches");
  let count = 0;
  for (const [key, { rows, guards, levels }] of Object.entries(read("streetContours"))) {
    assert.equal(access[key], undefined);
    const [x, z] = key
      .slice(1)
      .split("_")
      .map((i) => 400 * i - 4000);
    const terrain = nearGround(x, z, grade);
    const result = gradeAccess(terrain, rows, { x, z, size: 400 }, grade, guards, levels);
    assert.ok(result, key);
    const view = sampling(result.geometry, x, z, grade);
    assert.equal(view.flips + view.flat, 0);
    assert.ok(view.areaError < 0.001 && view.edgeError < 0.0001);
    assert.equal(levels.length, (3 * rows.length) / 5);
    let before = 0,
      after = 0,
      drift = 0;
    for (const [ox, oz, c, s, w, d] of guards)
      for (const u of [-w, 0, w])
        for (const v of [-d, 0, d]) {
          const px = ox + c * u + s * v,
            pz = oz - s * u + c * v;
          if (px < x || px >= x + 400 || pz < z || pz >= z + 400) continue;
          drift = Math.max(drift, Math.abs(grade(px, pz) - view.heightAt(px, pz)));
        }
    for (let k = 0; k < rows.length; k += 5) {
      const row = rows.slice(k, k + 5);
      assert.ok(infill[key].some((_, n) => n % 5 === 0 && row.every((v, i) => v === infill[key][n + i])));
      const [a, b, h] = levels.slice((k * 3) / 5, (k * 3) / 5 + 3);
      const [ax, az, bx, bz] = row.map((v) => v * 0.1);
      const dx = bx - ax,
        dz = bz - az,
        len = Math.hypot(dx, dz);
      assert.ok(Math.abs(a - b) + 4 * Math.abs(h) <= 15 * len + 0.001);
      for (let j = 1; j < len - 1; j++) {
        const X = x + ax + (dx * j) / len,
          Z = z + az + (dz * j) / len;
        const cross = (f) => Math.abs(f(X + dz / len, Z - dx / len) - f(X - dz / len, Z + dx / len)) / 2;
        before = Math.max(before, cross(grade));
        after = Math.max(after, cross(view.heightAt));
        for (let u = -1; u <= 1; u += 0.5) {
          const i = X + (dz * u) / len,
            l = Z - (dx * u) / len;
          const y = result.floor(i, l) ?? grade(i, l);
          assert.ok(Math.abs(view.heightAt(i, l) - y) < 0.001, key);
          count++;
        }
      }
    }
    console.log(
      key,
      (result.geometry.index.count - terrain.index.count) / 3,
      before.toFixed(3),
      after.toFixed(3),
      drift.toFixed(4),
    );
    assert.ok(after < 0.08 && after < before, key);
    assert.ok((result.geometry.index.count - terrain.index.count) / 3 < 2200, key);
    assert.ok(drift < 0.001, key);
  }
  assert.ok(count > 300);
});

test("bank lighting follows the new face slopes across private UV seams", () => {
  const grade = (x, z) => (x - 200) * 0.32 + (z - 200) * 0.1;
  const tile = nearGround(0, 0, grade);
  const result = gradeAccess(
    tile,
    [2000, 1800, 2000, 2200, 42],
    { x: 0, z: 0, size: 400 },
    grade,
    [],
    [-200, 200, 0],
  );
  const { position, normal } = result.geometry.attributes;
  const shared = new Map();
  let repeated = 0,
    steep = 0,
    centre = 0;
  for (let i = tile.attributes.position.count; i < position.count; i++) {
    const x = position.getX(i),
      z = position.getZ(i);
    const n = [normal.getX(i), normal.getY(i), normal.getZ(i)];
    assert.ok(Math.abs(Math.hypot(...n) - 1) < 0.00001 && n[1] > 0);
    if (z < 186 || z > 214 || Math.abs(x - 200) > 7.5) continue;
    const id = x + "/" + z;
    if (shared.has(id)) {
      assert.deepEqual(n, shared.get(id));
      repeated++;
    }
    shared.set(id, n);
    if (x === 200) {
      assert.ok(Math.abs(n[2] / n[1] + 0.1) < 0.001);
      centre++;
    }
    if (Math.abs(n[0]) > 0.4) steep++;
  }
  assert.ok(steep > 0 && centre > 0 && repeated > 0);
});
