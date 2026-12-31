import test from "node:test";
import * as T from "three";
import { seatArchFaces } from "../../../src/game/objects/archFaces.ts";
// Exercise the fallback interpreter with the same indexed buffers as the
// browser. Node strips TS but does not resolve Next's extensionless imports.
import { registerHooks } from "node:module";
import { existsSync } from "node:fs";
import assert from "node:assert/strict";
const hook = registerHooks({
  resolve(path, ctx, next) {
    if (
      path.startsWith("./") &&
      ctx.parentURL?.includes("/src/game/objects/") &&
      existsSync(new URL(path + ".ts", ctx.parentURL))
    )
      return next(path + ".ts", ctx);
    return next(path, ctx);
  },
});
const { sourceGeometry } = await import("../../../src/game/objects/sourceCity.ts");
hook.deregister();
function shapeGeometry(shape, config = {}) {
  return sourceGeometry(
    {
      id: "doors.panel.test",
      materials: [{}],
      parts: [{ op: "extrude", depth: 0.15, shape, mat: 0, ...config }],
    },
    0,
    3,
  ).opaque;
}
function assertOutward(g) {
  const { position: p, normal: n } = g.attributes;
  const [a, b, c, d] = Array.from({ length: 4 }, () => new T.Vector3());
  for (let i = 0; i < g.index.count; i += 3) {
    const j = g.index.getX(i);
    a.fromBufferAttribute(p, j);
    b.fromBufferAttribute(p, g.index.getX(i + 1)).sub(a);
    c.fromBufferAttribute(p, g.index.getX(i + 2)).sub(a);
    assert.ok(b.cross(c).dot(d.fromBufferAttribute(n, j)) > 1e-8);
  }
}
// Concave head over a central opening. A triangle fan from either top
// corner would run across the opening, unlike two independent reveals.
const arch = [
  [2, 3],
  [-2, 3],
  [-2, 0],
  [-1, 0],
  [-0.7, 1.5],
  [0, 2],
  [0.7, 1.5],
  [1, 0],
  [2, 0],
];
test("door heads retain an open reveal, including mirrored and bevelled instances", () => {
  for (const mirror of [undefined, "x", "z"])
    for (const bevel of [false, true])
      for (const reverse of [false, true]) {
        const g = shapeGeometry(reverse ? [...arch].reverse() : arch, {
          mirror,
          bevel,
          rot: [32, 87, -13],
          pos: [-4, 1, 5],
        });
        const idx = g.index.count;
        const before = g.attributes.position.array.slice();
        assert.equal(seatArchFaces(g, "doors.panel.test"), mirror ? 2 : 1);
        assertOutward(g);
        assert.equal(g.index.count, idx);
        assert.deepEqual(g.attributes.position.array, before);
        assert.equal(seatArchFaces(g, "doors.panel.test"), 0);
        g.dispose();
      }
  const geometry = shapeGeometry(arch);
  seatArchFaces(geometry, "windows.arch.test");
  const mesh = new T.Mesh(geometry, new T.MeshBasicMaterial({ side: T.DoubleSide }));
  const hits = (y) =>
    new T.Raycaster(new T.Vector3(0.15, y, 2), new T.Vector3(0, 0, -1)).intersectObject(mesh).length;
  assert.equal(hits(1.2), 0);
  assert.equal(hits(2.6), 2);
});
test("convex, unrelated and incomplete topology keeps its original indices", () => {
  for (const [name, shape, damage] of [
    [
      "doors.window.test",
      [
        [0, 0],
        [1, 0],
        [1, 1],
        [0, 1],
      ],
      false,
    ],
    ["trees.example", arch, false],
    ["walls_gates.wall.test", arch, true],
  ]) {
    const g = shapeGeometry(shape);
    if (damage) g.index.array[0]++;
    const before = g.index.array.slice();
    assert.equal(seatArchFaces(g, name), 0);
    assert.deepEqual(g.index.array, before);
  }
});
