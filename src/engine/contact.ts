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

const step = 1 / 16;
export const contactGLSL = `
uniform highp sampler2D uFeet;
uniform vec2 uFootOrigin;
uniform highp sampler2D uDistrictFeet;
uniform vec2 uDistrictOrigin;
uniform float uFootSpan;
// Probe the facing side of the lane, past the current wall's own
// contact strip. The 256 m receiver fades before the edge of the cache.
float laneShade(vec2 xz, vec3 outward, float height) {
  vec2 uv=(xz+outward.xz*2.1-uDistrictOrigin)/256.;
  vec2 edge=abs(uv-.5);
  float weight=(1.-smoothstep(.39,.48,max(edge.x,edge.y)))*
    (1.-smoothstep(.18,.7,abs(outward.y)))*(1.-smoothstep(.35,5.4,height));
  return 1.-.34*weight*texture2D(uDistrictFeet,uv).r;
}
float groundContact(vec2 xz){
  vec2 uv=(xz-uFootOrigin)/uFootSpan;
  float edge=max(abs(uv.x-.5),abs(uv.y-.5));
  float local = texture2D(uFeet,uv).r;
  vec2 farUV = (xz-uDistrictOrigin)/256.;
  vec2 border = abs(farUV-.5);
  float district = texture2D(uDistrictFeet,farUV).r*(1.-smoothstep(.42,.49,max(border.x,border.y)));
  return 1.-.64*mix(district,local,1.-smoothstep(.39,.49,edge));
}`;

