import { RoadInterior } from "../../../src/engine/roadInterior.ts";
import { Vector2 } from "three";
import test from "node:test";
import assert from "node:assert/strict";
import { junctionAprons } from "../../../src/engine/roadJoints.ts";
import { roadWear } from "../../../src/game/objects/roadWear.ts";

const road = [0, 0, 1, 0, 7, 10];
const make = (...others) => Float64Array.from([road, ...others].flat());

test("junction underlay reaches a short T approach, preserving both road slabs", () => {
  const input = make([0, 12, 0, 1, 6, 14]);
  const out = junctionAprons(input);
  assert.deepEqual(out.slice(0, 12), input);
  assert.equal(out.length, 18);
  assert.equal(out[13], 7);
  assert.ok(out[13] + out[17] / 2 >= 9);
});

test("a change of width uses the narrower carriageway", () => {
  const input = make([0.65, 13, -1, 0, 5, 10]);
  const out = junctionAprons(input);
  assert.ok(out.length > input.length);
  for (let i = 12; i < out.length; i += 6) assert.equal(out[i + 4], 5);
});

test("no spur into a parallel lane, offset crossing, distant road or footpath", () => {
  for (const r of [
    [6, 12, 1, 0, 7, 10],
    [10, 10, 0, 1, 5, 8],
    [0, 18, 1, 0, 7, 10],
    [0, 12, 1, 0, 2, 10],
  ]) {
    const input = make(r);
    assert.equal(junctionAprons(input), input);
  }
});

test("asphalt maps are deterministic with sparse sealant and patch marks", () => {
  const a = roadWear(),
    b = roadWear();
  assert.deepEqual(a.image.data, b.image.data);
  for (const channel of [2, 3]) {
    let marked = 0;
    for (let i = channel; i < a.image.data.length; i += 4) if (a.image.data[i]) marked++;
    assert.ok(marked > 100 && marked < 512 * 512 * 0.12);
  }
  a.dispose();
  b.dispose();
});

test("Ramganj approach meets the diagonal service road through the gap", () => {
  const span = (x, z, deg, w, l) => [
    x,
    z,
    Math.cos((deg * Math.PI) / 180),
    Math.sin((deg * Math.PI) / 180),
    w,
    l,
  ];
  const input = Float64Array.from([
    ...span(2252.03, 1466.24, 358.67, 6.3, 4.5),
    ...span(2241.105, 1478.715, 299.17, 5, 10),
  ]);
  const result = junctionAprons(input);
  assert.ok(result.length > input.length);
  assert.equal(result[16], 5);
});

test("only an intersecting lane covers the kerb, including across tile boundaries", () => {
  const mask = new RoadInterior();
  const a = { x: 0, z: 0, c: 1, s: 0, width: 5, length: 10 };
  const angle = 1.43;
  const b = { ...a, x: 5, z: 1, c: Math.cos(angle), s: Math.sin(angle) };
  const tile = (r, x) => ({
    origin: new Vector2(x, -200),
    pavement: Float64Array.of(r.x, r.z, r.c, r.s, r.width, r.length),
  });
  function depth(x, z) {
    const { data, width } = mask.texture.image;
    const col = Math.floor(((x - mask.origin.x) * width) / mask.span);
    const row = Math.floor(((z - mask.origin.y) * width) / mask.span);
    return data[row * width + col] / 255;
  }
  mask.update(0, 0, 1, [tile(a, -400)]);
  assert.equal(depth(2.5, 1), 0);
  mask.update(0, 0, 2, [tile(a, -400), tile(b, 0)]);
  assert.equal(depth(2.5, 1), 1);
  assert.equal(depth(-2.625, 1), 0);
  assert.equal(depth(2.5, -4), 0);
  const version = mask.texture.version;
  mask.update(1, 0, 2, [tile(a, -400), tile(b, 0)]);
  assert.equal(mask.texture.version, version);
  mask.update(0, 0, 3, [tile(a, -400)]);
  assert.equal(depth(2.5, 1), 0);
  mask.update(80, 0, 3, [tile(a, -400)]);
  assert.ok(mask.texture.image.data.every((x) => x === 0));
  mask.texture.dispose();
});

test("the Ramganj diagonal kerb lies inside the service road only near its mouth", () => {
  const interior = new RoadInterior();
  const span = (x, z, degrees, w, d) => [
    x,
    z,
    Math.cos((degrees * Math.PI) / 180),
    Math.sin((degrees * Math.PI) / 180),
    w,
    d,
  ];
  const a = span(2252.03, 1466.24, 358.67, 6.3, 4.5);
  const b = span(2259.57, 1464.39, 283.8, 5, 10);
  const tile = (pavement) => ({ origin: new Vector2(2000, 1200), pavement });
  function kerb(t) {
    const x = a[0] + (a[2] * a[4]) / 2 + a[3] * t;
    const z = a[1] - (a[3] * a[4]) / 2 + a[2] * t;
    const { width, data } = interior.texture.image;
    const col = Math.floor(((x - interior.origin.x) * width) / interior.span);
    const row = Math.floor(((z - interior.origin.y) * width) / interior.span);
    return data[row * width + col] / 255;
  }
  interior.update(2253, 1475, 1, [tile(Float64Array.from(a))]);
  assert.ok(kerb(-1) < 0.09);
  interior.update(2253, 1475, 2, [tile(junctionAprons(Float64Array.from([...a, ...b])))]);
  assert.ok(kerb(-1) > 0.32);
  assert.ok(kerb(2) < 0.09);
  interior.texture.dispose();
});
