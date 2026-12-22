#!/usr/bin/env node
// Private N10 verification:
//  1) Forward & reverse traverse across a chunk/LOD boundary (5 ordered frames/dir)
//  2) Multi-angle orbit (front, obliques, rear, overhead) around Tonk Road pier
//  3) 5x repeated performance benchmark on worst 2 scenes (hillside_alley high,
//     tonk_road_pier high) + 1 control (hillside_alley potato) + holdout reload check.
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright-core");

const BASE = process.env.BASE || "http://127.0.0.2:3171";
const OUT = process.env.OUT || "/tmp/n10-cap/verify_n10";
const EXEC_PATH = process.env.CHROMIUM_PATH || (existsSync("/usr/bin/chromium") ? "/usr/bin/chromium" : undefined);

mkdirSync(OUT, { recursive: true });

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

async function waitStable(page) {
  const deadline = Date.now() + 200_000;
  let stable = 0,
    lastSig = "";
  while (Date.now() < deadline) {
    await page.waitForTimeout(400);
    const st = await page.evaluate(() => {
      const s = window.__ENGINE_STATS;
      const p = window.__PART2_STATS;
      const title = document.querySelector(".jw-loading, .jw-title");
      return { s, p, loading: Boolean(title && getComputedStyle(title).display !== "none") };
    });
    if (!st.s || st.loading) continue;
    const sig = `${st.s.chunksR1},${st.s.triangles},${st.p?.activeBatchedMeshes ?? 0},${st.p?.uploadQueueDepth ?? 0},${st.s.uploadQueueDepth}`;
    if (
      st.s.triangles > 8000 &&
      !st.s.queued &&
      !st.s.inFlight &&
      !st.s.uploadQueueDepth &&
      !(st.p?.uploadQueueDepth ?? 0) &&
      !(st.p?.pendingBuilds ?? 0)
    ) {
      if (sig === lastSig) stable++;
      else stable = 0;
      lastSig = sig;
      if (stable >= 2) return;
    } else {
      stable = 0;
      lastSig = sig;
    }
  }
  throw new Error("Timed out waiting for scene stability");
}

async function stepFrame(page) {
  const t0 = Date.now();
  const data = await page.evaluate(
    () =>
      new Promise((resolve) => {
        if (window.__qaResume) window.__qaResume();
        window.__qaOrigRAF(() => {
          window.__qaPause();
          const s = window.__ENGINE_STATS || {};
          resolve({
            draws: s.drawCalls ?? null,
            tris: s.triangles ?? null,
            planar: s.planarWaterDraws ?? 0,
            chunksR1: s.chunksR1 ?? null,
          });
        });
      }),
  );
  return { ms: Date.now() - t0, ...data };
}

async function openPaused(browser, params) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text());
  });
  await page.addInitScript(() => {
    const orig = window.requestAnimationFrame.bind(window);
    window.__qaOrigRAF = orig;
    let paused = false;
    let q = [];
    window.requestAnimationFrame = (cb) => {
      if (paused) {
        q.push(cb);
        return 0;
      }
      return orig(cb);
    };
    window.__qaPause = () => {
      paused = true;
    };
    window.__qaResume = () => {
      if (!paused) return;
      paused = false;
      const list = q.splice(0);
      for (const cb of list) orig(cb);
    };
  });
  const qs = new URLSearchParams({
    auto: "1",
    pos: `${params.x},${params.z}`,
    alt: String(params.y),
    heading: String(params.heading),
    pitch: String(params.pitch),
    tier: params.tier,
    t: String(params.t),
    pr: "1",
    rd: "800",
    doy: "46",
    lunar: "0.41",
  });
  await page.goto(`${BASE}/?${qs.toString()}`, { waitUntil: "domcontentloaded", timeout: 90000 });
  await waitStable(page);
  await page.evaluate(() => { window.__qaPause(); document.querySelectorAll(".jw-hud,.jw-controls,.jw-compass,.jw-minimap,[class*=hud],[class*=overlay]").forEach(e=>e.style.display="none"); });
  await stepFrame(page);
  return { page, errors };
}

const browser = await chromium.launch({ headless: true, executablePath: EXEC_PATH, args: launchArgs });
const report = { traverse: [], orbit: [], perf: [], reloadCheck: null };

