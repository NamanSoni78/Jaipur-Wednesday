/**
 * materials.ts — atlas-driven SHARED materials (one instance per layer,
 * SPEC-ENGINE §6). Per-building / per-road tile UV offsets are baked by the
 * worker, so a single material serves every chunk.
 *
 * Look-dev note: every tunable intensity lives here or in sky.ts presets so
 * the orchestrator can re-grade the game from one place.
 *
 * Deviation (documented in work/report-C.md): roofs get their OWN material
 * bound to the roof atlas — the engine spec's material list never assigned a
 * material to the roof caps, and a single facade texture cannot serve both.
 */

import * as THREE from "three";
import type { AtlasManifest } from "./types";
import { resolveUrl } from "./manifest";

export interface MaterialLibrary {
  buildings: THREE.MeshStandardMaterial;
  roofs: THREE.MeshStandardMaterial;
  roads: THREE.MeshStandardMaterial;
  ground: THREE.MeshStandardMaterial;
  treeTrunk: THREE.MeshStandardMaterial;
  treeCanopy: THREE.MeshStandardMaterial;
  pole: THREE.MeshStandardMaterial;
  bulb: THREE.MeshStandardMaterial;
  tank: THREE.MeshStandardMaterial;
  chhatri: THREE.MeshStandardMaterial;
  waterNormal: THREE.Texture | null;
  textures: THREE.Texture[];
  setWindowGlow: (intensity: number) => void;
  setBulbGlow: (intensity: number) => void;
  dispose: () => void;
}

const BULB_BASE = 1.6;

function loadTexture(
  url: string,
  srgb: boolean,
  anisotropy: number,
  repeat = false,
): Promise<THREE.Texture> {
  return new Promise((resolve, reject) => {
    const loader = new THREE.TextureLoader();
    loader.setCrossOrigin("anonymous");
    loader.load(
      url,
      (tex) => {
        tex.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
        // Atlas UVs are wrapped into single tiles by the worker -> clamp;
        // standalone tileable maps (waterNormal) use RepeatWrapping.
        const wrap = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
        tex.wrapS = wrap;
        tex.wrapT = wrap;
        tex.generateMipmaps = true;
        tex.minFilter = THREE.LinearMipmapLinearFilter;
        tex.magFilter = THREE.LinearFilter;
        tex.anisotropy = anisotropy;
        tex.needsUpdate = true;
        resolve(tex);
      },
      undefined,
      () => reject(new Error(`texture load failed: ${url}`)),
    );
  });
}

