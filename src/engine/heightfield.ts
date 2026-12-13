/**
 * heightfield.ts — global heightmap.bin (uint16, cm, row 0 = north) into a
 * bilinear sampler. The SAME buffer is copied into each chunk worker so every
 * consumer (ground mesh, props, camera clamp, HUD elevation) samples the
 * identical function -> zero terrain seams (SPEC-WORLD-DATA §2).
 *
 * W11 (BUG-0025): also exposes `groundMeshHeightAt()` — the exact piecewise-
 * linear barycentric height of the rendered 51x51 chunk ground mesh (+0.02 m
 * offset), matching `public/workers/chunkWorker.js`.
 */

import type { Terrain } from "@/wasm/pkg/jw_chunk";
import type { Delivery } from "@/wasm/runtime";

export class Heightfield {
  private terrain?: Terrain;
  readonly data: Uint16Array;
  readonly res: number;
  readonly sizeM: number;

  constructor(buffer: ArrayBuffer, res: number, sizeM: number) {
    this.data = new Uint16Array(buffer);
    this.res = res;
    this.sizeM = sizeM;
    if (this.data.length !== res * res) {
      throw new Error(
        `heightmap.bin size mismatch: expected ${res * res} uint16 samples, got ${this.data.length}`,
      );
    }
  }

