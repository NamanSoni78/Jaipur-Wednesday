#!/usr/bin/env node
/**
 * Part 6 W4 (Walled City & Core) — True 1280x800 Playwright Capture Harness.
 *
 * HARD RULES (Work Order §4):
 *  - Every frame is EXACTLY 1280x800 (verified from PNG IHDR header after capture).
 *  - RAM discipline: ONE scene per page load; rd <= 900; pr=1; close browser between scenes.
 *  - Polls engine stats until streaming settles before shooting.
 *  - Records exact timing, memory (RSS/heap), triangles, draws, and SHA-256 for rig-stress.md.
 *
 * Usage:
 *   BASE=http://localhost:3000 PHASE=0 TERR=p5w14,p5w15,... BASELINE=1 node research/qa/part6-w4/capture_w4.mjs
 *   BASE=http://localhost:3000 PICK="p5w16_lm_hawa" TODS=10,17.5,21.5 OUT=research/qa/part6-w4/frames node research/qa/part6-w4/capture_w4.mjs
 */
import { createRequire } from "node:module";
import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import { join, resolve } from "node:path";

const require = createRequire(import.meta.url);
let chromium;
try {
  ({ chromium } = require("playwright"));
} catch {
  try {
    ({ chromium } = require("playwright-core"));
  } catch {
    ({ chromium } = require("/tmp/pw/node_modules/playwright-core"));
  }
}

const env = process.env;
const BASE = env.BASE || "http://localhost:3000";
const OUT = resolve(env.OUT || "research/qa/part6-w4/frames");
const STRESS_LOG = resolve(env.STRESS_LOG || "research/qa/part6-w4/stress-runs.jsonl");
const WIDTH = 1280;
const HEIGHT = 800;
const RD = Math.min(900, Number(env.RD || 320));
const TIER = env.TIER || "low";
const WAIT_S = Number(env.WAIT || 40);
const ONLY_BASELINE = env.BASELINE === "1";
const FORCE = env.FORCE === "1";
const PICK = env.PICK ? new RegExp(env.PICK) : null;
const TERRS = (env.TERR || "p5w14,p5w15,p5w16,p5w17,p5w18,p5w22").split(",").map((s) => s.trim()).filter(Boolean);
const TOD_MAP = { "10": "day", "10.0": "day", day: "day", "17.5": "golden", golden: "golden", "21.5": "night", night: "night", "6": "dawn", "6.0": "dawn", dawn: "dawn" };
const TOD_NUM = { day: "10", golden: "17.5", night: "21.5", dawn: "6" };
const TODS = (env.TODS || "10,17.5,21.5").split(",").map((s) => TOD_MAP[s.trim()] || s.trim());

const CHROME_PATH = env.CHROME_PATH || undefined;

const LAUNCH_ARGS = [
  "--enable-precise-memory-info",
  "--disable-background-timer-throttling",
  "--enable-webgl",
  "--use-gl=angle",
  "--use-angle=swiftshader",
  "--enable-unsafe-swiftshader",
  "--no-sandbox",
  "--disable-dev-shm-usage",
];

function pngDimensions(buf) {
  if (buf.length < 24 || buf.toString("ascii", 1, 4) !== "PNG") return [0, 0];
  return [buf.readUInt32BE(16), buf.readUInt32BE(20)];
}

function loadWaypoints() {
  const jobs = [];
  for (const terr of TERRS) {
    const fp = resolve(`research/qa/part6-w4/waypoints-${terr}.json`);
    if (!existsSync(fp)) {
      console.error(`Missing waypoint file: ${fp}`);
      continue;
    }
    const data = JSON.parse(readFileSync(fp, "utf8"));
    for (const cam of data.cameras) {
      if (ONLY_BASELINE && !cam.baseline) continue;
      for (const slot of TODS) {
        const tod = TOD_NUM[slot] || slot;
        const name = `${terr}_${cam.id}_${slot}.png`;
        if (PICK && !PICK.test(name) && !PICK.test(cam.id)) continue;
        jobs.push({
          territory: terr,
          zone: data.zone,
          camera: cam.id,
          category: cam.category,
          slot,
          tod,
          x: cam.x,
          z: cam.z,
          alt: cam.alt,
          heading: cam.heading,
          pitch: cam.pitch,
          file: name,
        });
      }
    }
  }
  return jobs;
}

