#!/usr/bin/env node
/**
 * capture_w3.mjs — Headless Chromium SwiftShader capture runner for Part 5 W3 (z03 & z07).
 *
 * Usage:
 *   PATH="/tmp/tools/node22/bin:$PATH" node research/qa/part5-w3/capture_w3.mjs \
 *     --phase before --tods day,golden,night [--pick regex] [--f4] [--port 3000] [--rd 650]
 */
import { createRequire } from "node:module";
import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require("/tmp/pw/node_modules/playwright-core");

const args = process.argv.slice(2);
function getArg(name, def = null) {
  const idx = args.indexOf(name);
  if (idx === -1) return def;
  return args[idx + 1] ?? true;
}
const hasFlag = (name) => args.includes(name);

const PHASE = getArg("--phase", "before");
const PORT = getArg("--port", "3000");
const BASE = `http://localhost:${PORT}`;
const RD = getArg("--rd", "650");
const TIER = getArg("--tier", "high");
const WIDTH = Number(getArg("--width", "800"));
const HEIGHT = Number(getArg("--height", "450"));
const WAIT_S = Number(getArg("--wait", "90"));
const PICK = getArg("--pick", null);
const FORCE = hasFlag("--force");
const F4 = hasFlag("--f4");
const TOD_MAP = { day: 10.5, golden: 17.5, night: 22.0 };
const TODS = String(getArg("--tods", "day,golden,night"))
  .split(",")
  .map((s) => s.trim())
  .filter((s) => s in TOD_MAP);

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../../..");
const CAMS = JSON.parse(readFileSync(path.join(ROOT, "research/qa/part5-w3/cameras.json"), "utf8"));
const OUT_DIR = path.join(ROOT, "research/qa/part5-w3/captures", PHASE);
mkdirSync(OUT_DIR, { recursive: true });

const CHROMIUM_BIN = existsSync("/home/spark/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome")
  ? "/home/spark/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome"
  : "/usr/bin/chromium";

const filteredCams = PICK ? CAMS.filter((c) => new RegExp(PICK).test(c.id)) : CAMS;
const shots = [];
for (const cam of filteredCams) {
  for (const tod of TODS) {
    shots.push({ cam, tod, hour: TOD_MAP[tod], name: `${cam.id}_${tod}${F4 ? "_f4" : ""}` });
  }
}

console.log(`[capture_w3] phase=${PHASE} shots=${shots.length} (${filteredCams.length} cams x ${TODS.join(",")}) out=${OUT_DIR}`);

const browser = await chromium.launch({
  executablePath: CHROMIUM_BIN,
  headless: true,
  args: [
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--enable-webgl",
    "--disable-gpu-sandbox",
    "--no-sandbox",
    "--disable-background-timer-throttling",
  ],
});

const statsRows = [];
let ok = 0;
let fail = 0;

