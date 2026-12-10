/**
 * heightfield.ts — global heightmap.bin (uint16, cm, row 0 = north) into a
 * bilinear sampler. The SAME buffer is copied into each chunk worker so every
 * consumer (ground mesh, props, camera clamp, HUD elevation) samples the
 * identical function -> zero terrain seams (SPEC-WORLD-DATA §2).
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

  /** Copy of the raw buffer to hand to a worker (transferable). */
  bufferSlice(): ArrayBuffer {
    // typed-array .buffer is ArrayBufferLike; a heightmap built from an
    // ArrayBuffer response is never a SharedArrayBuffer
    return (this.data.buffer as ArrayBuffer).slice(0);
  }
}
