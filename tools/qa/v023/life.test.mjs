import test from "node:test";
import assert from "node:assert/strict";
import { caps, population, locate, routes, outfitSeed } from "../../../src/game/life/routes.ts";
import { footprint, Contact } from "../../../src/engine/contact.ts";

const road = { x: 1200, z: 1500, s: 0, c: 1, width: 6, lift: 0.12, length: 10 };
test("collinear segments join in either orientation and stop at cross streets", () => {
  const span = [road, { ...road, z: 1510, c: -1 }, { ...road, x: 1208 }, { ...road, s: 1, c: 0 }];
  const result = routes(span);
  assert.equal(result.length, 3);
  assert.equal(result.find((s) => s.length === 20).length, 20);
  assert.equal(result.find((s) => s.length === 20).z, 1505);
  assert.equal(road.length, 10);
});
test("quality limits, deterministic selection and empty terrain", () => {
  const streets = Array.from({ length: 12 }, (_, i) => ({ ...road, x: 1200 + 9 * i, length: 55 }));
  for (const [tier, cap] of Object.entries(caps)) {
    const a = population(streets, 1200, 1500, cap);
    assert.equal(a.length, cap, tier);
    assert.deepEqual(a, population([...streets].reverse(), 1200, 1500, cap));
    assert.equal(population(streets, 0, 0, cap).length, 0);
    assert.equal(population([], 1200, 1500, cap).length, 0);
  }
});
test("traffic stays inside the road profile over repeated turnarounds", () => {
  const cast = population([{ ...road, length: 42 }], 1200, 1500, 48);
  const car = cast.find((a) => a.kind === "auto" || a.kind === "cycle");
  assert.ok(car.speed * 3.6 >= 10 && car.speed * 3.6 <= 25);
  for (const a of cast)
    for (let t = 0; t < 180; t += 0.3) {
      const { x, z, yaw } = locate(a, t);
      assert.ok(Math.abs(x - road.x) <= 3 && Math.abs(z - road.z) <= 21 && Number.isFinite(yaw));
    }
});
test("a crossing connects opposite verges on a non-motor segment", () => {
  const walker = population([road], 1200, 1500, 48).find((a) => a.cross);
  assert.ok(walker);
  const path = Array.from({ length: 60 }, (_, i) => locate(walker, i / 5).x - road.x);
  assert.ok(Math.min(...path) < -2 && Math.max(...path) > 2);
});
test("ground contact follows the base course and releases on tile eviction", () => {
  const m = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 10, 0, 12, 1]);
  const foot = footprint(
    { id: "sample.bldg.test", parts: [{ op: "box", size: [4, 0.4, 2], pos: [0, 0.2, 0] }] },
    m,
    0,
  );
  assert.equal(foot.w, 2);
  const field = new Contact(),
    uniforms = {};
  field.bind(uniforms);
  field.begin(10, 12, 1, [{ feet: [foot] }]);
  const data = uniforms.uFeet.value.image.data;
  assert.ok(data[128 * 256 + 161] > data[128 * 256 + 165]);
  assert.equal(data[128 * 256 + 175], 0);
  field.begin(10, 12, 2, []);
  assert.ok(data.every((v) => v === 0));
  field.dispose();
});

test("southbound vehicles keep left of the road centre", () => {
  const a = population([{ ...road, length: 42 }], 1200, 1500, 48).find(
    (a) => a.kind === "auto" || a.kind === "cycle",
  );
  assert.ok(locate(a, 0).x > road.x);
  assert.ok(locate(a, 39.2 / a.speed).x < road.x);
});

test("frontage walkers use the shoulder height but vehicles stay on the raised road", () => {
  const cast = population([{ ...road, width: 7, length: 50, shoulder: true }], 1200, 1500, 48);
  for (const a of cast) {
    const pos = locate(a, 12);
    if (a.kind === "walker") {
      assert.ok(Math.abs(pos.x - road.x) > 4);
      assert.equal(pos.lift, 0);
    } else assert.equal(pos.lift, road.lift);
  }
});

test("moving contact follows solar direction, stays grounded at night and clears without ghosts", () => {
  const field = new Contact(512),
    uniforms = {};
  field.bind(uniforms);
  const sample = (u, v) => uniforms.uFeet.value.image.data[(256 + v) * 512 + 256 + u];
  const cast = (x, night = 0) => {
    field.begin(0, 0, 1, []);
    field.setLight({ x, y: 0.7, z: 0 }, night, 0);
    field.actor(0, 0, 0, true);
  };
  assert.equal(uniforms.uFootSpan.value, 32);
  cast(0.7);
  assert.ok(sample(-16, 0) > 0 && sample(16, 0) === 0);
  cast(-0.7);
  assert.ok(sample(-16, 0) === 0 && sample(16, 0) > 0);
  cast(1, 1);
  assert.ok(sample(-16, 0) === 0 && sample(16, 0) === 0 && sample(0, 0) > 0);
  field.begin(0, 0, 1, []);
  assert.equal(sample(0, 0), 0);
  field.dispose();
});

test("a sequence of bazaar spawns does not collapse to one clothing palette entry", () => {
  const outfits = Array.from({ length: 48 }, (_, i) => outfitSeed(300000 + 17 * i) % 8);
  assert.equal(new Set(outfits).size, 8);
  assert.notEqual(outfitSeed(300000), outfitSeed(300017));
});
