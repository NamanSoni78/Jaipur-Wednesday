#!/usr/bin/env node
// 5-repeat warm frame-time benchmark (baseline vs final) on window-heavy
// residential scenes + 1 preserved shop control under software Mesa.
import { existsSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { homedir } from "node:os";
import { join } from "node:path";

const require = createRequire(import.meta.url);
let playwright;
for (const c of ["playwright", "playwright-core", join(homedir(), ".local/pw/node_modules/playwright-core")]) {
  try { playwright = require(c); break; } catch {}
}
const { chromium } = playwright;

const BASE_URL = process.env.BASE_URL || "http://127.0.0.2:3165";
const CAND_URL = process.env.CAND_URL || "http://127.0.0.2:3166";
const REPEATS = Number(process.env.REPEATS || 5);
const OUT = process.env.OUT || "research/qa/part6-w7/n05-windows/bench.json";
const EXEC_PATH = existsSync("/usr/bin/chromium") ? "/usr/bin/chromium" : undefined;

const SCENES = [
  { name: "z18_apt_night_potato", preset: "potato", x: -3818.61, y: 67.2, z: 1177.21, heading: 154.9, pitch: 3, t: 21.5 },
  { name: "z18_apt_night_high", preset: "high", x: -3818.61, y: 67.2, z: 1177.21, heading: 154.9, pitch: 3, t: 21.5 },
  { name: "z24_malviya_night_potato", preset: "potato", x: 1963.89, y: 69.3, z: 3218.1, heading: 179.1, pitch: 5, t: 21.5 },
  { name: "ramganj_ctrl_night_potato", preset: "potato", x: 2208, y: 62, z: 1474, heading: 42, pitch: -22, t: 21.5 },
];

async function measureOne(baseUrl, scene) {
  const browser = await chromium.launch({
    headless: false,
    executablePath: EXEC_PATH,
    args: [
      "--disable-background-timer-throttling",
      "--enable-webgl",
      "--ignore-gpu-blocklist",
      "--no-sandbox",
      "--disable-dev-shm-usage",
      "--use-gl=angle",
      "--use-angle=gl",
      "--disable-software-rasterizer",
    ],
  });
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  try {
    const qs = new URLSearchParams({
      auto: "1",
      pos: `${scene.x},${scene.z}`,
      alt: String(scene.y),
      heading: String(scene.heading),
      pitch: String(scene.pitch),
      tier: scene.preset,
      t: String(scene.t),
      pr: "1",
      rd: "800",
      doy: "46",
      lunar: "0.41",
    });
    await page.goto(`${baseUrl}/?${qs.toString()}`, { waitUntil: "domcontentloaded", timeout: 90000 });
    const deadline = Date.now() + 180000;
    let stable = 0, lastSig = "";
    while (Date.now() < deadline) {
      await page.waitForTimeout(400);
      const st = await page.evaluate(() => {
        const s = window.__ENGINE_STATS;
        const p = window.__PART2_STATS;
        const title = document.querySelector(".jw-loading, .jw-title");
        return { s, p, loading: Boolean(title && getComputedStyle(title).display !== "none") };
      });
      if (!st.s || st.loading) continue;
      const sig = `${st.s.chunksR1 + st.s.chunksR2 + st.s.chunksR3},${st.s.triangles},${st.p?.activeBatchedMeshes ?? 0}`;
      if (st.s.triangles > 8000 && !st.s.queued && !st.s.inFlight && !st.s.uploadQueueDepth && !(st.p?.uploadQueueDepth ?? 0) && !(st.p?.pendingBuilds ?? 0)) {
        if (sig === lastSig) stable++; else stable = 0;
        lastSig = sig;
        if (stable >= 1) break;
      } else { lastSig = sig; stable = 0; }
    }
    // Warm up 2 frames, then measure REPEATS frames
    const res = await page.evaluate(async (repeats) => {
      const waitFrame = () => new Promise((r) => requestAnimationFrame(r));
      await waitFrame();
      await waitFrame();
      const times = [];
      for (let i = 0; i < repeats; i++) {
        const t0 = performance.now();
        await waitFrame();
        times.push(Number((performance.now() - t0).toFixed(1)));
      }
      const s = window.__ENGINE_STATS || {};
      const sorted = [...times].sort((a, b) => a - b);
      const med = sorted[Math.floor(sorted.length / 2)];
      return { times, medianMs: med, minMs: sorted[0], maxMs: sorted[sorted.length - 1], draws: s.drawCalls ?? s.calls ?? null, tris: s.triangles ?? null };
    }, REPEATS);
    return res;
  } finally {
    await browser.close();
  }
}

const results = [];
for (const sc of SCENES) {
  const base = await measureOne(BASE_URL, sc);
  const cand = await measureOne(CAND_URL, sc);
  const deltaPct = Number((((cand.medianMs - base.medianMs) / Math.max(1, base.medianMs)) * 100).toFixed(2));
  results.push({ scene: sc.name, preset: sc.preset, base, cand, deltaPct });
  console.log(`${sc.name}: base=${base.medianMs}ms [${base.minMs}..${base.maxMs}] draws=${base.draws} tris=${base.tris} | cand=${cand.medianMs}ms [${cand.minMs}..${cand.maxMs}] draws=${cand.draws} tris=${cand.tris} | delta=${deltaPct}%`);
}
writeFileSync(OUT, JSON.stringify({ repeats: REPEATS, results }, null, 2));
console.log("Wrote", OUT);
