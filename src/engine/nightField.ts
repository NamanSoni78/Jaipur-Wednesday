import * as THREE from "three";
import type { Part2LightEmitter } from "@/game/objects/part2Loader";

const EDGE = 512;
const HALF = EDGE / 2;
const SNAP = 32;

/** A metre per texel, linear RGB irradiance and dominant contributor's
 * world height (1 m relative to origin.y). Ground and road faces sample
 * this same map. Keep it fixed between cell crossings. Dusk is a uniform,
 * so changing the clock never entails repainting an entire district. */
export class NightField {
  readonly pixels = new Uint8Array(4 * EDGE * EDGE);
  readonly map = new THREE.DataTexture(this.pixels, EDGE, EDGE, THREE.RGBAFormat);
  readonly origin = new THREE.Vector3();
  readonly phase = new THREE.Vector4(0, 1, 1, 1);
  private readonly peak = new Float32Array(EDGE * EDGE);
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
    this.peak.fill(0);
    this.count = 0;
  }

  stamp(e: Part2LightEmitter) {
    const x = e.x - this.origin.x,
      z = e.z - this.origin.z;
    const height = Math.round(e.y - this.origin.y);
    if (height <= 0 || height > 255) return;
    const street = e.stratum === "street";
    const shop = e.stratum === "shop_interior";
    const radius = street ? Math.min(e.distance * 0.43, 18.5) : shop ? 6.0 : 4.2;
    if (x < -radius || z < -radius || x > EDGE + radius || z > EDGE + radius) return;
    this.count++;
    const light = this.tint.setHex(e.colorHex);
    const scale = (street ? 0.86 : shop ? 0.41 : 0.33) * 255 * Math.min(1, e.intensity / (street ? 48 : 26));
    const ax = e.armX ?? 0, az = e.armZ ?? 0;
    const arm = Math.hypot(ax, az);
    const invR2 = 1 / (radius * radius);
    const invH2 = (street ? 7.6 : 5.9) * invR2;
    const from = Math.max(0, Math.floor(x - radius));
    const to = Math.min(EDGE, Math.ceil(x + radius));
    const rowEnd = Math.min(EDGE, Math.ceil(z + radius));
    const data = this.pixels;
    const peak = this.peak;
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
          const dx = col + 0.5 - x, dz = row + 0.5 - z;
          const back = arm > 0.1 && dx * ax + dz * az < -arm * arm;
          const blocked = back && Math.abs(dx * az - dz * ax) < 0.45 * arm;
          beam = blocked ? 0.18 : 0.65 + 1.65 * Math.max(0, 1 - d2 / 16);
        }
        const energy = (scale * edge * edge * beam) / (1 + d2 * invH2);
        const pIdx = row * EDGE + col;
        const i = pIdx * 4;
        // Soft shoulder above 135/255 prevents dense plaza clusters from blowing out
        // into flat yellow puddles while preserving single-lamp crispness and 255 cap.
        const addR = energy * light.r;
        const addG = energy * light.g;
        const addB = energy * light.b;
        const damp = data[i] > 135 ? 1 - 0.58 * ((data[i] - 135) / 120) : 1;
        data[i] = Math.min(255, data[i] + addR * damp + 0.5);
        data[i + 1] = Math.min(255, data[i + 1] + addG * damp + 0.5);
        data[i + 2] = Math.min(255, data[i + 2] + addB * damp + 0.5);
        if (energy > 1 && energy > peak[pIdx]) {
          peak[pIdx] = energy;
          data[i + 3] = height;
        }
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

// Surface-aware bounded lamp attenuation: anchors pools to the receiving ground
// below the fixture, cuts off roof/awning glow above or right at bulb height,
// and prevents elevated viaduct/hillside fixtures from bleeding onto lower decks.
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
  if(pool.a < .004) return vec3(0.);
  float dy = local.y - pool.a * 255.;
  float above = 1. - smoothstep(-.35, 1.35, dy);
  float below = smoothstep(-10.5, -5.8, dy);
  float roofDamp = mix(1., .26, smoothstep(-2.8, -.4, dy) * smoothstep(.65, .92, n.y));
  return pool.rgb * power * fade * above * below * roofDamp * (.14 + .96 * max(n.y, 0.));
}`;
