/**
 * nightLights.ts — Stratified Night-City Light Pool & Dusk Controller (Part 2 W34).
 *
 * Replaces v0.15's flat 32-light procedural-only pool with a 4-stratum
 * adaptive pool that lights ALL merged Part-2 zones (0..30) + any remaining
 * procedural chunks:
 *   1. street         (45%): 2200K sodium & 2700K heritage pools on pink walls
 *   2. shop_interior  (30%): 5500-6500K cool tube spill + 3000K warm shop bays
 *                            (spatially clustered per 7 m cell — 1 local pool/bay)
 *   3. bazaar_festive (15%): walled-city bazaar strings, lanterns, neon bounce
 *   4. temple_deepam  (10%): temple diyas, aarti poles, chai tapri flame glow
 *
 * Unused stratum quota automatically spills over to populated strata so every
 * district (from dense Johari Bazaar to quiet Civil Lines) uses the full budget.
 *
 * Also drives the 20-minute dusk transition (17:45-19:30):
 *   - HPS sodium warm-up curve (#ff4c14 -> #ff8424 -> warm amber)
 *   - Staggered signboard/tube ballast flicker
 *   - Organic temple deepam flame breath
 *   - Open shop shutters (market.shop.shutter.open.a) pulling half-down at dusk
 */

import * as THREE from "three";
import type {
  DuskShutterMeta,
  Part2LightEmitter,
  Part2LightStratum,
} from "../game/objects/part2Loader";

const MAX_POOL_SIZE = 48;
const MAX_RANGE_M = 128;
const MAX_RANGE_SQ = MAX_RANGE_M * MAX_RANGE_M;
const FADE_START_M = 96;
const PROCEDURAL_BULB_Y_OFFSET = 6.0;
const RESCAN_MOVE_SQ = 100; // 10 m camera move triggers re-selection
const RESCAN_MIN_INTERVAL_MS = 350;

const SODIUM_COLD = new THREE.Color(0xff4c14);
const SODIUM_WARM = new THREE.Color(0xff8424);

interface TierBudget {
  total: number;
  quotas: Record<Part2LightStratum, number>;
}

function budgetForShadowTier(shadowMapSize: number): TierBudget {
  if (shadowMapSize <= 1024) {
    return {
      total: 24,
      quotas: { street: 11, shop_interior: 7, bazaar_festive: 4, temple_deepam: 2 },
    };
  }
  if (shadowMapSize >= 4096) {
    return {
      total: 48,
      quotas: { street: 22, shop_interior: 14, bazaar_festive: 7, temple_deepam: 5 },
    };
  }
  return {
    total: 40,
    quotas: { street: 18, shop_interior: 12, bazaar_festive: 6, temple_deepam: 4 },
  };
}

interface Candidate {
  x: number;
  y: number;
  z: number;
  colorHex: number;
  intensity: number;
  distance: number;
  decay: number;
  stratum: Part2LightStratum;
  seed: number;
  isSodium: boolean;
  isFlickerSign: boolean;
  d2: number;
  score: number;
}

interface AssignedSlot {
  active: boolean;
  baseColor: THREE.Color;
  baseIntensity: number;
  distFade: number;
  stratum: Part2LightStratum;
  seed: number;
  isSodium: boolean;
  isFlickerSign: boolean;
}

export interface NightLightsDebug {
  poolSize: number;
  activeLights: number;
  candidatesTotal: number;
  byStratum: Record<Part2LightStratum, number>;
  duskShutterProgress: number;
  timeOfDay: number;
}

export interface NightLightRig {
  readonly debug: NightLightsDebug;
  setQualityTier(shadowMapSize: number): void;
  markDirty(): void;
  update(
    camera: THREE.Camera,
    timeOfDay: number,
    nightFactor: number,
    elapsedS: number,
    lightsLayerEnabled: boolean,
    r1Count: number,
    forceRescan?: boolean,
  ): void;
  dispose(): void;
}

