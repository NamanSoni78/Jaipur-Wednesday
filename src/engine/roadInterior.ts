import { DataTexture, RedFormat, LinearFilter, Vector2 } from "three";

// Distance inside the union of at-grade lanes. A kerb is outside its own
// carriageway, so a positive sample means another lane crosses it. Rasterize
// across resident tile boundaries at 0.25 m/texel over a 128 m window so
// crossing kerbs stay lowered through medium establishing ranges (30-60 m)
// without changing road geometry, with hysteresis at the 4 m snapping boundary
// to prevent rebuild thrashing and zero per-frame texture allocations.
const N = 512,
  scale = 4,
  invScale = 1 / scale,
  snapStep = 4,
  snapDeadband = 2.35, // half-step (2.0 m) + 0.35 m hysteresis
  tileMargin = 24;

export class RoadInterior {
  readonly origin = new Vector2();
  readonly span = N / scale;
  private pixels = new Uint8Array(N * N);
  readonly texture = new DataTexture(this.pixels, N, N, RedFormat);
  private revision = -1;
  private centerX = NaN;
  private centerZ = NaN;
  rebuilds = 0;

  constructor() {
    this.texture.magFilter = this.texture.minFilter = LinearFilter;
  }

  update(
    x: number,
    z: number,
    revision: number,
    tiles: Iterable<{ pavement: Float64Array; origin: Vector2 }>,
  ) {
    let cx = this.centerX;
    let cz = this.centerZ;
    if (
      revision === this.revision &&
      Number.isFinite(cx) &&
      Math.abs(x - cx) <= snapDeadband &&
      Math.abs(z - cz) <= snapDeadband
    ) {
      return;
    }
    if (!Number.isFinite(cx) || Math.abs(x - cx) > snapDeadband) {
      cx = Math.round(x / snapStep) * snapStep;
    }
    if (!Number.isFinite(cz) || Math.abs(z - cz) > snapDeadband) {
      cz = Math.round(z / snapStep) * snapStep;
    }
    const ox = cx - this.span / 2;
    const oz = cz - this.span / 2;
    if (revision === this.revision && this.origin.x === ox && this.origin.y === oz) return;
    this.revision = revision;
    this.centerX = cx;
    this.centerZ = cz;
    this.origin.set(ox, oz);
    this.pixels.fill(0);
    const span = this.span;
    const pixels = this.pixels;
    for (const tile of tiles) {
      // Include a 24 m margin so border slabs overhanging a 400 m tile edge
      // survive even when the neighbouring tile is missing or evicted.
      if (
        tile.origin.x > ox + span + tileMargin ||
        tile.origin.y > oz + span + tileMargin ||
        tile.origin.x + 400 < ox - tileMargin ||
        tile.origin.y + 400 < oz - tileMargin
      )
        continue;
      const boxes = tile.pavement;
      for (let k = 0; k < boxes.length; k += 6) {
        const c = boxes[k + 2],
          s = boxes[k + 3];
        const w = boxes[k + 4] * 0.5,
          h = boxes[k + 5] * 0.5;
        const cxBox = boxes[k] - ox,
          czBox = boxes[k + 1] - oz;
        const reach = w + h;
        if (cxBox < -reach || czBox < -reach || cxBox > span + reach || czBox > span + reach)
          continue;
        const rx = Math.abs(c) * w + Math.abs(s) * h,
          rz = Math.abs(c) * h + Math.abs(s) * w;
        const left = Math.max(0, Math.floor((cxBox - rx) * scale));
        const right = Math.min(N, Math.ceil((cxBox + rx) * scale));
        const top = Math.max(0, Math.floor((czBox - rz) * scale));
        const bottom = Math.min(N, Math.ceil((czBox + rz) * scale));
        for (let j = top; j < bottom; j++) {
          const dz = (j + 0.5) * invScale - czBox;
          const rowOff = j * N;
          const dsz = dz * s;
          const dcz = dz * c;
          for (let i = left; i < right; i++) {
            const dx = (i + 0.5) * invScale - cxBox;
            const lat = w - Math.abs(dx * c - dsz);
            if (lat <= 0) continue;
            const lon = h - Math.abs(dx * s + dcz);
            if (lon <= 0) continue;
            const depth = lat < lon ? lat : lon;
            const q = depth >= 1 ? 255 : (depth * 255) | 0;
            const pixel = rowOff + i;
            if (q > pixels[pixel]) pixels[pixel] = q;
          }
        }
      }
    }
    this.rebuilds++;
    this.texture.needsUpdate = true;
  }
}