export async function createMaterialLibrary(
  atlas: AtlasManifest,
  maxAnisotropy: number,
): Promise<MaterialLibrary> {
  const base = resolveUrl("world/atlas/");
  const anisotropy = Math.min(4, maxAnisotropy);
  const textures: THREE.Texture[] = [];
  const load = (
    rel: string | undefined,
    srgb: boolean,
    repeat = false,
  ): Promise<THREE.Texture | null> => {
    if (!rel) return Promise.resolve(null);
    return loadTexture(base + rel, srgb, anisotropy, repeat).then((tex) => {
      textures.push(tex);
      return tex;
    });
  };

  const facadeAlbedo = await load(atlas.facades.images.albedo, true);
  const facadeNormal = await load(atlas.facades.images.normal, false);
  const facadeRough = await load(atlas.facades.images.rough, false);
  const facadeEmissive = await load(atlas.facades.images.emissive, true);
  const roofAlbedo = await load(atlas.roofs.images.albedo, true);
  const roofNormal = await load(atlas.roofs.images.normal, false);
  const roadAlbedo = await load(atlas.roads.images.albedo, true);
  const roadNormal = await load(atlas.roads.images.normal, false);
  const groundAlbedo = await load(atlas.ground.images.albedo, true);
  const groundNormal = await load(atlas.ground.images.normal, false);
  const waterNormal = await load(atlas.water.normal, false, true);

  const buildings = new THREE.MeshStandardMaterial({
    name: "buildings",
    map: facadeAlbedo ?? undefined,
    normalMap: facadeNormal ?? undefined,
    roughnessMap: facadeRough ?? undefined,
    emissiveMap: facadeEmissive ?? undefined,
    emissive: new THREE.Color(0xffffff),
    emissiveIntensity: 0.45, // golden-hour default; driven by sky anchors
    vertexColors: true,
    roughness: 1.0,
    metalness: 0.0,
  });
  if (buildings.normalMap) buildings.normalScale.set(1.35, 1.35);

  const roofs = new THREE.MeshStandardMaterial({
    name: "roofs",
    map: roofAlbedo ?? undefined,
    normalMap: roofNormal ?? undefined,
    vertexColors: true,
    roughness: 0.95,
    metalness: 0.0,
  });
  if (roofs.normalMap) roofs.normalScale.set(1.0, 1.0);

  const roads = new THREE.MeshStandardMaterial({
    name: "roads",
    map: roadAlbedo ?? undefined,
    normalMap: roadNormal ?? undefined,
    vertexColors: true,
    roughness: 0.94,
    metalness: 0.0,
    polygonOffset: true,
    polygonOffsetFactor: -2,
    polygonOffsetUnits: -2,
  });
  if (roads.normalMap) roads.normalScale.set(1.1, 1.1);

  const ground = new THREE.MeshStandardMaterial({
    name: "ground",
    map: groundAlbedo ?? undefined,
    normalMap: groundNormal ?? undefined,
    vertexColors: true,
    roughness: 0.94,
    metalness: 0.0,
  });
  if (ground.normalMap) ground.normalScale.set(1.15, 1.15);
  // W35 Ground Truth: seamless world-space Rajasthani mineral macro/micro breakup
  // continuous across all 20x20 chunk borders (eliminates 8 m quad tiling & Part2 seams).
  ground.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader
      .replace(
        "#include <common>",
        "#include <common>\nvarying vec3 vW35WorldPos;\nvarying vec3 vW35WorldNor;"
      )
      .replace(
        "#include <worldpos_vertex>",
        "#include <worldpos_vertex>\nvec4 w35wp = modelMatrix * vec4(transformed, 1.0);\nvW35WorldPos = w35wp.xyz;\nvW35WorldNor = normalize(mat3(modelMatrix) * objectNormal);"
      );
    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        `#include <common>
varying vec3 vW35WorldPos;
varying vec3 vW35WorldNor;
float w35Hash(vec2 p) {
  p = fract(p * vec2(127.1, 311.7));
  p += dot(p, p + 34.5);
  return fract(p.x * p.y);
}
float w35Noise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(w35Hash(i), w35Hash(i + vec2(1.0, 0.0)), u.x),
    mix(w35Hash(i + vec2(0.0, 1.0)), w35Hash(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}`
      )
      .replace(
        "#include <color_fragment>",
        `#include <color_fragment>
  float w35Macro = w35Noise(vW35WorldPos.xz * 0.011);
  float w35Mid   = w35Noise(vW35WorldPos.xz * 0.048);
  float w35Micro = w35Noise(vW35WorldPos.xz * 0.34);
  // Warm sandstone dust vs weathered Aravalli ochre variation (continuous across chunk seams)
  vec3 w35DustTint = mix(vec3(0.91, 0.89, 0.86), vec3(1.08, 1.02, 0.94), w35Macro * 0.65 + w35Mid * 0.35);
  float w35Grain = 0.93 + 0.14 * w35Micro;
  // Steep Aravalli slopes get crisp dark quartzite crevice contrast
  float w35Slope = clamp((0.90 - vW35WorldNor.y) * 4.2, 0.0, 1.0);
  vec3 w35Scree = mix(vec3(1.0), vec3(0.76, 0.72, 0.68) * (0.85 + 0.30 * w35Mid), w35Slope * 0.65);
  diffuseColor.rgb *= w35DustTint * w35Grain * w35Scree;`
      )
      .replace(
        "#include <roughnessmap_fragment>",
        `#include <roughnessmap_fragment>
  float w35RVar = w35Noise(vW35WorldPos.xz * 0.09);
  roughnessFactor = clamp(roughnessFactor * mix(0.88, 1.04, w35RVar), 0.78, 0.99);`
      );
  };

  const treeTrunk = new THREE.MeshStandardMaterial({
    name: "treeTrunk",
    color: 0x6b4a33,
    roughness: 0.95,
    metalness: 0,
  });
  const treeCanopy = new THREE.MeshStandardMaterial({
    name: "treeCanopy",
    color: 0x5d7444, // arid-green canopy tint (matches golden-hour grade)
    roughness: 0.9,
    metalness: 0,
  });
  const pole = new THREE.MeshStandardMaterial({
    name: "pole",
    color: 0x3c4046,
    roughness: 0.6,
    metalness: 0.7,
  });
  const bulb = new THREE.MeshStandardMaterial({
    name: "bulb",
    color: 0xffd9a0,
    emissive: new THREE.Color(0xffaa44),
    emissiveIntensity: BULB_BASE, // sky adds anchor lightsI on top
    roughness: 0.4,
  });
  const tank = new THREE.MeshStandardMaterial({
    name: "tank",
    color: 0x14161a, // black Sintex rooftop tank
    roughness: 0.55,
    metalness: 0.1,
  });
  const chhatri = new THREE.MeshStandardMaterial({
    name: "chhatri",
    color: 0xc98d6d, // sandstone dome
    roughness: 0.85,
    metalness: 0,
  });

  return {
    buildings,
    roofs,
    roads,
    ground,
    treeTrunk,
    treeCanopy,
    pole,
    bulb,
    tank,
    chhatri,
    waterNormal,
    textures,
    setWindowGlow: (intensity: number) => {
      buildings.emissiveIntensity = intensity;
    },
    setBulbGlow: (intensity: number) => {
      bulb.emissiveIntensity = BULB_BASE + intensity;
    },
    dispose: () => {
      buildings.dispose();
      roofs.dispose();
      roads.dispose();
      ground.dispose();
      treeTrunk.dispose();
      treeCanopy.dispose();
      pole.dispose();
      bulb.dispose();
      tank.dispose();
      chhatri.dispose();
      for (const t of textures) t.dispose();
    },
  };
}
