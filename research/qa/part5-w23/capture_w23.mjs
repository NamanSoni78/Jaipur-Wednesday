#!/usr/bin/env node
/**
 * Part 5 W23 Capture Harness for z28 (Jaipur Junction South & Bhankrota).
 * Env vars:
 *   BASE=http://localhost:3024
 *   PHASE=before|after|iter1
 *   TODS=day,golden,night  (day=10.5, golden=17.5, night=21.5)
 *   PICK=regex             (filter camera ids)
 *   CAMS_FILE=cameras.json (file inside research/qa/part5-w23/)
 *   RD=450                 (render distance, max 900)
 *   TIER=low               (potato|low|high|ultra)
 *   WIDTH=960 HEIGHT=540
 *   WAIT=45                (seconds per shot max)
 *   FORCE=1                (overwrite existing PNGs)
 */
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("/tmp/pw/node_modules/playwright-core");
import { mkdirSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import { join } from "node:path";

const env = process.env;
const BASE = env.BASE || "http://localhost:3024";
const PHASE = env.PHASE || "after";
const OUT_DIR = join("/tmp/Jaipur-Wednesday/research/qa/part5-w23", PHASE);
const WIDTH = Number(env.WIDTH || 960);
const HEIGHT = Number(env.HEIGHT || 540);
const RD = Number(env.RD || 450);
const TIER = env.TIER || "low";
const FORCE = Boolean(env.FORCE);
const WAIT_SEC = Number(env.WAIT || 45);
const CAMS_FILE = env.CAMS_FILE || "cameras.json";

const TOD_MAP = {
  day: 10.5,
  golden: 17.5,
  night: 21.5,
};
const TODS = (env.TODS || "day").split(",").map((s) => s.trim()).filter(Boolean);
const PICK = new RegExp(env.PICK || ".");

const cams = JSON.parse(
  readFileSync(join("/tmp/Jaipur-Wednesday/research/qa/part5-w23", CAMS_FILE), "utf8")
).filter((c) => PICK.test(c.id));

mkdirSync(OUT_DIR, { recursive: true });

const args = [
  "--disable-background-timer-throttling",
  "--enable-webgl",
  "--use-gl=angle",
  "--use-angle=swiftshader",
  "--enable-unsafe-swiftshader",
  "--disable-dev-shm-usage",
];

const tasks = [];
for (const cam of cams) {
  for (const tod of TODS) {
    const t = TOD_MAP[tod] ?? Number(tod);
    const name = `${cam.id}_${tod}`;
    const pngPath = join(OUT_DIR, `${name}.png`);
    if (!FORCE && existsSync(pngPath)) continue;
    tasks.push({ cam, tod, t, name, pngPath, jsonPath: join(OUT_DIR, `${name}.json`) });
  }
}

console.log(`Capture W23 [${PHASE}]: ${tasks.length} shots queued (${WIDTH}x${HEIGHT}, rd=${RD}, tier=${TIER}, cams=${CAMS_FILE})`);

const BATCH_SIZE = Number(env.BATCH || 6);
let done = 0;
let failed = 0;

for (let i = 0; i < tasks.length; i += BATCH_SIZE) {
  const batch = tasks.slice(i, i + BATCH_SIZE);
  const exe = existsSync("/home/spark/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome")
    ? "/home/spark/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
    : existsSync("/home/spark/.cache/ms-playwright/chromium-1255/chrome-linux/chrome")
    ? "/home/spark/.cache/ms-playwright/chromium-1255/chrome-linux/chrome"
    : undefined;
  const browser = await chromium.launch({ headless: true, executablePath: exe, args });
  try {
    for (const task of batch) {
      const ctx = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT } });
      const page = await ctx.newPage();
      const errors = [];
      page.on("pageerror", (e) => errors.push("pageerror: " + String(e).slice(0, 300)));
      page.on("console", (m) => {
        if (m.type() === "error") errors.push(m.text().slice(0, 300));
      });
      const qs = `/?pos=${task.cam.x},${task.cam.z}&alt=${task.cam.alt}&heading=${task.cam.heading}&pitch=${task.cam.pitch}&t=${task.t}&tier=${TIER}&rd=${RD}&auto=1&pr=1`;
      const t0 = Date.now();
      let status = "timeout";
      let lastStats = null;
      try {
        await page.goto(BASE + qs, { waitUntil: "domcontentloaded", timeout: 60000 });
        await page.addStyleTag({
          content: ".jw-root>:not(canvas),nextjs-portal{visibility:hidden!important}",
        });
        let seen = false;
        let unchanged = 0;
        let prevKey = "";
        const deadline = t0 + WAIT_SEC * 1000;
        while (Date.now() < deadline) {
          await page.waitForTimeout(500);
          const state = await page.evaluate(() => {
            const st = window.__ENGINE_STATS;
            const p = window.__PART2_DEBUG?.getStats?.() || window.__PART2_DEBUG;
            return { st, p };
          });
          const { st, p } = state;
          if (!st) continue;
          lastStats = {
            tris: st.triangles,
            draws: st.drawCalls,
            r1: st.chunksR1,
            r2: st.chunksR2,
            r3: st.chunksR3,
            queued: st.queued,
            inFlight: st.inFlight,
            upQ: st.uploadQueueDepth,
            pLoaded: p?.chunksLoaded,
            pBatches: p?.activeBatchedMeshes,
            pUpQ: p?.uploadQueueDepth,
            pPending: p?.pendingBuilds ?? 0,
            pPlacements: p?.placements,
            backend: p?.backend,
          };
          const count = (st.chunksR1 || 0) + (st.chunksR2 || 0) + (st.chunksR3 || 0);
          if (!seen && st.chunksR1 && p?.activeBatchedMeshes) seen = true;
          const key = `${count},${p?.chunksLoaded},${p?.activeBatchedMeshes},${st.uploadQueueDepth},${st.triangles}`;
          if (key === prevKey) unchanged++;
          else {
            unchanged = 0;
            prevKey = key;
          }
          if (
            seen &&
            st.triangles >= 20000 &&
            !st.queued &&
            !st.inFlight &&
            !st.uploadQueueDepth &&
            (p?.uploadQueueDepth ?? 0) <= 1 &&
            (p?.pendingBuilds ?? 0) === 0 &&
            (p?.chunksLoaded ?? 0) >= count &&
            unchanged >= 3
          ) {
            status = "settled";
            break;
          }
        }
        await page.evaluate(
          () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))
        );
        await page.screenshot({ path: task.pngPath, timeout: 45000 });
        writeFileSync(
          task.jsonPath,
          JSON.stringify(
            {
              name: task.name,
              phase: PHASE,
              tod: task.tod,
              t: task.t,
              cam: task.cam,
              qs,
              status,
              elapsedMs: Date.now() - t0,
              stats: lastStats,
              errors: errors.slice(0, 5),
            },
            null,
            2
          )
        );
        done++;
        console.log(
          `[${done}/${tasks.length}] ${task.name} ${status} ${((Date.now() - t0) / 1000).toFixed(1)}s tris=${lastStats?.tris ?? 0} batches=${lastStats?.pBatches ?? 0} err=${errors.length}`
        );
      } catch (err) {
        failed++;
        console.error(`FAIL ${task.name}:`, err.message);
      } finally {
        await ctx.close();
      }
    }
  } finally {
    await browser.close();
  }
}
console.log(`Done: ${done} ok, ${failed} failed`);
if (failed > 0) process.exit(1);