for (let i = 0; i < shots.length; i++) {
  const { cam, tod, hour, name } = shots[i];
  const pngPath = path.join(OUT_DIR, `${name}.png`);
  const metaPath = path.join(OUT_DIR, `${name}.json`);
  if (!FORCE && existsSync(pngPath) && existsSync(metaPath)) {
    statsRows.push(JSON.parse(readFileSync(metaPath, "utf8")));
    ok++;
    continue;
  }

  const qs = `/?pos=${cam.x},${cam.z}&alt=${cam.alt}&heading=${cam.heading}&pitch=${cam.pitch}&t=${hour}&tier=${TIER}&rd=${RD}&auto=1&pr=1`;
  const url = BASE + qs;
  const ctx = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT } });
  const page = await ctx.newPage();
  const errors = [];
  page.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text().slice(0, 300));
  });
  page.on("pageerror", (e) => errors.push("pageerror: " + String(e).slice(0, 300)));

  const t0 = Date.now();
  let status = "timeout";
  let lastSt = null;
  try {
    await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });
    await page.addStyleTag({
      content: ".jw-root>:not(canvas):not(.jw-grade):not(.jw-perf),nextjs-portal{visibility:hidden!important}",
    });

    const deadline = t0 + WAIT_S * 1000;
    let stableCount = 0;
    let prevKey = "";
    while (Date.now() < deadline) {
      await page.waitForTimeout(500);
      const st = await page.evaluate(() => {
        const e = window.__ENGINE_STATS || null;
        const p = window.__PART2_DEBUG || null;
        return {
          e,
          p: p
            ? {
                chunksLoaded: p.chunksLoaded,
                activeBatchedMeshes: p.activeBatchedMeshes,
                uploadQueueDepth: p.uploadQueueDepth,
                pendingBuilds: p.pendingBuilds ?? 0,
                placements: p.placements,
              }
            : null,
          hasTitle: Boolean(document.querySelector(".jw-title")),
        };
      });
      if (!st.e) continue;
      lastSt = st;
      const chunks = (st.e.chunksR1 || 0) + (st.e.chunksR2 || 0) + (st.e.chunksR3 || 0);
      const pLoaded = st.p?.chunksLoaded ?? 0;
      const pBatches = st.p?.activeBatchedMeshes ?? 0;
      const pUp = st.p?.uploadQueueDepth ?? 0;
      const pPend = st.p?.pendingBuilds ?? 0;
      const key = `${chunks},${st.e.triangles},${pLoaded},${pBatches},${pUp},${pPend}`;
      if (
        !st.hasTitle &&
        chunks > 0 &&
        (st.e.triangles || 0) >= 8000 &&
        !(st.e.queued || 0) &&
        !(st.e.inFlight || 0) &&
        !(st.e.uploadQueueDepth || 0) &&
        pUp === 0 &&
        pPend === 0 &&
        pLoaded >= chunks &&
        pBatches > 0
      ) {
        if (key === prevKey) stableCount++;
        else {
          stableCount = 1;
          prevKey = key;
        }
        if (stableCount >= 3) {
          status = "settled";
          break;
        }
      } else {
        stableCount = 0;
        prevKey = key;
      }
    }

    if (F4) {
      await page.keyboard.press("F4");
      await page.waitForTimeout(800);
    }

    await page.evaluate(
      () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))),
    );
    const png = await page.screenshot({ timeout: 90000 });
    writeFileSync(pngPath, png);
    const sha256 = createHash("sha256").update(png).digest("hex");
    const elapsedMs = Date.now() - t0;
    const rec = {
      name,
      phase: PHASE,
      cameraId: cam.id,
      zone: cam.zone,
      chunk: cam.chunk,
      category: cam.category,
      tod,
      hour,
      f4: F4,
      qs,
      status,
      elapsedMs,
      sha256,
      bytes: png.length,
      tris: lastSt?.e?.triangles ?? 0,
      drawCalls: lastSt?.e?.drawCalls ?? 0,
      chunks: (lastSt?.e?.chunksR1 || 0) + (lastSt?.e?.chunksR2 || 0) + (lastSt?.e?.chunksR3 || 0),
      part2Batches: lastSt?.p?.activeBatchedMeshes ?? 0,
      errorCount: errors.length,
      errors: errors.slice(0, 5),
      ts: new Date().toISOString(),
    };
    writeFileSync(metaPath, JSON.stringify(rec, null, 2) + "\n");
    statsRows.push(rec);
    ok++;
    console.log(
      `[${i + 1}/${shots.length}] ${name} ${status} ${elapsedMs}ms tris=${rec.tris} batches=${rec.part2Batches} errs=${rec.errorCount}`,
    );
  } catch (err) {
    fail++;
    console.error(`[${i + 1}/${shots.length}] ${name} FAILED: ${String(err).slice(0, 200)}`);
  } finally {
    await page.close().catch(() => {});
    await ctx.close().catch(() => {});
  }
}

await browser.close();
writeFileSync(
  path.join(OUT_DIR, "stats.jsonl"),
  statsRows.map((r) => JSON.stringify(r)).join("\n") + "\n",
);
console.log(`[capture_w3] DONE ok=${ok} fail=${fail}`);
