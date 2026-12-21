import { DataTexture, RedFormat, LinearFilter, Vector2 } from "three";

// Distance inside the union of at-grade lanes. A kerb is outside its own
// carriageway, so a positive sample means another lane crosses it. Rasterize
// across resident tile boundaries and only when moving onto a new 4 m cell.
const N = 256,
  scale = 4;
export class RoadInterior {
  readonly origin = new Vector2();
  readonly span = N / scale;
  private pixels = new Uint8Array(N * N);
  readonly texture = new DataTexture(this.pixels, N, N, RedFormat);
  private revision = -1;

  constructor() {
    this.texture.magFilter = this.texture.minFilter = LinearFilter;
  }

  update(
    x: number,
    z: number,
    revision: number,
    tiles: Iterable<{ pavement: Float64Array; origin: Vector2 }>,
  ) {
    const ox = Math.round(x / 4) * 4 - this.span / 2;
    const oz = Math.round(z / 4) * 4 - this.span / 2;
    if (revision === this.revision && this.origin.x === ox && this.origin.y === oz) return;
    this.revision = revision;
    this.origin.set(ox, oz);
    this.pixels.fill(0);
    for (const tile of tiles) {
      // The same 400 m tiles and neighbour fringe as the terrain underlay.
      if (
        tile.origin.x > ox + this.span ||
        tile.origin.y > oz + this.span ||
        tile.origin.x + 400 < ox ||
        tile.origin.y + 400 < oz
      )
        continue;
      const boxes = tile.pavement;
      for (let k = 0; k < boxes.length; k += 6) {
        const c = boxes[k + 2],
          s = boxes[k + 3];
        const w = boxes[k + 4] / 2,
          h = boxes[k + 5] / 2;
        const cx = boxes[k] - ox,
          cz = boxes[k + 1] - oz;
        if (cx < -w - h || cz < -w - h || cx > this.span + w + h || cz > this.span + w + h) continue;
        const rx = Math.abs(c) * w + Math.abs(s) * h,
          rz = Math.abs(c) * h + Math.abs(s) * w;
        const right = Math.min(N, Math.ceil((cx + rx) * scale));
        const bottom = Math.min(N, Math.ceil((cz + rz) * scale));
        for (let j = Math.max(0, Math.floor((cz - rz) * scale)); j < bottom; j++) {
          const dz = (j + 0.5) / scale - cz;
          for (let i = Math.max(0, Math.floor((cx - rx) * scale)); i < right; i++) {
            const dx = (i + 0.5) / scale - cx;
            const depth = Math.min(w - Math.abs(dx * c - dz * s), h - Math.abs(dx * s + dz * c));
            const pixel = j * N + i;
            this.pixels[pixel] = Math.max(this.pixels[pixel], Math.min(255, depth * 255));
          }
        }
      }
    }
    this.texture.needsUpdate = true;
  }
}
