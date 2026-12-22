#!/usr/bin/env node
// N06 private QA capture script: holdouts, orbits, 5-frame fwd/rev traverse,
// control poses, and 5x warm repeat performance benchmark.
// Mirrors tools/qa/v023/capture.mjs readiness and telemetry protocol without
// modifying shared harness files.
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright-core");

const env = process.env;
const BASE = env.BASE || "http://127.0.0.1:3217";
const OUT = env.OUT || "/tmp/n06_cap/custom";
const MODE = env.MODE || "holdouts"; // holdouts | traverse | perf
const EXEC_PATH = env.CHROMIUM_PATH || "/tmp/pw-browsers/chromium-1260/chrome-linux64/chrome";
const WIDTH = 1280;
const HEIGHT = 800;

mkdirSync(OUT, { recursive: true });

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

// Pose definitions: [name, x, y, z, heading, pitch, tier, t]
const HOLDOUT_AND_ORBIT_POSES = [
  ["holdout_east__c18_13__high__day", 3299.5, 71.5, 1304.2, 277, -8, "high", 10.5],
  ["holdout_north__c14_6__high__day", 1711.8, 37.5, -1201.2, 9, -8, "high", 10.5],
  ["orbit_tonk__close_driver__high__day", 987.8, 52.8, 3728.0, 8.5, -6, "high", 10.5],
  ["orbit_tonk__oblique_left__high__day", 972.0, 58.0, 3732.0, 52, -16, "high", 10.5],
  ["orbit_tonk__overhead__high__day", 988.0, 92.0, 3735.0, 8.5, -68, "high", 10.5],
  ["control_statue__ring__high__day", 42.0, 56.5, 3920.0, 169, -6, "high", 10.5],
];

// 5-frame forward & 5-frame reverse driver-height traverse along Tonk Road c12_19
const TRAVERSE_POSES = [
  ["traverse_fwd_01__high__day", 986.4, 52.4, 3720.0, 8.5, -5, "high", 10.5],
  ["traverse_fwd_02__high__day", 987.6, 52.8, 3728.0, 8.5, -5, "high", 10.5],
  ["traverse_fwd_03__high__day", 988.8, 53.2, 3736.0, 8.5, -5, "high", 10.5],
  ["traverse_fwd_04__high__day", 990.0, 53.6, 3744.0, 8.5, -5, "high", 10.5],
  ["traverse_fwd_05__high__day", 991.2, 53.7, 3752.0, 8.5, -5, "high", 10.5],
  ["traverse_rev_01__high__day", 991.2, 53.7, 3752.0, 188.5, -5, "high", 10.5],
  ["traverse_rev_02__high__day", 990.0, 53.6, 3744.0, 188.5, -5, "high", 10.5],
  ["traverse_rev_03__high__day", 988.8, 53.2, 3736.0, 188.5, -5, "high", 10.5],
  ["traverse_rev_04__high__day", 987.6, 52.8, 3728.0, 188.5, -5, "high", 10.5],
  ["traverse_rev_05__high__day", 986.4, 52.4, 3720.0, 188.5, -5, "high", 10.5],
];

// 5x warm repeat perf benchmark targets (2 worst scenes + 1 control on potato)
const PERF_POSES = [
  ["perf__west_highway__crossing__potato__day", -1080, 55.01, 3017, 270, -5, "potato", 10.5],
  ["perf__tonk_road__highway__potato__day", 1015, 72.1, 3800, 198, -22, "potato", 10.5],
  ["perf__ramganj__market__potato__day", 2228, 63.2, 1494, 0, -14, "potato", 10.5],
];

async function setupPage(browser) {
  const context = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  await page.addInitScript(() => {
    const origRAF = window.requestAnimationFrame.bind(window);
    let paused = false;
    let queued = [];
    window.__qaOrigRAF = origRAF;
    window.__qaPause = () => { paused = true; };
    window.__qaResume = () => {
      paused = false;
      const list = queued;
      queued = [];
      for (const fn of list) origRAF(fn);
    };
    window.requestAnimationFrame = (fn) => {
      if (paused) { queued.push(fn); return 0; }
      return origRAF(fn);
    };
  });
  return { context, page };
}

