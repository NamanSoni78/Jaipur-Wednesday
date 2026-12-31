import test from "node:test";
import assert from "node:assert/strict";
import { gradeSteps, stepFloor, stepAprons, retainingEdges } from "../../../src/engine/gradeSteps.ts";
import { sampling, nearGround } from "./apron-audit.mjs";

function fixture(angle = 0, x = 202, z = 201, slope = 0.59) {
  const c = Math.cos(angle),
    s = Math.sin(angle);
  const grade = (X, Z) => 32 + slope * ((X - x) * c - (Z - z) * s);
  const caps = [];
  for (let j = 0; j < 4; j++) {
    const v = (j + 0.5) * 0.275 - (j ? 0 : 0.08);
    caps.push({
      x: x + v * s,
      z: z + v * c,
      c,
      s,
      w: 1.85 + j * 0.08,
      d: 0.293 + (j ? 0 : 0.16),
      y: 32 + 0.6 - 0.15 * j - 0.0275,
      h: 0.055,
      finish: "step",
      palette: 1,
      stone: true,
    });
  }
  const [a] = stepAprons([caps]);
  return { grade, caps, a };
}

test("the downhill corner stays founded without cutting a hollow below the centreline", () => {
  for (const angle of [0, 0.63, -1.72, Math.PI / 2, Math.PI]) {
    const { a, grade, caps } = fixture(angle);
    const g = nearGround(0, 0, grade),
      index = g.index,
      positions = g.attributes.position.array.slice();
    const result = gradeSteps(g, [a], { x: 0, z: 0, size: 400 });
    assert.ok(result);
    assert.equal(g.index, index);
    assert.deepEqual(g.attributes.position.array, positions);
    const surface = sampling(result, 0, 0, grade);
    assert.ok(surface.areaError < 0.001);
    assert.equal(surface.flips + surface.flat, 0);
    for (const cap of caps) {
      for (const u of [-0.5, -0.47, 0, 0.17, 0.49, 0.5])
        for (const v of [-0.5, 0, 0.5]) {
          const px = cap.x + u * cap.w * a.c + v * cap.d * a.s,
            pz = cap.z - u * cap.w * a.s + v * cap.d * a.c;
          const h = surface.heightAt(px, pz);
          assert.ok(h < cap.y + 0.5 * cap.h + 0.0001);
          assert.ok(h <= grade(px, pz) + 0.0001);
        }
      assert.ok(Math.abs(stepFloor(a, cap.x, cap.z) - cap.y - 0.0275) < 0.0001);
    }
    const end = caps.at(-1);
    const drop =
      end.y + end.h / 2 - surface.heightAt(end.x + (end.s * end.d) / 2, end.z + (end.c * end.d) / 2);
    assert.ok(drop > 0.149 && drop < 0.151);
    assert.equal(stepFloor(a, a.x + 4, a.z), undefined);
    const walls = [];
    retainingEdges([a], grade, walls);
    assert.equal(walls.length, 2);
    const [shaft, cap] = walls;
    assert.ok(cap.w > shaft.w);
    assert.ok(Math.abs(cap.y - cap.h / 2 - shaft.y - shaft.h / 2) < 0.0001);
    assert.ok(shaft.y - shaft.h / 2 < grade(shaft.x, shaft.z));
    for (const attr of Object.values(result.attributes))
      assert.equal(attr.count, result.attributes.position.count);
    const uv = result.attributes.uv;
    assert.ok(uv.array.every((t) => t >= 0 && t <= 1));
  }
});

test("no new terrain buffer on an unaffected cell or an invalid kit", () => {
  const { grade, caps, a } = fixture(0.4);
  const g = nearGround(0, 0, grade);
  assert.equal(gradeSteps(g, [], { x: 0, z: 0, size: 400 }), undefined);
  assert.equal(gradeSteps(g, [a], { x: 400, z: 0, size: 400 }), undefined);
  caps[1].x += 0.3;
  assert.equal(stepAprons([caps]).length, 0);
});

test("a cut near a neighbouring tile keeps shared border vertices on the same DEM", () => {
  const { grade, a } = fixture(0.23, 398.76, 110, 0.43);
  const g = nearGround(0, 0, grade);
  const result = gradeSteps(g, [a], { x: 0, z: 0, size: 400 });
  assert.ok(result);
  const check = sampling(result, 0, 0, grade);
  assert.ok(check.edgeError < 0.00005);
  assert.equal(check.flat + check.flips, 0);
  assert.ok(check.areaError < 0.001);
  for (let i = 0; i <= 30; i++) {
    const z = 108 + 0.17 * i;
    assert.ok(Math.abs(check.heightAt(400, z) - grade(400, z)) < 0.0001);
  }
});