  static async load(url: string, res: number, sizeM: number, delivery?: Delivery): Promise<Heightfield> {
    let kernel: typeof import("@/wasm/pkg/jw_chunk") | undefined;
    if (delivery?.wasm) {
      try {
        const runtime = await import("../wasm/runtime");
        kernel = await runtime.loadKernel();
        if (delivery.packs) {
          const { generation } = delivery.packs;
          const bytes = await runtime.requestAsset("height", generation);
          // Header, resolution and side in metres precede the original DEM.
          const info = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
          if (info.getUint32(24, true) !== res || info.getFloat64(28, true) !== sizeM) {
            throw new Error("height metadata differs from world manifest");
          }
          const heightfield = new Heightfield(bytes.slice(36).buffer, res, sizeM);
          heightfield.terrain = kernel.Terrain.from_pack(bytes, generation);
          return heightfield;
        }
      } catch (e) {
        console.warn("[JW] Using raw terrain", e);
      }
    }
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(
        "Failed to load heightmap: HTTP " + response.status + " " + response.statusText,
      );
    }
    const buffer = await response.arrayBuffer();
    const field = new Heightfield(buffer, res, sizeM);
    if (kernel) field.terrain = new kernel.Terrain(new Uint8Array(buffer), res, sizeM);
    return field;
  }

  get usesWasm(): boolean {
    return !!this.terrain;
  }

  dispose(): void {
    this.terrain?.free();
    this.terrain = undefined;
  }

  /** Inputs per footprint are x,y,z, yaw in degrees, width, slab top and depth.
   * Outputs are DEM, mesh, pivot minus DEM, centre/min/max top clearance. */
  grades(footprints: Float64Array): Float64Array {
    if (this.terrain) return this.terrain.grade(footprints);
    if (footprints.length % 7) throw Error("Incomplete grade sample");
    const values = new Float64Array(footprints.length / 7 * 6);
    for (let i = 0, k = 0; i < footprints.length; i += 7, k += 6) {
      const x = footprints[i], y = footprints[i + 1], z = footprints[i + 2];
      const rotation = footprints[i + 3] * (Math.PI / 180);
      const w = footprints[i + 4], top = footprints[i + 5], d = footprints[i + 6];
      const c = Math.cos(rotation), s = Math.sin(rotation);
      values[k] = this.heightAt(x, z);
      values[k + 1] = this.groundMeshHeightAt(x, z);
      values[k + 2] = y - values[k];
      values[k + 3] = values[k + 4] = values[k + 5] = y + top - values[k + 1];
      if (w <= 0 && d <= 0) continue;
      for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) {
        const u = a * w * 0.25, v = b * d * 0.25;
        const delta = y + top - this.groundMeshHeightAt(x + c * u + s * v, z - s * u + c * v);
        values[k + 4] = Math.min(values[k + 4], delta);
        values[k + 5] = Math.max(values[k + 5], delta);
      }
    }
    return values;
  }

  /** Local, stratified footprint sample. Does not invent elevation beyond the DEM. */
  footprintHeight(x: number, z: number, width: number, samples = 5): number {
    const n = Math.min(33, Math.max(1, Math.round(samples)));
    if (this.terrain) return this.terrain.average(x, z, width, n);
    let sum = 0;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      sum += this.groundMeshHeightAt(
        x + width * ((i + 0.5) / n - 0.5),
        z + width * ((j + 0.5) / n - 0.5),
      );
    }
    return sum / (n * n);
  }

  normalAt(x: number, z: number, radius = 0.5): Float64Array {
    if (this.terrain) return this.terrain.normal(x, z, radius);
    const r = Math.max(radius, 0.01);
    const dx = this.groundMeshHeightAt(x - r, z) - this.groundMeshHeightAt(x + r, z);
    const dz = this.groundMeshHeightAt(x, z - r) - this.groundMeshHeightAt(x, z + r);
    const inv = 1 / Math.hypot(dx, 2 * r, dz);
    return Float64Array.of(dx * inv, 2 * r * inv, dz * inv);
  }

  /** First hit along a finite ray in metres. Available with the optional WASM surface. */
  rayDistance(origin: Float64Array, direction: Float64Array, limit: number): number | undefined {
    return this.terrain?.ray(origin, direction, limit);
  }

  /** Bilinear height in meters at world (x, z). Edges are clamped. */
  heightAt(x: number, z: number): number {
    if (this.terrain) return this.terrain.height(x, z);
    const res = this.res;
    const half = this.sizeM / 2;
    const fx = ((x + half) / this.sizeM) * (res - 1);
    const fz = ((z + half) / this.sizeM) * (res - 1);
    const cx = Math.min(res - 2, Math.max(0, Math.floor(fx)));
    const cz = Math.min(res - 2, Math.max(0, Math.floor(fz)));
    const tx = Math.min(1, Math.max(0, fx - cx));
    const tz = Math.min(1, Math.max(0, fz - cz));
    const d = this.data;
    const i = cz * res + cx;
    const a = d[i];
    const b = d[i + 1];
    const c = d[i + res];
    const e = d[i + res + 1];
    const top = a + (b - a) * tx;
    const bottom = c + (e - c) * tx;
    return (top + (bottom - top) * tz) / 100; // cm -> m
  }

  /**
   * Exact rendered height of the 51x51 ground mesh triangle at world (x, z),
   * including the +0.02 m ground lift. Matches buildGround() in chunkWorker.js.
   */
  groundMeshHeightAt(x: number, z: number, chunkSizeM = 400, gridN = 51): number {
    if (this.terrain) return this.terrain.surface(x, z, chunkSizeM, gridN);
    const half = this.sizeM / 2;
    const gridChunks = Math.max(1, Math.round(this.sizeM / chunkSizeM));
    const ci = Math.max(0, Math.min(gridChunks - 1, Math.floor((x + half) / chunkSizeM)));
    const cj = Math.max(0, Math.min(gridChunks - 1, Math.floor((z + half) / chunkSizeM)));
    const x0Chunk = -half + ci * chunkSizeM;
    const z0Chunk = -half + cj * chunkSizeM;
    const step = chunkSizeM / (gridN - 1);
    const gx = Math.max(0, Math.min(gridN - 2, Math.floor((x - x0Chunk) / step)));
    const gz = Math.max(0, Math.min(gridN - 2, Math.floor((z - z0Chunk) / step)));
    const lx = Math.max(0, Math.min(1, (x - (x0Chunk + gx * step)) / step));
    const lz = Math.max(0, Math.min(1, (z - (z0Chunk + gz * step)) / step));
    const vx0 = x0Chunk + gx * step;
    const vz0 = z0Chunk + gz * step;
    const y00 = this.heightAt(vx0, vz0) + 0.02;
    const y10 = this.heightAt(vx0 + step, vz0) + 0.02;
    const y01 = this.heightAt(vx0, vz0 + step) + 0.02;
    const y11 = this.heightAt(vx0 + step, vz0 + step) + 0.02;
    if (lx + lz <= 1) {
      return y00 + lx * (y10 - y00) + lz * (y01 - y00);
    }
    return y11 + (1 - lx) * (y01 - y11) + (1 - lz) * (y10 - y11);
  }

  /** Copy of the raw buffer to hand to a worker (transferable). */
  bufferSlice(): ArrayBuffer {
    // typed-array .buffer is ArrayBufferLike; a heightmap built from an
    // ArrayBuffer response is never a SharedArrayBuffer
    return (this.data.buffer as ArrayBuffer).slice(0);
  }
}
