"use client";

/**
 * GameShell.tsx — React HUD shell (SPEC-ENGINE §8).
 *
 * Owns the <canvas>, mounts the Engine, subscribes to its event bus.
 * React state updates are throttled to the engine's 4 Hz stats events;
 * the compass strip / speed / clock are updated via direct DOM writes in a
 * rAF loop (never per-frame setState).
 *
 * No emojis — icons are inline SVG or plain glyphs. Theme: dark glass +
 * amber accent (globals.css).
 */

import { useCallback, useEffect, useRef, useState } from "react";
import type { Engine } from "@/engine/engine";
import { createEngine } from "@/engine/engine";
import type {
  BenchReport,
  EngineSettings,
  HudStats,
  LabParams,
  Landmark,
  LayerToggles,
} from "@/engine/types";
import { SETTINGS_KEY } from "@/engine/types";

type Phase = "loading" | "title" | "entered";

/* ------------------------------ helpers ------------------------------ */

const PX_PER_DEG = 3.4;
const COMPASS_LABELS: Record<number, string> = {
  0: "N",
  45: "NE",
  90: "E",
  135: "SE",
  180: "S",
  225: "SW",
  270: "W",
  315: "NW",
};
const CARDINALS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"];

interface Tick {
  deg: number;
  label: string | null;
  major: boolean;
}
const TICKS: Tick[] = [];
for (let deg = -180; deg <= 540; deg += 15) {
  const norm = ((deg % 360) + 360) % 360;
  TICKS.push({ deg, label: COMPASS_LABELS[norm] ?? null, major: norm % 45 === 0 });
}

const TAG_ORDER = [
  "monument",
  "fort",
  "palace",
  "temple",
  "museum",
  "market",
  "gate",
  "park",
  "lake",
  "transit",
  "civic",
];
const TAG_LABELS: Record<string, string> = {
  monument: "Monuments",
  fort: "Forts",
  palace: "Palaces",
  temple: "Temples",
  museum: "Museums",
  market: "Markets",
  gate: "Gates",
  park: "Parks",
  lake: "Lakes",
  transit: "Transit",
  civic: "Civic",
};

function fmtClock(hours: number): string {
  const h = Math.floor(((hours % 24) + 24) % 24);
  const m = Math.floor((hours - Math.floor(hours)) * 60);
  return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}`;
}

type QualityPresetId = "potato" | "balanced" | "cinema";

const QUALITY_PRESETS: Record<
  QualityPresetId,
  {
    label: string;
    patch: Pick<
      EngineSettings,
      "renderDistance" | "pixelRatio" | "ao" | "bloom" | "shadows" | "shadowMapSize"
    >;
  }
> = {
  potato: {
    label: "POTATO",
    patch: {
      renderDistance: 600,
      pixelRatio: 1,
      ao: false,
      bloom: true,
      shadows: false,
      shadowMapSize: 1024,
    },
  },
  balanced: {
    label: "BALANCED",
    patch: {
      renderDistance: 1000,
      pixelRatio: 1,
      ao: true,
      bloom: true,
      shadows: true,
      shadowMapSize: 2048,
    },
  },
  cinema: {
    label: "CINEMA",
    patch: {
      renderDistance: 2000,
      pixelRatio: 1.5,
      ao: true,
      bloom: true,
      shadows: true,
      shadowMapSize: 2048,
    },
  },
};

function matchesPreset(s: EngineSettings, id: QualityPresetId): boolean {
  const p = QUALITY_PRESETS[id].patch;
  return (
    s.renderDistance === p.renderDistance &&
    s.pixelRatio === p.pixelRatio &&
    s.ao === p.ao &&
    s.bloom === p.bloom &&
    s.shadows === p.shadows &&
    (!p.shadows || s.shadowMapSize === p.shadowMapSize)
  );
}

function fmtNum(n: number): string {
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1)}M`;
  if (n >= 1_000) return `${(n / 1_000).toFixed(1)}K`;
  return String(Math.round(n));
}

/** W16 (PERF-A): integrated Intel graphics detection for the GPU hint —
 *  if this matches, the browser picked the integrated adapter and a
 *  dedicated GPU (if present) is going unused. */
