/**
 * Types mirroring docs/SPEC-WORLD-DATA.md, docs/SPEC-TEXTURES.md and
 * docs/SPEC-ENGINE.md. These are the shared contracts between the worker
 * protocol, the streamer and the React shell. Keep in sync with the specs.
 */

// ---------------------------------------------------------------------------
// World data files (SPEC-WORLD-DATA)
// ---------------------------------------------------------------------------

export interface HeightmapInfo {
  file: string;
  res: number;
  hMinAbsM: number;
  hMaxRelM: number;
  unit: string;
  row0: string;
}

export interface WorldManifest {
  version: string;
  worldName: string;
  centerLatLon: [number, number];
  rotationDeg: number;
  sizeM: number;
  chunkSizeM: number;
  gridN: number;
  heightmap: HeightmapInfo;
  minimap: string;
  atlas: string;
  landmarks: string;
  roadClasses: string[];
  roadWidthsM: number[];
  roles: string[];
  roofStyles: string[];
  zoneTypes: string[];
  treeKinds: string[];
  stats: Record<string, number>;
  sources: { name: string; url: string; license: string }[];
}

export interface Landmark {
  n: string;
  tag: string;
  lat: number;
  lon: number;
  x: number;
  z: number;
  hoverM: number;
}

export interface LandmarksFile {
  v: number;
  items: Landmark[];
}

// ---------------------------------------------------------------------------
// Texture atlas (SPEC-TEXTURES)
// ---------------------------------------------------------------------------

export interface AtlasTile {
  x: number;
  y: number;
}

export interface AtlasImages {
  albedo?: string;
  normal?: string;
  rough?: string;
  emissive?: string;
}

export interface AtlasGroup {
  images: AtlasImages;
  gridPx?: number;
  tiles: Record<string, AtlasTile>;
}

export interface AtlasManifest {
  v: number;
  gridPx: number;
  tilePx: number;
  facades: AtlasGroup;
  roofs: AtlasGroup;
  roads: AtlasGroup;
  ground: AtlasGroup;
  water: { normal: string };
  noise: { file: string };
  params: { floorsPerTile: number; floorM: number; facadeTileWorldWidthM: number };
  sources: { asset: string; url: string; license: string }[];
}

// ---------------------------------------------------------------------------
// Worker protocol (SPEC-ENGINE §2)
// ---------------------------------------------------------------------------

export type ChunkRing = 1 | 2 | 3;

export interface GeoArrays {
  pos: Float32Array;
  nor: Float32Array;
  uv: Float32Array;
  col: Float32Array;
  idx: Uint32Array;
}

export interface ChunkProps {
  /** [x, y, z, scale, kind] * n */
  trees: Float32Array;
  /** [x, y, z] * n */
  lights: Float32Array;
  /** [x, y, z] * n (y = roof plane) */
  tanks: Float32Array;
  /** [x, y, z] * n (y = roof plane) */
  chhatris: Float32Array;
}

export interface WorkerDone {
  type: "done";
  i: number;
  j: number;
  ring: ChunkRing;
  /** worker geometry build duration in ms (W13 telemetry) */
  buildMs?: number;
  ground: GeoArrays;
  buildings: GeoArrays;
  /** roof caps + gable slopes — separate atlas (deviation note in report-C) */
  roofs: GeoArrays;
  roads: GeoArrays;
  water: GeoArrays | null;
  props: ChunkProps;
}

export interface WorkerInit {
  type: "init";
  heightBuffer: ArrayBuffer;
  res: number;
  worldSizeM: number;
  manifest: WorldManifest;
  atlas: AtlasManifest;
}

export interface WorkerBuild {
  type: "build";
  i: number;
  j: number;
  ring: ChunkRing;
}

export type WorkerRequest = WorkerInit | WorkerBuild;
export type WorkerResponse = WorkerDone | { type: "error"; i: number; j: number; message: string };

// ---------------------------------------------------------------------------
// Engine settings (persisted to localStorage "jw-settings-v1")
// ---------------------------------------------------------------------------

export interface LayerToggles {
  buildings: boolean;
  roads: boolean;
  water: boolean;
  trees: boolean;
  lights: boolean;
  tanks: boolean;
}

export type QualityTier = "potato" | "low" | "high" | "ultra";

export interface QualityTierConfig {
  id: QualityTier;
  label: string;
  renderDistance: number;
  r1MaxM: number;
  r2MaxM: number;
  /** 0 = full LOD (R1=lod0, R2=lod1, R3=lod2); 1 = shifted (R1=lod1, R2/R3=lod2) */
  lodBias: 0 | 1;
  pixelRatio: number;
  shadows: boolean;
  shadowMapSize: 1024 | 2048 | 4096;
  ao: boolean;
  bloom: boolean;
  smaa: boolean;
  grade: boolean;
  texTileSize: 64 | 128;
  texMaxLayers: number;
  geoCacheMax: number;
  anisotropy: number;
  shadowBoxHalfM: number;
}

