/**
 * A stable night sky can illuminate the entire city. Near fixtures still
 * need high-frequency highlights and directional light. Use a fixed light
 * count per tier and a shared, camera-relative irradiance texture for
 * long rows of lamps. No per-light draw calls or per-frame light sorting.
 */
import * as THREE from "three";
import { NightField } from "./nightField";
import type { DuskShutterMeta, Part2LightEmitter, Part2LightStratum } from "../game/objects/part2Loader";

const strata = ["street", "shop_interior", "bazaar_festive", "temple_deepam"] as const;
const MAX_NEAR = 6;
const MAX_HALOS = 2048;
function budget(size: number) {
  return size >= 4096 ? [3, 1, 1, 1] : size >= 2048 ? [2, 1, 1, 0] : [1, 1, 0, 0];
}

export interface NightLightsDebug {
  poolSize: number;
  activeLights: number;
  candidatesTotal: number;
  byStratum: Record<Part2LightStratum, number>;
  duskShutterProgress: number;
  timeOfDay: number;
  pools: number;
  halos: number;
  rebuilds: number;
  uploadMs: number;
}

export interface NightLightRig {
  readonly debug: NightLightsDebug;
  readonly field: NightField;
  setQualityTier(shadowMapSize: number): void;
  markDirty(): void;
  update(
    camera: THREE.Camera,
    hour: number,
    elevation: number,
    elapsed: number,
    enabled: boolean,
    ringCount: number,
    force?: boolean,
  ): void;
  dispose(): void;
}

