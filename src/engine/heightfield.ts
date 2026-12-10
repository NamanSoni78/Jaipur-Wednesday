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

export class Heightfield {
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

  static async load(url: string, res: number, sizeM: number): Promise<Heightfield> {
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`Failed to load heightmap: HTTP ${response.status} ${response.statusText}`);
    }
    const buffer = await response.arrayBuffer();
    return new Heightfield(buffer, res, sizeM);
  }

  /** Bilinear height in meters at world (x, z). Edges are clamped. */
  heightAt(x: number, z: number): number {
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