const INTEL_IGPU_RE = /intel.*(uhd|iris|hd graphics)/i;

/* --------------------------- QA Lab params --------------------------- */

/**
 * QA Lab URL parameters (WO-A A3). Parsed ONCE (client only — called inside
 * a useEffect) and passed into createEngine. Absent/invalid params = exact
 * default behavior; ?auto=1 additionally bypasses the title click-through.
 */
function parseLabParams(search: string): LabParams | null {
  if (!search || search === "?") return null;
  const q = new URLSearchParams(search);
  const num = (key: string, min: number, max: number): number | undefined => {
    const raw = q.get(key);
    if (raw === null || raw.trim() === "") return undefined;
    const v = Number(raw);
    if (!Number.isFinite(v)) return undefined;
    return Math.min(max, Math.max(min, v));
  };
  const flag = (key: string): boolean | undefined => {
    const raw = q.get(key);
    if (raw === null) return undefined;
    if (raw === "1" || raw.toLowerCase() === "true") return true;
    if (raw === "0" || raw.toLowerCase() === "false") return false;
    return undefined;
  };
  const lab: LabParams = {};
  const t = num("t", 0, 24);
  if (t !== undefined) lab.t = t;
  const pr = num("pr", 0.25, 4);
  if (pr !== undefined) lab.pr = pr;
  const rd = num("rd", 80, 2600);
  if (rd !== undefined) lab.rd = rd;
  const fog = num("fog", 0, 100);
  if (fog !== undefined) lab.fog = fog;
  const ao = flag("ao");
  if (ao !== undefined) lab.ao = ao;
  const bloom = flag("bloom");
  if (bloom !== undefined) lab.bloom = bloom;
  const shadows = flag("shadows");
  if (shadows !== undefined) lab.shadows = shadows;
  const spawn = q.get("spawn");
  if (spawn && spawn.trim() !== "") lab.spawn = spawn.trim();
  const posRaw = q.get("pos");
  if (posRaw && posRaw.trim() !== "") {
    const parts = posRaw.split(",").map((s) => Number(s.trim()));
    if (parts.length === 2 && parts.every((v) => Number.isFinite(v))) {
      const alt = num("alt", -100, 3000);
      const heading = num("heading", -3600, 3600);
      lab.pos = {
        x: parts[0],
        z: parts[1],
        ...(alt !== undefined ? { y: alt } : {}),
        ...(heading !== undefined ? { headingDeg: heading } : {}),
      };
    }
  }
  const auto = flag("auto");
  if (auto !== undefined) lab.auto = auto;
  const bench = flag("bench");
  if (bench !== undefined) lab.bench = bench;
  if (Object.keys(lab).length === 0) return null; // only unknown params
  return lab;
}

/* ------------------------------- icons ------------------------------- */

function IconSettings() {
  return (
    <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
      <path
        d="M2 4h12M2 8h12M2 12h12"
        stroke="currentColor"
        strokeWidth="1.5"
        fill="none"
      />
      <circle cx="6" cy="4" r="2" fill="currentColor" />
      <circle cx="11" cy="8" r="2" fill="currentColor" />
      <circle cx="5" cy="12" r="2" fill="currentColor" />
    </svg>
  );
}

function IconTravel() {
  return (
    <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
      <path
        d="M8 1.5c-2.5 0-4.5 2-4.5 4.5C3.5 9.5 8 14.5 8 14.5s4.5-5 4.5-8.5C12.5 3.5 10.5 1.5 8 1.5z"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.5"
      />
      <circle cx="8" cy="6" r="1.6" fill="currentColor" />
    </svg>
  );
}

function IconHelp() {
  return (
    <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
      <path
        d="M5.6 5.8c0-1.4 1.1-2.4 2.4-2.4s2.4 1 2.4 2.3c0 1.9-2.4 1.9-2.4 3.9"
        stroke="currentColor"
        strokeWidth="1.5"
        fill="none"
      />
      <circle cx="8" cy="12.4" r="1" fill="currentColor" />
    </svg>
  );
}

/* ------------------------------ component ------------------------------ */