function smoothstep01(edge0: number, edge1: number, x: number): number {
  const t = Math.max(0, Math.min(1, (x - edge0) / Math.max(1e-5, edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

/**
 * Compute real-time PointLight intensity multiplier + color shift for dusk/night.
 */
function evalSlotModulation(
  slot: AssignedSlot,
  hours: number,
  nightFactor: number,
  elapsedS: number,
  outColor: THREE.Color,
): number {
  outColor.copy(slot.baseColor);
  const h = ((hours % 24) + 24) % 24;
  // Normalize evening/night hours (00:00..05:30 -> 24..29.5)
  const isDawn = h >= 5.2 && h <= 7.8;
  if (isDawn) {
    const tOff = 5.5 + slot.seed * 1.1;
    const f = 1 - smoothstep01(tOff - 0.15, tOff + 0.35, h);
    return f * nightFactor;
  }
  const hn = h < 5.2 ? h + 24 : h;

  if (slot.isSodium) {
    // HPS 2200K sodium warm-up curve: staggered 18:02..18:34, ~16m warm-up
    const tOn = 18.04 + slot.seed * 0.52;
    if (hn < tOn) return 0;
    const warmP = smoothstep01(tOn, tOn + 0.28, hn);
    if (warmP < 0.55) {
      outColor.copy(SODIUM_COLD).lerp(SODIUM_WARM, warmP / 0.55);
    } else {
      outColor.copy(SODIUM_WARM).lerp(slot.baseColor, (warmP - 0.55) / 0.45);
    }
    return 0.16 + 0.84 * warmP;
  }

  if (slot.isFlickerSign) {
    // Signboards & shop fluorescent tubes flickering on one by one (17:48..18:52)
    const tOn = 17.80 + slot.seed * 1.02;
    if (hn < tOn) return 0;
    const age = hn - tOn;
    if (age < 0.14) {
      const phase = elapsedS * (7.5 + slot.seed * 5.0) + slot.seed * 37.0;
      const pulse = Math.sin(phase) * Math.sin(phase * 2.3 + 1.1);
      const steady = smoothstep01(0, 0.14, age);
      const strike = pulse > -0.15 ? 0.92 : 0.2;
      return steady * 0.65 + strike * (1 - steady * 0.55);
    }
    return 1.0;
  }

  if (slot.stratum === "temple_deepam") {
    const tOn = 17.60 + slot.seed * 0.45;
    if (hn < tOn) return 0;
    const ramp = smoothstep01(tOn, tOn + 0.25, hn);
    const flame =
      0.89 +
      0.065 * Math.sin(elapsedS * (4.1 + slot.seed * 2.3) + slot.seed * 17.0) +
      0.045 * Math.sin(elapsedS * (8.7 + slot.seed * 3.1) + slot.seed * 31.0);
    return ramp * flame;
  }

  if (slot.stratum === "bazaar_festive") {
    const tOn = 17.92 + slot.seed * 0.72;
    if (hn < tOn) return 0;
    const ramp = smoothstep01(tOn, tOn + 0.20, hn);
    const shimmer = 0.96 + 0.04 * Math.sin(elapsedS * (2.5 + slot.seed * 2.0) + slot.seed * 23.0);
    return ramp * shimmer;
  }

  // Warm shop interiors & LED streetlights
  const tOn = slot.stratum === "shop_interior" ? 17.55 + slot.seed * 0.75 : 18.08 + slot.seed * 0.45;
  if (hn < tOn) return 0;
  return smoothstep01(tOn, tOn + 0.22, hn);
}

/** Dusk shutter pull-down progress in [0, 1]: 0 in daytime, ramps 18:15..19:45. */
function duskShutterProgressAt(hours: number): number {
  const h = ((hours % 24) + 24) % 24;
  if (h >= 7.5 && h <= 18.2) return 0;
  if (h > 18.2) return smoothstep01(18.25, 19.75, h);
  if (h < 5.5) return 1;
  return 1 - smoothstep01(5.5, 7.5, h);
}

export function createNightLightRig(
  scene: THREE.Scene,
  proceduralBulbMaterial: THREE.Material,
  initialShadowMapSize: number,
): NightLightRig {
  const group = new THREE.Group();
  group.name = "w34NightLightRig";
  scene.add(group);

  // Separate child group for additive volumetric cones & halos so GTAOPass
  // skips them during its depth/normal pass (prevents faint dark AO quad boxes).
  const atmoGroup = new THREE.Group();
  atmoGroup.name = "w34NightAtmosphereFX";
  group.add(atmoGroup);

  // W34: Volumetric sodium light cone geometry & Fresnel soft-fade shader (zero hard edges)
  const coneGeo = new THREE.CylinderGeometry(0.18, 3.1, 6.4, 16, 1, true);
  coneGeo.translate(0, -3.2, 0);

  // Shared radial-Gaussian glow sprite texture for humid Rajasthan night-air lamp halos
  const haloCanvas = document.createElement("canvas");
  haloCanvas.width = 128;
  haloCanvas.height = 128;
  const hCtx = haloCanvas.getContext("2d");
  if (hCtx) {
    const grad = hCtx.createRadialGradient(64, 64, 0, 64, 64, 64);
    grad.addColorStop(0.0, "rgba(255, 255, 255, 0.95)");
    grad.addColorStop(0.18, "rgba(255, 245, 225, 0.52)");
    grad.addColorStop(0.45, "rgba(255, 220, 170, 0.16)");
    grad.addColorStop(0.75, "rgba(255, 190, 130, 0.035)");
    grad.addColorStop(1.0, "rgba(0, 0, 0, 0.0)");
    hCtx.fillStyle = grad;
    hCtx.fillRect(0, 0, 128, 128);
  }
  const haloTex = new THREE.CanvasTexture(haloCanvas);
  haloTex.colorSpace = THREE.SRGBColorSpace;
  haloTex.needsUpdate = true;

  const pool: THREE.PointLight[] = [];
  const coneMeshes: THREE.Mesh[] = [];
  const coneMats: THREE.ShaderMaterial[] = [];
  const haloSprites: THREE.Sprite[] = [];
  const haloMats: THREE.SpriteMaterial[] = [];
  const slots: AssignedSlot[] = [];

  const coneVert = `
    varying vec2 vUv;
    varying vec3 vViewNormal;
    varying vec3 vViewPos;
    void main() {
      vUv = uv;
      vec4 mvPos = modelViewMatrix * vec4(position, 1.0);
      vViewPos = -mvPos.xyz;
      vViewNormal = normalize(normalMatrix * normal);
      gl_Position = projectionMatrix * mvPos;
    }
  `;
  const coneFrag = `
    uniform vec3 uColor;
    uniform float uOpacity;
    varying vec2 vUv;
    varying vec3 vViewNormal;
    varying vec3 vViewPos;
    void main() {
      vec3 n = normalize(vViewNormal);
      vec3 v = normalize(vViewPos);
      float edge = pow(abs(dot(n, v)), 1.85);
      float vertical = smoothstep(0.0, 0.58, vUv.y) * smoothstep(1.0, 0.84, vUv.y);
      float alpha = edge * vertical * uOpacity;
      if (alpha < 0.002) discard;
      gl_FragColor = vec4(uColor * alpha, alpha);
    }
  `;

  for (let i = 0; i < MAX_POOL_SIZE; i++) {
    const pl = new THREE.PointLight(0xffb85c, 0, 38, 1.5);
    pl.castShadow = false;
    pl.visible = false;
    group.add(pl);
    pool.push(pl);

    const cMat = new THREE.ShaderMaterial({
      uniforms: {
        uColor: { value: new THREE.Color(0xff9c42) },
        uOpacity: { value: 0 },
      },
      vertexShader: coneVert,
      fragmentShader: coneFrag,
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      side: THREE.DoubleSide,
      fog: false,
    });
    const cMesh = new THREE.Mesh(coneGeo, cMat);
    cMesh.visible = false;
    cMesh.renderOrder = 4;
    cMesh.frustumCulled = false;
    atmoGroup.add(cMesh);
    coneMeshes.push(cMesh);
    coneMats.push(cMat);

    const hMat = new THREE.SpriteMaterial({
      map: haloTex,
      color: 0xffb85c,
      transparent: true,
      opacity: 0,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      fog: false,
    });
    const hSprite = new THREE.Sprite(hMat);
    hSprite.visible = false;
    hSprite.renderOrder = 5;
    atmoGroup.add(hSprite);
    haloSprites.push(hSprite);
    haloMats.push(hMat);

    slots.push({
      active: false,
      baseColor: new THREE.Color(0xffb85c),
      baseIntensity: 0,
      distFade: 1,
      stratum: "street",
      seed: 0,
      isSodium: false,
      isFlickerSign: false,
    });
  }

  let budget = budgetForShadowTier(initialShadowMapSize);
  let dirty = true;
  let lastActive = false;
  let lastR1Count = -1;
  let lastP2LightChunks = -1;
  let lastRescanMs = 0;
  let lastShutterCheckMs = 0;
  const lastCamPos = new THREE.Vector3(1e9, 0, 1e9);
  const camFwd = new THREE.Vector3();
  const tmpColor = new THREE.Color();
  const shutterDummy = new THREE.Object3D();

  // Per-stratum reusable candidate buckets (zero GC across rescans)
  const buckets: Record<Part2LightStratum, Candidate[]> = {
    street: [],
    shop_interior: [],
    bazaar_festive: [],
    temple_deepam: [],
  };
  const bucketLen: Record<Part2LightStratum, number> = {
    street: 0,
    shop_interior: 0,
    bazaar_festive: 0,
    temple_deepam: 0,
  };
  const STRATA: readonly Part2LightStratum[] = [
    "street",
    "shop_interior",
    "bazaar_festive",
    "temple_deepam",
  ];

  const debug: NightLightsDebug = {
    poolSize: budget.total,
    activeLights: 0,
    candidatesTotal: 0,
    byStratum: { street: 0, shop_interior: 0, bazaar_festive: 0, temple_deepam: 0 },
    duskShutterProgress: 0,
    timeOfDay: 17.5,
  };
  if (typeof window !== "undefined") {
    (window as unknown as Record<string, unknown>).__NIGHT_LIGHTS_DEBUG = debug;
  }

  function pushCandidate(
    x: number,
    y: number,
    z: number,
    colorHex: number,
    intensity: number,
    distance: number,
    decay: number,
    stratum: Part2LightStratum,
    seed: number,
    isSodium: boolean,
    isFlickerSign: boolean,
    cx: number,
    cy: number,
    cz: number,
  ): void {
    const dx = x - cx;
    const dy = y - cy;
    const dz = z - cz;
    const d2 = dx * dx + dy * dy + dz * dz;
    if (d2 > MAX_RANGE_SQ) return;

    // Frustum-forward bias: lights ahead of the camera get 0.55x distance score
    const dist = Math.sqrt(d2) || 1;
    const fwdDot = (dx * camFwd.x + dy * camFwd.y + dz * camFwd.z) / dist;
    const dirWeight = fwdDot > -0.1 ? 0.55 : 2.15;
    const score = d2 * dirWeight;

    const arr = buckets[stratum];
    const idx = bucketLen[stratum]++;
    let c = arr[idx];
    if (!c) {
      c = {
        x: 0, y: 0, z: 0,
        colorHex: 0, intensity: 0, distance: 28, decay: 1.65,
        stratum, seed: 0, isSodium: false, isFlickerSign: false,
        d2: 0, score: 0,
      };
      arr[idx] = c;
    }
    c.x = x;
    c.y = y;
    c.z = z;
    c.colorHex = colorHex;
    c.intensity = intensity;
    c.distance = distance;
    c.decay = decay;
    c.stratum = stratum;
    c.seed = seed;
    c.isSodium = isSodium;
    c.isFlickerSign = isFlickerSign;
    c.d2 = d2;
    c.score = score;
  }

  function turnAllOff(): void {
    for (let i = 0; i < MAX_POOL_SIZE; i++) {
      pool[i].visible = false;
      pool[i].intensity = 0;
      coneMeshes[i].visible = false;
      haloSprites[i].visible = false;
      slots[i].active = false;
    }
    debug.activeLights = 0;
  }

  /**
   * Update tagged open shop-shutter slat curtains (market.shop.shutter.open.a mat 0)
   * so ~65% of open shops pull half-down during the dusk transition (18:15-19:45).
   * Anchored from the top slat edge (local y=2.23, height=0.14).
   */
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
          const yShift = (2.23 - newH * 0.5) - 2.16 * scaleMult;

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

  function rescanPool(camera: THREE.Camera): void {
    const cx = camera.position.x;
    const cy = camera.position.y;
    const cz = camera.position.z;
    camera.getWorldDirection(camFwd);

    bucketLen.street = 0;
    bucketLen.shop_interior = 0;
    bucketLen.bazaar_festive = 0;
    bucketLen.temple_deepam = 0;

    for (let ci = 0; ci < scene.children.length; ci++) {
      const grp = scene.children[ci];
      if (!grp.userData.chunk || !grp.name.endsWith("_r1")) continue;

      // 1. Part-2 extracted & clustered light emitters
      const p2Lights = grp.userData.part2Lights as Part2LightEmitter[] | undefined;
      if (p2Lights && p2Lights.length > 0) {
        for (let k = 0; k < p2Lights.length; k++) {
          const e = p2Lights[k];
          pushCandidate(
            e.x, e.y, e.z,
            e.colorHex, e.intensity, e.distance, e.decay,
            e.stratum, e.seed, e.isSodium, e.isFlickerSign,
            cx, cy, cz,
          );
        }
      }

      // 2. Legacy procedural streetlights (when unmerged zones or jw-part2=0)
      for (let mi = 0; mi < grp.children.length; mi++) {
        const child = grp.children[mi];
        if (
          !(child instanceof THREE.InstancedMesh) ||
          child.userData.layer !== "lights" ||
          child.material !== proceduralBulbMaterial
        ) {
          continue;
        }
        const arr = child.instanceMatrix.array;
        const count = child.count;
        for (let k = 0; k < count; k++) {
          const base = k * 16;
          const bx = arr[base + 12];
          const by = arr[base + 13] + PROCEDURAL_BULB_Y_OFFSET;
          const bz = arr[base + 14];
          const seed = Math.abs(Math.sin(bx * 12.9898 + bz * 78.233) * 43758.5453) % 1;
          pushCandidate(
            bx, by, bz,
            0xffae48, 26, 28, 1.65,
            "street", seed, true, false,
            cx, cy, cz,
          );
        }
      }
    }

    // Sort each stratum bucket by frustum-weighted score
    let totalCands = 0;
    for (const s of STRATA) {
      const len = bucketLen[s];
      buckets[s].length = len;
      if (len > 1) buckets[s].sort((a, b) => a.score - b.score);
      totalCands += len;
    }
    debug.candidatesTotal = totalCands;

    // Pass 1: allocate guaranteed stratified quotas
    const taken: Record<Part2LightStratum, number> = {
      street: 0,
      shop_interior: 0,
      bazaar_festive: 0,
      temple_deepam: 0,
    };
    let used = 0;
    const cap = budget.total;

    for (const s of STRATA) {
      const q = Math.min(budget.quotas[s], bucketLen[s], cap - used);
      taken[s] = q;
      used += q;
    }

    // Pass 2: dynamic spillover of unused quota to populated strata
    if (used < cap) {
      let progress = true;
      while (used < cap && progress) {
        progress = false;
        for (const s of STRATA) {
          if (used >= cap) break;
          if (taken[s] < bucketLen[s]) {
            taken[s]++;
            used++;
            progress = true;
          }
        }
      }
    }

    // Assign pooled PointLights
    let slotIdx = 0;
    for (const s of STRATA) {
      const n = taken[s];
      const arr = buckets[s];
      debug.byStratum[s] = n;
      for (let i = 0; i < n; i++) {
        const c = arr[i];
        const pl = pool[slotIdx];
        const sl = slots[slotIdx];
        pl.position.set(c.x, c.y, c.z);
        pl.distance = c.distance;
        pl.decay = c.decay;
        pl.visible = true;

        const dist = Math.sqrt(c.d2);
        const distFade = dist <= FADE_START_M ? 1 : 1 - smoothstep01(FADE_START_M, MAX_RANGE_M, dist);

        sl.active = true;
        sl.baseColor.setHex(c.colorHex);
        sl.baseIntensity = c.intensity;
        sl.distFade = distFade;
        sl.stratum = c.stratum;
        sl.seed = c.seed;
        sl.isSodium = c.isSodium;
        sl.isFlickerSign = c.isFlickerSign;
        coneMeshes[slotIdx].position.set(c.x, c.y - 0.12, c.z);
        haloSprites[slotIdx].position.set(c.x, c.y, c.z);
        const hScale =
          c.stratum === "street"
            ? 4.2
            : c.stratum === "bazaar_festive"
              ? 2.8
              : c.stratum === "temple_deepam"
                ? 2.5
                : 2.0;
        haloSprites[slotIdx].scale.set(hScale, hScale, 1);
        slotIdx++;
      }
    }

    for (let i = slotIdx; i < MAX_POOL_SIZE; i++) {
      pool[i].visible = false;
      pool[i].intensity = 0;
      coneMeshes[i].visible = false;
      haloSprites[i].visible = false;
      slots[i].active = false;
    }

    debug.poolSize = cap;
    debug.activeLights = slotIdx;
  }

  return {
    debug,
    setQualityTier(shadowMapSize: number) {
      const next = budgetForShadowTier(shadowMapSize);
      if (next.total !== budget.total) {
        budget = next;
        debug.poolSize = budget.total;
        dirty = true;
      }
    },
    markDirty() {
      dirty = true;
    },
    update(
      camera: THREE.Camera,
      timeOfDay: number,
      nightFactor: number,
      elapsedS: number,
      lightsLayerEnabled: boolean,
      r1Count: number,
      forceRescan = false,
    ) {
      const nowMs = performance.now();
      debug.timeOfDay = Math.round(timeOfDay * 100) / 100;

      // Always keep dusk shutters in sync with timeOfDay (cheaply throttled)
      updateDuskShutters(timeOfDay, nowMs, forceRescan);

      // Active window includes dusk transition (17:25 -> 07:35) so shop bays & diyas ignite before full night
      const h = ((timeOfDay % 24) + 24) % 24;
      const inLightWindow = h >= 17.4 || h <= 7.6 || nightFactor > 0.01;
      const active = inLightWindow && lightsLayerEnabled;

      if (!active) {
        if (lastActive) {
          turnAllOff();
          lastActive = false;
        }
        return;
      }

      // Count R1 chunks whose async Part-2 placements have attached part2Lights
      let p2LightChunks = 0;
      for (let ci = 0; ci < scene.children.length; ci++) {
        const g = scene.children[ci];
        if (g.userData.chunk && g.name.endsWith("_r1") && g.userData.part2Lights) {
          p2LightChunks++;
        }
      }

      const moved = camera.position.distanceToSquared(lastCamPos) > RESCAN_MOVE_SQ;
      const needRescan =
        forceRescan ||
        dirty ||
        !lastActive ||
        moved ||
        r1Count !== lastR1Count ||
        p2LightChunks !== lastP2LightChunks;

      if (needRescan && (forceRescan || nowMs - lastRescanMs >= RESCAN_MIN_INTERVAL_MS)) {
        lastRescanMs = nowMs;
        dirty = false;
        lastActive = true;
        lastCamPos.copy(camera.position);
        lastR1Count = r1Count;
        lastP2LightChunks = p2LightChunks;
        rescanPool(camera);
      }

      // Per-frame modulation of active pooled lights + volumetric cones & atmospheric halos
      let litCount = 0;
      const duskAtmo = smoothstep01(0.05, 0.75, Math.max(nightFactor, 0.15));
      for (let i = 0; i < budget.total; i++) {
        const sl = slots[i];
        const pl = pool[i];
        const cMesh = coneMeshes[i];
        const hSpr = haloSprites[i];
        if (!sl.active) continue;
        const mod = evalSlotModulation(sl, timeOfDay, Math.max(nightFactor, 0.25), elapsedS, tmpColor);
        const finalI = sl.baseIntensity * sl.distFade * mod;
        if (finalI <= 0.02) {
          pl.visible = false;
          pl.intensity = 0;
          cMesh.visible = false;
          hSpr.visible = false;
        } else {
          pl.visible = true;
          pl.color.copy(tmpColor);
          pl.intensity = finalI;
          litCount++;

          const visStrength = sl.distFade * mod * duskAtmo;
          if (sl.stratum === "street" && visStrength > 0.05) {
            cMesh.visible = true;
            coneMats[i].uniforms.uColor.value.copy(tmpColor);
            coneMats[i].uniforms.uOpacity.value = Math.min(0.145, 0.13 * visStrength);
          } else {
            cMesh.visible = false;
          }

          if (sl.stratum !== "shop_interior" && visStrength > 0.04) {
            hSpr.visible = true;
            haloMats[i].color.copy(tmpColor);
            const baseOp =
              sl.stratum === "street" ? 0.34 : sl.stratum === "temple_deepam" ? 0.32 : 0.24;
            haloMats[i].opacity = baseOp * visStrength;
          } else {
            hSpr.visible = false;
          }
        }
      }
      debug.activeLights = litCount;
    },
    dispose() {
      for (const pl of pool) pl.dispose();
      for (const m of coneMats) m.dispose();
      for (const m of haloMats) m.dispose();
      coneGeo.dispose();
      haloTex.dispose();
      scene.remove(group);
    },
  };
}
