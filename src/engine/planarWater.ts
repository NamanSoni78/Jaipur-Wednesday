import * as THREE from "three";

const OFF = -1e5;
interface WaterTile {
  planes: THREE.Box3[];
  query: WebGLQuery | null;
  active: boolean;
  pending: boolean;
  visible: boolean;
  checkAt: number;
}

// The terrain worker concatenates all the water polygons of a tile. Its
// first polygon may be an entirely different pond at a different elevation.
function waterPlanes(geometry: THREE.BufferGeometry) {
  const positions = geometry.getAttribute("position");
  const boxes = new Map<number, THREE.Box3>();
  const point = new THREE.Vector3();
  for (let i = 0; i < positions.count; i++) {
    point.fromBufferAttribute(positions, i);
    let bounds = boxes.get(point.y);
    if (!bounds) boxes.set(point.y, (bounds = new THREE.Box3()));
    bounds.expandByPoint(point);
  }
  return Array.from(boxes.values());
}

/** One projective probe shared by coplanar water tiles. Other elevations
 * retain sky IBL. Oblique near clipping excludes submerged terrain. */
export class PlanarWater {
  readonly target = new THREE.WebGLRenderTarget(512, 288, { type: THREE.HalfFloatType });
  readonly matrix = new THREE.Matrix4();
  readonly level = { value: OFF };
  private readonly tiles = new Map<THREE.Mesh, WaterTile>();
  private gl?: WebGL2RenderingContext;
  private canvas?: HTMLCanvasElement;
  private clock = 0;
  private frameCamera?: THREE.Camera;
  private dirty = true;
  private readonly lastView = new THREE.Matrix4();
  private readonly lastProjection = new THREE.Matrix4();
  readonly stats = { renders: 0, samples: 0, occluded: 0, reused: 0, visible: 0 };
  private readonly eye = new THREE.PerspectiveCamera();
  private readonly direction = new THREE.Vector3();
  private readonly clip = new THREE.Vector4();
  private readonly q = new THREE.Vector4();
  private readonly plane = new THREE.Plane();
  private readonly frustum = new THREE.Frustum();
  private readonly vp = new THREE.Matrix4();
  private last = -1e6;

  // Use the real transparent water draw against the main opaque depth. A
  // sphere/frustum overlap by itself would redraw the city even for a tank
  // behind a wall. Never request a result until WebGL signals availability.
  observe(mesh: THREE.Mesh) {
    const tile: WaterTile = {
      planes: waterPlanes(mesh.geometry),
      query: null,
      active: false,
      pending: false,
      visible: false,
      checkAt: 0,
    };
    this.tiles.set(mesh, tile);
    mesh.onBeforeRender = (_renderer, _scene, camera) => {
      const gl = this.gl;
      if (!gl || camera !== this.frameCamera || tile.pending || this.clock < tile.checkAt) return;
      tile.query ??= gl.createQuery();
      if (!tile.query) {
        tile.visible = true;
        return;
      }
      gl.beginQuery(gl.ANY_SAMPLES_PASSED, tile.query);
      tile.active = true;
    };
    mesh.onAfterRender = () => {
      if (!tile.active || !this.gl) return;
      this.gl.endQuery(this.gl.ANY_SAMPLES_PASSED);
      tile.pending = true;
      tile.active = false;
      this.stats.samples++;
      tile.checkAt = this.clock + 0.1;
    };
    const release = () => {
      mesh.geometry.removeEventListener("dispose", release);
      if (tile.query) this.gl?.deleteQuery(tile.query);
      this.tiles.delete(mesh);
      this.dirty = true;
    };
    mesh.geometry.addEventListener("dispose", release);
  }

  private readonly reset = () => {
    for (const tile of this.tiles.values()) {
      tile.query = null;
      tile.active = tile.visible = tile.pending = false;
      tile.checkAt = 0;
    }
    this.level.value = OFF;
    this.dirty = true;
  };

  dispose() {
    this.canvas?.removeEventListener("webglcontextrestored", this.reset);
    for (const tile of this.tiles.values()) if (tile.query) this.gl?.deleteQuery(tile.query);
    this.tiles.clear();
    this.gl = undefined;
    this.target.dispose();
  }

  render(
    renderer: THREE.WebGLRenderer,
    scene: THREE.Scene,
    camera: THREE.PerspectiveCamera,
    water: THREE.Material,
    time: number,
    size: number,
    changed = false,
  ) {
    if (!size || !this.tiles.size) {
      this.level.value = OFF;
      return;
    }
    if (!this.gl) {
      this.gl = renderer.getContext() as WebGL2RenderingContext;
      this.canvas = renderer.domElement;
      this.canvas.addEventListener("webglcontextrestored", this.reset);
    }
    this.frameCamera = camera;
    this.clock = time;
    this.dirty ||= changed;
    this.stats.visible = 0;
    const gl = this.gl;
    camera.updateMatrixWorld();
    this.frustum.setFromProjectionMatrix(
      this.vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse),
    );
    let nearest = Infinity,
      y = OFF;
    for (const [mesh, tile] of this.tiles) {
      if (!mesh.visible || !mesh.parent?.visible) continue;
      if (tile.pending && gl.getQueryParameter(tile.query!, gl.QUERY_RESULT_AVAILABLE)) {
        tile.visible = Boolean(gl.getQueryParameter(tile.query!, gl.QUERY_RESULT));
        tile.pending = false;
        if (!tile.visible) this.stats.occluded++;
      }
      if (!tile.visible) continue;
      for (const box of tile.planes) {
        if (box.min.y >= camera.position.y || !this.frustum.intersectsBox(box)) continue;
        const d = box.distanceToPoint(camera.position);
        if (d >= 650) continue;
        this.stats.visible++;
        if (d < nearest) {
          nearest = d;
          y = box.min.y;
        }
      }
    }
    if (y === OFF) {
      this.level.value = OFF;
      return;
    }
    const height = Math.max(1, Math.round(size / camera.aspect));
    if (this.level.value === y && size === this.target.width && height === this.target.height) {
      const moving =
        !this.lastView.equals(camera.matrixWorldInverse) ||
        !this.lastProjection.equals(camera.projectionMatrix);
      // Wave motion uses the original projection, independently of reflection
      // refresh. Reuse a stationary view between sky updates.
      const period = moving || this.dirty ? (size >= 512 ? 0.05 : 0.1) : 0.75;
      if (time - this.last < period) {
        this.stats.reused++;
        return;
      }
    }
    this.level.value = y;
    this.dirty = false;
    this.last = time;
    this.lastView.copy(camera.matrixWorldInverse);
    this.lastProjection.copy(camera.projectionMatrix);
    this.target.setSize(size, height);
    const eye = this.eye;
    eye.userData.planarWater = true;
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
      this.level.value = OFF;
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
      this.stats.renders++;
    } finally {
      renderer.setRenderTarget(old);
      renderer.shadowMap.autoUpdate = auto;
      renderer.shadowMap.needsUpdate = dirty;
      water.visible = visible;
    }
  }
}
