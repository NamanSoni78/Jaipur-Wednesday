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
  let target = "original",
    renders = 0;
  const renderer = {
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
  assert.throws(() => probe.render(renderer, scene, camera, water, 1, 256), /lost context/);
  assert.equal(target, "original");
  assert.equal(water.visible, true);
  assert.equal(renderer.shadowMap.needsUpdate, true);
  tile.visible = false;
  probe.render(renderer, scene, camera, water, 2, 256);
  assert.equal(renders, 1);
  assert.ok(probe.level.value < -1000);
  probe.target.dispose();
});
