import assert from "node:assert/strict";
import test from "node:test";
import { registerHooks } from "node:module";
import { existsSync } from "node:fs";
import * as T from "three";
import { plans } from "../../../src/engine/roomPlan.ts";
import { stamp } from "../../../src/engine/roomMesh.ts";
const hook = registerHooks({
  resolve(path, context, next) {
    if (
      path.startsWith("./") &&
      context.parentURL?.includes("/src/engine/") &&
      existsSync(new URL(path + ".ts", context.parentURL))
    )
      return next(path + ".ts", context);
    return next(path, context);
  },
});
const { kitchenEntry, kitchenLook, kitchenSeat, canVisit, roomVisibility, throughDoor, freshKitchen } =
  await import("../../../src/engine/kitchenPlan.ts");
const { kitchenMesh } = await import("../../../src/engine/kitchenMesh.ts");
const { sittingRoom } = await import("../../../src/engine/sittingRoom.ts");
hook.deregister();

test("a clear path from every entry to the kitchen and sink, with no tunnelling through jambs or furniture", () => {
  for (const plan of plans) {
    for (let i = 0; i < 198; i++) assert.ok(canVisit(plan, i * 0.02, 2.82, 1));
    for (let i = 0; i <= 155; i++) assert.ok(canVisit(plan, 4.56, 2.63 - i * 0.02, 1));
    for (let i = 0; i < 20; i++) assert.ok(canVisit(plan, 4.56 + i * 0.02, -0.527, 1));
    for (let i = 0; i < 63; i++) {
      const x = 2.95 + i * 0.01;
      assert.ok(!canVisit(plan, x, 2.55, 0));
      assert.ok(throughDoor(x, 2.55));
      assert.ok(!canVisit(plan, x, 2.55, 0.125));
      assert.ok(!canVisit(plan, x, 1.97, 1));
      assert.ok(!canVisit(plan, x, 3.14, 1));
    }
    for (const [x, z] of [
      [6.36, 1.96],
      [3.84, 0.5],
      [8.15, 1.12],
      [5.5, -1.43],
      [6.5, 2.77],
      [6.4, 3.7],
    ])
      assert.ok(!canVisit(plan, x, z, 1));
    assert.ok(canVisit(plan, kitchenEntry[0], kitchenEntry[2], 1));
  }
  assert.ok(throughDoor(3.26, 2.66));
  assert.ok(!throughDoor(4.21, 2.61));
});

test("the other side draws only through a visible opening, including a near-plane crossing", () => {
  const camera = new T.PerspectiveCamera(73, 1.6, 0.04, 20);
  const check = roomVisibility();
  for (const x of [1.49, 4.14]) {
    const primary = x < 3.2;
    camera.position.set(x, 1.57, 2.61);
    camera.rotation.set(0, primary ? -1.57 : 1.57, 0, "YXZ");
    const one = { primary, kitchen: !primary };
    assert.deepEqual(check(camera, 0), one);
    for (const t of [0.01, 0.35, 1]) assert.deepEqual(check(camera, t), { primary: true, kitchen: true });
    camera.rotation.y *= -1;
    assert.deepEqual(check(camera, 1), one);
  }
  camera.position.set(3.24, 1.57, 2.61);
  assert.deepEqual(check(camera, 1), { primary: true, kitchen: true });
  camera.position.set(...kitchenEntry);
  camera.rotation.set(...kitchenLook);
  assert.deepEqual(check(camera, 1), { primary: false, kitchen: true });
  camera.position.set(...kitchenSeat);
  camera.rotation.set(-0.21, 0.03, 0, "YXZ");
  assert.deepEqual(check(camera, 1), { primary: false, kitchen: true });
});

test("the kitchen has a single bounded index buffer and a drain below the moving tap", () => {
  const g = kitchenMesh(),
    attr = g.attributes;
  assert.ok(g.index.count < 16000, g.index.count);
  for (const a of Object.values(attr)) {
    assert.equal(a.count, attr.position.count);
    assert.ok(a.array.every(Number.isFinite));
  }
  const fixtures = new Map();
  for (let j = 0; j < g.index.count; j++) {
    const v = g.index.getX(j),
      id = attr.roomPattern.getZ(v);
    assert.ok(v < attr.position.count);
    if (!fixtures.has(id)) fixtures.set(id, new T.Box3());
    fixtures.get(id).expandByPoint(new T.Vector3().fromBufferAttribute(attr.position, v));
  }
  for (const id of [stamp.pocket, stamp.stream, stamp.rack, stamp.bowl, stamp.work, stamp.light])
    assert.ok(fixtures.has(id));
  const basin = fixtures.get(stamp.bowl),
    stream = fixtures.get(stamp.stream);
  assert.ok(stream.min.y - basin.max.y < 0.01);
  assert.ok(
    stream.min.x > basin.min.x &&
      stream.max.x < basin.max.x &&
      stream.min.z > basin.min.z &&
      stream.max.z < basin.max.z,
  );
  g.dispose();
});

test("a street approach and a closed door never allocate the kitchen, multiple visits reuse it", () => {
  const room = sittingRoom(),
    state = freshKitchen(),
    eye = new T.PerspectiveCamera(73, 1.6, 0.04, 20);
  room.furnish("c10_10/75");
  eye.position.set(0, 1.57, 2.82);
  room.light(true, false, 0, false);
  room.rooms(eye, 0, 0, state, 0, 0);
  assert.deepEqual(room.views(), { primaryDrawn: true, kitchenDrawn: false, kitchenBuilt: false });
  eye.position.set(...kitchenEntry);
  eye.rotation.set(...kitchenLook);
  room.rooms(eye, 1, 0, state, 0, 0);
  const mesh = room.scene.getObjectByName("Dining kitchen");
  assert.ok(mesh?.visible);
  assert.ok(!room.scene.getObjectByName("Shared furnished interior").visible);
  eye.position.set(0, 1.57, 2.82);
  room.furnish("c10_10/77");
  room.light(false, true, 1, false);
  room.rooms(eye, 0, 0, state, 1, 0);
  assert.equal(mesh.visible, false);
  room.rooms(eye, 1, 0, state, 1, 0);
  assert.equal(room.scene.getObjectByName("Dining kitchen"), mesh);
  let released = 0;
  mesh.geometry.addEventListener("dispose", () => released++);
  room.dispose();
  assert.equal(released, 1);
});
