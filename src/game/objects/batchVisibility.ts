import * as THREE from "three";
import type { Visibility } from "@/wasm/pkg/jw_chunk";

/** Persistent world-space spheres. Rebuild only the indirect lists for batches
 * whose visible instance set changed since the last camera sample. */
export class BatchVisibility {
  private readonly slots: THREE.BatchedMesh[] = [];
  private readonly vacant: number[] = [];
  private readonly projection = new THREE.Matrix4();
  private readonly frustum = new THREE.Frustum();
  private readonly view = new Float32Array(28);
  private readonly lastRotation = new THREE.Quaternion();
  private readonly lastPosition = new THREE.Vector3();
  private dirty = true;
  private aspect = -1;
  private fov = -1;
  lastMs = 0;
  visible = 0;
  count = 0;

  private readonly state: Visibility;

  constructor(state: Visibility) {
    this.state = state;
  }

  add(batch: THREE.BatchedMesh, spheres: Float32Array, ids?: Uint16Array) {
    const id = this.vacant.pop() ?? this.slots.length;
    this.slots[id] = batch;
    this.state.add(id, spheres);
    batch.userData.cullId = id;
    batch.userData.lodIds = ids;
    batch.userData.visibleCount = spheres.length / 5;
    this.visible += spheres.length / 5;
    this.count += spheres.length / 5;
    this.dirty = true;
  }

  remove(batch: THREE.BatchedMesh) {
    const id = batch.userData.cullId;
    if (id === undefined) return;
    this.state.remove(id);
    this.vacant.push(id);
    delete this.slots[id];
    this.visible -= batch.userData.visibleCount;
    this.count -= batch.instanceCount;
    delete batch.userData.cullId;
    delete batch.userData.lodIds;
  }

  update(camera: THREE.PerspectiveCamera, bias: number) {
    const detail = bias > 0 ? 0.75 : 1;
    if (
      !this.dirty &&
      this.lastPosition.distanceToSquared(camera.position) < 1 &&
      Math.abs(this.lastRotation.dot(camera.quaternion)) > 0.999999 &&
      this.aspect === camera.aspect &&
      this.fov === camera.fov &&
      this.view[27] === detail
    )
      return;
    const started = performance.now();
    this.dirty = false;
    this.aspect = camera.aspect;
    this.fov = camera.fov;
    this.lastRotation.copy(camera.quaternion);
    this.lastPosition.copy(camera.position);
    camera.updateMatrixWorld();
    this.projection.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    this.frustum.setFromProjectionMatrix(this.projection);
    for (let i = 0; i < 6; i++) {
      const plane = this.frustum.planes[i];
      plane.normal.toArray(this.view, i * 4);
      this.view[i * 4 + 3] = plane.constant;
    }
    camera.position.toArray(this.view, 24);
    this.view[27] = detail;
    if (this.state.update(this.view)) {
      const changes = this.state.changes();
      for (let i = 0; i < changes.length; i++) {
        const v = changes[i],
          lod = v >>> 30,
          instance = v & 0xffff;
        const batch = this.slots[(v >>> 16) & 0x3fff];
        const ids = batch.userData.lodIds as Uint16Array | undefined;
        const show = lod !== 3;
        if (show && ids) {
          const id = ids[3 * instance + lod];
          if (batch.getGeometryIdAt(instance) !== id) batch.setGeometryIdAt(instance, id);
        }
        if (batch.getVisibleAt(instance) !== show) {
          batch.setVisibleAt(instance, show);
          const delta = show ? 1 : -1;
          this.visible += delta;
          batch.userData.visibleCount += delta;
          // Three will otherwise upload storage and schedule shadows even
          // for a batch whose indirect list contains no draws.
          if (batch.userData.visibleCount === 0) batch.visible = false;
          else if (show && batch.userData.visibleCount === 1)
            batch.visible = batch.userData.layerOn !== false;
        }
      }
    }
    this.lastMs = performance.now() - started;
  }

  dispose() {
    this.slots.length = this.vacant.length = 0;
    this.state.free();
  }
}
