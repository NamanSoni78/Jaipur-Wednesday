import { test } from "node:test";
import assert from "node:assert/strict";
import * as THREE from "three";
import { PlanarWater } from "../../../src/engine/planarWater.ts";

test("reflection camera uses the visible plane and restores the main render on failure", () => {
  const scene = new THREE.Scene(),
    water = new THREE.MeshBasicMaterial();
  const tile = new THREE.Group();
  tile.userData.chunk = true;
  tile.add(new THREE.Mesh(new THREE.PlaneGeometry(80, 80).rotateX(-Math.PI / 2).translate(0, 12, 0), water));
  scene.add(tile);
  const camera = new THREE.PerspectiveCamera(60, 2, 0.2, 600);
  camera.position.set(0, 20, 40);
  camera.lookAt(0, 12, 0);
  const probe = new PlanarWater();
  const mesh = tile.children[0];
  probe.observe(mesh);
  let target = "original",
    renders = 0;
  const renderer = {
    domElement: new EventTarget(),
    getContext: () => ({ createQuery: () => null }),
    getRenderTarget: () => target,
    setRenderTarget: (t) => {
      target = t;
    },
    shadowMap: { autoUpdate: false, needsUpdate: true },
    clear() {},
    render(s, c) {
      renders++;
      assert.equal(water.visible, false);
      assert.equal(c.position.y, 4);
      assert.ok(new THREE.Vector3(0, 14, 0).project(c).z > -1);
      assert.ok(new THREE.Vector3(0, 10, 0).project(c).z < -1);
      throw Error("lost context");
    },
  };
  probe.render(renderer, scene, camera, water, 0, 256);
  mesh.onBeforeRender(renderer, scene, camera);
  mesh.onAfterRender(renderer, scene, camera);
  assert.throws(() => probe.render(renderer, scene, camera, water, 1, 256), /lost context/);
  assert.equal(target, "original");
  assert.equal(water.visible, true);
  assert.equal(renderer.shadowMap.needsUpdate, true);
  tile.visible = false;
  probe.render(renderer, scene, camera, water, 2, 256);
  assert.equal(renders, 1);
  assert.ok(probe.level.value < -1000);
  probe.dispose();
});

test("hidden water never redraws the city and pending queries never block", () => {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(64, 1.5, 0.1, 400);
  camera.position.set(0, 10, 0);
  camera.lookAt(0, 5, -30);
  const geometry = new THREE.BufferGeometry();
  // Distant reservoir and nearer pond share a terrain tile.
  geometry.setAttribute(
    "position",
    new THREE.Float32BufferAttribute(
      [3, 7, -120, 6, 7, -120, 6, 7, -108, -2, 5, -28, 2, 5, -28, 2, 5, -32],
      3,
    ),
  );
  const mesh = new THREE.Mesh(geometry);
  const probe = new PlanarWater();
  scene.add(mesh);
  probe.observe(mesh);
  let ready = false,
    passed = false,
    active = false,
    deleted = false;
  const gl = {
    ANY_SAMPLES_PASSED: 1,
    QUERY_RESULT_AVAILABLE: 2,
    QUERY_RESULT: 3,
    createQuery: () => ({}),
    deleteQuery: () => {
      deleted = true;
    },
    beginQuery: () => {
      assert.ok(!active);
      active = true;
    },
    endQuery: () => {
      assert.ok(active);
      active = false;
    },
    getQueryParameter(_query, name) {
      if (name === 2) return ready;
      assert.ok(ready, "never request a pending query result");
      return passed;
    },
  };
  const renderer = {
    getContext: () => gl,
    domElement: new EventTarget(),
    shadowMap: {},
    getRenderTarget: () => null,
    setRenderTarget() {},
    clear() {},
    render() {},
  };
  const draw = (t, changed) => {
    probe.render(renderer, scene, camera, mesh.material, t, 256, changed);
    mesh.onBeforeRender(renderer, scene, camera);
    mesh.onAfterRender(renderer, scene, camera);
    return probe.stats.renders;
  };
  assert.equal(draw(0), 0);
  assert.equal(draw(0.1), 0);
  assert.equal(probe.stats.samples, 1);
  ready = true;
  assert.equal(draw(0.2), 0);
  assert.equal(probe.stats.occluded, 1);
  passed = true;
  assert.equal(draw(0.4), 1);
  assert.equal(probe.level.value, 5);
  assert.equal(draw(0.6), 1);
  assert.equal(probe.stats.reused, 1);
  assert.equal(draw(0.8, true), 2);
  camera.position.x += 0.2;
  assert.equal(draw(1.0), 3);
  renderer.domElement.dispatchEvent(new Event("webglcontextrestored"));
  assert.equal(draw(1.2), 3);
  assert.equal(draw(1.4), 4);
  geometry.dispose();
  assert.ok(deleted);
  probe.render(renderer, scene, camera, mesh.material, 3, 256);
  assert.equal(probe.stats.renders, 4);
  assert.ok(probe.level.value < -1000);
  probe.dispose();
});
