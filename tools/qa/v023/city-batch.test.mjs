import { test } from "node:test";
import assert from "node:assert/strict";
import * as T from "three";
import { roadMargin } from "../../../src/game/objects/roadBounds.ts";
import { refineCityBatch } from "../../../src/game/objects/cityBatch.ts";

import { SolidWalls } from "../../../src/engine/solidWalls.ts";

function fixture(walls) {
  const batch = new T.BatchedMesh(2, 48, 72, new T.MeshBasicMaterial());
  batch.sortObjects = false;
  refineCityBatch(batch, .39, walls);
  const box = batch.addGeometry(new T.BoxGeometry());
  const small = batch.addGeometry(new T.BoxGeometry(.2, .2, .2));
  const front = batch.addInstance(box);
  const rear = batch.addInstance(box);
  batch.setMatrixAt(front, new T.Matrix4().makeTranslation(0, 0, -8));
  batch.setMatrixAt(rear, new T.Matrix4().makeTranslation(0, 0, 8));
  const camera = new T.PerspectiveCamera(60, 1, .1, 100);
  const render = () => {
    camera.updateMatrixWorld();
    batch.onBeforeRender({}, null, camera, batch.geometry, batch.material);
    return batch._multiDrawCount;
  };
  return { batch, camera, front, rear, box, small, render };
}

test("a cached list follows geometry, membership and camera changes", () => {
  const { batch, camera, front, rear, small, render } = fixture();
  assert.equal(render(), 1);
  assert.equal(render(), 1);
  assert.equal(batch.perObjectFrustumCulled, false);
  batch.setGeometryIdAt(front, small);
  assert.equal(render(), 1);
  assert.equal(batch.perObjectFrustumCulled, true);
  batch.setVisibleAt(front, false);
  assert.equal(render(), 0);
  camera.rotation.y = Math.PI;
  assert.equal(render(), 1);
  batch.setMatrixAt(rear, new T.Matrix4().makeTranslation(20, 0, 8));
  assert.equal(render(), 0);
  assert.equal(batch.getVisibleAt(rear), true);
});

test("a shadow pass can recover a rear caster without leaking its list into the main view", () => {
  const { batch, camera, front, render } = fixture();
  batch.setVisibleAt(front, false);
  assert.equal(render(), 0);
  const shadow = camera.clone();
  shadow.rotation.y = Math.PI;
  shadow.updateMatrixWorld();
  batch.onBeforeShadow({}, batch, camera, shadow, batch.geometry, batch.material);
  assert.equal(batch._multiDrawCount, 1);
  assert.equal(render(), 0);
});

test("cornice padding is stable across passes", () => {
  const { batch, box } = fixture();
  const bounds = new T.Sphere();
  for (let i = 0; i < 3; i++) {
    batch.getBoundingSphereAt(box, bounds);
    assert.ok(Math.abs(bounds.radius - Math.sqrt(.75) - .39) < 1e-5);
  }
});

test("unpacked instance data uses the existing kernel for detail and layer visibility", async () => {
  const { BatchVisibility } = await import("../../../src/game/objects/batchVisibility.ts");
  const { initSync, Visibility } = await import("../../../src/wasm/pkg/jw_chunk.js");
  const { readFileSync } = await import("node:fs");
  initSync({ module: readFileSync("src/wasm/pkg/jw_chunk_bg.wasm") });
  const state = new BatchVisibility(new Visibility());
  const { batch, camera, front, rear, box, small, render } = fixture();
  try {
    const spheres = new Float32Array([0, 0, -8, 2, 190, 0, 0, 8, 2, 190]);
    state.add(batch, spheres, new Uint16Array([box, small, small, box, small, small]));
    state.update(camera, 0);
    assert.equal(state.visible, 2); // caster halo
    assert.equal(render(), 1);
    camera.position.z = 80;
    state.update(camera, 0);
    assert.equal(batch.getGeometryIdAt(front), small);
    assert.equal(batch.getGeometryIdAt(rear), small);
    assert.equal(render(), 2);
    camera.position.z = 320;
    state.update(camera, 0);
    assert.equal(batch.visible, false);
    batch.userData.layerOn = false;
    camera.position.z = 0;
    state.update(camera, 0);
    assert.equal(batch.visible, false);
    assert.equal(batch.getGeometryIdAt(front), box);
    state.remove(batch);
    assert.equal(state.visible, 0);
    assert.equal(state.count, 0);
  } finally {
    state.dispose();
  }
});

function street(wall = {}) {
  const walls = new SolidWalls();
  const { batch, camera, front, rear, render } = fixture(walls);
  const group = new T.Group(), mesh = new T.Group();
  const boxes = [{ x: 0, z: -4, y: 0, c: 1, s: 0, w: 4, h: 4, d: 1, ...wall }];
  const groups = new Map([[group, { solids: { mesh, boxes } }]]);
  const update = (enabled = true) => {
    camera.updateMatrixWorld();
    walls.update(camera, groups, enabled);
  };
  update();
  const hidden = (x, y, z, r = .1) => walls.hides(new T.Sphere(new T.Vector3(x, y, z), r));
  return { update, hidden, group, mesh, walls, boxes, camera, batch, front, rear, render };
}

