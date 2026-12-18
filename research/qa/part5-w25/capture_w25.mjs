#!/usr/bin/env node
// Part 5 W25 (Zone z30) fixed-camera capture harness.
// One page per scene, rd <= 750, pr = 1, SwiftShader WebGL, settle-polled via __QA_SAMPLE.
import { createRequire } from "node:module";
import { readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(__dirname, "../../..");
const require = createRequire(import.meta.url);

let chromium;
try {
  ({ chromium } = require("playwright"));
} catch {
  ({ chromium } = require("/tmp/pw/node_modules/playwright-core"));
}

const { profile } = await import(resolve(ROOT, "tools/qa/v021/gl-profile.mjs"));

const env = process.env;
const BASE = env.BASE || "http://127.0.0.1:3000";
const PASS = env.PASS || "before";
const OUT = resolve(ROOT, "research/qa/part5-w25", PASS);
const WIDTH = Number(env.WIDTH || 800);
const HEIGHT = Number(env.HEIGHT || 500);
const WAIT_SEC = Number(env.WAIT || 120);
const PICK = new RegExp(env.PICK || ".");
const TOD_MAP = { day: "10", golden: "17.5", night: "21.5" };
const TODS = (env.TODS || "day,golden,night").split(",").filter((t) => TOD_MAP[t]);
const FORCE = env.FORCE === "1";

const cameras = JSON.parse(readFileSync(resolve(__dirname, "cameras.json"), "utf8")).filter((c) =>
  PICK.test(c.name)
);

mkdirSync(OUT, { recursive: true });

const args = [
  "--no-sandbox",
  "--disable-dev-shm-usage",
  "--enable-precise-memory-info",
  "--disable-background-timer-throttling",
  "--enable-webgl",
  "--use-gl=angle",
  "--use-angle=swiftshader",
  "--enable-unsafe-swiftshader",
];

const jobs = [];
for (const cam of cameras) {
  for (const todName of TODS) {
    jobs.push({ cam, todName, todVal: TOD_MAP[todName] });
  }
}

console.log(`W25 Capture: pass=${PASS} jobs=${jobs.length} size=${WIDTH}x${HEIGHT} out=${OUT}`);

let done = 0;
let skipped = 0;
let failed = 0;

for (const [idx, job] of jobs.entries()) {
  const { cam, todName, todVal } = job;
  const stem = `${cam.name}_${todName}`;
  const pngPath = resolve(OUT, `${stem}.png`);
  const metaPath = resolve(OUT, `${stem}.json`);
  if (!FORCE && existsSync(pngPath) && existsSync(metaPath)) {
    skipped++;
    continue;
  }

  const browser = await chromium.launch({
    headless: true,
    executablePath: existsSync("/usr/bin/chromium") ? "/usr/bin/chromium" : undefined,
    args,
  });
  const ctx = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT } });
  const page = await ctx.newPage();
  const errors = [];
  const t0 = Date.now();
  let status = "timeout";

  try {
    await page.addInitScript(profile);
    await page.addInitScript(() => {
      let seed = 0x4a575025;
      Math.random = () => {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        return seed / 4294967296;
      };
    });
    page.on("pageerror", (e) => errors.push("pageerror: " + String(e).slice(0, 300)));
    page.on("console", (m) => {
      if (m.type() === "error") errors.push("console: " + m.text().slice(0, 300));
    });

    const params = new URLSearchParams({
      pos: `${cam.x},${cam.z}`,
      alt: String(cam.alt),
      heading: String(cam.heading),
      pitch: String(cam.pitch),
      t: todVal,
      tier: env.TIER || "high",
      rd: String(Math.min(cam.rd || 550, 750)),
      auto: "1",
      pr: "1",
    });
    const url = `${BASE}/?${params}`;
    await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });
    await page.addStyleTag({
      content: ".jw-root>:not(canvas):not(.jw-grade):not(.jw-perf),nextjs-portal{visibility:hidden!important}",
    });

    let seen = 0;
    let unchanged = 0;
    let key = "";
    let last = null;
    const deadline = t0 + WAIT_SEC * 1000;

    while (Date.now() < deadline) {
      await page.waitForTimeout(500);
      const state = await page.evaluate(() => (window.__QA_SAMPLE ? window.__QA_SAMPLE() : null));
      if (!state || !state.st) continue;
      const { now, st, p, title, frames } = state;
      if (!seen && st.chunksR1 && p?.activeBatchedMeshes) seen = now;
      const count = st.chunksR1 + st.chunksR2 + st.chunksR3;
      const cur = [count, p?.chunksLoaded, p?.activeBatchedMeshes, p?.uploadQueueDepth, st.uploadQueueDepth].join(",");
      if (cur !== key) {
        unchanged = frames.length;
        key = cur;
      }
      last = state;
      if (
        title ||
        !seen ||
        st.triangles < 10000 ||
        st.queued ||
        p?.uploadQueueDepth ||
        (p?.chunksLoaded ?? 0) < count ||
        (p?.pendingBuilds ?? 0) > 0
      ) {
        continue;
      }
      if (frames.length - unchanged >= 3 && !st.inFlight && !st.uploadQueueDepth) {
        status = "settled";
        break;
      }
    }

    // Advance 2 frames so lighting/postfx settle cleanly
    await page.evaluate(
      () =>
        new Promise((r) =>
          requestAnimationFrame(() => requestAnimationFrame(r))
        )
    );

    const png = await page.screenshot({ timeout: 60000 });
    writeFileSync(pngPath, png);
    writeFileSync(
      metaPath,
      JSON.stringify(
        {
          frame: `${stem}.png`,
          camera: cam.name,
          group: cam.group,
          chunk: cam.chunk,
          pos: `${cam.x},${cam.z}`,
          alt: cam.alt,
          heading: cam.heading,
          pitch: cam.pitch,
          tod: todVal,
          todName,
          status,
          elapsedMs: Date.now() - t0,
          triangles: last?.st?.triangles ?? 0,
          drawCalls: last?.st?.drawCalls ?? 0,
          placements: last?.p?.placements ?? 0,
          batches: last?.p?.activeBatchedMeshes ?? 0,
          errors: errors.slice(0, 5),
        },
        null,
        2
      )
    );
    done++;
    console.log(
      `[${idx + 1}/${jobs.length}] ${status} ${stem} ${Math.round((Date.now() - t0) / 1000)}s tris=${last?.st?.triangles ?? 0} draws=${last?.st?.drawCalls ?? 0} plcmts=${last?.p?.placements ?? 0} errs=${errors.length}`
    );
  } catch (e) {
    failed++;
    console.error(`[${idx + 1}/${jobs.length}] FAIL ${stem}: ${e.message}`);
  } finally {
    await ctx.close().catch(() => {});
    await browser.close().catch(() => {});
  }
}

console.log(`W25 Capture finished: done=${done} skipped=${skipped} failed=${failed}`);
if (failed > 0) process.exitCode = 1;