try {
  // 1. Forward & Reverse Traverse across chunk boundary x=376..416 (5 frames each direction)
  const { page: tPage, errors: tErr } = await openPaused(browser, {
    x: 376,
    z: 227,
    y: 66.5,
    heading: 90,
    pitch: -20,
    tier: "high",
    t: 17.45,
  });
  const xs = [376, 386, 396, 406, 416];
  for (let i = 0; i < xs.length; i++) {
    const x = xs[i];
    await tPage.evaluate((px) => window.__jwSky.setCameraPos(px, 66.5, 227, 90, -20), x);
    const f = await stepFrame(tPage);
    const fname = `traverse_fwd_${i + 1}_x${x}.png`;
    await tPage.screenshot({ path: `${OUT}/${fname}`, timeout: 90000 });
    report.traverse.push({ dir: "fwd", step: i + 1, x, file: fname, ...f });
  }
  const revXs = [...xs].reverse();
  for (let i = 0; i < revXs.length; i++) {
    const x = revXs[i];
    await tPage.evaluate((px) => window.__jwSky.setCameraPos(px, 66.5, 227, 270, -20), x);
    const f = await stepFrame(tPage);
    const fname = `traverse_rev_${i + 1}_x${x}.png`;
    await tPage.screenshot({ path: `${OUT}/${fname}`, timeout: 90000 });
    report.traverse.push({ dir: "rev", step: i + 1, x, file: fname, ...f });
  }
  report.traverseErrors = tErr;
  await tPage.close();

  // 2. Orbit Tonk Road pier (front, oblique L, oblique R, rear, overhead)
  const pierX = 975,
    pierZ = 3682;
  const orbitPoses = [
    { id: "front", x: pierX, z: pierZ - 28, y: 54.5, heading: 180, pitch: -8 },
    { id: "oblique_left", x: pierX - 24, z: pierZ - 18, y: 55.0, heading: 127, pitch: -10 },
    { id: "oblique_right", x: pierX + 24, z: pierZ - 18, y: 55.0, heading: 233, pitch: -10 },
    { id: "rear", x: pierX, z: pierZ + 28, y: 54.5, heading: 0, pitch: -8 },
    { id: "overhead", x: pierX - 10, z: pierZ - 16, y: 78.0, heading: 148, pitch: -55 },
  ];
  const { page: oPage, errors: oErr } = await openPaused(browser, {
    ...orbitPoses[0],
    tier: "high",
    t: 17.45,
  });
  for (const op of orbitPoses) {
    await oPage.evaluate((p) => window.__jwSky.setCameraPos(p.x, p.y, p.z, p.heading, p.pitch), op);
    const f = await stepFrame(oPage);
    const fname = `orbit_pier_${op.id}.png`;
    await oPage.screenshot({ path: `${OUT}/${fname}`, timeout: 90000 });
    report.orbit.push({ id: op.id, file: fname, ...f });
  }
  report.orbitErrors = oErr;
  await oPage.close();

  // 3. 5x Repeated Performance Benchmark (worst 2 scenes + 1 potato control)
  const perfScenes = [
    { name: "hillside_alley_high", x: 157, z: 359, y: 17, heading: 355, pitch: -37, tier: "high", t: 10.5 },
    { name: "tonk_road_pier_high", x: 968, z: 3644, y: 55.0, heading: 166, pitch: -5, tier: "high", t: 17.45 },
    { name: "hillside_alley_potato", x: 157, z: 359, y: 17, heading: 355, pitch: -37, tier: "potato", t: 10.5 },
  ];
  for (const sc of perfScenes) {
    const { page, errors } = await openPaused(browser, sc);
    const samples = [];
    for (let k = 0; k < 5; k++) {
      samples.push(await stepFrame(page));
    }
    const msList = samples.map((s) => s.ms).sort((a, b) => a - b);
    report.perf.push({
      name: sc.name,
      tier: sc.tier,
      medianMs: msList[2],
      minMs: msList[0],
      maxMs: msList[4],
      draws: samples[2].draws,
      tris: samples[2].tris,
      samples,
      errors,
    });
    await page.close();
  }

  // 4. Reload holdout check on Statue Circle (verify clean state after full reload)
  const { page: rPage, errors: rErr } = await openPaused(browser, {
    x: 42,
    z: 3920,
    y: 52,
    heading: 169,
    pitch: -8,
    tier: "high",
    t: 17.45,
  });
  const beforeReload = await stepFrame(rPage);
  await rPage.reload({ waitUntil: "domcontentloaded", timeout: 90000 });
  await waitStable(rPage);
  await rPage.evaluate(() => window.__qaPause());
  const afterReload = await stepFrame(rPage);
  report.reloadCheck = { beforeReload, afterReload, errors: rErr };
  await rPage.close();
} finally {
  await browser.close();
}

writeFileSync(`${OUT}/verify_report.json`, JSON.stringify(report, null, 2));
console.log("Wrote", `${OUT}/verify_report.json`);
console.log("Traverse:", report.traverse.map((x) => `${x.dir}${x.step}:${x.draws}/${x.tris}`).join(" "));
console.log("Orbit:", report.orbit.map((x) => `${x.id}:${x.draws}/${x.tris}`).join(" "));
console.log("Perf:", report.perf.map((x) => `${x.name}: med=${x.medianMs}ms [${x.minMs}-${x.maxMs}] d=${x.draws} t=${x.tris}`).join(" | "));
console.log("Reload:", JSON.stringify(report.reloadCheck));
