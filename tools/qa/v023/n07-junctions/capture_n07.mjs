#!/usr/bin/env node
// Private Neon 07 QA capture script for holdout sites, orbit/height views,
// forward/reverse cross-tile boundary traverse, and 5x warm performance repeats.
// Matches tools/qa/v023/capture.mjs viewport (1280x800, pr=1), readiness, RNG, rAF pause, and CDP capture.
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { homedir } from "node:os";
import { join } from "node:path";
import { hf } from "../map-input.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require(join(homedir(), ".local/pw/node_modules/playwright-core"));

const env = process.env;
const BASE = env.BASE || "http://127.0.0.2:3155";
const OUT = env.OUT || "/dev/shm/n07-cap/custom";
const SUITE = env.SUITE || "holdout"; // holdout | orbit | traverse | perf
const WIDTH = 1280;
const HEIGHT = 800;
const RD = 800;
const TICKS = Math.max(1, Number(env.TICKS || 2));
const EXEC_PATH = existsSync("/usr/bin/chromium") ? "/usr/bin/chromium" : undefined;

const elev = (x, z) => hf.groundMeshHeightAt(x, z);
const shot = (name, x, z, h, heading, pitch, preset = "high", slot = "day", t = 10.5) => ({
  name,
  x,
  z,
  y: +(elev(x, z) + h).toFixed(2),
  heading,
  pitch,
  preset,
  slot,
  t,
});

const SUITES = {
  holdout: [
    // Two previously unoptimized real sites from different chunks (c10_19 & c13_13)
    shot("holdout__statue_circle__high__day", 38, 3926, 14, 248, -26, "high", "day", 10.5),
    shot("holdout__statue_circle__potato__day", 38, 3926, 14, 248, -26, "potato", "day", 10.5),
    shot("holdout__hawa_mahal__high__day", 1390, 1495, 12, 34, -22, "high", "day", 10.5),
    shot("holdout__hawa_mahal__potato__day", 1390, 1495, 12, 34, -22, "potato", "day", 10.5),
  ],
  orbit: [
    // Ramganj Chaupar orbit & heights: driver (1.6m), reverse oblique (14m), overhead (38m)
    shot("orbit__ramganj_driver__high__day", 2219, 1463, 1.6, 52, -8, "high", "day", 10.5),
    shot("orbit__ramganj_reverse__high__day", 2262, 1445, 14, 232, -26, "high", "day", 10.5),
    shot("orbit__ramganj_overhead__high__day", 2235, 1458, 38, 0, -78, "high", "day", 10.5),
  ],
  traverse: [
    // 5 ordered forward frames crossing x=-1200 tile boundary (West Highway seam)
    shot("traverse__fwd_01__high__day", -1220, 3006, 6, 90, -14, "high", "day", 10.5),
    shot("traverse__fwd_02__high__day", -1210, 3006, 6, 90, -14, "high", "day", 10.5),
    shot("traverse__fwd_03__high__day", -1200, 3006, 6, 90, -14, "high", "day", 10.5),
    shot("traverse__fwd_04__high__day", -1190, 3006, 6, 90, -14, "high", "day", 10.5),
    shot("traverse__fwd_05__high__day", -1180, 3006, 6, 90, -14, "high", "day", 10.5),
    // 5 ordered reverse frames crossing back across x=-1200 tile boundary
    shot("traverse__rev_01__high__day", -1180, 3006, 6, 270, -14, "high", "day", 10.5),
    shot("traverse__rev_02__high__day", -1190, 3006, 6, 270, -14, "high", "day", 10.5),
    shot("traverse__rev_03__high__day", -1200, 3006, 6, 270, -14, "high", "day", 10.5),
    shot("traverse__rev_04__high__day", -1210, 3006, 6, 270, -14, "high", "day", 10.5),
    shot("traverse__rev_05__high__day", -1220, 3006, 6, 270, -14, "high", "day", 10.5),
  ],
  perf: [
    // Worst 2 scenes + 1 control (both high and potato) for 5x warm repeats
    shot("ramganj__corner__high__day", 2208, 1474, 15, 42, -22, "high", "day", 10.5),
    shot("west_highway__seam__high__day", -1180, 3006, 13, 244, -18, "high", "day", 10.5),
    shot("tonk_road__median__high__day", 985, 3750, 4, 172, -7, "high", "day", 10.5),
    shot("ramganj__corner__potato__day", 2208, 1474, 15, 42, -22, "potato", "day", 10.5),
    shot("west_highway__seam__potato__day", -1180, 3006, 13, 244, -18, "potato", "day", 10.5),
    shot("tonk_road__median__potato__day", 985, 3750, 4, 172, -7, "potato", "day", 10.5),
  ],
};

mkdirSync(OUT, { recursive: true });
const shots = SUITES[SUITE];
if (!shots) throw new Error(`Unknown SUITE=${SUITE}`);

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

async function tick(page, n = 2) {
  await page.evaluate(
    (count) =>
      new Promise((resolve) => {
        if (window.__qaResume) window.__qaResume();
        let left = count;
        const step = () => (--left <= 0 ? resolve() : window.__qaOrigRAF(step));
        window.__qaOrigRAF(step);
      }),
    n,
  );
}

