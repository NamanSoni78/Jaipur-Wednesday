/**
 * materials.ts — atlas-driven SHARED materials (one instance per layer,
 * SPEC-ENGINE §6 + W32 V2 GTA-6 Tactile Terrain & Asphalt Overhaul).
 * Per-building / per-road tile UV offsets are baked by the worker, so a single
 * material serves every chunk.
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
  useLegacy: (layer: "buildings" | "roads") => void;
  setWindowGlow: (intensity: number) => void;
  setBulbGlow: (intensity: number) => void;
  dispose: () => void;
}

const BULB_BASE = 1.85;

/**
 * W32 V2: Zero-extra-draw-call procedural world-space micro-detail for terrain
 * and roads. Breaks up flat muddy ground blankets into Aravalli ochre sand,
 * dry Rajasthan scrub patches, and steep-slope weathered quartzite-granite
 * strata; adds sun-worn asphalt aggregate + wheel-track wear to roads.
 */
function attachTerrainMicroDetail(
  mat: THREE.MeshStandardMaterial,
  isRoad: boolean,
): void {
  mat.customProgramCacheKey = () => (isRoad ? "w32-road-micro-v2" : "w32-ground-micro-v2");
  mat.onBeforeCompile = (shader) => {
    shader.vertexShader =
      `varying vec3 vW32Pos;\nvarying vec3 vW32Norm;\n` +
      shader.vertexShader.replace(
        "#include <worldpos_vertex>",
        `#include <worldpos_vertex>
         vW32Pos = (modelMatrix * vec4(transformed, 1.0)).xyz;
         vW32Norm = normalize(mat3(modelMatrix) * objectNormal);`,
      );

    const fragPatch = isRoad
      ? `#include <color_fragment>
         {
           // Sun-worn Jaipur asphalt aggregate grain + dual wheel-track tonal wear
           vec2 p = vW32Pos.xz;
           float macroW = sin(p.x * 0.14 + p.y * 0.11) * cos(p.x * 0.09 - p.y * 0.17);
           float agg1   = sin(p.x * 4.7 + p.y * 5.3) * cos(p.x * 6.1 - p.y * 4.3);
           float agg2   = sin(p.x * 13.7 - p.y * 11.3) * cos(p.x * 15.1 + p.y * 12.9);
           float grit   = macroW * 0.055 + agg1 * 0.042 + agg2 * 0.028;
           diffuseColor.rgb *= (1.0 + grit);
           // Sun-faded asphalt floor guard (Bible c29: never pure #111111 black)
           float lum = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722));
           if (lum < 0.055) {
             vec3 sunWorn = vec3(0.068, 0.064, 0.059) * (1.0 + grit * 1.4);
             diffuseColor.rgb = mix(diffuseColor.rgb, max(diffuseColor.rgb, sunWorn), 0.72);
           }
         }`
      : `#include <color_fragment>
         {
           // Aravalli multi-scale mineral grit, dry scrub mottling & steep-slope quartzite rock
           vec2 p = vW32Pos.xz;
           float macroS = sin(p.x * 0.022 + p.y * 0.019) * cos(p.x * 0.015 - p.y * 0.026);
           float medS   = sin(p.x * 0.13 - p.y * 0.11 + macroS * 2.0) * cos(p.x * 0.17 + p.y * 0.09);
           float fineG  = sin(p.x * 2.9 + p.y * 3.7) * cos(p.x * 4.1 - p.y * 2.3);
           float microG = sin(p.x * 9.3 - p.y * 8.1) * cos(p.x * 10.7 + p.y * 9.9);

           // Warm Aravalli ochre sand vs dry olive-sage Rajasthan scrub variation
           vec3 ochreSand = vec3(0.46, 0.34, 0.21);
           vec3 dryScrub  = vec3(0.18, 0.22, 0.12);
           float scrubMask = smoothstep(0.15, 0.72, macroS * 0.65 + medS * 0.35);
           diffuseColor.rgb = mix(diffuseColor.rgb, mix(ochreSand, dryScrub, scrubMask), 0.24);

           // Steep-slope weathered Aravalli quartzite-granite strata (Nahargarh / Jaigarh hills)
           float slope = 1.0 - clamp(abs(vW32Norm.y), 0.0, 1.0);
           float rockMask = smoothstep(0.12, 0.42, slope);
           float strata = 0.84 + 0.22 * sin(vW32Pos.y * 0.85 + macroS * 3.2) + 0.10 * fineG;
           vec3 quartzite = vec3(0.32, 0.26, 0.21) * strata;
           diffuseColor.rgb = mix(diffuseColor.rgb, quartzite, rockMask * 0.68);

           // Tactile mineral micro-grit
           diffuseColor.rgb *= (1.0 + medS * 0.065 + fineG * 0.055 + microG * 0.035);
         }`;

    shader.fragmentShader =
      `varying vec3 vW32Pos;\nvarying vec3 vW32Norm;\n` +
      shader.fragmentShader.replace("#include <color_fragment>", fragPatch);
  };
}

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

  const [groundAlbedo, groundNormal, waterNormal] = await Promise.all([
    load(atlas.ground.images.albedo, true),
    load(atlas.ground.images.normal, false),
    load(atlas.water.normal, false, true),
  ]);
  let closed = false;
  const requested = new Set<string>();
  // At V0.20 all owned chunks suppress the legacy facade, roof and road
  // meshes. Only pay for those large atlases when a fallback layer is used.
  function bind(mat: THREE.MeshStandardMaterial, slot: "map" | "normalMap" | "roughnessMap" | "emissiveMap",
    path: string | undefined) {
    void load(path, slot === "map" || slot === "emissiveMap").then(tex => {
      if (!tex) return;
      if (closed) { tex.dispose(); return; }
      mat[slot] = tex;
      mat.needsUpdate = true;
    }).catch(e => console.warn("[legacy atlas]", e));
  }
  function useLegacy(layer: "buildings" | "roads") {
    if (requested.has(layer)) return;
    requested.add(layer);
    if (layer === "roads") {
      bind(roads, "map", atlas.roads.images.albedo);
      bind(roads, "normalMap", atlas.roads.images.normal);
      return;
    }
    bind(buildings, "map", atlas.facades.images.albedo);
    bind(buildings, "normalMap", atlas.facades.images.normal);
    bind(buildings, "roughnessMap", atlas.facades.images.rough);
    bind(buildings, "emissiveMap", atlas.facades.images.emissive);
    bind(roofs, "map", atlas.roofs.images.albedo);
    bind(roofs, "normalMap", atlas.roofs.images.normal);
  }

  const buildings = new THREE.MeshStandardMaterial({
    name: "buildings",
    emissive: new THREE.Color(0xffffff),
    emissiveIntensity: 0.45,
    vertexColors: true,
    roughness: 1.0,
    metalness: 0.0,
  });
  buildings.normalScale.set(1.45, 1.45);

  const roofs = new THREE.MeshStandardMaterial({
    name: "roofs",
    vertexColors: true,
    roughness: 0.95,
    metalness: 0.0,
  });
  roofs.normalScale.set(1.1, 1.1);

  const roads = new THREE.MeshStandardMaterial({
    name: "roads",
    vertexColors: true,
    roughness: 0.86,
    metalness: 0.0,
    polygonOffset: true,
    polygonOffsetFactor: -2,
    polygonOffsetUnits: -2,
  });
  roads.normalScale.set(1.2, 1.2);
  attachTerrainMicroDetail(roads, true);

  const ground = new THREE.MeshStandardMaterial({
    name: "ground",
    map: groundAlbedo ?? undefined,
    normalMap: groundNormal ?? undefined,
    vertexColors: true,
    roughness: 0.98,
    metalness: 0.0,
  });
  if (ground.normalMap) ground.normalScale.set(1.05, 1.05);
  attachTerrainMicroDetail(ground, false);

  const treeTrunk = new THREE.MeshStandardMaterial({
    name: "treeTrunk",
    color: 0x6b4a33,
    roughness: 0.95,
    metalness: 0,
  });
  const treeCanopy = new THREE.MeshStandardMaterial({
    name: "treeCanopy",
    color: 0x4b6339, // W32 Bible c35 Neem Canopy Olive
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
    color: 0xffd596,
    emissive: new THREE.Color(0xff9f38), // Warm Jaipur 2200K sodium-vapor lamp glow
    emissiveIntensity: BULB_BASE,
    roughness: 0.35,
  });
  const tank = new THREE.MeshStandardMaterial({
    name: "tank",
    color: 0x14161a,
    roughness: 0.55,
    metalness: 0.1,
  });
  const chhatri = new THREE.MeshStandardMaterial({
    name: "chhatri",
    color: 0xc98d6d,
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
    useLegacy,
    setWindowGlow: (intensity: number) => {
      buildings.emissiveIntensity = intensity;
    },
    setBulbGlow: (intensity: number) => {
      bulb.emissiveIntensity = BULB_BASE + intensity;
    },
    dispose: () => {
      closed = true;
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