// A local distance falloff on the actual receiving surface. Cached static
// mask and moving contacts share one R8 texture on all quality tiers.
export class Contact {
  // Half-metre texels cover an entire block. Rebuild only on tile
  // changes, an eight metre camera step, or a significant solar angle change,
  // independently of moving feet.
  private district = new Uint8Array(512 * 512);
  private districtMap = new T.DataTexture(this.district, 512, 512, T.RedFormat);
  private corner = new T.Vector2();
  private base: Uint8Array;
  private pixels: Uint8Array;
  private texture: T.DataTexture;
  private half: number;
  private light = new T.Vector2();
  private opacity = 0;
  private lastDistrictLightX = 0;
  private lastDistrictLightZ = 0;
  private lastDistrictOpacity = -1;
  private origin = new T.Vector2();
  private revision = -1;
  private moving = false;
  private readonly N: number;
  constructor(N = 256) {
    this.districtMap.magFilter = this.districtMap.minFilter = T.LinearFilter;
    this.N = N;
    this.half = (N * step) / 2;
    this.base = new Uint8Array(N * N);
    const pixels = new Uint8Array(N * N);
    this.pixels = pixels;
    this.texture = new T.DataTexture(pixels, N, N, T.RedFormat);
    this.texture.magFilter = this.texture.minFilter = T.LinearFilter;
  }
  bind(u: Record<string, T.IUniform>) {
    u.uDistrictFeet = { value: this.districtMap };
    u.uDistrictOrigin = { value: this.corner };
    u.uFootSpan = { value: 2 * this.half };
    u.uFeet = { value: this.texture };
    u.uFootOrigin = { value: this.origin };
  }
  begin(x: number, z: number, revision: number, tiles: Iterable<{ feet: Foot[] }>) {
    const ox = Math.round(x) - this.half,
      oz = Math.round(z) - this.half;
    const cx = Math.round(x / 8) * 8 - 128,
      cz = Math.round(z / 8) * 8 - 128;
    const lightChanged =
      this.lastDistrictOpacity >= 0 &&
      (Math.abs(this.opacity - this.lastDistrictOpacity) > 0.06 ||
        (this.opacity > 0.03 &&
          (Math.abs(this.light.x - this.lastDistrictLightX) > 0.1 ||
            Math.abs(this.light.y - this.lastDistrictLightZ) > 0.1)));
    const refresh =
      cx !== this.corner.x || cz !== this.corner.y || revision !== this.revision || lightChanged;
    const localDirty = this.origin.x !== ox || this.origin.y !== oz || revision !== this.revision;
    if (localDirty || refresh) {
      if (refresh) {
        this.corner.set(cx, cz);
        this.district.fill(0);
        this.districtMap.needsUpdate = true;
        this.lastDistrictLightX = this.light.x;
        this.lastDistrictLightZ = this.light.y;
        this.lastDistrictOpacity = this.opacity;
      }
      if (localDirty) {
        this.origin.set(ox, oz);
        this.base.fill(0);
        this.moving = true;
      }
      this.revision = revision;
      for (const tile of tiles)
        for (const f of tile.feet) {
          if (refresh && Math.abs(f.x - x) < 134 + f.w + f.d && Math.abs(f.z - z) < 134 + f.w + f.d) {
            this.stampDistrict(f);
          }
          if (
            localDirty &&
            Math.abs(f.x - x) <= this.half + 1 + f.w + f.d &&
            Math.abs(f.z - z) <= this.half + 1 + f.w + f.d
          ) {
            this.stamp(this.base, f, 0.48);
          }
        }
    }
    if (this.moving) {
      this.pixels.set(this.base);
      this.texture.needsUpdate = true;
      this.moving = false;
    }
  }
  private stampDistrict(f: Foot) {
    // Tight isotropic base seam so sun-facing walls avoid dark rings.
    const maxDim = Math.max(f.w, f.d);
    const tightBlur = maxDim < 0.6 ? 0.52 : 0.62;
    this.stamp(this.district, f, tightBlur, this.corner, 0.5, 512, 1);

    // Directional sun-away grounding skirt (active in day/golden, vanishes cleanly at night).
    if (this.opacity <= 0.03) return;
    const mag = Math.hypot(this.light.x, this.light.y);
    if (mag < 0.05) return;
    const ux = this.light.x / mag,
      uz = this.light.y / mag;
    const maxReach = maxDim < 0.6 ? 2.5 : Math.min(5.2, 1.85 + 0.45 * maxDim);
    const reach = Math.min(maxReach, mag * (maxDim < 0.6 ? 1.65 : 2.1));
    const strength = (maxDim < 0.6 ? 0.72 : 0.88) * this.opacity;
    const skirtBlur = maxDim < 0.6 ? 0.62 : 0.88;
    // Three stepped projections keep continuous contact from the wall base outward.
    const steps: [number, number][] = [
      [0.34, 1.0],
      [0.68, 0.86],
      [1.0, 0.66],
    ];
    for (const [frac, w] of steps) {
      const shifted: Foot = {
        x: f.x + ux * reach * frac,
        z: f.z + uz * reach * frac,
        c: f.c,
        s: f.s,
        w: f.w,
        d: f.d,
        sides: f.sides,
      };
      this.stamp(this.district, shifted, skirtBlur, this.corner, 0.5, 512, strength * w);
    }
  }
  // Project simplified silhouettes onto the same receiving surface as
  // the slab contacts. The sun vector points toward the light source.
  setLight(sun: T.Vector3, night: number, overcast: number) {
    this.light.set(-sun.x, -sun.z).multiplyScalar(1 / Math.max(0.26, sun.y));
    this.opacity = 0.83 * (1 - night) * (1 - 0.82 * overcast);
  }
  private segment(x: number, z: number, endX: number, endZ: number, radius: number, fade: number) {
    const dx = endX - x,
      dz = endZ - z;
    const count = Math.max(1, Math.ceil(Math.hypot(dx, dz) / Math.max(0.07, radius)));
    const r = (radius + fade) / step;
    const N = this.N;
    for (let k = 0; k <= count; k++) {
      const cx = (x - this.origin.x + (dx * k) / count) / step - 0.5;
      const cz = (z - this.origin.y + (dz * k) / count) / step - 0.5;
      for (let j = Math.max(0, Math.ceil(cz - r)); j <= Math.min(N - 1, cz + r); j++)
        for (let i = Math.max(0, Math.ceil(cx - r)); i <= Math.min(N - 1, cx + r); i++) {
          const distance = Math.sqrt((i - cx) ** 2 + (j - cz) ** 2) * step;
          const coverage = Math.min(1, Math.max(0, 1 - (distance - radius) / fade));
          const index = j * N + i;
          this.pixels[index] = Math.max(this.pixels[index], 255 * this.opacity * coverage);
        }
    }
  }
  actor(x: number, z: number, yaw: number, walker: boolean, travel = 0, size = 1) {
    const m = this.half;
    if (Math.abs(x - this.origin.x - m) > m + 1 || Math.abs(z - this.origin.y - m) > m + 1) return;
    if (this.opacity > 0.03) {
      const dx = this.light.x * size,
        dz = this.light.y * size;
      if (walker) {
        const c = Math.cos(yaw),
          s = Math.sin(yaw);
        const swing = 0.68 * Math.sin(0.4 * Math.sin(travel * 4.3));
        for (const side of [-1, 1]) {
          const footX = x + side * (0.096 * c - swing * s),
            footZ = z - side * (0.096 * s + swing * c);
          this.segment(
            footX,
            footZ,
            x + 0.77 * dx + side * 0.09 * c,
            z + 0.77 * dz - side * 0.09 * s,
            0.073,
            0.1,
          );
          this.segment(
            x + 1.38 * dx + side * 0.19 * c,
            z + 1.38 * dz - side * 0.19 * s,
            x + 0.9 * dx + side * (0.21 * c + swing * s),
            z + 0.9 * dz + side * (swing * c - 0.21 * s),
            0.056,
            0.16,
          );
        }
        this.segment(x + 0.66 * dx, z + 0.66 * dz, x + 1.38 * dx, z + 1.38 * dz, 0.17, 0.14);
        this.segment(x + 1.51 * dx, z + 1.51 * dz, x + 1.7 * dx, z + 1.7 * dz, 0.105, 0.16);
      } else {
        for (const a of [-0.65, 0, 0.65]) {
          const u = x + a * Math.sin(yaw),
            v = z + a * Math.cos(yaw);
          this.segment(u, v, u + 1.46 * dx, v + 1.46 * dz, 0.42, 0.24);
        }
      }
    }
    this.stamp(
      this.pixels,
      { x, z, c: Math.cos(yaw), s: Math.sin(yaw), w: walker ? 0.12 : 0.43, d: walker ? 0.12 : 0.9, sides: 0 },
      0.32,
    );
    this.texture.needsUpdate = true;
    this.moving = true;
  }
  private stamp(
    data: Uint8Array,
    f: Foot,
    blur: number,
    origin = this.origin,
    step = 1 / 16,
    N = this.N,
    weight = 1,
  ) {
    const x = f.x - origin.x,
      z = f.z - origin.y,
      r = Math.hypot(f.w, f.d) + blur;
    const sector = (2 * Math.PI) / (f.sides || 1);
    const scale = 255 * weight;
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
        data[k] = Math.max(data[k], scale * t * t);
      }
  }
  dispose() {
    this.districtMap.dispose();
    this.texture.dispose();
  }
}
