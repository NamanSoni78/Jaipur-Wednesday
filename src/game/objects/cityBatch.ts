import { Matrix4, type BatchedMesh } from "three";

// The streaming kernel keeps a 42 m halo for off-camera shadow casters.
// Refine that conservative set against each actual camera. Once assembled,
// these batches only change through the visibility kernel (membership/LOD).
export function refineCityBatch(batch: BatchedMesh, margin = 0.39) {
  const previous = new Matrix4(), clip = new Matrix4();
  let valid = false;
  const { getBoundingSphereAt, onBeforeRender, onBeforeShadow, setMatrixAt, setGeometryIdAt, setVisibleAt } = batch;

  batch.getBoundingSphereAt = function (id, target) {
    const bounds = getBoundingSphereAt.call(this, id, target);
    // Match the +/- 0.38 m cornice offset before instance scale.
    if (bounds) bounds.radius += margin;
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
    onBeforeShadow.apply(this, args);
  };
  batch.onBeforeRender = function (...args) {
    const camera = args[2];
    clip.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse).multiply(this.matrixWorld);
    this.perObjectFrustumCulled = !valid || !previous.equals(clip);
    onBeforeRender.apply(this, args);
    previous.copy(clip);
    valid = true;
  };
}
