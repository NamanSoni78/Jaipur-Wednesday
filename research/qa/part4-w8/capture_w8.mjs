#!/usr/bin/env node
/**
 * capture_w8.mjs — Fast, resilient headless QA screenshot runner for Part 4 W8 (furniture).
 *
 * Uses in-place ObjectLab UI switching (sidebar search + DAY/GOLDEN/NIGHT buttons)
 * to reuse a single WebGL context per small batch (default 6 assets = 12 frames),
 * with automatic browser-context recovery on any SwiftShader protocol error.
 *
 * Usage:
 *   node research/qa/part4-w8/capture_w8.mjs --family charpai --shots day,golden --out /dev/shm/w8_raw/charpai --start-idx 1
 *   node research/qa/part4-w8/capture_w8.mjs --families bed,bunk,mattress --shots day,golden --out /dev/shm/w8_raw/groupB --start-idx 101
 *   node research/qa/part4-w8/capture_w8.mjs --ids id1,id2 --shots day,golden --out /dev/shm/w8_raw/rebuilt --start-idx 850
 *   node research/qa/part4-w8/capture_w8.mjs --batch16 furniture.charpai.khaat_jute_rope --light golden --out /dev/shm/w8_raw/sheets --start-idx 1100
 */

import { mkdirSync, readdirSync, writeFileSync, readFileSync, existsSync } from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
let chromium;
try {
  ({ chromium } = require("playwright"));
} catch {
  ({ chromium } = require("/tmp/w8_pw/node_modules/playwright-core"));
}

function parseArgs(argv) {
  const args = {
    base: "http://127.0.0.1:3008",
    out: "/dev/shm/w8_raw/frames",
    shots: "day,golden",
    family: null,
    families: null,
    ids: null,
    idsFile: null,
    batch16: null,
    light: "day",
    lod: "0",
    prefix: "w8",
    startIdx: 1,
    settleMs: 300,
    batchSize: 6,
    bbox: false,
    skip: 0,
    limit: 0,
  };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    const v = argv[i + 1];
    if (k === "--base") { args.base = v; i++; }
    else if (k === "--out") { args.out = v; i++; }
    else if (k === "--shots") { args.shots = v; i++; }
    else if (k === "--family") { args.family = v; i++; }
    else if (k === "--families") { args.families = v.split(",").filter(Boolean); i++; }
    else if (k === "--ids") { args.ids = v.split(",").filter(Boolean); i++; }
    else if (k === "--ids-file") { args.idsFile = v; i++; }
    else if (k === "--batch16") { args.batch16 = v; i++; }
    else if (k === "--light") { args.light = v; i++; }
    else if (k === "--lod") { args.lod = v; i++; }
    else if (k === "--prefix") { args.prefix = v; i++; }
    else if (k === "--start-idx") { args.startIdx = Number(v); i++; }
    else if (k === "--settle-ms") { args.settleMs = Number(v); i++; }
    else if (k === "--batch-size") { args.batchSize = Number(v); i++; }
    else if (k === "--bbox") { args.bbox = true; }
    else if (k === "--skip") { args.skip = Number(v); i++; }
    else if (k === "--limit") { args.limit = Number(v); i++; }
  }
  return args;
}

function loadFurnitureIds(familyFilter = null, familiesFilter = null) {
  const dir = path.resolve("public/assets/objects/catalog/furniture");
  const files = readdirSync(dir).filter((f) => f.endsWith(".json")).sort();
  const ids = [];
  for (const f of files) {
    const id = f.replace(/\.json$/, "");
    const fam = id.split(".")[1];
    if (familyFilter && fam !== familyFilter) continue;
    if (familiesFilter && !familiesFilter.includes(fam)) continue;
    ids.push(id);
  }
  return ids;
}

async function launchBrowser() {
  return chromium.launch({
    headless: true,
    args: [
      "--no-sandbox",
      "--disable-setuid-sandbox",
      "--disable-dev-shm-usage",
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-webgl",
      "--ignore-gpu-blocklist",
    ],
  });
}

async function waitForCanvasAndHud(page, timeoutMs = 30000) {
  await page.waitForSelector("canvas", { timeout: timeoutMs });
  await page.waitForFunction(
    () => {
      const m = document.body.innerText.match(/TRIS\s+([\d,]+)/);
      return m && parseInt(m[1].replace(/,/g, ""), 10) > 0;
    },
    { timeout: timeoutMs },
  );
  await page.evaluate(
    () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))),
  );
}

async function getHudStats(page) {
  return page.evaluate(() => {
    const text = document.body.innerText;
    const mTris = text.match(/TRIS\s+([\d,]+)/);
    const mCalls = text.match(/DRAW CALLS\s+(\d+)/);
    return {
      tris: mTris ? Number(mTris[1].replace(/,/g, "")) : null,
      calls: mCalls ? Number(mCalls[1]) : null,
    };
  });
}

async function clickLighting(page, shot, settleMs) {
  const label = shot === "day" ? "DAY" : shot === "golden" ? "GOLDEN" : "NIGHT";
  const btn = page.locator(`button:text-is("${label}")`).first();
  if (await btn.count()) {
    await btn.click();
    await page.evaluate(
      () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))),
    );
    await page.waitForTimeout(settleMs);
  }
}

async function selectObjectInSidebar(page, id, settleMs) {
  const input = page.locator('input[placeholder*="search id"]').first();
  await input.fill(id);
  await page.waitForTimeout(120);
  const item = page.locator("button", { hasText: id }).first();
  await item.waitFor({ state: "visible", timeout: 10000 });
  await item.click();
  await page.waitForTimeout(180);
  const resetBtn = page.locator('button:text-is("RESET CAMERA")').first();
  if (await resetBtn.count()) {
    await resetBtn.click();
  }
  await page.evaluate(
    () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))),
  );
  await page.waitForTimeout(settleMs);
}

