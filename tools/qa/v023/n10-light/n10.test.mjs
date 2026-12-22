import test from "node:test";
import assert from "node:assert/strict";
import { register } from "node:module";
import * as THREE from "three";
import { Contact } from "../../../../src/engine/contact.ts";
import { NightField, lightFieldGLSL } from "../../../../src/engine/nightField.ts";

// Allow Node --experimental-strip-types to resolve extensionless local .ts imports in sky.ts / nightLights.ts
register(
  "data:text/javascript," +
    encodeURIComponent(`
    import { existsSync } from "node:fs";
    import { fileURLToPath, pathToFileURL } from "node:url";
    import { dirname, resolve as pathResolve } from "node:path";
    export async function resolve(specifier, context, nextResolve) {
      if ((specifier.startsWith("./") || specifier.startsWith("../")) && !specifier.endsWith(".ts") && !specifier.endsWith(".js") && !specifier.endsWith(".mjs") && context.parentURL?.startsWith("file:")) {
        const candidate = pathResolve(dirname(fileURLToPath(context.parentURL)), specifier + ".ts");
        if (existsSync(candidate)) return { url: pathToFileURL(candidate).href, shortCircuit: true };
      }
      return nextResolve(specifier, context);
    }
  `),
);

const { createSkySystem } = await import("../../../../src/engine/sky.ts");
const { createNightLightRig } = await import("../../../../src/engine/nightLights.ts");

// 1. Directional district contact grounding at 40-100 m (sun-facing vs shadow-facing base edge)
test("district contact grounds shadow-facing base edge more strongly than sun-facing edge at 60m", () => {
  const c = new Contact(512);
  const u = {};
  c.bind(u);
  // Sun in +X (east) at ~39 deg elevation -> shadow casts toward -X
  c.setLight(new THREE.Vector3(0.78, 0.62, 0).normalize(), 0, 0);
  // Building footprint at x=60, z=0, half-width w=4, half-depth d=4 (edges at x=56 and x=64)
  const foot = { x: 60, z: 0, w: 4, d: 4, c: 1, s: 0, sides: 0 };
  c.begin(0, 0, 1, [{ feet: [foot] }]);
  const data = u.uDistrictFeet.value.image.data;
  const corner = u.uDistrictOrigin.value;
  const sampleWorld = (wx, wz) => {
    const i = Math.floor((wx - corner.x) / 0.5);
    const j = Math.floor((wz - corner.y) / 0.5);
    return data[j * 512 + i];
  };

  // Sample 1.25 m outside the shadow-facing edge (x = 54.75) vs sun-facing edge (x = 65.25)
  const shadowSide = sampleWorld(54.75, 0);
  const sunSide = sampleWorld(65.25, 0);
  assert.ok(
    shadowSide > sunSide + 35,
    `Expected shadow-facing edge (${shadowSide}) to be significantly darker than sun-facing edge (${sunSide})`,
  );
  // Sun-facing edge should NOT have a heavy dark ring 1.25 m out
  assert.ok(sunSide < 80, `Expected sun-facing edge (${sunSide}) to avoid heavy dark halo`);
  // Interior of footprint still anchored
  assert.equal(sampleWorld(60, 0), 255);
  // Close 32 m receiver remains completely untouched by 60 m building
  assert.equal(u.uFootSpan.value, 32);
  assert.ok(u.uFeet.value.image.data.every((v) => v === 0));

  // At night (night=1), directional skirt vanishes so both sides are symmetric
  c.setLight(new THREE.Vector3(0.78, 0.62, 0).normalize(), 1, 0);
  c.begin(0, 0, 1, [{ feet: [foot] }]);
  const nightShadowSide = sampleWorld(54.75, 0);
  const nightSunSide = sampleWorld(65.25, 0);
  assert.ok(
    Math.abs(nightShadowSide - nightSunSide) <= 2,
    `Expected night district contact to be symmetric (${nightShadowSide} vs ${nightSunSide})`,
  );

  c.dispose();
});

