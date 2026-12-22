import { test } from "node:test";
import assert from "node:assert/strict";
import * as T from "three";
import { refineCityBatch } from "../../../src/game/objects/cityBatch.ts";

function fixture() {
  const batch = new T.BatchedMesh(2, 48, 72, new T.MeshBasicMaterial());
  batch.sortObjects = false;
  refineCityBatch(batch);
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
