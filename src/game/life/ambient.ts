import * as T from "three";
import type { TerrainSystem } from "../../engine/terrain";
import { Figures } from "./figures";
import { caps, locate, population, type Agent } from "./routes";

export class AmbientLife {
  private figures?: Figures;
  private cast: Agent[] = [];
  private origin = new T.Vector3(Infinity, 0, Infinity);
  private revision = -1;
  private cap = 0;
  private frustum = new T.Frustum();
  private matrix = new T.Matrix4();
  private sphere = new T.Sphere();
  private clock = 0;
  private readonly occupied = new Float32Array(3 * caps.ultra);
  private captureTime?: number;
  set fixedTime(t: number | undefined) {
    this.captureTime = t;
    this.revision = -1;
  }
  stats = { walkers: 0, cycle: 0, auto: 0, cow: 0, inFrustum: 0, nonRoad: 0 };

  constructor(
    private scene: T.Scene,
    private terrain: TerrainSystem,
  ) {}

  update(camera: T.Camera, dt: number, night: number, tier: keyof typeof caps, enabled: boolean) {
    this.clock += dt;
    const { x, y, z } = camera.position;
    const cap = enabled && Math.abs(y - this.terrain.field.heightAt(x, z)) < 150 ? caps[tier] : 0;
    if (
      this.cap !== cap ||
      this.revision !== this.terrain.streetRevision ||
      (x - this.origin.x) ** 2 + (z - this.origin.z) ** 2 > 144
    ) {
      this.origin.set(x, 0, z);
      this.cap = cap;
      this.revision = this.terrain.streetRevision;
      this.cast = cap ? population(this.terrain.streetsNear(x, z), x, z, cap) : [];
      const stats = (this.stats = { walkers: 0, cycle: 0, auto: 0, cow: 0, inFrustum: 0, nonRoad: 0 });
      for (const a of this.cast) stats[a.kind === "walker" ? "walkers" : a.kind]++;
    }
    if (!this.cast.length) {
      if (this.figures) this.figures.batch.visible = false;
      return;
    }
    if (!this.figures) {
      this.figures = new Figures();
      this.scene.add(this.figures.batch);
      this.figures.load();
    }
    const time = this.captureTime ?? this.clock;
    camera.updateMatrixWorld();
    this.frustum.setFromProjectionMatrix(
      this.matrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse),
    );
    this.stats.inFrustum = this.stats.nonRoad = 0;
    for (const a of this.cast) {
      const pos = locate(a, time);
      const dist = Math.hypot(pos.x - x, pos.z - z);
      if (dist > 150 || dist < 1) continue;
      // Resolve close approaches deterministically, including intersections
      // shared by two independently authored roads.
      const radius = a.kind === "walker" ? 0.27 : a.kind === "cow" ? 0.82 : 1.2;
      let overlap = false;
      for (let i = 0; i < this.stats.inFrustum * 3; i += 3) {
        const dx = pos.x - this.occupied[i],
          dz = pos.z - this.occupied[i + 1];
        if (dx * dx + dz * dz < (radius + this.occupied[i + 2]) ** 2) {
          overlap = true;
          break;
        }
      }
      if (overlap) continue;
      const terrain = this.terrain.field.groundMeshHeightAt(pos.x, pos.z);
      const ground = (a.street.deck === undefined ? terrain + pos.lift : Math.max(terrain, a.street.deck)) + .006;
      this.sphere.center.set(pos.x, ground + 0.9, pos.z);
      this.sphere.radius = a.kind === "walker" ? 1 : 2;
      if (!this.frustum.intersectsSphere(this.sphere)) continue;
      if (this.figures.draw(a.kind, pos.x, ground, pos.z, pos.yaw, a.seed, time * a.speed, dist)) {
        this.terrain.contact.actor(
          pos.x,
          pos.z,
          pos.yaw,
          a.kind === "walker",
          time * a.speed,
          0.9 + 0.025 * (a.seed % 8),
        );
        if (a.street.surface) this.stats.nonRoad++;
        const index = this.stats.inFrustum++ * 3;
        this.occupied[index] = pos.x;
        this.occupied[index + 1] = pos.z;
        this.occupied[index + 2] = radius;
      }
    }
    this.figures.finish(night);
  }
  dispose() {
    if (this.figures) {
      this.scene.remove(this.figures.batch);
      this.figures.dispose();
    }
  }
}
