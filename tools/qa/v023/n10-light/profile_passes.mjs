#!/usr/bin/env node
// Private N10 pass profiler: measures stationary vs moving views, sun changes,
// and shadow-refresh spikes without modifying engine.ts or shared harness files.
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname } from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright-core");

const BASE = process.env.BASE || "http://127.0.0.2:3170";
const OUT = process.env.OUT || "/tmp/n10-profile-base.json";
const EXEC_PATH = process.env.CHROMIUM_PATH || (existsSync("/usr/bin/chromium") ? "/usr/bin/chromium" : undefined);

const SCENES = [
  { name: "hillside_alley", x: 157, z: 359, y: 17, heading: 355, pitch: -37, tier: "high", t: 10.5 },
  { name: "north_lots_ridge", x: 345, z: 227, y: 65.62, heading: 125, pitch: -20, tier: "high", t: 10.5 },
  { name: "tonk_road_pier", x: 968, z: 3644, y: 51.0, heading: 166, pitch: -5, tier: "high", t: 17.45 },
  { name: "hillside_alley_potato", x: 157, z: 359, y: 17, heading: 355, pitch: -37, tier: "potato", t: 10.5 },
];

const launchArgs = [
  "--enable-precise-memory-info",
  "--disable-background-timer-throttling",
  "--enable-webgl",
  "--ignore-gpu-blocklist",
  "--no-sandbox",
  "--disable-dev-shm-usage",
];
if (process.env.MESA) launchArgs.push("--use-gl=angle", "--use-angle=gl", "--disable-software-rasterizer");
else launchArgs.push("--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader");

async function stepFrame(page) {
  const t0 = Date.now();
  const data = await page.evaluate(
    () =>
      new Promise((resolve) => {
        if (window.__qaResume) window.__qaResume();
        window.__qaOrigRAF(() => {
          window.__qaPause();
          const canvas = document.querySelector(".jw-root canvas");
          const gl = canvas.getContext("webgl2");
          gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
          resolve({
            stats: window.__ENGINE_STATS ? { ...window.__ENGINE_STATS } : null,
            planar: window.__jwSky?.getState?.()?.planar ?? null,
            night: window.__NIGHT_LIGHTS_DEBUG ? { ...window.__NIGHT_LIGHTS_DEBUG } : null,
          });
        });
      }),
  );
  return { ms: Date.now() - t0, ...data };
}

const results = [];

const only = process.env.ONLY ? new Set(process.env.ONLY.split(",")) : null;
for (const sc of SCENES) {
  if (only && !only.has(sc.name)) continue;
  const browser = await chromium.launch({ headless: !process.env.MESA, executablePath: EXEC_PATH, args: launchArgs });
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  await page.addInitScript(() => {
    let seed = 0x4a575022;
    Math.random = () => {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      return seed / 4294967296;
    };
    const origRAF = window.requestAnimationFrame.bind(window);
    window.__qaOrigRAF = origRAF;
    window.__qaPaused = false;
    window.__qaQueued = [];
    window.requestAnimationFrame = (cb) => {
      if (window.__qaPaused) {
        window.__qaQueued.push(cb);
        return 0;
      }
      return origRAF(cb);
    };
    window.__qaPause = () => { window.__qaPaused = true; };
    window.__qaResume = () => {
      if (!window.__qaPaused) return;
      window.__qaPaused = false;
      const q = window.__qaQueued.splice(0);
      for (const cb of q) origRAF(cb);
    };
  });

  const qs = new URLSearchParams({
    auto: "1", pos: `${sc.x},${sc.z}`, alt: String(sc.y),
    heading: String(sc.heading), pitch: String(sc.pitch),
    tier: sc.tier, t: String(sc.t), pr: "1", rd: "800", doy: "46", lunar: "0.41",
  });
  await page.goto(`${BASE}/?${qs.toString()}`, { waitUntil: "domcontentloaded", timeout: 90000 });

  const deadline = Date.now() + 240_000;
  let stable = 0, lastSig = "";
  while (Date.now() < deadline) {
    await page.waitForTimeout(500);
    const st = await page.evaluate(() => {
      const s = window.__ENGINE_STATS;
      const p = window.__PART2_STATS;
      const title = document.querySelector(".jw-loading, .jw-title");
      return { s, p, loading: Boolean(title && getComputedStyle(title).display !== "none") };
    });
    if (!st.s || st.loading) continue;
    const sig = `${st.s.chunksR1},${st.s.triangles},${st.p?.activeBatchedMeshes ?? 0},${st.p?.uploadQueueDepth ?? 0},${st.s.uploadQueueDepth}`;
    if (st.s.triangles > 8000 && !st.s.queued && !st.s.inFlight && !st.s.uploadQueueDepth && !(st.p?.uploadQueueDepth ?? 0) && !(st.p?.pendingBuilds ?? 0)) {
      if (sig === lastSig) stable++;
      else stable = 0;
      lastSig = sig;
      if (stable >= 1) {
        await page.evaluate(() => window.__qaPause());
        break;
      }
    } else {
      lastSig = sig;
      stable = 0;
    }
  }

  // 1. Stationary warm frames (4 frames)
  const stationary = [];
  for (let i = 0; i < 4; i++) stationary.push(await stepFrame(page));

  // 2. Camera move (+6m forward -> triggers shadow refresh on throttle)
  const moving = [];
  for (let i = 1; i <= 5; i++) {
    await page.evaluate(({ x, y, z, heading, pitch, step }) => {
      window.__jwSky.setCameraPos(x + step * 3, y, z, heading, pitch);
    }, { ...sc, step: i });
    moving.push(await stepFrame(page));
  }

  // 3. Sun time change (day -> golden -> night)
  const sunChange = [];
  for (const nt of [17.45, 21.5]) {
    await page.evaluate(({ t }) => {
      window.__jwSky.setTime(t);
      window.__jwSky.refreshEnv?.();
    }, { t: nt });
    const f1 = await stepFrame(page);
    const f2 = await stepFrame(page);
    sunChange.push({ t: nt, first: { ms: f1.ms, draws: f1.stats?.drawCalls, tris: f1.stats?.triangles, planar: f1.planar?.renders }, second: { ms: f2.ms, draws: f2.stats?.drawCalls, tris: f2.stats?.triangles, planar: f2.planar?.renders } });
  }

  const row = {
    scene: sc.name,
    tier: sc.tier,
    stationary: stationary.map((f) => ({ ms: f.ms, draws: f.stats?.drawCalls, tris: f.stats?.triangles, planar: f.planar?.renders })),
    moving: moving.map((f) => ({ ms: f.ms, draws: f.stats?.drawCalls, tris: f.stats?.triangles, planar: f.planar?.renders })),
    sunChange,
  };
  results.push(row);
  console.log(JSON.stringify(row));
  await browser.close();
}

mkdirSync(dirname(OUT), { recursive: true });
writeFileSync(OUT, JSON.stringify(results, null, 2));
console.log("Wrote profile to", OUT);
