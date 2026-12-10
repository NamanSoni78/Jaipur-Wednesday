/**
 * manifest.ts — fetch + validate world.json / manifest.json, atlas.json,
 * landmarks.json (SPEC-WORLD-DATA §3, SPEC-TEXTURES §6).
 *
 * All paths are resolved against document.baseURI so the app also works when
 * served behind a path-prefixed gateway.
 */

import type { AtlasManifest, LandmarksFile, WorldManifest } from "./types";

export interface WorldFiles {
  manifest: WorldManifest;
  atlas: AtlasManifest;
  landmarks: LandmarksFile;
}

function resolveUrl(path: string): string {
  return new URL(path.replace(/^\//, ""), document.baseURI).href;
}

async function fetchJson<T>(path: string): Promise<T> {
  const res = await fetch(resolveUrl(path));
  if (!res.ok) {
    throw new Error(`Failed to load ${path}: HTTP ${res.status} ${res.statusText}`);
  }
  try {
    return (await res.json()) as T;
  } catch (err) {
    throw new Error(`Failed to parse ${path}: ${(err as Error).message}`);
  }
}

export async function loadWorldFiles(): Promise<WorldFiles> {
  const manifest = await fetchJson<WorldManifest>("world/manifest.json");
  if (!manifest || typeof manifest.sizeM !== "number" || typeof manifest.gridN !== "number") {
    throw new Error("manifest.json is missing required fields (sizeM / gridN)");
  }
  const atlas = await fetchJson<AtlasManifest>(`world/${manifest.atlas}`);
  const landmarks = await fetchJson<LandmarksFile>(`world/${manifest.landmarks}`);
  if (!atlas || !atlas.facades || !atlas.facades.tiles) {
    throw new Error("atlas.json is missing the facades tile table");
  }
  return { manifest, atlas, landmarks };
}

export { resolveUrl };

/**
 * Inverse of the pipeline transform (SPEC-WORLD-DATA §1.6):
 * world X/Z (east/south axes) -> lat/lon. Used by the stats HUD.
 */
export function worldToLatLon(
  manifest: WorldManifest,
  x: number,
  z: number,
): { lat: number; lon: number } {
  const [cLat, cLon] = manifest.centerLatLon;
  const theta = (-manifest.rotationDeg * Math.PI) / 180; // +theta in radians
  const cos = Math.cos(theta);
  const sin = Math.sin(theta);
  // y_n = -Z ; rotate axis-aligned frame back by +theta to true east/north
  const de = cos * x + sin * -z;
  const dn = -sin * x + cos * -z;
  const lat = cLat + dn / 111320;
  const lon = cLon + de / (111320 * Math.cos((cLat * Math.PI) / 180));
  return { lat, lon };
}
