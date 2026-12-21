/**
 * materials.ts — atlas-driven SHARED materials (one instance per layer,
 * SPEC-ENGINE §6 + W32 V2 GTA-6 Tactile Terrain & Asphalt Overhaul).
 * Per-building / per-road tile UV offsets are baked by the worker, so a single
 * material serves every chunk.
 */

import * as THREE from "three";
import type { AtlasManifest } from "./types";
import { resolveUrl } from "./manifest";
import { bc7Levels } from "@/wasm/texture";
import { loadKernel, requestAsset, type Delivery, type TileSchedule } from "@/wasm/runtime";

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
  groundLayers?: THREE.CompressedArrayTexture;
  textures: THREE.Texture[];
  useLegacy: (layer: "buildings" | "roads") => void;
  setWindowGlow: (intensity: number) => void;
  setBulbGlow: (intensity: number) => void;
  dispose: () => void;
}

const BULB_BASE = 1.85;

// The legacy procedural road layer is still supported when a zone opts out.
function attachRoadDetail(mat: THREE.MeshStandardMaterial) {
  mat.customProgramCacheKey = () => "jw-road-micro";
  mat.onBeforeCompile = shader => {
    shader.vertexShader = `varying vec3 vW32Pos;\n` + shader.vertexShader.replace(
      "#include <worldpos_vertex>",
      "#include <worldpos_vertex>\n vW32Pos = (modelMatrix * vec4(transformed, 1.0)).xyz;",
    );
    const fragPatch = `#include <color_fragment>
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
         }`;
    shader.fragmentShader = `varying vec3 vW32Pos;\n` +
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

async function loadGroundArrays(renderer: THREE.WebGLRenderer, delivery: Delivery, anisotropy: number) {
  const packs = delivery.packs;
  if (!packs?.terrain || !delivery.compressed || !renderer.extensions.has("EXT_texture_compression_bptc")) return;
  const { color, normals } = packs.terrain;
  if (color.item !== 512 || color.layers !== 6 || normals.item !== 513 || normals.layers !== 2) {
    throw Error("Unrecognized terrain schedule");
  }
  async function read(tile: TileSchedule, generation: number) {
    const [data, kernel] = await Promise.all([requestAsset("a" + tile.item, generation), loadKernel()]);
    return bc7Levels(tile, kernel.decode_atlas(data, generation, tile.item));
  }
  const [albedo, normal] = await Promise.all([read(color, packs.generation), read(normals, packs.generation)]);
  const layers = new THREE.CompressedArrayTexture(
    albedo.levels, albedo.edge, albedo.edge, albedo.depth, THREE.RGBA_BPTC_Format,
  );
  layers.name = "Jaipur · terrain";
  layers.colorSpace = THREE.SRGBColorSpace;
  function normalMap(layer: number) {
    const mips = normal.levels.map(({ width, height, data }) => {
      const stride = data.byteLength / normal.depth;
      return { width, height, data: data.subarray(layer * stride, (layer + 1) * stride) };
    });
    return new THREE.CompressedTexture(mips, normal.edge, normal.edge, THREE.RGBA_BPTC_Format);
  }
  const ground = normalMap(0), water = normalMap(1);
  ground.name = "Jaipur · terrain normals";
  water.name = "Jaipur · water normals";
  for (const t of [layers, ground, water]) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.generateMipmaps = false;
    t.minFilter = THREE.LinearMipmapLinearFilter;
    t.magFilter = THREE.LinearFilter;
    t.anisotropy = anisotropy;
    t.needsUpdate = true;
  }
  return { layers, ground, water };
}

export async function createMaterialLibrary(
  atlas: AtlasManifest,
  maxAnisotropy: number,
  renderer?: THREE.WebGLRenderer,
  delivery?: Delivery,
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

  const packed = renderer && delivery
    ? await loadGroundArrays(renderer, delivery, anisotropy).catch((e) => {
        console.warn("[terrain] using PNG sources", e);
        return undefined;
      })
    : undefined;
  if (packed) textures.push(packed.layers, packed.ground, packed.water);
  const [groundAlbedo, groundNormal, waterNormal] = packed ? [null, packed.ground, packed.water] : await Promise.all([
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
  attachRoadDetail(roads);

  const ground = new THREE.MeshStandardMaterial({
    name: "ground",
    map: groundAlbedo ?? undefined,
    normalMap: groundNormal ?? undefined,
    vertexColors: true,
    roughness: 0.98,
    metalness: 0.0,
  });
  if (ground.normalMap) ground.normalScale.set(1.05, 1.05);
  // TerrainSystem creates a shared shader with per-chunk shoulder uniforms.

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
    roughness: 0.27,
    metalness: 0.84,
    envMapIntensity: 1.8,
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
    groundLayers: packed?.layers,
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
