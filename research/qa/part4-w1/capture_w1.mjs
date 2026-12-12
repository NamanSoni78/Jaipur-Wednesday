#!/usr/bin/env node
/**
 * capture_w1.mjs — resilient headless /objectlab capture harness for Part 4 Work Order 1 (walls_gates).
 *
 * - Uses Playwright Chromium + SwiftShader WebGL in batches of <=16 objects, closing the page between batches.
 * - Waits for textures to settle after switching objects before capturing DAY so zero untextured frames occur.
 * - Retries batch page boot up to 3 times with 60s timeout for 2-CPU sandbox resilience.
 * - Supports --shard k/n, --skip-existing, --mode fast|url, and --fullpage.
 */

import { createRequire } from "node:module";
import { mkdirSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
let playwright;
try {
  playwright = require("playwright");
} catch {
  playwright = require("/working_dir/c_6d7ee61a7803d2c1/pw_runner/node_modules/playwright-core");
}

const args = process.argv.slice(2);
function getArg(name, def = null) {
  const i = args.indexOf(name);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : def;
}

const BASE = getArg("--base", "http://localhost:3000");
const OUT = getArg("--out", "/tmp/w1_captures");
const IDS_ARG = getArg("--ids", "");
const IDS_FILE = getArg("--ids-file", "");
const SHOTS_ARG = getArg("--shots", "day,golden");
const BATCH_SIZE = Number(getArg("--batch-size", "16"));
const WAIT_MS = Number(getArg("--wait-ms", "1100"));
const SKIP_EXISTING = args.includes("--skip-existing");
const FULLPAGE = args.includes("--fullpage");
const MODE = getArg("--mode", "fast");
const SHARD = getArg("--shard", "");

const SHOT_PARAMS = {
  day: "&light=day&lod=0&refcube=1",
  day_bbox: "&light=day&lod=0&bbox=1&refcube=1",
  golden: "&light=golden&lod=0",
  night: "&light=night&lod=0",
  lod1: "&light=day&lod=1",
  lod2: "&light=day&lod=2",
  batch16: "&light=day&lod=0&batch=16",
  batch16_golden: "&light=golden&lod=0&batch=16",
  batch16_night: "&light=night&lod=0&batch=16",
};

function buildQueue() {
  let q;
  if (IDS_FILE) {
    q = JSON.parse(readFileSync(IDS_FILE, "utf8"));
  } else {
    const ids = IDS_ARG.split(",").map((s) => s.trim()).filter(Boolean);
    const shots = SHOTS_ARG.split(",").map((s) => s.trim()).filter(Boolean);
    q = ids.map((id) => ({ id, shots }));
  }
  if (SHARD && SHARD.includes("/")) {
    const [k, n] = SHARD.split("/").map(Number);
    q = q.filter((_, idx) => idx % n === k);
  }
  return q;
}

async function grabFrame(page, cdp, outPath) {
  if (FULLPAGE) {
    const { data } = await cdp.send("Page.captureScreenshot", { format: "png" });
    writeFileSync(outPath, Buffer.from(data, "base64"));
  } else {
    const dataUrl = await page.evaluate(() =>
      new Promise((res) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => {
            const c = document.querySelector("canvas");
            res(c ? c.toDataURL("image/png") : null);
          }),
        ),
      ),
    );
    if (!dataUrl) throw new Error("canvas not found");
    writeFileSync(outPath, Buffer.from(dataUrl.split(",")[1], "base64"));
  }
}

async function applyShotControls(page, shot) {
  await page.evaluate((s) => {
    const btns = Array.from(document.querySelectorAll(".lab-ctrl button, button"));
    const clickExact = (txt) => {
      const b = btns.find((x) => x.textContent.trim() === txt);
      if (b) b.click();
    };
    const setToggle = (txt, desired) => {
      const b = btns.find((x) => x.textContent.trim() === txt);
      if (!b) return;
      const on = b.className.includes("active");
      if (on !== desired) b.click();
    };
    if (s === "day") {
      clickExact("DAY");
      clickExact("LOD0");
      setToggle("1M", true);
      setToggle("BBOX", false);
    } else if (s === "day_bbox") {
      clickExact("DAY");
      clickExact("LOD0");
      setToggle("1M", true);
      setToggle("BBOX", true);
    } else if (s === "golden") {
      clickExact("GOLDEN");
      clickExact("LOD0");
      setToggle("1M", false);
      setToggle("BBOX", false);
    } else if (s === "night") {
      clickExact("NIGHT");
      clickExact("LOD0");
      setToggle("1M", false);
      setToggle("BBOX", false);
    } else if (s === "lod2") {
      clickExact("DAY");
      clickExact("LOD2");
      setToggle("1M", false);
      setToggle("BBOX", false);
    } else if (s === "lod1") {
      clickExact("DAY");
      clickExact("LOD1");
    }
  }, shot);
}