/** W31 quality tiers — each tier switches real rendering & streaming strategy */
export const QUALITY_TIERS: Record<QualityTier, QualityTierConfig> = {
  potato: {
    id: "potato",
    label: "POTATO",
    renderDistance: 700,
    r1MaxM: 340,
    r2MaxM: 600,
    lodBias: 1,
    pixelRatio: 0.75,
    shadows: false,
    shadowMapSize: 1024,
    ao: false,
    bloom: false,
    smaa: false,
    grade: false,
    texTileSize: 64,
    texMaxLayers: 256,
    geoCacheMax: 600,
    anisotropy: 1,
    shadowBoxHalfM: 80,
  },
  low: {
    id: "low",
    label: "LOW",
    renderDistance: 1100,
    r1MaxM: 440,
    r2MaxM: 880,
    lodBias: 1,
    pixelRatio: 1.0,
    shadows: true,
    shadowMapSize: 1024,
    ao: false,
    bloom: true,
    smaa: false,
    grade: true,
    texTileSize: 64,
    texMaxLayers: 384,
    geoCacheMax: 900,
    anisotropy: 2,
    shadowBoxHalfM: 96,
  },
  high: {
    id: "high",
    label: "HIGH",
    renderDistance: 1800,
    r1MaxM: 580,
    r2MaxM: 1250,
    lodBias: 0,
    pixelRatio: 1,
    shadows: true,
    shadowMapSize: 2048,
    ao: true,
    bloom: true,
    smaa: true,
    grade: true,
    texTileSize: 64,
    texMaxLayers: 512,
    geoCacheMax: 1400,
    anisotropy: 4,
    shadowBoxHalfM: 130,
  },
  ultra: {
    id: "ultra",
    label: "ULTRA",
    renderDistance: 2400,
    r1MaxM: 680,
    r2MaxM: 1450,
    lodBias: 0,
    pixelRatio: 1.5,
    shadows: true,
    shadowMapSize: 4096,
    ao: true,
    bloom: true,
    smaa: true,
    grade: true,
    texTileSize: 128,
    texMaxLayers: 768,
    geoCacheMax: 2200,
    anisotropy: 8,
    shadowBoxHalfM: 180,
  },
};

export interface EngineSettings {
  /** hours 0-24 */
  timeOfDay: number;
  /** W31 quality tier preset */
  qualityTier?: QualityTier;
  /** W31 LOD bias (0 = normal, 1 = shifted +1 LOD) */
  lodBias?: 0 | 1;
  /** W31 SMAA toggle */
  smaa?: boolean;
  /** render distance in meters (R3 radius), 1200-2600 */
  renderDistance: number;
  /** FogExp2 density 0.00006-0.0004 */
  fogDensity: number;
  /** Canvas pixel ratio. Internal post-FX resolution may adapt independently. */
  pixelRatio: number;
  dynamicResolution?: boolean;
  shadows: boolean;
  /** 1024 | 2048 | 4096 */
  shadowMapSize: 1024 | 2048 | 4096;
  ao: boolean;
  bloom: boolean;
  /** advance time automatically (1 game hour per real minute) */
  dayCycle: boolean;
  layers: LayerToggles;
}

export const DEFAULT_SETTINGS: EngineSettings = {
  timeOfDay: 17.5,
  qualityTier: "high",
  renderDistance: QUALITY_TIERS.high.renderDistance,
  fogDensity: 0.00016,
  pixelRatio: QUALITY_TIERS.high.pixelRatio,
  dynamicResolution: false,
  shadows: true,
  shadowMapSize: 2048,
  ao: true,
  bloom: true,
  dayCycle: false,
  layers: {
    buildings: true,
    roads: true,
    water: true,
    trees: true,
    lights: true,
    tanks: true,
  },
};

export const SETTINGS_KEY = "jw-settings-v1";

// ---------------------------------------------------------------------------
// QA Lab URL parameters (WO-A A3) — client-side overrides for screenshots.
// Parsed ONCE in GameShell from window.location.search and passed into
// createEngine(); every field is optional and absent = exact default
// (production) behavior. Values are pure overrides, never persisted.
// ---------------------------------------------------------------------------

/** explicit camera spawn (?pos=x,z + ?alt= + ?heading=) — beats ?spawn= */
export interface LabSpawnPos {
  /** world meters, x = east */
  x: number;
  /** world meters, z = south */
  z: number;
  /** camera altitude (meters, world Y); default = ground + 60 m hover */
  y?: number;
  /** yaw degrees: 0 = north (-Z), 90 = east (+X) — sky azimuth convention */
  headingDeg?: number;
}