export default function GameShell() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const hudRootRef = useRef<HTMLDivElement>(null);
  const engineRef = useRef<Engine | null>(null);
  const settingsRef = useRef<EngineSettings | null>(null);
  const compassTrackRef = useRef<HTMLDivElement>(null);
  const headingTextRef = useRef<HTMLSpanElement>(null);
  const speedTextRef = useRef<HTMLSpanElement>(null);
  const clockTextRef = useRef<HTMLSpanElement>(null);

  const [phase, setPhase] = useState<Phase>("loading");
  const [progress, setProgress] = useState({ loaded: 0, total: 1 });
  const [error, setError] = useState<string | null>(null);
  const [stats, setStats] = useState<HudStats | null>(null);
  const [locked, setLocked] = useState(false);
  const [landmarks, setLandmarks] = useState<Landmark[]>([]);
  const [settings, setSettingsState] = useState<EngineSettings | null>(null);
  const [engine, setEngine] = useState<Engine | null>(null);
  const [showSettings, setShowSettings] = useState(false);
  const [showTravel, setShowTravel] = useState(false);
  const [showHelp, setShowHelp] = useState(true);
  const [benchReport, setBenchReport] = useState<BenchReport | null>(null);
  const [showPerf, setShowPerf] = useState(false);
  const [gradeOn, setGradeOn] = useState(true);

  /* ------------------------ engine lifecycle ------------------------ */
  useEffect(() => {
    const canvas = canvasRef.current;
    const hudRoot = hudRootRef.current;
    if (!canvas || !hudRoot) return;
    let cancelled = false;

    // QA Lab: parse the URL once, before engine creation (pure overrides)
    const lab = parseLabParams(window.location.search);
    if (lab) console.info("[qa-lab] params active:", lab);

    // Strict Mode tears down its first effect synchronously. Let that cleanup
    // cancel boot before either renderer can claim the same canvas and hooks.
    Promise.resolve().then(() => cancelled ? null : createEngine(canvas, hudRoot, lab ?? undefined))
      .then((eng) => {
        if (!eng) return;
        if (cancelled) {
          eng.dispose();
          return;
        }
        engineRef.current = eng;
        setEngine(eng);
        const initial = eng.getSettings();
        settingsRef.current = initial;
        setSettingsState(initial);
        setLandmarks(eng.getLandmarks());
        const qGrade = new URLSearchParams(window.location.search).get("grade");
        if (qGrade === "0" || qGrade === "false") {
          eng.setColorGradeEnabled(false);
          setGradeOn(false);
        } else {
          setGradeOn(eng.getColorGradeEnabled());
        }

        eng.on("progress", (p) => setProgress(p));
        // QA Lab: ?auto=1 or ?bench=1 bypasses the title-screen click-through
        eng.on("ready", () => setPhase(lab?.auto || lab?.bench ? "entered" : "title"));
        eng.on("lock", (l) => setLocked(l));
        eng.on("error", (e) => setError(e.message));
        eng.on("benchDone", (r) => setBenchReport(r));
        eng.on("stats", (s) => {
          setStats(s);
          const cur = settingsRef.current;
          if (cur && cur.dayCycle && Math.abs(cur.timeOfDay - s.timeOfDay) > 0.05) {
            const next = { ...cur, timeOfDay: s.timeOfDay };
            settingsRef.current = next;
            setSettingsState(next);
          }
        });
        eng.start();
      })
      .catch((err: unknown) => {
        if (!cancelled) setError(err instanceof Error ? err.message : String(err));
      });

    return () => {
      cancelled = true;
      engineRef.current?.dispose();
      engineRef.current = null;
    };
  }, []);

  /* --------------------- smooth HUD widgets (rAF) --------------------- */
  useEffect(() => {
    if (phase !== "entered") return;
    let raf = 0;
    const tick = () => {
      raf = requestAnimationFrame(tick);
      const eng = engineRef.current;
      if (!eng) return;
      const snap = eng.getSnapshot();
      if (compassTrackRef.current) {
        const center = compassTrackRef.current.parentElement?.clientWidth ?? 340;
        compassTrackRef.current.style.transform = `translateX(${
          center / 2 - (snap.heading + 180) * PX_PER_DEG
        }px)`;
      }
      if (headingTextRef.current) {
        const card = CARDINALS[Math.round(snap.heading / 45) % 8];
        headingTextRef.current.textContent = `${card} ${String(
          Math.round(snap.heading),
        ).padStart(3, "0")}`;
      }
      if (speedTextRef.current) {
        speedTextRef.current.textContent = String(Math.round(snap.speedKmh));
      }
      if (clockTextRef.current) {
        clockTextRef.current.textContent = fmtClock(snap.timeOfDay);
      }
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [phase]);

  /* --------------------------- hotkeys --------------------------- */
  useEffect(() => {
    if (phase !== "entered") return;
    const onKey = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement | null)?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      if (process.env.NODE_ENV === "development" && e.code === "F3") {
        e.preventDefault();
        if (!e.repeat) setShowPerf(v => !v);
      } else if (e.code === "KeyM") {
        engineRef.current?.toggleBigMap();
      } else if (e.code === "KeyH") {
        setShowHelp((v) => !v);
      } else if (e.code === "KeyF") {
        setShowTravel((v) => !v);
      } else if (e.code === "Escape") {
        setShowSettings(false);
        setShowTravel(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [phase]);

  /* --------------------------- settings --------------------------- */
  const applySetting = useCallback(
    <K extends keyof EngineSettings>(key: K, value: EngineSettings[K]) => {
      const cur = settingsRef.current;
      if (!cur) return;
      const next = { ...cur, [key]: value };
      settingsRef.current = next;
      setSettingsState(next);
      engineRef.current?.applySettings(next);
      try {
        localStorage.setItem(SETTINGS_KEY, JSON.stringify(next));
      } catch {
        // private mode: settings just will not persist
      }
    },
    [],
  );

  const applyLayer = useCallback(
    (key: keyof LayerToggles, value: boolean) => {
      const cur = settingsRef.current;
      if (!cur) return;
      const next: EngineSettings = { ...cur, layers: { ...cur.layers, [key]: value } };
      settingsRef.current = next;
      setSettingsState(next);
      engineRef.current?.applySettings(next);
      try {
        localStorage.setItem(SETTINGS_KEY, JSON.stringify(next));
      } catch {
        // ignore
      }
    },
    [],
  );

  const applyPreset = useCallback((id: QualityPresetId) => {
    const cur = settingsRef.current;
    if (!cur) return;
    const next: EngineSettings = { ...cur, ...QUALITY_PRESETS[id].patch };
    settingsRef.current = next;
    setSettingsState(next);
    engineRef.current?.applySettings(next);
    try {
      localStorage.setItem(SETTINGS_KEY, JSON.stringify(next));
    } catch {
      // ignore
    }
  }, []);

  const downloadBench = useCallback(() => {
    if (!benchReport) return;
    const blob = new Blob([JSON.stringify(benchReport, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `jw-bench-rd${benchReport.settings.renderDistance}.json`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }, [benchReport]);

  const onEnter = () => {
    engine?.enter();
    setPhase("entered");
  };

  const travelTo = (l: Landmark) => {
    engine?.teleportToLandmark(l);
    setShowTravel(false);
  };

  const groups: { tag: string; label: string; items: Landmark[] }[] = [];
  {
    const map = new Map<string, Landmark[]>();
    for (const l of landmarks) {
      const arr = map.get(l.tag) ?? [];
      arr.push(l);
      map.set(l.tag, arr);
    }
    for (const tag of TAG_ORDER) {
      const items = map.get(tag);
      if (!items || items.length === 0) continue;
      groups.push({ tag, label: TAG_LABELS[tag] ?? tag.toUpperCase(), items });
    }
    for (const [tag, items] of map) {
      if (!TAG_ORDER.includes(tag)) {
        groups.push({ tag, label: TAG_LABELS[tag] ?? tag.toUpperCase(), items });
      }
    }
  }

  const pct = Math.min(
    100,
    Math.round((progress.loaded / Math.max(1, progress.total)) * 100),
  );

  return (
    <div className="jw-root">
      <canvas ref={canvasRef} className="jw-canvas" />

      {/* minimap module mounts its own DOM here (mini + big map) */}
      <div ref={hudRootRef} />

      {process.env.NODE_ENV === "development" && showPerf && stats?.perf ? (
        <aside aria-label="Frame diagnostics" style={{
          position:"absolute",right:16,top:92,zIndex:40,background:"rgba(10,18,32,.91)",
          borderLeft:"3px solid #6fe5d1",padding:"12px 16px",color:"#e3f3ff",pointerEvents:"none",
          font:"12px/1.7 ui-monospace, monospace",fontVariantNumeric:"tabular-nums",
        }}>
          <strong style={{color:"#6fe5d1"}}>F3 · {stats.perf.backend} · {stats.fps} FPS</strong>
          <div>Frame p50 {stats.perf.p50} · p99 {stats.perf.p99} ms</div>
          <div>{fmtNum(stats.drawCalls)} calls · {fmtNum(stats.triangles)} tris</div>
          <div>Geometry {stats.perf.geometry} · Texture {stats.perf.texture} MiB</div>
          <div>Atlas {stats.perf.atlas} · Renderbuffers {stats.perf.targets} MiB</div>
          <div>WASM {stats.perf.wasm} · Cull {stats.perf.cull} ms</div>
          <div>Mesh pages {stats.perf.pages} MiB · Jobs {stats.perf.queue}</div>
          <div>Queued {stats.queued} · Uploads {(stats.uploadQueueDepth ?? 0) + stats.perf.uploads}</div>
          <div>Heap {stats.jsHeapMb ?? "?"} MiB · {stats.perf.gc === null ?
            "GC unavailable · heap drops " + stats.perf.heapDrops : "GC pauses " + stats.perf.gc}</div>
        </aside>
      ) : null}

      {/* ---------------- title / loading ---------------- */}
      {phase !== "entered" && !error ? (
        <div className="jw-title">
          <div className="jw-title-inner">
            <div className="jw-kicker">8 x 8 KM / REAL DATA / V0.1</div>
            <h1 className="jw-title-heading">JAIPUR WEDNESDAY</h1>
            <div className="jw-title-sub">V0.1 — THE WORLD</div>
            <div className="jw-progress">
              <div className="jw-progress-bar" style={{ width: `${pct}%` }} />
            </div>
            <div className="jw-progress-label">
              {phase === "loading"
                ? `STREAMING WORLD — ${progress.loaded} / ${progress.total} CHUNKS`
                : "WORLD READY"}
            </div>
            {phase === "title" ? (
              <button type="button" className="jw-enter" onClick={onEnter}>
                CLICK TO ENTER
              </button>
            ) : (
              <div className="jw-enter jw-enter-wait">CLICK TO ENTER</div>
            )}
          </div>
          <div className="jw-attr jw-attr-title">
            Map data © OpenStreetMap contributors · Copernicus GLO-30 · ambientCG CC0
          </div>
        </div>
      ) : null}

      {/* ---------------- HUD ---------------- */}
      {phase === "entered" && !error ? (
        <div className={`jw-hud${locked ? " jw-locked" : ""}`}>
          {/* stats panel */}
          <div className="jw-panel jw-stats">
            <div className="jw-stats-row jw-stats-big">
              <span className="jw-stat-val">{stats ? stats.fps : "--"}</span>
              <span className="jw-stat-key">FPS</span>
              <span className="jw-stat-val">{stats ? fmtNum(stats.triangles) : "--"}</span>
              <span className="jw-stat-key">TRIS</span>
              <span className="jw-stat-val">{stats ? stats.drawCalls : "--"}</span>
              <span className="jw-stat-key">CALLS</span>
            </div>
            <div className="jw-stats-grid">
              <span>CHUNKS</span>
              <b>
                {stats ? `${stats.chunksR1} / ${stats.chunksR2} / ${stats.chunksR3}` : "--"}
              </b>
              <span>STREAM</span>
              <b>{stats ? `${stats.inFlight} UP / ${stats.queued} Q` : "--"}</b>
              <span>POS</span>
              <b>
                {stats ? `${stats.x} ${stats.z}` : "--"}
              </b>
              <span>LATLON</span>
              <b>
                {stats
                  ? `${stats.lat.toFixed(4)} ${stats.lon.toFixed(4)}`
                  : "--"}
              </b>
              <span>ELEV</span>
              <b>{stats ? `${Math.round(stats.elevation)} m` : "--"}</b>
              <span>SPEED</span>
              <b>
                <span ref={speedTextRef}>0</span> km/h
              </b>
              <span>TIME</span>
              <b>
                <span ref={clockTextRef}>17:30</span>
              </b>
              <span>MEM</span>
              <b>
                {stats
                  ? `${stats.geoMemory ?? 0}G / ${stats.texMemory ?? 0}T${
                      stats.jsHeapMb != null ? ` / ${stats.jsHeapMb}MB` : ""
                    }`
                  : "--"}
              </b>
              <span>BUILD</span>
              <b>
                {stats
                  ? `${stats.workerBuildAvgMs ?? 0} / ${stats.workerBuildP95Ms ?? 0} ms`
                  : "--"}
              </b>
              <span>UPLOAD</span>
              <b>
                {stats
                  ? `${stats.uploadQueueDepth ?? 0} Q / ${stats.streamHitches ?? 0} H`
                  : "--"}
              </b>
              <span>LAYERS</span>
              <b>
                {stats?.drawCallsByLayer
                  ? `G${stats.drawCallsByLayer.ground} B${stats.drawCallsByLayer.buildings} Rf${stats.drawCallsByLayer.roofs} Rd${stats.drawCallsByLayer.roads} W${stats.drawCallsByLayer.water} P${
                      stats.drawCallsByLayer.trees +
                      stats.drawCallsByLayer.lights +
                      stats.drawCallsByLayer.tanks
                    }`
                  : "--"}
              </b>
              <span>GPU</span>
              <b className="jw-stats-gpu" title={stats?.gpu ?? "adapter"}>
                {stats?.gpu ?? "--"}
              </b>
            </div>
            {benchReport ? (
              <div style={{ marginTop: 8 }}>
                <button type="button" className="jw-mini jw-mini-on" onClick={downloadBench}>
                  BENCH DONE ({benchReport.summary.avgFps} FPS) - DOWNLOAD JSON
                </button>
              </div>
            ) : null}
          </div>

          {/* compass */}
          <div className="jw-compass">
            <div className="jw-compass-window" ref={compassTrackRef}>
              {TICKS.map((t) => (
                <span
                  key={t.deg}
                  className={`jw-tick${t.major ? " jw-tick-major" : ""}`}
                  style={{ left: (t.deg + 180) * PX_PER_DEG }}
                >
                  {t.label ? <i>{t.label}</i> : null}
                </span>
              ))}
            </div>
            <div className="jw-compass-center" />
            <span className="jw-compass-heading" ref={headingTextRef}>
              N 000
            </span>
          </div>

          {/* top-right buttons */}
          <div className="jw-topright jw-hide-locked">
            <button
              type="button"
              className="jw-chip"
              onClick={() => {
                setShowTravel((v) => !v);
                setShowSettings(false);
              }}
            >
              <IconTravel />
              FAST TRAVEL
            </button>
            <button
              type="button"
              className="jw-chip"
              onClick={() => {
                setShowSettings((v) => !v);
                setShowTravel(false);
              }}
            >
              <IconSettings />
              SETTINGS
            </button>
            <button
              type="button"
              className="jw-chip"
              onClick={() => setShowHelp((v) => !v)}
            >
              <IconHelp />
              HELP
            </button>
          </div>

          {/* help card */}
          {showHelp ? (
            <div className="jw-panel jw-help jw-hide-locked">
              <div className="jw-help-title">CONTROLS</div>
              <div className="jw-help-grid">
                <span>CLICK</span><b>LOCK MOUSE / SKIP INTRO</b>
                <span>W A S D</span><b>MOVE</b>
                <span>Q / E</span><b>DOWN / UP</b>
                <span>SHIFT</span><b>SPRINT x4</b>
                <span>WHEEL</span><b>BASE SPEED 4-120</b>
                <span>ESC</span><b>RELEASE MOUSE</b>
                <span>M</span><b>BIG MAP</b>
                <span>F</span><b>FAST TRAVEL</b>
                <span>H</span><b>TOGGLE THIS CARD</b>
              </div>
            </div>
          ) : null}

          {/* attribution */}
          <div className="jw-attr">
            Map data © OpenStreetMap contributors · Copernicus GLO-30 · ambientCG CC0
          </div>
        </div>
      ) : null}

      {/* ---------------- fast travel menu ---------------- */}
      {showTravel && phase === "entered" && !error ? (
        <div className="jw-drawer-wrap">
          <div className="jw-panel jw-drawer">
            <div className="jw-drawer-head">
              <span>FAST TRAVEL</span>
              <button
                type="button"
                className="jw-x"
                onClick={() => setShowTravel(false)}
                aria-label="Close fast travel"
              >
                ×
              </button>
            </div>
            <div className="jw-drawer-body">
              {groups.length === 0 ? (
                <div className="jw-drawer-empty">No landmarks loaded.</div>
              ) : (
                groups.map((g) => (
                  <div key={g.tag} className="jw-travel-group">
                    <div className="jw-travel-group-title">{g.label}</div>
                    {g.items.map((l) => (
                      <button
                        key={`${l.n}-${l.x}-${l.z}`}
                        type="button"
                        className="jw-travel-item"
                        onClick={() => travelTo(l)}
                      >
                        {l.n}
                      </button>
                    ))}
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      ) : null}

      {/* ---------------- settings drawer ---------------- */}
      {showSettings && settings && phase === "entered" && !error ? (
        <div className="jw-drawer-wrap">
          <div className="jw-panel jw-drawer">
            <div className="jw-drawer-head">
              <span>SETTINGS</span>
              <button
                type="button"
                className="jw-x"
                onClick={() => setShowSettings(false)}
                aria-label="Close settings"
              >
                ×
              </button>
            </div>
            <div className="jw-drawer-body">
              <div className="jw-set-title">QUALITY PRESET</div>
              <div className="jw-btnrow">
                {(["potato", "balanced", "cinema"] as QualityPresetId[]).map((id) => (
                  <button
                    key={id}
                    type="button"
                    className={`jw-mini${matchesPreset(settings, id) ? " jw-mini-on" : ""}`}
                    onClick={() => applyPreset(id)}
                  >
                    {QUALITY_PRESETS[id].label}
                  </button>
                ))}
              </div>

              <div className="jw-set-title">GPU</div>
              <div className="jw-set-gpu" title={stats?.gpu ?? undefined}>
                {stats?.gpu ?? "--"}
              </div>
              {stats?.gpu && INTEL_IGPU_RE.test(stats.gpu) ? (
                <div className="jw-set-note">
                  Integrated GPU detected — if you have a dedicated GPU, set your
                  browser to High Performance in Windows Settings &gt; System &gt;
                  Display &gt; Graphics.
                </div>
              ) : null}

              <div className="jw-set-title">TIME OF DAY — {fmtClock(settings.timeOfDay)}</div>
              <input
                className="jw-range"
                type="range"
                min={0}
                max={24}
                step={0.1}
                value={settings.timeOfDay}
                onChange={(e) => applySetting("timeOfDay", Number(e.target.value))}
              />
              <div className="jw-btnrow">
                <button type="button" className="jw-mini" onClick={() => applySetting("timeOfDay", 12.0)}>DAY</button>
                <button type="button" className="jw-mini jw-mini-on" onClick={() => applySetting("timeOfDay", 17.5)}>GOLDEN</button>
                <button type="button" className="jw-mini" onClick={() => applySetting("timeOfDay", 19.8)}>DUSK</button>
                <button type="button" className="jw-mini" onClick={() => applySetting("timeOfDay", 22.0)}>NIGHT</button>
              </div>
              <label className="jw-toggle">
                <input
                  type="checkbox"
                  checked={settings.dayCycle}
                  onChange={(e) => applySetting("dayCycle", e.target.checked)}
                />
                <span>AUTO DAY CYCLE (1 H / MIN)</span>
              </label>

              <div className="jw-set-title">
                RENDER DISTANCE — {settings.renderDistance} m
              </div>
              <input
                className="jw-range"
                type="range"
                min={80}
                max={2600}
                step={20}
                value={settings.renderDistance}
                onChange={(e) => applySetting("renderDistance", Number(e.target.value))}
              />

              <div className="jw-set-title">
                FOG — {(settings.fogDensity * 10000).toFixed(1)}e-4
              </div>
              <input
                className="jw-range"
                type="range"
                min={0.00006}
                max={0.0004}
                step={0.00001}
                value={settings.fogDensity}
                onChange={(e) => applySetting("fogDensity", Number(e.target.value))}
              />

              <div className="jw-set-title">PIXEL RATIO</div>
              <div className="jw-btnrow">
                {[1, 1.5, 2].map((pr) => (
                  <button
                    key={pr}
                    type="button"
                    className={`jw-mini${settings.pixelRatio === pr ? " jw-mini-on" : ""}`}
                    onClick={() => applySetting("pixelRatio", pr)}
                  >
                    {pr}x
                  </button>
                ))}
              </div>

              <div className="jw-set-title">SHADOWS</div>
              <div className="jw-btnrow">
                <button
                  type="button"
                  className={`jw-mini${settings.shadows ? " jw-mini-on" : ""}`}
                  onClick={() => applySetting("shadows", !settings.shadows)}
                >
                  {settings.shadows ? "ON" : "OFF"}
                </button>
                <button
                  type="button"
                  className={`jw-mini${settings.shadowMapSize === 1024 ? " jw-mini-on" : ""}`}
                  onClick={() => applySetting("shadowMapSize", 1024)}
                >
                  1024
                </button>
                <button
                  type="button"
                  className={`jw-mini${settings.shadowMapSize === 2048 ? " jw-mini-on" : ""}`}
                  onClick={() => applySetting("shadowMapSize", 2048)}
                >
                  2048
                </button>
                <button
                  type="button"
                  className={`jw-mini${settings.shadowMapSize === 4096 ? " jw-mini-on" : ""}`}
                  onClick={() => applySetting("shadowMapSize", 4096)}
                >
                  4096
                </button>
              </div>

              <div className="jw-set-title">POST FX</div>
              <div className="jw-btnrow">
                <button
                  type="button"
                  className={`jw-mini${settings.ao ? " jw-mini-on" : ""}`}
                  onClick={() => applySetting("ao", !settings.ao)}
                >
                  AO {settings.ao ? "ON" : "OFF"}
                </button>
                <button
                  type="button"
                  className={`jw-mini${settings.bloom ? " jw-mini-on" : ""}`}
                  onClick={() => applySetting("bloom", !settings.bloom)}
                >
                  BLOOM {settings.bloom ? "ON" : "OFF"}
                </button>
                <button
                  type="button"
                  className={`jw-mini${gradeOn ? " jw-mini-on" : ""}`}
                  onClick={() => {
                    const next = !gradeOn;
                    setGradeOn(next);
                    engineRef.current?.setColorGradeEnabled(next);
                  }}
                >
                  GRADE {gradeOn ? "ON" : "OFF"}
                </button>
              </div>

              <div className="jw-set-title">LAYERS</div>
              <div className="jw-layer-grid">
                {(
                  [
                    ["buildings", "BUILDINGS"],
                    ["roads", "ROADS"],
                    ["water", "WATER"],
                    ["trees", "TREES"],
                    ["lights", "LIGHTS"],
                    ["tanks", "ROOF TANKS"],
                  ] as [keyof LayerToggles, string][]
                ).map(([key, label]) => (
                  <label key={key} className="jw-toggle">
                    <input
                      type="checkbox"
                      checked={settings.layers[key]}
                      onChange={(e) => applyLayer(key, e.target.checked)}
                    />
                    <span>{label}</span>
                  </label>
                ))}
              </div>
            </div>
          </div>
        </div>
      ) : null}

      {/* ---------------- error / webgl2 overlay ---------------- */}
      {error ? (
        <div className="jw-error">
          <div className="jw-panel jw-error-panel">
            <div className="jw-error-title">
              {error.startsWith("WebGL2") ? "WEBGL2 NOT AVAILABLE" : "ERROR"}
            </div>
            <div className="jw-error-text">{error}</div>
            <div className="jw-error-hint">
              Try a recent Chrome / Firefox / Edge with hardware acceleration
              enabled.
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}