async function openLabPage(browser, firstUrl, waitForSidebar = true) {
  let lastErr;
  for (let attempt = 1; attempt <= 3; attempt++) {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    const cdp = await page.context().newCDPSession(page);
    await page.addInitScript(() => {
      const orig = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (type, attrs) {
        if (type && type.includes("webgl")) {
          attrs = Object.assign({}, attrs || {}, { preserveDrawingBuffer: true });
        }
        return orig.call(this, type, attrs);
      };
    });
    try {
      await page.goto(firstUrl, { waitUntil: "domcontentloaded", timeout: 60000 });
      await page.waitForFunction(() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready), { timeout: 60000 });
      if (waitForSidebar) {
        await page.waitForSelector(".lab-obj", { timeout: 45000 });
      }
      return { page, cdp };
    } catch (e) {
      lastErr = e;
      await page.close().catch(() => {});
      console.log(`  [retry ${attempt}/3] page boot failed: ${String(e).slice(0, 120)}`);
    }
  }
  throw lastErr;
}

async function captureBatchUrlMode(browser, slice, results, errors) {
  const firstItem = slice[0];
  const firstShot = (firstItem.shots || ["batch16"])[0];
  const firstQ = SHOT_PARAMS[firstShot] || `&light=${firstShot}&lod=0`;
  const { page, cdp } = await openLabPage(
    browser,
    `${BASE}/objectlab?object=${encodeURIComponent(firstItem.id)}${firstQ}${firstItem.extraQuery || ""}`,
    false,
  );
  const pageErrors = [];
  page.on("console", (m) => { if (m.type() === "error") pageErrors.push(m.text().slice(0, 200)); });
  page.on("pageerror", (e) => pageErrors.push(String(e).slice(0, 200)));

  let isFirst = true;
  for (const item of slice) {
    const id = item.id;
    for (const shot of item.shots || ["batch16"]) {
      const fname = item.files?.[shot] || `${id}__${shot}.png`;
      const outPath = path.join(OUT, fname);
      if (SKIP_EXISTING && existsSync(outPath)) {
        results.push({ id, shot, file: fname, skipped: true });
        isFirst = false;
        continue;
      }
      const q = SHOT_PARAMS[shot] || `&light=${shot}&lod=0`;
      const url = `${BASE}/objectlab?object=${encodeURIComponent(id)}${q}${item.extraQuery || ""}`;
      const errBefore = pageErrors.length;
      try {
        if (!isFirst) {
          await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });
          await page.waitForFunction(() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready), { timeout: 60000 });
        }
        isFirst = false;
        await page.waitForTimeout(WAIT_MS + 400);
        const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
        await grabFrame(page, cdp, outPath);
        const newErrs = pageErrors.slice(errBefore);
        if (newErrs.length > 0 || !stats || stats.tris === 0) errors.push({ id, shot, newErrs, stats });
        results.push({ id, shot, file: fname, stats, errCount: newErrs.length });
      } catch (e) {
        errors.push({ id, shot, exception: String(e).slice(0, 200) });
        results.push({ id, shot, file: fname, error: String(e).slice(0, 200) });
      }
    }
  }
  await page.close();
}

