import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stonePath } from "../../../src/engine/stonePath.ts";

test("walks meet through a tile cut at grade without changing the road channel", () => {
  const n = 800;
  const paths = [38500, 10025, 40000, 10025, 40000, 10025, 41600, 10025];
  const red = new Uint8Array(n * n).fill(33);
  assert.equal(stonePath(red, 0, 0, n, []), red);
  const a = stonePath(red, 0, 0, n, paths),
    b = stonePath(red, 400, 0, n, paths);
  for (let i = 0; i < n * n; i++) {
    assert.equal(a[i * 2], 33);
    assert.equal(b[i * 2], 33);
  }
  for (let x = 0; x < 26; x++) {
    assert.ok(a[2 * (n * 200 + 799 - x) + 1] > 240);
    assert.ok(b[2 * (n * 200 + x) + 1] > 240);
  }
  assert.equal(a[2 * (n * 215 + 790) + 1], 0);
  assert.equal(a[2 * (n * 200 + 700) + 1], 0);
});

test("wheel offsets, avenue texels and every paint byte survive a path crossing", () => {
  const n = 400,
    d = new Uint8Array(n * n * 4);
  const off = (x) => 4 * (100 * n + x);
  d.set([138, 48, 0, 0], off(16));
  d.set([12, 222, 197, 68], off(18));
  const p = [500, 10050, 2700, 10050];
  const dst = stonePath(d, 0, 0, n, p);
  assert.equal(dst, d);
  assert.deepEqual([...dst.subarray(off(16), off(17))], [138, 48, 0, 0]);
  assert.deepEqual([...dst.subarray(off(18), off(19))], [12, 222, 197, 68]);
  assert.equal(dst[off(20) + 1], 255);
  assert.deepEqual(stonePath(dst.slice(), 0, 0, n, p), dst);
});

test("Kota paths have finite coordinates and a single replacement per supported station", () => {
  const plans = JSON.parse(readFileSync("src/engine/walkways.json"));
  let count = 0;
  for (const { pads, path } of Object.values(plans)) {
    assert.equal(new Set(pads).size, pads.length);
    count += pads.length;
    assert.ok(path.length > 0 && path.every(Number.isInteger));
    for (let k = 0; k < path.length; k += 4) {
      const d = Math.hypot(path[k + 2] - path[k], path[k + 3] - path[k + 1]);
      assert.ok(d >= 318 && d < 3602);
    }
  }
  assert.ok(count >= 2900);
  // The two sides of Jamwa Ramgarh Road are independent routes.
  // A side street interrupts one sidewalk for more than 30 metres.
  const path = plans.c19_15.path;
  assert.ok(
    path.some(
      (x, k) =>
        k % 4 === 0 &&
        x === 377518 &&
        path[k + 1] === 209339 &&
        path[k + 2] === 376915 &&
        path[k + 3] === 206032,
    ),
  );
});
