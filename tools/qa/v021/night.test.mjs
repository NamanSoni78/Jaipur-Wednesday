import test from "node:test";
import assert from "node:assert/strict";
import { Vector3 } from "three";
import { NightField } from "../../../src/engine/nightField.ts";

test("lamp irradiance is bounded, smooth and fixed to the ground across cell boundaries", () => {
  const f = new NightField();
  const lamp = {
    x: 10.5,
    y: 64,
    z: 10.5,
    colorHex: 0xffaf50,
    intensity: 52,
    distance: 36,
    stratum: "street",
  };
  const sample = (x) =>
    f.pixels.slice(
      4 * ((10 - f.origin.z) * 512 + x - f.origin.x),
      4 * ((10 - f.origin.z) * 512 + x - f.origin.x) + 4,
    );
  f.begin(new Vector3(0, 58, 0));
  f.stamp(lamp);
  const core = sample(10);
  assert.ok(core[0] > core[1] && core[1] > core[2]);
  assert.equal(core[3] + f.origin.y, 64);
  assert.ok(sample(10)[0] > sample(15)[0] && sample(15)[0] > sample(20)[0]);
  assert.equal(sample(27)[0], 0);
  f.begin(new Vector3(33, 58, 2));
  f.stamp(lamp);
  assert.deepEqual(sample(10), core);
  for (let i = 0; i < 50; i++) f.stamp(lamp);
  assert.equal(sample(10)[0], 255);
  f.dispose();
});

test("solar dusk, shop closing and lights toggle are independent", () => {
  const f = new NightField();
  assert.equal(f.setTime(17.5, 10, true), 0);
  assert.equal(f.setTime(21.5, -22, true), 1);
  const occupied = f.phase.y;
  f.setTime(1, -50, true);
  assert.ok(f.phase.y < occupied);
  assert.equal(f.setTime(1, -50, false), 0);
  f.dispose();
});

test("high aerial cameras keep pools at the surveyed street elevation", () => {
  const f = new NightField();
  const camera = new Vector3(0, 480, 0);
  f.begin(camera, 54);
  f.stamp({ x: 8.5, z: 11.5, y: 63.2, intensity: 52, colorHex: 0xffab55, stratum: "street", distance: 38 });
  const k = 4 * ((11 - f.origin.z) * 512 + 8 - f.origin.x);
  assert.ok(f.pixels[k] > 0);
  assert.equal(f.pixels[k + 3] + f.origin.y, 63);
  assert.equal(f.moved(camera), false);
  f.dispose();
});
