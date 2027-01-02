import * as THREE from "three";
import type { Part2LightEmitter } from "@/game/objects/part2Loader";

const EDGE = 512;
const HALF = EDGE / 2;
const SNAP = 32;

/** A metre per texel, linear RGB irradiance and highest contributor's
 * world height (1 m relative to origin.y). Ground and road faces sample
 * this same map. Keep it fixed between cell crossings. Dusk is a uniform,
 * so changing the clock never entails repainting an entire district. */
export class NightField {
  readonly pixels = new Uint8Array(4 * EDGE * EDGE);
  readonly map = new THREE.DataTexture(this.pixels, EDGE, EDGE, THREE.RGBAFormat);
  readonly origin = new THREE.Vector3();
  readonly phase = new THREE.Vector4(0, 1, 1, 1);
  private focusY = 0;
  private readonly tint = new THREE.Color();
  version = 0;
  count = 0;

  constructor() {
    this.map.name = "Jaipur · lamp pools";
    this.map.minFilter = this.map.magFilter = THREE.LinearFilter;
    this.map.needsUpdate = true;
  }

  bind(uniforms: Record<string, THREE.IUniform>) {
    uniforms.uLightField = { value: this.map };
    uniforms.uLightCorner = { value: this.origin };
    uniforms.uNight = { value: this.phase };
  }

  setTime(hour: number, sunElevation: number, enabled: boolean) {
    const h = hour < 12 ? hour + 24 : hour;
    const dusk = 1 - THREE.MathUtils.smoothstep(sunElevation, -4, 5);
    const shops = 1 - 0.85 * THREE.MathUtils.smoothstep(h, 21.1, 24.1);
    const homes =
      1 - 0.7 * THREE.MathUtils.smoothstep(h, 22.4, 25.8) + 0.19 * THREE.MathUtils.smoothstep(h, 28.5, 30);
    // Opening counts can fall at closing time without toggling whole floors.
    this.phase.set(dusk, shops, homes, Number(enabled));
    return dusk * this.phase.w;
  }

  moved(p: THREE.Vector3) {
    return (
      Math.abs(p.x - this.origin.x - HALF) >= SNAP ||
      Math.abs(p.z - this.origin.z - HALF) >= SNAP ||
      Math.abs(p.y - this.focusY) > 64
    );
  }

  begin(p: THREE.Vector3, groundY = p.y) {
    this.focusY = p.y;
    this.origin.set(
      Math.round(p.x / SNAP) * SNAP - HALF,
      Math.floor(groundY) - 128,
      Math.round(p.z / SNAP) * SNAP - HALF,
    );
    this.pixels.fill(0);
    this.count = 0;
  }

  stamp(e: Part2LightEmitter) {
    const x = e.x - this.origin.x,
      z = e.z - this.origin.z;
    const height = Math.round(e.y - this.origin.y);
    if (height <= 0 || height > 255) return;
    const street = e.stratum === "street";
    const shop = e.stratum === "shop_interior";
    const radius = street ? Math.min(e.distance * 0.44, 19) : shop ? 6.1 : 4.25;
    if (x < -radius || z < -radius || x > EDGE + radius || z > EDGE + radius) return;
    this.count++;
    const light = this.tint.setHex(e.colorHex);
    const scale = (street ? 0.84 : shop ? 0.41 : 0.33) * 255 * Math.min(1, e.intensity / (street ? 48 : 26));
    const ax = e.armX ?? 0, az = e.armZ ?? 0;
    const arm = Math.hypot(ax, az);
    const invR2 = 1 / (radius * radius);
    const invH2 = (street ? 7.8 : 5.8) * invR2;
    const from = Math.max(0, Math.floor(x - radius));
    const to = Math.min(EDGE, Math.ceil(x + radius));
    const rowEnd = Math.min(EDGE, Math.ceil(z + radius));
    const data = this.pixels;
    for (let row = Math.max(0, Math.floor(z - radius)); row < rowEnd; row++) {
      const dz2 = (row + 0.5 - z) ** 2;
      for (let col = from; col < to; col++) {
        const d2 = (col + 0.5 - x) ** 2 + dz2;
        const edge = 1 - d2 * invR2;
        if (edge <= 0) continue;
        // Smooth finite support times inverse-square falloff above grade.
        // Concentrate the downlight under the head. The post interrupts
        // the cone on the side opposite the arm, even outside point-light range.
        let beam = 1;
        if (street) {
          const dx = col + .5 - x, dz = row + .5 - z;
          const back = arm > .1 && dx * ax + dz * az < -arm * arm;
          const blocked = back && Math.abs(dx * az - dz * ax) < .45 * arm;
          beam = blocked ? .18 : .69 + 1.7 * Math.max(0, 1 - d2 / 18);
        }
        const energy = (scale * edge * edge * beam) / (1 + d2 * invH2);
        const i = (row * EDGE + col) * 4;
        data[i] = Math.min(255, data[i] + energy * light.r + 0.5);
        data[i + 1] = Math.min(255, data[i + 1] + energy * light.g + 0.5);
        data[i + 2] = Math.min(255, data[i + 2] + energy * light.b + 0.5);
        if (energy > 1 && height > data[i + 3]) data[i + 3] = height;
      }
    }
  }

  commit() {
    this.map.needsUpdate = true;
  }

  dispose() {
    this.map.dispose();
  }
}

// The lower wall response is deliberately weak. The near point lights
// supply the directional BRDF, shadow-facing fill and moving highlights.
export const lightFieldGLSL = `
uniform vec3 uLightCorner;
uniform vec4 uNight;
uniform highp sampler2D uLightField;
vec3 poolAt(vec3 world, vec3 n) {
  float power = uNight.x * uNight.w;
  if(power < .001) return vec3(0.);
  vec3 local = world - uLightCorner;
  vec2 uv = local.xz * (1./${EDGE}.);
  vec2 border = abs(uv-.5);
  float fade = 1. - smoothstep(.38,.48,max(border.x,border.y));
  if(fade <= .0) return vec3(0.);
  vec4 pool = texture(uLightField, uv);
  float high = 1.-smoothstep(-.5, 3.5, local.y-pool.a*255.);
  return pool.rgb * power * fade * high * (.18 + .98*max(n.y,0.));
}`;
