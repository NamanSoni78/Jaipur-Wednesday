import * as THREE from "three";

/** One projective probe shared by coplanar water tiles. Other elevations
 * retain sky IBL. Oblique near clipping excludes submerged terrain. */
export class PlanarWater {
  readonly target = new THREE.WebGLRenderTarget(512, 288, { type: THREE.HalfFloatType });
  readonly matrix = new THREE.Matrix4();
  readonly level = { value: -1e5 };
  private readonly eye = new THREE.PerspectiveCamera();
  private readonly direction = new THREE.Vector3();
  private readonly clip = new THREE.Vector4();
  private readonly q = new THREE.Vector4();
  private readonly plane = new THREE.Plane();
  private readonly frustum = new THREE.Frustum();
  private readonly vp = new THREE.Matrix4();
  private last = -1e6;

  render(
    renderer: THREE.WebGLRenderer,
    scene: THREE.Scene,
    camera: THREE.PerspectiveCamera,
    water: THREE.Material,
    time: number,
    size: number,
  ) {
    if (!size) {
      this.level.value = -1e5;
      return;
    }
    if (time - this.last < (size >= 512 ? 0.05 : 0.1)) return;
    camera.updateMatrixWorld();
    this.frustum.setFromProjectionMatrix(
      this.vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse),
    );
    let nearest = Infinity,
      y = -1e5;
    for (const group of scene.children) {
      if (!group.visible || !group.userData.chunk) continue;
      for (const mesh of group.children) {
        if (
          !(mesh instanceof THREE.Mesh) ||
          mesh.material !== water ||
          !mesh.visible ||
          !this.frustum.intersectsObject(mesh)
        )
          continue;
        const g = mesh.geometry;
        if (!g.boundingBox) g.computeBoundingBox();
        const d = g.boundingBox.distanceToPoint(camera.position);
        if (d < nearest && d < 650 && g.attributes.position.count) {
          const planeY = g.attributes.position.getY(0);
          if (planeY >= camera.position.y) continue;
          y = planeY;
          nearest = d;
        }
      }
    }
    this.level.value = y;
    if (!Number.isFinite(nearest)) return;
    this.last = time;
    this.target.setSize(size, Math.round(size / camera.aspect));
    const eye = this.eye;
    eye.position.copy(camera.position);
    eye.position.y = 2 * y - eye.position.y;
    camera.getWorldDirection(this.direction);
    this.direction.y *= -1;
    eye.up.set(0, 1, 0).applyQuaternion(camera.quaternion);
    eye.up.y *= -1;
    eye.lookAt(this.direction.add(eye.position));
    eye.updateMatrixWorld();
    eye.projectionMatrix.copy(camera.projectionMatrix);
    this.matrix.multiplyMatrices(eye.projectionMatrix, eye.matrixWorldInverse);
    this.plane.normal.set(0, 1, 0);
    this.plane.constant = -y + 0.035;
    this.plane.applyMatrix4(eye.matrixWorldInverse);
    const n = this.plane.normal;
    const c = this.clip.set(n.x, n.y, n.z, this.plane.constant);
    const p = eye.projectionMatrix.elements;
    const q = this.q.set(
      (Math.sign(c.x) + p[8]) / p[0],
      (Math.sign(c.y) + p[9]) / p[5],
      -1,
      (1 + p[10]) / p[14],
    );
    if (Math.abs(c.dot(q)) < 1e-6) {
      this.level.value = -1e5;
      return;
    }
    c.multiplyScalar(2 / c.dot(q));
    p[2] = c.x;
    p[6] = c.y;
    p[10] = c.z + 1;
    p[14] = c.w;
    eye.projectionMatrixInverse.copy(eye.projectionMatrix).invert();
    const old = renderer.getRenderTarget(),
      visible = water.visible;
    const dirty = renderer.shadowMap.needsUpdate,
      auto = renderer.shadowMap.autoUpdate;
    try {
      water.visible = false;
      renderer.shadowMap.autoUpdate = renderer.shadowMap.needsUpdate = false;
      renderer.setRenderTarget(this.target);
      renderer.clear();
      renderer.render(scene, eye);
    } finally {
      renderer.setRenderTarget(old);
      renderer.shadowMap.autoUpdate = auto;
      renderer.shadowMap.needsUpdate = dirty;
      water.visible = visible;
    }
  }
}