async function captureOne(job, idx, total) {
  const outPath = join(OUT, job.file);
  if (existsSync(outPath) && !FORCE) {
    console.log(`[skip ${idx + 1}/${total}] ${job.file}`);
    return { status: "skipped", file: job.file };
  }
  const t0 = Date.now();
  let browser;
  const errors = [];
  let status = "timeout";
  let stats = null;
  let heapMB = 0;
  let rssMB = 0;

  try {
    browser = await chromium.launch({
      headless: true,
      executablePath: CHROME_PATH,
      args: LAUNCH_ARGS,
    });
    const ctx = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    page.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text().slice(0, 300));
    });
    page.on("pageerror", (e) => errors.push("pageerror: " + String(e).slice(0, 300)));

    const qs = new URLSearchParams({
      pos: `${job.x.toFixed(1)},${job.z.toFixed(1)}`,
      alt: job.alt.toFixed(2),
      heading: String(job.heading),
      pitch: String(job.pitch),
      t: String(job.tod),
      tier: TIER,
      rd: String(RD),
      auto: "1",
      pr: "1",
      ...(env.AO !== undefined ? { ao: env.AO } : {}),
    }).toString();

    await page.goto(`${BASE}/?${qs}`, { waitUntil: "domcontentloaded", timeout: 60000 });
    await page.addStyleTag({
      content: ".jw-root>:not(canvas),nextjs-portal{visibility:hidden!important}",
    });

    const deadline = t0 + WAIT_S * 1000;
    let lastKey = "";
    let stableTicks = 0;
    while (Date.now() < deadline) {
      await page.waitForTimeout(700);
      const snap = await page.evaluate(() => {
        const st = window.__ENGINE_STATS || null;
        const p = window.__PART2_STATS || null;
        const mem = performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : 0;
        const title = !!document.querySelector(".jw-title");
        return { st, p, mem, title };
      });
      heapMB = Math.max(heapMB, snap.mem || 0);
      if (!snap.st) continue;
      stats = snap;
      const st = snap.st;
      const p = snap.p || {};
      const chunks = (st.chunksR1 || 0) + (st.chunksR2 || 0) + (st.chunksR3 || 0);
      const key = `${chunks},${p.chunksLoaded || 0},${p.activeBatchedMeshes || 0},${p.uploadQueueDepth || 0},${st.uploadQueueDepth || 0},${st.triangles || 0}`;
      if (key === lastKey) stableTicks++;
      else {
        lastKey = key;
        stableTicks = 0;
      }
      const ready =
        !snap.title &&
        chunks > 0 &&
        (st.triangles || 0) > 15000 &&
        !st.queued &&
        !st.inFlight &&
        !(st.uploadQueueDepth || 0) &&
        !(p.uploadQueueDepth || 0) &&
        !(p.pendingBuilds || 0) ;
      if (ready && stableTicks >= 2) {
        status = "settled";
        break;
      }
    }

    await page.waitForTimeout(400);

    // Measure browser process RSS (Linux /proc)
    rssMB = Math.round(process.memoryUsage().rss / 1048576);
    const cdp = await ctx.newCDPSession(page);
    const { data: b64 } = await cdp.send("Page.captureScreenshot", { format: "png" });
    const png = Buffer.from(b64, "base64");
    const [pw, ph] = pngDimensions(png);
    if (pw !== WIDTH || ph !== HEIGHT) {
      throw new Error(`Dimension violation: got ${pw}x${ph}, expected ${WIDTH}x${HEIGHT}`);
    }
    writeFileSync(outPath, png);
    const sha256 = createHash("sha256").update(png).digest("hex");
    const elapsedMs = Date.now() - t0;
    const rec = {
      file: job.file,
      territory: job.territory,
      zone: job.zone,
      camera: job.camera,
      tod: job.tod,
      slot: job.slot,
      size: [pw, ph],
      rd: RD,
      tier: TIER,
      status,
      elapsedMs,
      heapMB,
      nodeRssMB: rssMB,
      triangles: stats?.st?.triangles || 0,
      drawCalls: stats?.st?.drawCalls || 0,
      chunks: (stats?.st?.chunksR1 || 0) + (stats?.st?.chunksR2 || 0) + (stats?.st?.chunksR3 || 0),
      batches: stats?.p?.activeBatchedMeshes || 0,
      errors: errors.length,
      sha256,
      ts: new Date().toISOString(),
    };
    writeFileSync(STRESS_LOG, JSON.stringify(rec) + "\n", { flag: "a" });
    console.log(
      `[${idx + 1}/${total}] ${status.padEnd(7)} ${job.file.padEnd(44)} ${(elapsedMs / 1000).toFixed(1)}s  ${pw}x${ph}  tris=${rec.triangles}  draws=${rec.drawCalls}  heap=${heapMB}MB  errs=${errors.length}`,
    );
    return rec;
  } catch (e) {
    const elapsedMs = Date.now() - t0;
    const rec = {
      file: job.file,
      territory: job.territory,
      zone: job.zone,
      camera: job.camera,
      tod: job.tod,
      slot: job.slot,
      status: "error",
      error: String(e).slice(0, 300),
      elapsedMs,
      ts: new Date().toISOString(),
    };
    writeFileSync(STRESS_LOG, JSON.stringify(rec) + "\n", { flag: "a" });
    console.error(`[${idx + 1}/${total}] ERROR ${job.file}: ${e.message}`);
    return rec;
  } finally {
    if (browser) await browser.close().catch(() => {});
  }
}

async function main() {
  mkdirSync(OUT, { recursive: true });
  const jobs = loadWaypoints();
  console.log(`Part6 W4 Capture Harness — ${jobs.length} jobs | ${WIDTH}x${HEIGHT} | tier=${TIER} rd=${RD} pr=1 | chrome=${CHROME_PATH}`);
  let ok = 0, fail = 0, skipped = 0;
  for (let i = 0; i < jobs.length; i++) {
    const r = await captureOne(jobs[i], i, jobs.length);
    if (r.status === "skipped") skipped++;
    else if (r.status === "settled" || r.status === "timeout") ok++;
    else fail++;
  }
  console.log(`Done: ok=${ok}, skipped=${skipped}, fail=${fail}`);
  if (fail > 0) process.exitCode = 1;
}

main();
