/**
 * heroGLB.ts — V0.11: hand-authored hero landmark meshes (Mech3D / Blender
 * GLB exports) dropped into `public/world/heroes/`.
 *
 * Contract (SPEC-ENGINE §9):
 *   public/world/heroes/manifest.json
 *     { "v": 1, "items": [ { "name", "file", "x", "z", "y"?, "ry"?, "s"? } ] }
 *   - x/z: world meters (same frame as landmarks.json); y: world Y (default
 *     = ground sample at x/z); ry: yaw radians; s: uniform scale.
 *   - Meshes render in layer 0, cast shadows, frustum-culled per chunk.
 *   - Missing manifest or files = silent no-op (chunk-data heroes from
 *     scripts/pipeline/06_heroes.py remain the baseline system).
 */

import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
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
  dispose: () => void;
}

export function loadHeroGLBs(
  scene: THREE.Scene,
  heightfield: Heightfield,
): HeroGLBSystem {
  const group = new THREE.Group();
  group.name = "heroGLBs";

  const ready = fetch("/world/heroes/manifest.json")
    .then((r) => (r.ok ? r.json() : null))
    .then(async (manifest: { v: number; items: HeroItem[] } | null) => {
      if (!manifest || !Array.isArray(manifest.items) || manifest.items.length === 0) {
        return 0;
      }
      const loader = new GLTFLoader();
      let loaded = 0;
      for (const item of manifest.items) {
        try {
          const gltf = await loader.loadAsync(`/world/heroes/${item.file}`);
          const root = gltf.scene;
          const y = item.y ?? (heightfield.heightAt(item.x, item.z) - 0.4);
          root.position.set(item.x, y, item.z);
          root.rotation.y = item.ry ?? 0;
          const s = item.s ?? 1;
          root.scale.setScalar(s);
          root.traverse((o) => {
            if ((o as THREE.Mesh).isMesh) {
              o.castShadow = true;
              o.receiveShadow = true;
            }
          });
          group.add(root);
          loaded++;
        } catch (e) {
          console.warn(`[heroGLB] failed to load ${item.file}`, e);
        }
      }
      if (group.children.length > 0) scene.add(group);
      return loaded;
    })
    .catch(() => 0);

  return {
    group,
    ready,
    dispose() {
      group.traverse((o) => {
        const m = o as THREE.Mesh;
        if (m.isMesh) {
          m.geometry.dispose();
          const mats = Array.isArray(m.material) ? m.material : [m.material];
          for (const mat of mats) mat.dispose();
        }
      });
      scene.remove(group);
    },
  };
}