async function waitSettled(page) {
  await page.addStyleTag({ content: ".jw-root>:not(canvas),nextjs-portal{visibility:hidden!important}" });
  const deadline = Date.now() + 120_000;
  let stableTicks = 0;
  let lastSig = "";
  while (Date.now() < deadline) {
    await page.waitForTimeout(500);
    const st = await page.evaluate(() => {
      const s = window.__ENGINE_STATS;
      const p = window.__PART2_STATS;
      const title = document.querySelector(".jw-loading, .jw-title");
      return { s, p, loading: Boolean(title && getComputedStyle(title).display !== "none") };
    });
    if (!st.s || st.loading) continue;
    const chunks = st.s.chunksR1 + st.s.chunksR2 + st.s.chunksR3;
    const sig = `${chunks},${st.s.triangles},${st.p?.activeBatchedMeshes ?? 0},${st.p?.uploadQueueDepth ?? 0},${st.s.uploadQueueDepth}`;
    if (
      st.s.triangles > 8000 &&
      !st.s.queued &&
      !st.s.inFlight &&
      !st.s.uploadQueueDepth &&
      !(st.p?.uploadQueueDepth ?? 0) &&
      !(st.p?.pendingBuilds ?? 0)
    ) {
      if (sig === lastSig) stableTicks++;
      else stableTicks = 0;
      lastSig = sig;
      if (stableTicks >= 1) {
        await page.evaluate(() => window.__qaPause());
        return st.s;
      }
    } else {
      lastSig = sig;
      stableTicks = 0;
    }
  }
  throw new Error("Streaming timeout " + lastSig);
}

async function tick(page, n = 1) {
  return page.evaluate(
    (count) =>
      new Promise((resolve) => {
        const t0 = performance.now();
        window.__qaResume();
        let left = count;
        function step() {
          if (--left <= 0) {
            window.__qaPause();
            const canvas = document.querySelector(".jw-root canvas");
            const gl = canvas?.getContext("webgl2");
            if (gl) gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
            const dt = performance.now() - t0;
            const s = window.__ENGINE_STATS || {};
            resolve({ frameMs: +(dt / count).toFixed(1), drawCalls: s.drawCalls ?? 0, triangles: s.triangles ?? 0 });
          } else window.__qaOrigRAF(step);
        }
        window.__qaOrigRAF(step);
      }),
    n,
  );
}

async function capturePose(browser, pose) {
  const [name, x, y, z, heading, pitch, tier, t] = pose;
  const outPng = join(OUT, `${name}.png`);
  const outJson = join(OUT, `${name}.json`);
  if (existsSync(outPng) && existsSync(outJson) && env.FORCE !== "1") {
    console.log(`  [skip] ${name}`);
    return;
  }
  const { context, page } = await setupPage(browser);
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));

  const url = `${BASE}/?auto=1&pos=${x}%2C${z}&alt=${y}&heading=${heading}&pitch=${pitch}&tier=${tier}&t=${t}&pr=1&rd=800&doy=46&lunar=0.41`;
  await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60_000 });
  await waitSettled(page);
  const stats = await tick(page, 1);

  const buf = await page.screenshot({ type: "png" });
  writeFileSync(outPng, buf);
  const sha256 = createHash("sha256").update(buf).digest("hex");
  writeFileSync(
    outJson,
    JSON.stringify({ name, x, y, z, heading, pitch, tier, t, ...stats, sha256, pageErrors: errors.length }, null, 2),
  );
  console.log(`  ${name}: draws=${stats.drawCalls} tris=${stats.triangles} ms=${stats.frameMs} err=${errors.length}`);
  await context.close();
}

async function runPerf(browser) {
  const results = {};
  for (const pose of PERF_POSES) {
    const [name, x, y, z, heading, pitch, tier, t] = pose;
    const { context, page } = await setupPage(browser);
    const url = `${BASE}/?auto=1&pos=${x}%2C${z}&alt=${y}&heading=${heading}&pitch=${pitch}&tier=${tier}&t=${t}&pr=1&rd=800&doy=46&lunar=0.41`;
    await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60_000 });
    await waitSettled(page);
    await tick(page, 1); // warm-up frame
    const samples = [];
    for (let r = 0; r < 5; r++) samples.push(await tick(page, 1));
    const msList = samples.map((s) => s.frameMs).sort((a, b) => a - b);
    const median = msList[Math.floor(msList.length / 2)];
    results[name] = {
      samples: msList,
      medianMs: median,
      minMs: msList[0],
      maxMs: msList[msList.length - 1],
      draws: samples[0].drawCalls,
      tris: samples[0].triangles,
    };
    console.log(`  [perf 5x] ${name}: median=${median}ms range=[${msList[0]}..${msList[4]}]ms draws=${samples[0].drawCalls} tris=${samples[0].triangles}`);
    await context.close();
  }
  writeFileSync(join(OUT, "perf_5x.json"), JSON.stringify(results, null, 2));
}

const browser = await chromium.launch({ executablePath: EXEC_PATH, headless: false, args: launchArgs });
try {
  if (MODE === "holdouts") {
    for (const p of HOLDOUT_AND_ORBIT_POSES) await capturePose(browser, p);
  } else if (MODE === "traverse") {
    for (const p of TRAVERSE_POSES) await capturePose(browser, p);
  } else if (MODE === "perf") {
    await runPerf(browser);
  }
} finally {
  await browser.close();
}