export interface LabParams {
  /** initial time of day, hours 0-24 (?t=17.5); day cycle continues from it */
  t?: number;
  /** renderer device pixel ratio override (?pr=0.75) */
  pr?: number;
  /** render distance in meters -> chunk streaming R3 radius (?rd=1600) */
  rd?: number;
  /** FogExp2 density multiplier vs the sky default (?fog=1.5) */
  fog?: number;
  /** force GTAOPass on/off (?ao=1|0) */
  ao?: boolean;
  /** force UnrealBloomPass on/off (?bloom=1|0) */
  bloom?: boolean;
  /** force shadows on/off (?shadows=1|0) */
  shadows?: boolean;
  /** landmark name substring, case-insensitive, first match (?spawn=hawa) */
  spawn?: string;
  /** explicit spawn — beats ?spawn= */
  pos?: LabSpawnPos;
  /** skip the title-screen click-through (?auto=1) — consumed by GameShell */
  auto?: boolean;
  /** 60 s auto-orbit benchmark path (?bench=1) — logs + downloads JSON snapshot (W13) */
  bench?: boolean;
  /** W31 quality tier override (?tier=potato|low|high|ultra) */
  tier?: QualityTier;
}

// ---------------------------------------------------------------------------
// HUD stats (4 Hz via event bus; snapshot for canvas draws)
// ---------------------------------------------------------------------------

export interface DrawCallsByLayer {
  ground: number;
  buildings: number;
  roofs: number;
  roads: number;
  water: number;
  trees: number;
  lights: number;
  tanks: number;
  other: number;
}

export interface HudStats {
  perf?: import("./performance").FrameMetrics;
  fps: number;
  drawCalls: number;
  triangles: number;
  chunksR1: number;
  chunksR2: number;
  chunksR3: number;
  inFlight: number;
  queued: number;
  x: number;
  y: number;
  z: number;
  lat: number;
  lon: number;
  /** terrain elevation under camera, meters */
  elevation: number;
  speedKmh: number;
  /** hours 0-24 */
  timeOfDay: number;
  /** degrees, 0 = north (compass heading) */
  heading: number;
  /** W13 extended performance telemetry */
  drawCallsByLayer?: DrawCallsByLayer;
  geoMemory?: number;
  texMemory?: number;
  workerBuildAvgMs?: number;
  workerBuildP95Ms?: number;
  uploadQueueDepth?: number;
  maxUploadQueueDepth?: number;
  streamHitches?: number;
  jsHeapMb?: number | null;
  /** W16 (PERF-A): unmasked WebGL adapter string (WEBGL_debug_renderer_info),
   *  so dual-GPU users can verify which adapter the browser actually picked */
  gpu?: string;
  renderScale?: number;
}

export interface BenchSample {
  tS: number;
  fps: number;
  frameMs: number;
  triangles: number;
  drawCalls: number;
  chunksR1: number;
  chunksR2: number;
  chunksR3: number;
  geoMemory: number;
  texMemory: number;
  workerBuildAvgMs: number;
  workerBuildP95Ms: number;
  uploadQueueDepth: number;
  streamHitches: number;
  jsHeapMb: number | null;
}

export interface BenchReport {
  version: string;
  timestamp: string;
  durationS: number;
  settings: {
    renderDistance: number;
    pixelRatio: number;
    shadows: boolean;
    shadowMapSize: number;
    ao: boolean;
    bloom: boolean;
  };
  summary: {
    avgFps: number;
    p05Fps: number;
    avgFrameMs: number;
    p95FrameMs: number;
    avgTriangles: number;
    maxTriangles: number;
    avgDrawCalls: number;
    maxDrawCalls: number;
    drawCallsByLayer: DrawCallsByLayer;
    workerBuildAvgMs: number;
    workerBuildP95Ms: number;
    maxUploadQueueDepth: number;
    streamHitches: number;
    geoMemoryStart: number;
    geoMemoryPeak: number;
    geoMemoryEnd: number;
    jsHeapStartMb: number | null;
    jsHeapPeakMb: number | null;
    jsHeapEndMb: number | null;
  };
  samples: BenchSample[];
}

export interface EngineEventMap {
  progress: { loaded: number; total: number };
  ready: undefined;
  stats: HudStats;
  error: { message: string; fatal?: boolean };
  lock: boolean;
  timeOfDay: number;
  teleportEnd: undefined;
  introDone: undefined;
  benchDone: BenchReport;
}

export type EngineEvent = keyof EngineEventMap;
