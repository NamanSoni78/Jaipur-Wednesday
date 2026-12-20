import * as T from "three";
import type { RenderRecipe } from "../game/objects/packedCity";

export interface Foot {
  x: number;
  z: number;
  c: number;
  s: number;
  w: number;
  d: number;
  sides: number;
}

// Sample the bottom course, not the roof overhang or a lamp's arm.
export function footprint(r: RenderRecipe, m: Float32Array, i: number): Foot | undefined {
  if (!/\.bldg\.|\.building\.|\.wall\.|^lights\.post\.|\.landmark\.|viaduct_pier/.test(r.id)) return;
  const sx = Math.hypot(m[i], m[i + 2]),
    sz = Math.hypot(m[i + 8], m[i + 10]);
  if (!sx || !sz) return;
  const f = { x: m[i + 12], z: m[i + 14], w: 0, d: 0, c: m[i] / sx, s: -m[i + 2] / sx, sides: 0 };
  if ("parts" in r) {
    const p = r.parts[0];
    if (!p?.size || p.rot || !p.pos || !["box", "cyl"].includes(p.op)) return;
    const cylinder = p.op === "cyl";
    if (Math.abs(p.pos[1] - 0.5 * p.size[cylinder ? 2 : 1]) > 0.28) return;
    f.x += m[i] * p.pos[0] + m[i + 8] * p.pos[2];
    f.z += m[i + 2] * p.pos[0] + m[i + 10] * p.pos[2];
    f.w = sx * (cylinder ? p.size[1] : p.size[0] / 2);
    f.d = sz * (cylinder ? p.size[1] : p.size[2] / 2);
    f.sides = cylinder ? (p.seg ?? 16) : 0;
  } else {
    if (!r.id.includes(".bldg.")) return;
    f.w = 0.46 * r.bbox[0] * sx;
    f.d = 0.46 * r.bbox[2] * sz;
  }
  return f;
}

const N = 256,
  step = 1 / 16;
export const contactGLSL = `
uniform highp sampler2D uFeet;
uniform vec2 uFootOrigin;
float groundContact(vec2 xz){
  vec2 uv=(xz-uFootOrigin)/16.;
  float edge=max(abs(uv.x-.5),abs(uv.y-.5));
  return 1.-.64*texture2D(uFeet,uv).r*(1.-smoothstep(.39,.49,edge));
}`;

// A local distance falloff on the actual receiving surface. Cached static
// mask and moving contacts share one R8 texture on all quality tiers.
export class Contact {
  private base = new Uint8Array(N * N);
  private pixels = new Uint8Array(N * N);
  private texture = new T.DataTexture(this.pixels, N, N, T.RedFormat);
  private origin = new T.Vector2();
  private revision = -1;
  private moving = false;
  constructor() {
    this.texture.magFilter = this.texture.minFilter = T.LinearFilter;
  }
  bind(u: Record<string, T.IUniform>) {
    u.uFeet = { value: this.texture };
    u.uFootOrigin = { value: this.origin };
  }
  begin(x: number, z: number, revision: number, tiles: Iterable<{ feet: Foot[] }>) {
    const ox = Math.round(x) - 8,
      oz = Math.round(z) - 8;
    if (this.origin.x !== ox || this.origin.y !== oz || revision !== this.revision) {
      this.origin.set(ox, oz);
      this.revision = revision;
      this.base.fill(0);
      for (const tile of tiles)
        for (const f of tile.feet) {
          if (Math.abs(f.x - x) > 9 + f.w + f.d || Math.abs(f.z - z) > 9 + f.w + f.d) continue;
          this.stamp(this.base, f, 0.48);
        }
      this.moving = true;
    }
    if (this.moving) {
      this.pixels.set(this.base);
      this.texture.needsUpdate = true;
      this.moving = false;
    }
  }
  actor(x: number, z: number, yaw: number, walker: boolean) {
    if (Math.abs(x - this.origin.x - 8) > 9 || Math.abs(z - this.origin.y - 8) > 9) return;
    this.stamp(
      this.pixels,
      { x, z, c: Math.cos(yaw), s: Math.sin(yaw), w: walker ? 0.12 : 0.43, d: walker ? 0.12 : 0.9, sides: 0 },
      0.32,
    );
    this.texture.needsUpdate = true;
    this.moving = true;
  }
  private stamp(data: Uint8Array, f: Foot, blur: number) {
    const x = f.x - this.origin.x,
      z = f.z - this.origin.y,
      r = Math.hypot(f.w, f.d) + blur;
    const sector = (2 * Math.PI) / (f.sides || 1);
    for (let j = Math.max(0, Math.floor((z - r) / step)); j < Math.min(N, (z + r) / step); j++)
      for (let i = Math.max(0, Math.floor((x - r) / step)); i < Math.min(N, (x + r) / step); i++) {
        const dx = (i + 0.5) * step - x,
          dz = (j + 0.5) * step - z;
        const u = f.c * dx - f.s * dz,
          v = f.s * dx + f.c * dz;
        let dist = Math.max(Math.abs(u) - f.w, Math.abs(v) - f.d);
        if (f.sides) {
          const a = Math.atan2(u, v);
          dist =
            Math.hypot(u, v) * Math.cos(a - (Math.floor(a / sector) + 0.5) * sector) -
            f.w * Math.cos(sector / 2);
        }
        const t = Math.max(0, 1 - Math.max(0, dist) / blur);
        const k = j * N + i;
        data[k] = Math.max(data[k], 255 * t * t);
      }
  }
  dispose() {
    this.texture.dispose();
  }
}