test("only a whole sphere strictly behind the visible face is hidden", () => {
  const { hidden, update, group, mesh, camera, walls } = street();
  assert.ok(hidden(0, 0, -9));
  assert.ok(!hidden(0, 0, -3.94, .4)); // crosses the wall itself
  for (const s of [-1, 1]) {
    assert.ok(!hidden(4.7 * s, 0, -9, .55)); // side of sphere peeks past jamb
    assert.ok(!hidden(0, 4.7 * s, -9, .55)); // above or below wall
  }
  const rev = walls.revision;
  update();
  assert.equal(walls.revision, rev);
  group.visible = false;
  update();
  assert.ok(!hidden(0, 0, -9));
  group.visible = true;
  mesh.visible = false;
  update();
  assert.ok(!walls.ready);
  mesh.visible = true;
  update(false);
  assert.ok(!walls.ready);
  camera.near = 3.2;
  camera.updateProjectionMatrix();
  update();
  assert.ok(!walls.ready);
  assert.ok(!street({ z: -1.5 }).walls.ready);
  assert.ok(!street({ z: 4 }).hidden(0, 0, -9));
});

test("rotated sides and off-axis cameras cast skew cones with clear silhouettes", () => {
  const { hidden, camera, update } = street({ c: 0, s: 1, w: 1, d: 4 });
  camera.position.set(1.5, .7, 0);
  update();
  assert.ok(hidden(-4.3, -2.8, -8));
  assert.ok(!hidden(3.2, 0, -8));
  assert.ok(!hidden(0, 4.3, -8));
  const a = Math.SQRT1_2;
  const oblique = street({ c: a, s: a, x: -4 });
  assert.ok(oblique.hidden(-8, 0, -8));
  assert.ok(!oblique.hidden(1, 0, -8));
});

test("main list excludes hidden props, without leaking into casters or reflection passes", () => {
  const { camera, batch, front, render, update, group } = street();
  assert.equal(render(), 0);
  assert.equal(render(), 0);
  assert.equal(batch.perObjectFrustumCulled, false);
  assert.equal(batch.getVisibleAt(front), true);
  const reflection = camera.clone();
  batch.onBeforeRender({}, null, reflection, batch.geometry, batch.material);
  assert.equal(batch._multiDrawCount, 1);
  assert.equal(render(), 0);
  batch.onBeforeShadow({}, batch, camera, camera, batch.geometry, batch.material);
  assert.equal(batch._multiDrawCount, 1);
  assert.equal(render(), 0);
  group.visible = false;
  update();
  assert.equal(render(), 1);
  group.visible = true;
  update();
  assert.equal(render(), 0);
  camera.rotation.y = Math.PI;
  update();
  assert.equal(render(), 1);
});

test("road bounds follow the active terrain lattice across a tile boundary", () => {
  const grid = new Float32Array(1001 * 1001).fill(10);
  const m = new T.Matrix4().makeTranslation(-1, 10, -1).elements;
  const slab = [7, .16, 10];
  const small = roadMargin(grid, 1, m, slab);
  assert.ok(small > .16 && small < 1);
  grid[501 * 1001 + 501] = 17;
  assert.ok(roadMargin(grid, 1, m, slab) >= 7);
  assert.equal(roadMargin(grid, 2, m, slab), small);
  grid[502 * 1001 + 502] = -3;
  assert.ok(roadMargin(grid, 2, m, slab) >= 13);
  assert.equal(roadMargin(null, 2, m, slab), Infinity);
  m[12] = m[14] = 4015;
  grid[grid.length - 1] = 14;
  assert.ok(roadMargin(grid, 2, m, slab) >= 4);
});

test("a split connector retains its eased bends without inflating other recipes", () => {
  const grid = new Float32Array(1001 * 1001);
  const m = new T.Matrix4().elements;
  m[8] = .44;
  const pad = roadMargin(grid, 1, m, [7, .16, 10]);
  assert.ok(pad > .44);
  const batch = new T.BatchedMesh(2, 48, 72, new T.MeshBasicMaterial());
  const margins = [];
  refineCityBatch(batch, margins);
  const a = batch.addGeometry(new T.BoxGeometry());
  const b = batch.addGeometry(new T.BoxGeometry());
  margins[a] = pad;
  margins[b] = .54;
  for (const id of [a, b, a]) {
    const sphere = batch.getBoundingSphereAt(id, new T.Sphere());
    assert.ok(Math.abs(sphere.radius - Math.sqrt(.75) - margins[id]) < 1e-5);
  }
});
