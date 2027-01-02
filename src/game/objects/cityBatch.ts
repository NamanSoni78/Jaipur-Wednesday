import { Matrix4, Sphere, type BatchedMesh } from "three";

import type { SolidWalls } from "../../engine/solidWalls";

// The streaming kernel keeps a 42 m halo for off-camera shadow casters.
// Refine that conservative set against each actual camera. Once assembled,
// these batches only change through the visibility kernel (membership/LOD).
export function refineCityBatch(batch: BatchedMesh, margin: number | readonly number[] = 0.39, walls?: SolidWalls) {
  const previous = new Matrix4(), clip = new Matrix4();
  let valid = false, revision = -1;
  // Use the per-pass draw list, preserving its order. Never remove the
  // instance from the visibility kernel, shadow casters or water probe.
  if (walls) {
    const matrix = new Matrix4(), bounds = new Sphere();
    batch.setCustomSort(function (list, camera) {
      if (camera !== walls.camera) return;
      let kept = 0;
      for (const item of list) {
        // Three supplies the instance index, not yet in @types/three.
        // If unavailable, conservatively retain the entire draw.
        const id = (item as { index?: number }).index;
        if (id !== undefined && this.getBoundingSphereAt(this.getGeometryIdAt(id), bounds)) {
          this.getMatrixAt(id, matrix);
          bounds.applyMatrix4(matrix).applyMatrix4(this.matrixWorld);
          if (walls.hides(bounds)) continue;
        }
        list[kept++] = item;
      }
      list.length = kept;
    });
  }
  const { getBoundingSphereAt, onBeforeRender, onBeforeShadow, setMatrixAt, setGeometryIdAt, setVisibleAt } = batch;

  batch.getBoundingSphereAt = function (id, target) {
    const bounds = getBoundingSphereAt.call(this, id, target);
    // Match the +/- 0.38 m cornice offset before instance scale.
    if (bounds) bounds.radius += typeof margin === "number" ? margin : (margin[id] ?? .39);
    return bounds;
  };
  batch.setVisibleAt = function (id, visible) {
    valid = false;
    return setVisibleAt.call(this, id, visible);
  };
  batch.setGeometryIdAt = function (id, geometry) {
    valid = false;
    return setGeometryIdAt.call(this, id, geometry);
  };
  batch.setMatrixAt = function (id, matrix) {
    valid = false;
    return setMatrixAt.call(this, id, matrix);
  };
  batch.onBeforeShadow = function (...args) {
    valid = false;
    this.perObjectFrustumCulled = true;
    this.sortObjects = false;
    onBeforeShadow.apply(this, args);
  };
  batch.onBeforeRender = function (...args) {
    const camera = args[2];
    clip.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse).multiply(this.matrixWorld);
    const current = walls?.ready && walls.camera === camera ? walls.revision : -1;
    this.perObjectFrustumCulled = !valid || revision !== current || !previous.equals(clip);
    revision = current;
    this.sortObjects = this.perObjectFrustumCulled && revision >= 0;
    onBeforeRender.apply(this, args);
    this.sortObjects = false;
    previous.copy(clip);
    valid = true;
  };
}
