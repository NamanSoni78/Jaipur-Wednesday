import { readFileSync } from "node:fs";
import test from "node:test";
import assert from "node:assert/strict";
import { nearGround, sampling } from "./apron-audit.mjs";
import { hf } from "./map-input.mjs";
import { gradeAccess } from "../../../src/engine/gradeSteps.ts";
import { roadInfill } from "../../../src/engine/pavement.ts";
const grade = (x, z) => hf.groundMeshHeightAt(x, z);
const read = (file) => JSON.parse(readFileSync("src/engine/" + file + ".json"));
const plans = read("roadBenches");
const roads = read("streetInfill");

test("only supported narrow cross slopes change the ground", () => {
  const g = nearGround(0, 0, grade),
    tile = { x: 0, z: 0, size: 400 };
  assert.equal(gradeAccess(g, [], tile, grade), undefined);
  assert.equal(gradeAccess(g, [200, 300, 200, 300, 35], tile, grade), undefined);
  assert.equal(gradeAccess(g, [200, 300, 400, 600, 70], tile, grade), undefined);
});

test("the access road, camera and interpolated terrain agree across every fitted hillside", () => {
  let n = 0,
    before = 0,
    after = 0,
    error = 0;
  for (const [key, { rows, guards }] of Object.entries(plans)) {
    const [x, z] = key
      .slice(1)
      .split("_")
      .map((k) => 400 * Number(k) - 4000);
    const original = nearGround(x, z, grade);
    const cut = gradeAccess(original, rows, { x, z, size: 400 }, grade, guards);
    assert.ok(cut);
    const view = sampling(cut.geometry, x, z, grade);
    assert.equal(view.flips, 0);
    assert.equal(view.flat, 0);
    assert.ok(view.areaError < 0.001 && view.edgeError < 0.0001);
    const extra = (cut.geometry.index.count - original.index.count) / 3;
    const spans = roadInfill(x, z, rows);
    assert.ok(extra > 0 && extra < 2650, key + " refinement budget");
    for (const [ox, oz, c, s, w, d] of guards) {
      for (const u of [-w, 0, w])
        for (const v of [-d, 0, d]) {
          const a = ox + u * c + v * s,
            b = oz - u * s + v * c;
          assert.ok(Math.abs(grade(a, b) - view.heightAt(a, b)) < 0.001, key + " foundation changed");
        }
    }
    console.log(key, extra);
    for (let j = 0; j < spans.length; j += 6) {
      const [cx, cz, c, s, w, len] = spans.slice(j, j + 6);
      assert.ok(
        roads[key].some(
          (_, k) =>
            k % 5 === 0 && rows.slice((j / 6) * 5, (j / 6) * 5 + 5).every((v, i) => v === roads[key][k + i]),
        ),
      );
      for (let i = 1; i < Math.floor(len - 0.7); i++) {
        const a = cx + (i - (len - 0.7) / 2) * s,
          b = cz + (i - (len - 0.7) / 2) * c;
        const cross = (f) => Math.abs(f(a + 1.5 * c, b - 1.5 * s) - f(a - 1.5 * c, b + 1.5 * s)) / 3;
        before = Math.max(before, cross(grade));
        after = Math.max(after, cross(view.heightAt));
        for (let k = -3; k <= 3; k++) {
          const px = a + k * 0.5 * c,
            pz = b - k * 0.5 * s;
          const y = view.heightAt(px, pz);
          const h = cut.floor(px, pz);
          assert.ok(Number.isFinite(h), key + " missing camera surface");
          error = Math.max(error, Math.abs(h - y));
          n++;
        }
      }
    }
  }
  console.log({ n, before, after, error });
  assert.ok(n > 1000 && error < 0.001);
  assert.ok(before > 0.3 && after < 0.08);
});

test("the street cache keeps the original elevation while the near view seats freestanding props", async () => {
  const { seatRoadside } = await import("../../../src/game/objects/roadsideGrade.ts");
  const m = new Float32Array(16 * 3);
  for (let i = 0; i < 3; i++) m.set([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 12, i === 2 ? 13 : 10, 30, 1], 16 * i);
  const group = {
    recipeId: "lights.post.test",
    count: 3,
    matrices: m,
    sources: new Uint32Array([0, 17, 0]),
    reach: 16,
  };
  const other = { ...group, recipeId: "heritage.wall.entrance" };
  const input = { layers: [{ groups: [group, other], sphere: [0, 0, 0, 20] }] };
  assert.equal(
    seatRoadside(
      input,
      () => undefined,
      () => 10,
    ),
    input,
  );
  const moved = seatRoadside(
    input,
    () => 8.5,
    () => 10,
  );
  const layer = moved.layers[0];
  assert.equal(layer.groups[0].matrices[13], 8.5);
  assert.equal(layer.groups[0].matrices[29], 10);
  assert.equal(layer.groups[0].matrices[45], 13);
  assert.equal(layer.groups[1], other);
  assert.equal(m[13], 10);
  assert.equal(layer.sphere[3], 21.5);
  assert.equal(layer.groups[0].reach, 17.5);
  assert.equal(input.layers[0].sphere[3], 20);
});