async function captureBatchFastMode(browser, slice, results, errors) {
  if (SKIP_EXISTING) {
    const anyNeeded = slice.some((item) =>
      (item.shots || ["day", "golden"]).some((shot) => !existsSync(path.join(OUT, item.files?.[shot] || `${item.id}__${shot}.png`)))
    );
    if (!anyNeeded) {
      for (const item of slice) {
        for (const shot of item.shots || ["day", "golden"]) {
          results.push({ id: item.id, shot, file: item.files?.[shot] || `${item.id}__${shot}.png`, skipped: true });
        }
      }
      return;
    }
  }

  const firstId = slice[0].id;
  const { page, cdp } = await openLabPage(
    browser,
    `${BASE}/objectlab?object=${encodeURIComponent(firstId)}&light=day&lod=0&refcube=1`,
    true,
  );
  const pageErrors = [];
  page.on("console", (m) => { if (m.type() === "error") pageErrors.push(m.text().slice(0, 200)); });
  page.on("pageerror", (e) => pageErrors.push(String(e).slice(0, 200)));

  for (let idx = 0; idx < slice.length; idx++) {
    const item = slice[idx];
    const id = item.id;
    const shots = item.shots || ["day", "golden"];
    const neededShots = SKIP_EXISTING
      ? shots.filter((s) => !existsSync(path.join(OUT, item.files?.[s] || `${id}__${s}.png`)))
      : shots;
    if (neededShots.length === 0) {
      for (const s of shots) results.push({ id, shot: s, file: item.files?.[s] || `${id}__${s}.png`, skipped: true });
      continue;
    }

    const errBefore = pageErrors.length;
    try {
      if (idx > 0) {
        const clicked = await page.evaluate((targetId) => {
          const btns = Array.from(document.querySelectorAll("button.lab-obj"));
          const match = btns.find((el) => (el.getAttribute("title") || "").startsWith(targetId + " "));
          if (match) {
            match.click();
            return true;
          }
          return false;
        }, id);
        if (!clicked) throw new Error(`Sidebar item not found for ${id}`);
      }
      // Wait for recipe fetch + PNG texture decode + initial render
      await page.waitForTimeout(WAIT_MS);

      for (const shot of neededShots) {
        const fname = item.files?.[shot] || `${id}__${shot}.png`;
        const outPath = path.join(OUT, fname);
        await applyShotControls(page, shot);
        await page.waitForTimeout(350);
        const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
        const recipeErr = await page.evaluate(() => document.querySelector(".lab-error")?.textContent || null);
        await grabFrame(page, cdp, outPath);
        const newErrs = pageErrors.slice(errBefore);
        if (recipeErr || newErrs.length > 0 || !stats || stats.tris === 0) {
          errors.push({ id, shot, recipeErr, newErrs, stats });
        }
        results.push({ id, shot, file: fname, stats, recipeErr, errCount: newErrs.length });
      }
    } catch (e) {
      errors.push({ id, exception: String(e).slice(0, 200) });
      results.push({ id, error: String(e).slice(0, 200) });
    }
  }
  await page.close();
}

async function main() {
  mkdirSync(OUT, { recursive: true });
  const queue = buildQueue();
  if (queue.length === 0) {
    console.error("No objects to capture.");
    process.exit(1);
  }

  const browser = await playwright.chromium.launch({
    headless: true,
    args: [
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader",
      "--disable-gpu-sandbox",
      "--no-sandbox",
      "--disable-dev-shm-usage",
    ],
  });

  const results = [];
  const errors = [];
  const tStart = Date.now();
  const tag = SHARD ? `[shard ${SHARD}]` : "";

  for (let b = 0; b < queue.length; b += BATCH_SIZE) {
    const slice = queue.slice(b, b + BATCH_SIZE);
    if (MODE === "url") {
      await captureBatchUrlMode(browser, slice, results, errors);
    } else {
      await captureBatchFastMode(browser, slice, results, errors);
    }
    const elapsed = ((Date.now() - tStart) / 1000).toFixed(1);
    console.log(
      `${tag}[batch ${Math.floor(b / BATCH_SIZE) + 1}/${Math.ceil(queue.length / BATCH_SIZE)}] ` +
      `${Math.min(b + BATCH_SIZE, queue.length)}/${queue.length} objects (${results.length} frames, ${errors.length} errs, ${elapsed}s)`
    );
  }

  await browser.close();
  const suffix = SHARD ? `-${SHARD.replace("/", "of")}` : "";
  const reportPath = path.join(OUT, `capture-results${suffix}.json`);
  writeFileSync(reportPath, JSON.stringify({ total: results.length, errors, results }, null, 2) + "\n");
  console.log(`${tag} DONE: ${results.length} frames, ${errors.length} errors -> ${reportPath}`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