async function captureBatch(args, batch, shots, startFrameIdx, manifest, doneOffset, totalFrames) {
  const browser = await launchBrowser();
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage();
  let frameIdx = startFrameIdx;
  let done = doneOffset;

  try {
    const firstId = batch[0];
    const firstUrl = `${args.base}/objectlab?object=${encodeURIComponent(firstId)}&light=${shots[0]}&lod=${args.lod}&refcube=1${args.bbox ? "&bbox=1" : ""}`;
    await page.goto(firstUrl, { waitUntil: "domcontentloaded", timeout: 45000 });
    await waitForCanvasAndHud(page, 45000);
    await page.waitForTimeout(args.settleMs + 200);

    for (let i = 0; i < batch.length; i++) {
      const id = batch[i];
      if (i > 0) {
        await selectObjectInSidebar(page, id, args.settleMs);
      }
      for (let s = 0; s < shots.length; s++) {
        const shot = shots[s];
        if (!(i === 0 && s === 0)) {
          await clickLighting(page, shot, args.settleMs);
        }
        const fname = `${args.prefix}-${String(frameIdx).padStart(4, "0")}.png`;
        const outPath = path.join(args.out, fname);
        await page.screenshot({ path: outPath });
        const stats = await getHudStats(page);
        done++;
        console.log(`  [${done}/${totalFrames}] ${fname} ${id} (${shot}) tris=${stats.tris} calls=${stats.calls}`);
        manifest.push({
          frame: fname,
          asset: id,
          shot,
          lod: Number(args.lod),
          tris: stats.tris,
          calls: stats.calls,
          ts: new Date().toISOString(),
        });
        frameIdx++;
      }
    }
    return { ok: true, nextFrameIdx: frameIdx, done };
  } catch (err) {
    console.warn(`  [WARN] Batch failed at frameIdx=${frameIdx}: ${err.message.split("\n")[0]}`);
    return { ok: false, nextFrameIdx: frameIdx, done };
  } finally {
    await ctx.close().catch(() => {});
    await browser.close().catch(() => {});
  }
}

async function main() {
  const args = parseArgs(process.argv);
  mkdirSync(args.out, { recursive: true });

  if (args.batch16) {
    const browser = await launchBrowser();
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const page = await ctx.newPage();
    try {
      const url = `${args.base}/objectlab?object=${encodeURIComponent(args.batch16)}&light=${args.light}&lod=${args.lod}&batch=16&refcube=1`;
      await page.goto(url, { waitUntil: "domcontentloaded", timeout: 45000 });
      await waitForCanvasAndHud(page, 45000);
      await page.waitForTimeout(800);
      const fname = `${args.prefix}-${String(args.startIdx).padStart(4, "0")}.png`;
      const outPath = path.join(args.out, fname);
      await page.screenshot({ path: outPath });
      const stats = await getHudStats(page);
      console.log(`BATCH16 ${fname} (${args.batch16}, ${args.light}) tris=${stats.tris} calls=${stats.calls}`);
    } finally {
      await ctx.close().catch(() => {});
      await browser.close().catch(() => {});
    }
    return;
  }

  let ids = [];
  if (args.ids) ids = args.ids;
  else if (args.idsFile) ids = readFileSync(args.idsFile, "utf8").split(/\r?\n/).map((s) => s.trim()).filter(Boolean);
  else ids = loadFurnitureIds(args.family, args.families);

  if (args.skip > 0) ids = ids.slice(args.skip);
  if (args.limit > 0) ids = ids.slice(0, args.limit);

  const shots = args.shots.split(",").filter(Boolean);
  const totalFrames = ids.length * shots.length;
  console.log(`Capturing ${totalFrames} frames (${ids.length} assets x ${shots.length} shots) -> ${args.out}`);

  const manifestPath = path.join(args.out, "manifest.json");
  let manifest = [];
  if (existsSync(manifestPath)) {
    try { manifest = JSON.parse(readFileSync(manifestPath, "utf8")); } catch {}
  }

  let frameIdx = args.startIdx;
  let done = 0;

  for (let b = 0; b < ids.length; b += args.batchSize) {
    const batch = ids.slice(b, b + args.batchSize);
    const res = await captureBatch(args, batch, shots, frameIdx, manifest, done, totalFrames);
    writeFileSync(manifestPath, JSON.stringify(manifest, null, 2));
    if (res.ok) {
      frameIdx = res.nextFrameIdx;
      done = res.done;
    } else {
      // Retry remaining assets in this batch one-by-one from where it stopped
      const capturedAssets = new Set(manifest.filter((m) => batch.includes(m.asset)).map((m) => m.asset));
      // Keep only fully captured assets in manifest; retry partial or missing ones
      for (const id of batch) {
        const haveShots = manifest.filter((m) => m.asset === id).length;
        if (haveShots >= shots.length) continue;
        // Remove partial entries for this id
        manifest = manifest.filter((m) => m.asset !== id);
        const retryRes = await captureBatch(args, [id], shots, frameIdx, manifest, done, totalFrames);
        frameIdx = retryRes.nextFrameIdx;
        done = retryRes.done;
        writeFileSync(manifestPath, JSON.stringify(manifest, null, 2));
      }
    }
  }
  console.log(`DONE: ${done} frames captured. Manifest -> ${manifestPath}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