async function openAndSettle(browser, anchor) {
  const ctx = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  const cdp = await ctx.newCDPSession(page);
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
    window.__qaPause = () => {
      window.__qaPaused = true;
    };
    window.__qaResume = () => {
      if (!window.__qaPaused) return;
      window.__qaPaused = false;
      const q = window.__qaQueued.splice(0);
      for (const cb of q) origRAF(cb);
    };
  });
  const qs = new URLSearchParams({
    auto: "1",
    pos: `${anchor.x},${anchor.z}`,
    alt: String(anchor.y),
    heading: String(anchor.heading),
    pitch: String(anchor.pitch),
    tier: anchor.preset,
    t: String(anchor.t),
    pr: "1",
    rd: String(RD),
    doy: "46",
    lunar: "0.41",
  });
  await page.goto(`${BASE}/?${qs}`, { waitUntil: "domcontentloaded", timeout: 90000 });
  await page.addStyleTag({ content: ".jw-root>:not(canvas),nextjs-portal{visibility:hidden!important}" });
  const deadline = Date.now() + 180000;
  let lastSig = "";
  let stable = 0;
  while (Date.now() < deadline) {
    await page.waitForTimeout(500);
    const st = await page.evaluate(() => ({
      s: window.__ENGINE_STATS || null,
      p: window.__PART2_STATS || null,
      loading: Boolean(document.querySelector(".jw-loading, .jw-title") && getComputedStyle(document.querySelector(".jw-loading, .jw-title")).display !== "none"),
    }));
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
      if (sig === lastSig) stable++;
      else stable = 0;
      lastSig = sig;
      if (stable >= 1) {
        await page.evaluate(() => window.__qaPause());
        return { ctx, page, cdp };
      }
    } else {
      lastSig = sig;
      stable = 0;
    }
  }
  throw new Error("Streaming timeout " + lastSig);
}

const browser = await chromium.launch({
  headless: !env.MESA,
  executablePath: EXEC_PATH,
  args: launchArgs,
});

try {
  if (SUITE === "perf") {
    const results = [];
    for (const s of shots) {
      const { ctx, page } = await openAndSettle(browser, s);
      await page.evaluate(({ x, y, z, heading, pitch, t }) => {
        window.__jwSky.setLifeTime?.(12);
        window.__jwSky.setTime(t);
        window.__jwSky.refreshEnv?.();
        window.__jwSky.setCameraPos(x, y, z, heading, pitch);
      }, s);
      await tick(page, 2); // warmup
      const runs = [];
      for (let r = 0; r < 5; r++) {
        const t0 = Date.now();
        await tick(page, 2);
        const dt = Math.round((Date.now() - t0) / 2);
        const st = await page.evaluate(() => window.__ENGINE_STATS || {});
        runs.push({ run: r + 1, ms: dt, draws: st.drawCalls ?? null, tris: st.triangles ?? null });
      }
      const sorted = runs.map((x) => x.ms).sort((a, b) => a - b);
      const rec = {
        name: s.name,
        preset: s.preset,
        medianMs: sorted[2],
        minMs: sorted[0],
        maxMs: sorted[4],
        p95Ms: sorted[4],
        draws: runs[4].draws,
        tris: runs[4].tris,
        runs,
      };
      results.push(rec);
      console.log(
        `[perf] ${s.name} median=${rec.medianMs}ms range=[${rec.minMs},${rec.maxMs}] draws=${rec.draws} tris=${rec.tris}`,
      );
      await ctx.close();
    }
    writeFileSync(join(OUT, "perf_repeats.json"), JSON.stringify(results, null, 2));
  } else {
    let session = null;
    for (let idx = 0; idx < shots.length; idx++) {
      const s = shots[idx];
      const pngPath = join(OUT, `${s.name}.png`);
      const jsonPath = join(OUT, `${s.name}.json`);
      if (existsSync(pngPath) && existsSync(jsonPath) && env.FORCE !== "1") {
        console.log(`[skip] ${s.name}`);
        continue;
      }
      if (!session || SUITE === "holdout") {
        if (session) await session.ctx.close();
        session = await openAndSettle(browser, s);
      }
      const { page, cdp } = session;
      await page.evaluate(({ x, y, z, heading, pitch, t }) => {
        window.__jwSky.setLifeTime?.(12);
        window.__jwSky.setTime(t);
        window.__jwSky.refreshEnv?.();
        window.__jwSky.setCameraPos(x, y, z, heading, pitch);
      }, s);
      await tick(page, 2);
      const t0 = Date.now();
      await tick(page, TICKS);
      const renderMs = Math.round((Date.now() - t0) / TICKS);
      await page.evaluate(() => window.__qaPause());
      const st = await page.evaluate(() => window.__ENGINE_STATS || {});
      const cdpRes = await cdp.send("Page.captureScreenshot", { format: "png" });
      const png = Buffer.from(cdpRes.data, "base64");
      writeFileSync(pngPath, png);
      const sha256 = createHash("sha256").update(png).digest("hex");
      const meta = {
        name: s.name,
        suite: SUITE,
        preset: s.preset,
        slot: s.slot,
        x: s.x,
        y: s.y,
        z: s.z,
        heading: s.heading,
        pitch: s.pitch,
        renderMs,
        draws: st.drawCalls ?? null,
        tris: st.triangles ?? null,
        sha256,
        bytes: png.length,
      };
      writeFileSync(jsonPath, JSON.stringify(meta, null, 2));
      console.log(
        `[${idx + 1}/${shots.length}] ${s.name} draws=${meta.draws} tris=${meta.tris} ${renderMs}ms/f sha=${sha256.slice(0, 10)}`,
      );
    }
    if (session) await session.ctx.close();
  }
} finally {
  await browser.close();
}
