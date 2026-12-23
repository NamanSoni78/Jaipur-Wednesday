#!/usr/bin/env node
// Neon 04: 5x warm frame-time repeat benchmark on potato tier (2 heavy scenes + 1 control).
import { createRequire } from "node:module";
import { writeFileSync } from "node:fs";
import { elev, SLOTS } from "../../v022/poses.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright-core");

const BASE = process.env.BASE || "http://127.0.0.1:3184";
const OUT = process.env.OUT || "/tmp/n04-perf.json";
const REPEATS = Number(process.env.REPEATS || 5);
const EXEC_PATH = process.env.CHROMIUM_PATH;

const SCENES = [
  { id: "ramganj__market__potato__day", x: 2228, z: 1494, h: 8, heading: 0, pitch: -8, slot: "day" },
  { id: "ward15__row__potato__day", x: 156, z: 284, h: 3, heading: 262, pitch: -3, slot: "day" },
  { id: "north_lots__facades__potato__day", x: 153, z: 315, h: 5, heading: 280, pitch: -9, slot: "day" },
];

const launchArgs = [
  "--enable-precise-memory-info",
  "--disable-background-timer-throttling",
  "--enable-webgl",
  "--ignore-gpu-blocklist",
  "--no-sandbox",
  "--disable-dev-shm-usage",
  "--use-gl=angle",
  "--use-angle=gl",
  "--disable-software-rasterizer",
];

const results = [];
for (const sc of SCENES) {
  const y = +(elev(sc.x, sc.z) + sc.h).toFixed(2);
  const t = SLOTS[sc.slot];
  const qs = new URLSearchParams({
    auto: "1",
    pos: `${sc.x},${sc.z}`,
    alt: String(y),
    heading: String(sc.heading),
    pitch: String(sc.pitch),
    tier: "potato",
    t: String(t),
    pr: "1",
    rd: "800",
    doy: "46",
    lunar: "0.41",
  });
  const browser = await chromium.launch({ headless: false, executablePath: EXEC_PATH, args: launchArgs });
  try {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    await page.addInitScript(() => {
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
    await page.goto(`${BASE}/?${qs.toString()}`, { waitUntil: "domcontentloaded", timeout: 90000 });
    const deadline = Date.now() + 120000;
    let lastSig = "", stable = 0;
    while (Date.now() < deadline) {
      await page.waitForTimeout(400);
      const st = await page.evaluate(() => ({
        s: window.__ENGINE_STATS,
        p: window.__PART2_STATS,
        loading: Boolean(document.querySelector(".jw-loading, .jw-title") && getComputedStyle(document.querySelector(".jw-loading, .jw-title")).display !== "none"),
      }));
      if (!st.s || st.loading) continue;
      const sig = `${st.s.chunksR1},${st.s.triangles},${st.p?.activeBatchedMeshes ?? 0}`;
      if (st.s.triangles > 8000 && !st.s.queued && !st.s.inFlight && !st.s.uploadQueueDepth && !(st.p?.uploadQueueDepth ?? 0) && !(st.p?.pendingBuilds ?? 0)) {
        if (sig === lastSig) stable++; else stable = 0;
        lastSig = sig;
        if (stable >= 1) { await page.evaluate(() => window.__qaPause()); break; }
      } else { lastSig = sig; stable = 0; }
    }

    const times = [];
    let draws = 0, tris = 0;
    for (let r = 0; r < REPEATS + 1; r++) {
      const t0 = Date.now();
      const stats = await page.evaluate(() => new Promise((resolve) => {
        window.__qaResume();
        window.__qaOrigRAF(() => {
          window.__qaPause();
          const gl = document.querySelector(".jw-root canvas").getContext("webgl2");
          gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
          resolve({ draws: window.__ENGINE_STATS?.drawCalls ?? 0, tris: window.__ENGINE_STATS?.triangles ?? 0 });
        });
      }));
      const ms = Date.now() - t0;
      if (r > 0) { times.push(ms); draws = stats.draws; tris = stats.tris; }
    }
    const sorted = [...times].sort((a, b) => a - b);
    const median = sorted[Math.floor(sorted.length / 2)];
    results.push({ id: sc.id, draws, tris, samplesMs: times, medianMs: median, minMs: sorted[0], maxMs: sorted.at(-1) });
    console.log(`  ${sc.id}: draws=${draws} tris=${tris} median=${median}ms range=[${sorted[0]}, ${sorted.at(-1)}]`);
  } finally {
    await browser.close();
  }
}
writeFileSync(OUT, JSON.stringify({ base: BASE, repeats: REPEATS, results }, null, 2));
