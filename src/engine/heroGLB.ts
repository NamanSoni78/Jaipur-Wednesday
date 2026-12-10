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

const MANIFESTS = [
  "manifest.json",
  ...Array.from({ length: 10 }, (_, k) => `a${k + 1}.json`),
  "w11.json",
  "w12.json",
  "w13.json",
  "w14.json",
];

export function loadHeroGLBs(
  scene: THREE.Scene,
  heightfield: Heightfield,
): HeroGLBSystem {
  const group = new THREE.Group();
  group.name = "heroGLBs";

  const ready = (async () => {
    const items: HeroItem[] = [];
    for (const mf of MANIFESTS) {
      try {
        const r = await fetch(`/world/heroes/${mf}`);
        if (!r.ok) continue;
        const m = (await r.json()) as { v: number; items?: HeroItem[] } | null;
        if (m && Array.isArray(m.items)) items.push(...m.items);
      } catch {
        // missing per-agent manifest = no heroes from that agent
      }
    }
    if (items.length === 0) return 0;

    const loader = new GLTFLoader();
    let loaded = 0;
    for (const item of items) {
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
  })();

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
      group.clear();
      scene.remove(group);
    },
  };
}
