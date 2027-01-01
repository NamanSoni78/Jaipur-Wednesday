import { Matrix4, Vector3, type Object3D, type PerspectiveCamera, type Sphere } from "three";
import type { Backing } from "./masonry";

export type WallGroup = {
  solids?: { mesh: Object3D; boxes: Backing[] };
};

type Cone = {
  nx: number;
  nz: number;
  depth: number;
  score: number;
  left: number;
  right: number;
  bottom: number;
  top: number;
  l: number;
  r: number;
  b: number;
  t: number;
};

// A few large opaque walls account for much of the hidden city at street
// level. Each occluder is a real face of a visible box. Its four edges and
// the eye define four planes. A whole sphere must clear ALL four planes and
// be behind that face. Never union different walls across gaps or windows.
export class SolidWalls {
  private readonly previous = new Matrix4();
  private readonly clip = new Matrix4();
  private readonly eye = new Vector3();
  private readonly active: Backing[][] = [];
  private readonly faces: Cone[] = [];
  private count = 0;
  camera?: PerspectiveCamera;
  revision = 0;

  update(camera: PerspectiveCamera, groups: ReadonlyMap<Object3D, WallGroup>, enabled: boolean) {
    let used = 0,
      changed = false;
    if (enabled && !camera.view?.enabled)
      for (const [group, tile] of groups) {
        const batch = tile.solids;
        if (!batch || !group.visible || !batch.mesh.visible || !camera.layers.test(batch.mesh.layers)) continue;
        if (this.active[used] !== batch.boxes) changed = true;
        this.active[used++] = batch.boxes;
      }
    this.clip.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    if (!changed && this.active.length === used && this.camera === camera && this.clip.equals(this.previous))
      return;
    this.active.length = used;
    this.camera = camera;
    this.previous.copy(this.clip);
    this.revision++;
    this.count = 0;
    if (used === 0 || camera.filmOffset !== 0) return;
    this.eye.setFromMatrixPosition(camera.matrixWorld);
    const p = camera.projectionMatrix.elements;
    // Even the corners of the near clip plane must stay on the eye side.
    const nearest = Math.max(1.2, camera.near * Math.hypot(1, 1 / p[0], 1 / p[5]) + 0.18);
    const view = camera.matrixWorld.elements;
    for (const boxes of this.active)
      for (const a of boxes) {
        const dx = this.eye.x - a.x,
          dz = this.eye.z - a.z,
          dy = this.eye.y - a.y;
        const radius = (a.w + a.h + a.d) * 0.5;
        if (
          dx * dx + dz * dz > 65 * 65 ||
          Math.abs(dy) > a.h * 0.5 + 4 ||
          dx * view[8] + dy * view[9] + dz * view[10] < -radius
        )
          continue;
        // Both front and side faces can be visible from this position.
        const u = dx * a.c - dz * a.s,
          v = dx * a.s + dz * a.c;
        const x = Math.abs(u) - a.w * 0.5,
          z = Math.abs(v) - a.d * 0.5;
        if (x > nearest) this.add(Math.sign(u) * a.c, -Math.sign(u) * a.s, x, dx, dz, dy, a.d, a.h);
        if (z > nearest) this.add(Math.sign(v) * a.s, Math.sign(v) * a.c, z, dx, dz, dy, a.w, a.h);
      }
  }

  private add(
    nx: number,
    nz: number,
    depth: number,
    dx: number,
    dz: number,
    y: number,
    width: number,
    height: number,
  ) {
    const w = width * 0.5 - 0.065,
      h = height * 0.5 - 0.065,
      x = dx * nz - dz * nx;
    if (w <= 0 || h <= 0) return;
    const d2 = depth * depth;
    const score = (w * h * depth) / (d2 + y * y + x * x + 1) ** 1.5;
    if (score < 0.002 || (this.count === 16 && this.faces[15].score >= score)) return;
    // Insert into a fixed-size pool. Most tests hit one of the first faces.
    let i = Math.min(15, this.count);
    const face = this.faces[i] ?? ({} as Cone);
    while (i > 0 && this.faces[i - 1].score < score) {
      this.faces[i] = this.faces[i - 1];
      i--;
    }
    this.faces[i] = face;
    if (this.count < 16) this.count++;
    face.nx = nx;
    face.nz = nz;
    face.depth = depth;
    face.score = score;
    face.left = w + x;
    face.right = w - x;
    face.bottom = h + y;
    face.top = h - y;
    face.l = Math.sqrt(face.left ** 2 + d2);
    face.r = Math.sqrt(face.right ** 2 + d2);
    face.b = Math.sqrt(face.bottom ** 2 + d2);
    face.t = Math.sqrt(face.top ** 2 + d2);
  }

  get ready() {
    return this.count !== 0;
  }

  hides(sphere: Sphere) {
    const dx = sphere.center.x - this.eye.x,
      dy = sphere.center.y - this.eye.y,
      dz = sphere.center.z - this.eye.z;
    const r = sphere.radius + 0.26;
    for (let i = 0; i < this.count; i++) {
      const f = this.faces[i];
      const z = -(dx * f.nx + dz * f.nz);
      if (z - r <= f.depth + 0.1) continue;
      const x = (dx * f.nz - dz * f.nx) * f.depth;
      if (z * f.left + x <= r * f.l || z * f.right - x <= r * f.r) continue;
      const y = dy * f.depth;
      if (z * f.bottom + y > r * f.b && z * f.top - y > r * f.t) return true;
    }
    return false;
  }
}
