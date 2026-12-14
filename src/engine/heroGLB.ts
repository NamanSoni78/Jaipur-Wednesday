/**
 * heroGLB.ts — V0.11: hand-authored hero landmark meshes (Mech3D / Blender
 * GLB exports) dropped into `public/world/heroes/`.
 *
 * Contract (SPEC-ENGINE §9):
 *   MULTIPLE manifests are loaded and merged (V0.11.1) so parallel agents
 *   never share a file:
 *     public/world/heroes/manifest.json   — shared/baseline (orchestrator)
 *     public/world/heroes/a1..a10.json    — per-area GLM agents (area = aN)
 *     public/world/heroes/w11..w14.json   — per-track Gemini agents
 *   Each manifest: { "v": 1, "items": [ { "name", "file", "x", "z",
 *   "y"?, "ry"?, "s"? } ] }
 *   - x/z: world meters (same frame as landmarks.json); y: world Y (default
 *     = ground sample at x/z); ry: yaw radians; s: uniform scale.
 *   - GLB files live next to the manifests; use a per-agent file prefix
 *     (e.g. `a3_hawa_screen.glb`) so file names never collide.
 *   - Meshes render in layer 0, cast shadows, frustum-culled per chunk.
 *   - Missing manifests or files = silent no-op (chunk-data heroes from
 *     scripts/pipeline/06_heroes.py remain the baseline system).
 */

import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { prepareSandstone, finishPalace } from "./heritage";
import type { Heightfield } from "./heightfield";

interface HeroItem {
  name: string;
  file: string;
  x: number;
  z: number;
  y?: number;
  ry?: number;
  s?: number;
}

export interface HeroGLBSystem {
  group: THREE.Group;
  ready: Promise<number>;
  update: (camera: THREE.Camera, distance: number, show: boolean) => boolean;
  dispose: () => void;
}

const MANIFESTS = [
  "manifest.json",
  ...Array.from({ length: 10 }, (_, k) => `a${k + 1}.json`),
  "w11.json",
  "w12.json",
  "w13.json",
  "w14.json",
];

// Preserve animated, instanced and multi-material imports as supplied. Static
// Blender exports often contain hundreds of separate pillars with one material.
function consolidate(root: THREE.Group) {
  root.updateMatrixWorld(true);
  const groups = new Map<string, THREE.Mesh[]>();
  let eligible = true;
  root.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (!mesh.isMesh) return;
    mesh.castShadow = mesh.receiveShadow = true;
    if (
      Array.isArray(mesh.material) ||
      mesh.material.transparent ||
      (mesh as THREE.SkinnedMesh).isSkinnedMesh ||
      (mesh as THREE.InstancedMesh).isInstancedMesh ||
      mesh.morphTargetInfluences ||
      mesh.matrixWorld.determinant() <= 0
    ) {
      eligible = false;
      return;
    }
    const g = mesh.geometry;
    const key = mesh.material.uuid + ":" + !!g.index + ":" + Object.keys(g.attributes).sort().join();
    const list = groups.get(key) ?? [];
    list.push(mesh);
    groups.set(key, list);
  });
  if (!eligible) return root;
  const result = new THREE.Group();
  for (const meshes of groups.values()) {
    const parts = meshes.map((mesh) => mesh.geometry.clone().applyMatrix4(mesh.matrixWorld));
    const geometry = parts.length === 1 ? parts[0] : mergeGeometries(parts, false);
    if (!geometry) return root;
    const merged = new THREE.Mesh(geometry, meshes[0].material);
    merged.castShadow = merged.receiveShadow = true;
    result.add(merged);
  }
  return result;
}

function release(root: THREE.Object3D) {
  root.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    mesh.geometry.dispose();
    const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    for (const mat of mats) {
      for (const value of Object.values(mat)) if (value?.isTexture) value.dispose();
      mat.dispose();
    }
  });
}

export function loadHeroGLBs(
  scene: THREE.Scene,
  heightfield: Heightfield,
  manifests: string[] | null = null,
  phase = new THREE.Vector4(),
): HeroGLBSystem {
  const group = new THREE.Group();
  group.name = "heroGLBs";
  scene.add(group);
  const loader = new GLTFLoader();
  const items: (HeroItem & { root?: THREE.Group; requested?: boolean })[] = [];
  let disposed = false;
  let changed = false;
  const ready = Promise.all(
    (manifests ?? MANIFESTS).map(async (name) => {
      try {
        const response = await fetch("/world/heroes/" + name);
        if (!response.ok || disposed) return;
        const file = await response.json();
        if (Array.isArray(file?.items)) items.push(...file.items);
      } catch {
        /* optional area manifest */
      }
    }),
  ).then(() => items.length);
  return {
    group,
    ready,
    update(camera, distance, show) {
      let redraw = changed;
      changed = false;
      group.visible = show;
      for (let i = 0; i < items.length; i++) {
        const item = items[i];
        const dx = item.x - camera.position.x,
          dz = item.z - camera.position.z;
        const d2 = dx * dx + dz * dz;
        if (item.root) {
          const visible = show && d2 < (distance + 90) ** 2;
          if (item.root.visible !== visible) redraw = true;
          item.root.visible = visible;
        } else if (show && !item.requested && d2 < (distance + 180) ** 2) {
          item.requested = true;
          void loader
            .loadAsync("/world/heroes/" + item.file)
            .then((gltf) => {
              if (disposed) {
                release(gltf.scene);
                return;
              }
              const root = gltf.animations.length ? gltf.scene : consolidate(gltf.scene);
              if (item.file.startsWith("a3_") && !gltf.animations.length) {
                const palace = item.file === "a3_hawa_mahal.glb";
                root.traverse((mesh) => {
                  if (!(mesh instanceof THREE.Mesh) || !(mesh.material instanceof THREE.MeshStandardMaterial)) return;
                  const count = prepareSandstone(mesh.geometry, palace);
                  if (palace && count) finishPalace(mesh.material, phase);
                });
              }
              root.position.set(item.x, item.y ?? heightfield.heightAt(item.x, item.z) - 0.4, item.z);
              root.rotation.y = item.ry ?? 0;
              root.scale.setScalar(item.s ?? 1);
              item.root = root;
              group.add(root);
              changed = true;
            })
            .catch((e) => console.warn("[heroGLB] " + item.file, e));
        }
      }
      return redraw;
    },
    dispose() {
      disposed = true;
      release(group);
      group.clear();
      items.length = 0;
      scene.remove(group);
    },
  };
}