function smoothstep01(edge0: number, edge1: number, x: number): number {
  const t = Math.max(0, Math.min(1, (x - edge0) / Math.max(1e-5, edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

/** Dusk shutter pull-down progress in [0, 1]: 0 in daytime, ramps 18:15..19:45. */
function duskShutterProgressAt(hours: number): number {
  const h = ((hours % 24) + 24) % 24;
  if (h >= 7.5 && h <= 18.2) return 0;
  if (h > 18.2) return smoothstep01(18.25, 19.75, h);
  if (h < 5.5) return 1;
  return 1 - smoothstep01(5.5, 7.5, h);
}

/** A single sprite batch with a subpixel core, bounded glow and real depth.
 * Bias the point toward its viewer only by a lamp cover's thickness. */
function makeHalos(field: NightField) {
  const position = new THREE.BufferAttribute(new Float32Array(MAX_HALOS * 3), 3);
  const tint = new THREE.BufferAttribute(new Float32Array(MAX_HALOS * 3), 3);
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", position);
  geometry.setAttribute("tint", tint);
  geometry.setDrawRange(0, 0);
  const material = new THREE.ShaderMaterial({
    depthWrite: false,
    depthTest: true,
    blending: THREE.AdditiveBlending,
    transparent: true,
    uniforms: { uNight: { value: field.phase }, uFocal: { value: 390 } },
    vertexShader: `
      uniform float uFocal;
      uniform vec4 uNight;
      attribute vec3 tint;
      varying vec3 vLamp;
      void main() {
        vec4 view = modelViewMatrix * vec4(position,1.);
        float depth = max(.1,-view.z);
        vLamp = tint * uNight.x * uNight.w * (1. - smoothstep(120.,238.,depth));
        view.xyz *= 1. - min(.4,.13/depth);
        gl_Position = projectionMatrix * view;
        gl_PointSize = clamp(1.15*uFocal/depth,2.,max(13.,uFocal*.053));
      }`,
    fragmentShader: `
      varying vec3 vLamp;
      void main() {
        vec2 q=2.*gl_PointCoord-1.;
        float r2=dot(q,q);
        float glow=(1.-smoothstep(.28,1.,r2))*(.16*exp(-5.*r2)+1.42*exp(-85.*r2));
        gl_FragColor=vec4(vLamp*glow,1.);
      }`,
  });
  const points = new THREE.Points(geometry, material);
  points.name = "Jaipur · fixture glints";
  points.frustumCulled = false;
  const viewport = new THREE.Vector4();
  points.onBeforeRender = (renderer, _scene, camera) => {
    material.uniforms.uFocal.value =
      0.5 * renderer.getCurrentViewport(viewport).w * camera.projectionMatrix.elements[5];
  };
  return { points, position, tint, geometry, material };
}

export function createNightLightRig(
  scene: THREE.Scene,
  proceduralBulbMaterial: THREE.Material,
  initialShadowMapSize: number,
  heightAt?: (x: number, z: number) => number,
): NightLightRig {
  const field = new NightField();
  const group = new THREE.Group();
  group.name = "Jaipur · near street lights";
  group.visible = false;
  scene.add(group);
  const halo = makeHalos(field);
  group.add(halo.points);
  const lamps: THREE.PointLight[] = [];
  for (let i = 0; i < MAX_NEAR; i++) {
    const lamp = new THREE.PointLight(0xffffff, 0, 16, 2);
    lamps.push(lamp);
    group.add(lamp);
  }

  const debug: NightLightsDebug = {
    poolSize: 0,
    activeLights: 0,
    candidatesTotal: 0,
    byStratum: { street: 0, shop_interior: 0, bazaar_festive: 0, temple_deepam: 0 },
    duskShutterProgress: 0,
    timeOfDay: 0,
    pools: 0,
    halos: 0,
    rebuilds: 0,
    uploadMs: 0,
  };
  const win = typeof window === "undefined" ? undefined : (window as unknown as Record<string, unknown>);
  if (win) win.__NIGHT_LIGHTS_DEBUG = debug;
  let quota = budget(initialShadowMapSize);
  let dirty = true,
    revision = -1,
    lastRing = -1;
  let lastScan = -1e9,
    lastSelect = -1e9,
    lastShutterCheckMs = -1e9;
  const candidates: Part2LightEmitter[] = [];
  const chosen: Part2LightEmitter[] = [];
  const active: (Part2LightEmitter | undefined)[] = [];
  const lastCamera = new THREE.Vector3(Infinity, 0, 0);
  const forward = new THREE.Vector3(0, 0, -1);
  const lastForward = new THREE.Vector3(0, 0, -1);
  const color = new THREE.Color();
  const shutterDummy = new THREE.Object3D();

  function setQualityTier(size: number) {
    quota = budget(size);
    debug.poolSize = quota.reduce((a, b) => a + b);
    for (let i = 0; i < lamps.length; i++) lamps[i].visible = i < debug.poolSize;
    dirty = true;
  }
  setQualityTier(initialShadowMapSize);

  function updateDuskShutters(timeOfDay: number, nowMs: number, force: boolean): void {
    const prog = duskShutterProgressAt(timeOfDay);
    debug.duskShutterProgress = Math.round(prog * 100) / 100;
    if (!force && nowMs - lastShutterCheckMs < 450) return;
    lastShutterCheckMs = nowMs;

    for (let ci = 0; ci < scene.children.length; ci++) {
      const grp = scene.children[ci];
      if (!grp.userData.chunk || !grp.name.endsWith("_r1")) continue;
      for (let mi = 0; mi < grp.children.length; mi++) {
        const child = grp.children[mi];
        const meta = child.userData.duskShutter as DuskShutterMeta | undefined;
        if (!meta || !(child instanceof THREE.InstancedMesh)) continue;
        if (Math.abs(meta.lastProgress - prog) < 0.015) continue;
        meta.lastProgress = prog;

        const recs = meta.records;
        for (let k = 0; k < meta.count; k++) {
          const off = k * 8;
          const px = recs[off];
          const py = recs[off + 1];
          const pz = recs[off + 2];
          const rotY = recs[off + 3];
          const sx = recs[off + 4];
          const sy = recs[off + 5];
          const sz = recs[off + 6];
          const seed = recs[off + 7];

          // ~15% stay open late, ~60% pull half-down, ~25% pull 3/4 down
          const targetDropM = seed < 0.15 ? 0 : seed < 0.75 ? 0.95 : 1.45;
          // Stagger each shop's pull-down slightly across dusk
          const localP = smoothstep01(seed * 0.35, 0.65 + seed * 0.35, prog);
          const dropM = targetDropM * localP;

          // Original slat box has h=0.14 centered at local y=2.16 (top at 2.23).
          // Scaling Y by scaleMult shifts center down so top stays pinned at 2.23.
          const newH = 0.14 + dropM;
          const scaleMult = newH / 0.14;
          const yShift = 2.23 - newH * 0.5 - 2.16 * scaleMult;

          shutterDummy.position.set(px, py + yShift * sy, pz);
          shutterDummy.rotation.set(0, rotY, 0);
          shutterDummy.scale.set(sx, sy * scaleMult, sz);
          shutterDummy.updateMatrix();
          child.setMatrixAt(k, shutterDummy.matrix);
        }
        child.instanceMatrix.needsUpdate = true;
      }
    }
  }

  function append(e: Part2LightEmitter) {
    if (Math.abs(e.x - field.origin.x - 256) > 272 || Math.abs(e.z - field.origin.z - 256) > 272) return;
    candidates.push(e);
    field.stamp(e);
    // Shop and festive emitters are averages of several fixtures. Drawing
    // a glint there would put a floating light in front of the actual sign.
    if (debug.halos >= MAX_HALOS || e.stratum !== "street") return;
    const i = debug.halos++;
    color.setHex(e.colorHex);
    halo.position.setXYZ(i, e.x, e.y, e.z);
    halo.tint.setXYZ(i, color.r, color.g, color.b);
  }

  function rebuild(p: THREE.Vector3) {
    const start = performance.now();
    field.begin(p, heightAt?.(p.x, p.z));
    debug.halos = 0;
    candidates.length = 0;
    for (let i = 0; i < scene.children.length; i++) {
      const g = scene.children[i];
      if (!g.userData.chunk || !g.name.endsWith("_r1") || !g.visible) continue;
      const emitters = g.userData.part2Lights as Part2LightEmitter[] | undefined;
      if (emitters) for (let j = 0; j < emitters.length; j++) append(emitters[j]);
      // Procedural mode is still supported for unmigrated chunks.
      for (let j = 0; j < g.children.length; j++) {
        const child = g.children[j];
        if (!(child instanceof THREE.InstancedMesh) || child.material !== proceduralBulbMaterial) continue;
        const m = child.instanceMatrix.array;
        for (let k = 0; k < child.count * 16; k += 16)
          append({
            x: m[k + 12],
            y: m[k + 13] + 6,
            z: m[k + 14],
            colorHex: 0xffb96c,
            intensity: 40,
            distance: 32,
            decay: 2,
            stratum: "street",
            seed: 0,
            isSodium: true,
            isFlickerSign: false,
          });
      }
    }
    halo.geometry.setDrawRange(0, debug.halos);
    if (debug.halos) {
      halo.position.needsUpdate = true;
      halo.tint.needsUpdate = true;
    }
    halo.points.visible = debug.halos > 0;
    field.commit();
    debug.pools = field.count;
    debug.candidatesTotal = candidates.length;
    debug.rebuilds++;
    debug.uploadMs = performance.now() - start;
  }

  // At most six linear scans of a cached local list. Hysteresis keeps a
  // stationary light from hopping at the bisector between two lamp posts, while
  // camera-forward weighting avoids spending tight tier slots behind the viewer.
  function choose(p: THREE.Vector3, fwd: THREE.Vector3, stratum?: Part2LightStratum) {
    let best: Part2LightEmitter | undefined;
    let bestScore = 48 * 48 * 1.6;
    for (let i = 0; i < candidates.length; i++) {
      const e = candidates[i];
      if (stratum && stratum !== e.stratum) continue;
      const dx = e.x - p.x;
      const dy = e.y - p.y;
      const dz = e.z - p.z;
      const d2 = dx * dx + dy * dy + dz * dz;
      if (d2 > 48 * 48 || chosen.includes(e)) continue;
      const dist = Math.max(0.5, Math.sqrt(d2));
      const dot = (dx * fwd.x + dy * fwd.y + dz * fwd.z) / dist;
      const viewBias = dot >= 0 ? 1 - 0.25 * dot : 1 + 0.55 * -dot;
      const score = d2 * viewBias * (active.includes(e) ? 0.79 : 1);
      if (score < bestScore) {
        best = e;
        bestScore = score;
      }
    }
    if (!best) return false;
    chosen.push(best);
    debug.byStratum[best.stratum]++;
    return true;
  }
  function select(camera: THREE.Camera) {
    const p = camera.position;
    camera.getWorldDirection(forward);
    chosen.length = 0;
    for (let k = 0; k < strata.length; k++) {
      debug.byStratum[strata[k]] = 0;
      for (let n = 0; n < quota[k]; n++) if (!choose(p, forward, strata[k])) break;
    }
    while (chosen.length < debug.poolSize && choose(p, forward)) {
      /* spill unused quota */
    }
    active.length = 0;
    for (let i = 0; i < debug.poolSize; i++) {
      const lamp = lamps[i],
        e = chosen[i];
      active.push(e);
      if (!e) {
        lamp.intensity = 0;
        continue;
      }
      lamp.position.set(e.x, e.y, e.z);
      lamp.color.setHex(e.colorHex);
      lamp.distance = Math.min(e.stratum === "street" ? 18 : 9.5, e.distance * 0.6);
    }
    debug.activeLights = chosen.length;
    lastCamera.copy(p);
    lastForward.copy(forward);
  }

  return {
    field,
    debug,
    setQualityTier,
    markDirty() {
      dirty = true;
    },
    update(camera, hour, elevation, elapsed, enabled, ringCount, force = false) {
      const now = performance.now();
      debug.timeOfDay = hour;
      updateDuskShutters(hour, now, force);
      const power = field.setTime(hour, elevation, enabled);
      if (power < 0.001) {
        if (group.visible) {
          group.visible = false;
          dirty = true;
          debug.activeLights = debug.pools = debug.halos = debug.candidatesTotal = 0;
          for (const stratum of strata) debug.byStratum[stratum] = 0;
        }
        return;
      }
      const p = camera.position;
      const refresh =
        !group.visible || dirty || revision !== field.version || ringCount !== lastRing || field.moved(p);
      const repaint = refresh && (!group.visible || force || now - lastScan >= 220);
      group.visible = true;
      if (repaint) {
        rebuild(p);
        revision = field.version;
        lastRing = ringCount;
        lastScan = now;
        dirty = false;
      }
      camera.getWorldDirection(forward);
      const turned = forward.dot(lastForward) < 0.90;
      if (repaint || ((p.distanceToSquared(lastCamera) > 16 || turned) && now - lastSelect >= 160)) {
        select(camera);
        lastSelect = now;
      }
      for (let i = 0; i < active.length; i++) {
        const e = active[i];
        if (!e) continue;
        const lamp = lamps[i];
        const fade = 1 - THREE.MathUtils.smoothstep(lamp.position.distanceToSquared(p), 25 ** 2, 48 ** 2);
        const factor =
          e.stratum === "street"
            ? 0.23
            : e.stratum === "shop_interior"
              ? 0.09 * field.phase.y
              : e.stratum === "temple_deepam"
                ? 0.048 * (1 + 0.046 * Math.sin(elapsed * 4 + e.seed * 55))
                : 0.065;
        lamp.intensity = Math.min(18, e.intensity * factor) * fade * power;
      }
    },
    dispose() {
      if (win?.__NIGHT_LIGHTS_DEBUG === debug) delete win.__NIGHT_LIGHTS_DEBUG;
      for (const lamp of lamps) lamp.dispose();
      halo.geometry.dispose();
      halo.material.dispose();
      field.dispose();
      scene.remove(group);
    },
  };
}