// 2. Shadow frustum depth precision, stabilization & far-range sunNear light leak
test("sky shadow frustum keeps tight depth range and bounds far-range sunNear light leak", () => {
  const scene = new THREE.Scene();
  const sky = createSkySystem(scene, new THREE.Vector3(0, 1, 0));
  sky.setShadowMapSize(2048, 130);
  sky.setTimeOfDay(17.45); // golden hour
  const cam = new THREE.PerspectiveCamera(60, 1.6, 0.1, 1000);
  cam.position.set(968, 51, 3644);
  cam.lookAt(968, 48, 3544);
  cam.updateMatrixWorld();
  sky.updateShadow(cam);

  const depthSpan = sky.sun.shadow.camera.far - sky.sun.shadow.camera.near;
  assert.ok(depthSpan <= 780, `Expected tightened shadow depth span <= 780m at golden hour, got ${depthSpan}`);

  // Check far-range unshadowed light leak from sunNear
  const totalKey = sky.sun.intensity + sky.sunNear.intensity;
  const nearShare = totalKey > 0 ? sky.sunNear.intensity / totalKey : 0;
  assert.ok(
    nearShare <= 0.12,
    `Expected sunNear unshadowed far-range share <= 12%, got ${(nearShare * 100).toFixed(1)}%`,
  );

  // Texel + depth quantization stability: tiny 5cm camera move must shift sunTarget by
  // either 0 or an exact integer multiple of worldUnitsPerTexel (no sub-texel crawl),
  // with zero unquantized depth drift along sunDir.
  const texel = (sky.sun.shadow.camera.right - sky.sun.shadow.camera.left) / sky.sun.shadow.mapSize.x;
  const p1 = sky.sun.target.position.clone();
  cam.position.x += 0.05;
  cam.updateMatrixWorld();
  sky.updateShadow(cam);
  const p2 = sky.sun.target.position.clone();
  const delta = p2.clone().sub(p1);
  const depthDrift = Math.abs(delta.dot(sky.state.sunDir));
  assert.ok(
    depthDrift < 1e-6 || Math.abs(depthDrift - texel * 2) < 1e-4,
    `Expected quantized depth step (0 or 2*texel=${(texel * 2).toFixed(4)}m), got ${depthDrift.toFixed(6)}m`,
  );
  const lateralDrift = Math.hypot(delta.length(), 0);
  const modTexel = Math.min(lateralDrift % texel, texel - (lateralDrift % texel));
  assert.ok(
    lateralDrift < 1e-6 || modTexel < 1e-3,
    `Expected lateral shift to be exact multiple of texel (${texel.toFixed(4)}m), got ${lateralDrift.toFixed(6)}m`,
  );

  sky.dispose();
});

// 3. NightField dominant-energy height tracking + vertical lower/upper bounds in GLSL
test("nightField tracks dominant emitter height and bounds vertical bleed both above and below", () => {
  const f = new NightField();
  f.begin(new THREE.Vector3(0, 50, 0), 50);

  // Bright low shop/street lamp at y=55 right at (10, 10)
  f.stamp({
    x: 10.5,
    y: 55,
    z: 10.5,
    colorHex: 0xffb96c,
    intensity: 50,
    distance: 32,
    stratum: "street",
  });
  // Weak distant high viaduct lamp at y=68, 12m away -> small fringe energy at (10, 10)
  f.stamp({
    x: 22.5,
    y: 68,
    z: 10.5,
    colorHex: 0xffb96c,
    intensity: 40,
    distance: 36,
    stratum: "street",
  });

  const idx = 4 * ((10 - f.origin.z) * 512 + (10 - f.origin.x));
  const storedY = f.pixels[idx + 3] + f.origin.y;
  assert.equal(
    storedY,
    55,
    `Expected dominant close lamp height (55) to win over weak fringe of distant high lamp (68), got ${storedY}`,
  );

  // Check for both upper and lower vertical cutoff in lightFieldGLSL (border, upper, lower)
  const smoothsteps = lightFieldGLSL.match(/smoothstep\(/g) || [];
  assert.ok(
    smoothsteps.length >= 3,
    `Expected >= 3 smoothstep calls in lightFieldGLSL (border, upper, lower), found ${smoothsteps.length}`,
  );

  f.dispose();
});

// 4. NightLights camera-forward preference while preserving tier caps
test("nightLights prioritizes in-front streetlamps over behind-camera lamps while preserving tier caps", () => {
  const scene = new THREE.Scene();
  const chunk = new THREE.Group();
  chunk.name = "c0_0_r1";
  chunk.userData.chunk = true;
  chunk.userData.part2Lights = [
    // Behind camera (-Z when camera looks +Z) at 14m
    { x: 0, y: 6, z: -14, colorHex: 0xffb96c, intensity: 40, distance: 32, decay: 2, stratum: "street", seed: 1, isSodium: true, isFlickerSign: false },
    // In front of camera (+Z) at 16m
    { x: 0, y: 6, z: 16, colorHex: 0xffb96c, intensity: 40, distance: 32, decay: 2, stratum: "street", seed: 2, isSodium: true, isFlickerSign: false },
  ];
  scene.add(chunk);

  const rig = createNightLightRig(scene, new THREE.MeshBasicMaterial(), 1024); // potato: budget [1,1,0,0] = 2 total, 1 street
  assert.equal(rig.debug.poolSize, 2);
  const cam = new THREE.PerspectiveCamera(60, 1.6, 0.1, 1000);
  cam.position.set(0, 2, 0);
  cam.lookAt(0, 2, 10); // looking +Z
  cam.updateMatrixWorld();

  rig.update(cam, 21.5, -43, 1.0, true, 1, true);
  // First chosen street lamp should be the one in front (+Z = 16) rather than behind (-Z = -14)
  const group = scene.children.find((c) => c.name === "Jaipur · near street lights");
  const lights = group.children.filter((c) => c.isPointLight && c.visible && c.intensity > 0);
  assert.equal(lights.length, 2);
  assert.equal(lights[0].position.z, 16, `Expected forward streetlamp (z=16) to be prioritized first, got z=${lights[0].position.z}`);

  rig.dispose();
});

// 5. Negative control: NightField remains zero during daytime and when disabled
test("negative control: nightField produces zero power in daytime and when disabled", () => {
  const f = new NightField();
  assert.equal(f.setTime(10.5, 38.97, true), 0);
  assert.equal(f.setTime(21.5, -43.24, false), 0);
  f.dispose();
});
