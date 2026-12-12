#!/usr/bin/env node
/**
 * capture_w5.mjs — High-speed headless /objectlab capture harness for Part 4 W5.
 *
 * Usage:
 *   node research/qa/part4-w5/capture_w5.mjs --jobs <jobs.json> --out <out_dir> [--base http://127.0.0.2:3005] [--wait 450]
 *
 * Modes:
 *   - Default (fast SPA switching): groups jobs into batches of <=16 assets per fresh BrowserContext.
 *     Loads /objectlab ONCE per batch, switches objects via .lab-search + .lab-obj click,
 *     and toggles DAY/GOLDEN/NIGHT + LOD0/LOD1/LOD2 in-place (~0.6s/frame vs ~25s reload).
 *   - Direct URL mode (for jobs with `direct: true` or `batch > 1`): navigates directly via query string.
 *
 * Job JSON item:
 *   { "frame": "w5-0001.png", "asset": "glass.mirror.wall.round.a", "shot": "day",
 *     "light": "day", "lod": 0, "refcube": true, "bbox": false, "batch": 1, "direct": false }
 */

import { createRequire } from "node:module";
import { mkdirSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import path from "node:path";

const require = createRequire("/tmp/pw/package.json");
const { chromium } = require("playwright-core");

function parseArgs(argv) {
  const args = { base: "http://127.0.0.2:3005", jobs: "", out: "", wait: 450, skipExisting: false };
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--base") args.base = argv[++i];
    else if (a === "--jobs") args.jobs = argv[++i];
    else if (a === "--out") args.out = argv[++i];
    else if (a === "--wait") args.wait = Number(argv[++i]);
    else if (a === "--skip-existing") args.skipExisting = true;
  }
  return args;
}

async function clickControl(page, text) {
  const btn = page.locator(".lab-controls button", { hasText: new RegExp(`^${text}$`) });
  if (await btn.count()) {
    const cls = (await btn.first().getAttribute("class")) || "";
    if (!cls.includes("active")) {
      await btn.first().click();
    }
  }
}

async function setToggle(page, text, wantOn) {
  const btn = page.locator(".lab-controls button", { hasText: new RegExp(`^${text}$`) });
  if (await btn.count()) {
    const cls = (await btn.first().getAttribute("class")) || "";
    const isOn = cls.includes("active");
    if (isOn !== wantOn) await btn.first().click();
  }
}

async function main() {
  const args = parseArgs(process.argv);
  if (!args.jobs || !args.out) {
    console.error("Usage: node capture_w5.mjs --jobs <jobs.json> --out <out_dir> [--base URL] [--wait 450] [--skip-existing]");
    process.exit(1);
  }
  const allJobs = JSON.parse(readFileSync(args.jobs, "utf8"));
  mkdirSync(args.out, { recursive: true });

  const jobs = args.skipExisting
    ? allJobs.filter((j) => !existsSync(path.join(args.out, j.frame)))
    : allJobs;

  if (jobs.length === 0) {
    console.log("All frames already exist, nothing to capture.");
    return;
  }

  // Group jobs by asset preserving order, then chunk into batches of <=16 assets (RAM discipline)
  const directJobs = jobs.filter((j) => j.direct || (j.batch && j.batch > 1));
  const spaJobs = jobs.filter((j) => !j.direct && !(j.batch && j.batch > 1));

  const byAsset = [];
  const assetMap = new Map();
  for (const j of spaJobs) {
    if (!assetMap.has(j.asset)) {
      const list = [];
      assetMap.set(j.asset, list);
      byAsset.push([j.asset, list]);
    }
    assetMap.get(j.asset).push(j);
  }

  const browser = await chromium.launch({
    executablePath: "/usr/bin/chromium",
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
  let done = 0;
  const total = jobs.length;
  const BATCH_ASSETS = 16;

  // 1. Fast SPA batches (<=16 assets per page/context)
  for (let i = 0; i < byAsset.length; i += BATCH_ASSETS) {
    const slice = byAsset.slice(i, i + BATCH_ASSETS);
    const firstAsset = slice[0][0];
    const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const page = await context.newPage();
    const errors = [];
    page.on("console", (msg) => {
      if (msg.type() === "error") errors.push(msg.text().slice(0, 180));
    });
    page.on("pageerror", (err) => errors.push(String(err).slice(0, 180)));

    try {
      const initUrl = `${args.base}/objectlab?object=${encodeURIComponent(firstAsset)}&light=day&lod=0&refcube=1`;
      await page.goto(initUrl, { waitUntil: "domcontentloaded", timeout: 30000 });
      await page.waitForFunction(() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready), { timeout: 30000 });
      await page.waitForTimeout(500);

      let currentAsset = firstAsset;
      for (const [assetId, assetJobs] of slice) {
        if (assetId !== currentAsset) {
          const search = page.locator("input.lab-search");
          await search.fill(assetId);
          const item = page.locator("button.lab-obj", { has: page.locator(".lab-obj-id", { hasText: new RegExp(`^${assetId.replace(/\./g, "\\.")}$`) }) });
          await item.first().waitFor({ state: "visible", timeout: 8000 });
          await item.first().click();
          currentAsset = assetId;
          await page.waitForTimeout(args.wait);
        }

        for (const job of assetJobs) {
          errors.length = 0;
          const lightLabel = (job.light || "day").toUpperCase();
          const lodLabel = `LOD${job.lod ?? 0}`;
          await clickControl(page, lightLabel);
          await clickControl(page, lodLabel);
          await setToggle(page, "1M", job.refcube !== false);
          await setToggle(page, "BBOX", Boolean(job.bbox));
          await page.waitForTimeout(args.wait);

          const outPath = path.join(args.out, job.frame);
          const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
          await page.screenshot({ path: outPath });
          results.push({ frame: job.frame, asset: job.asset, shot: job.shot, ok: true, stats, errors: [...errors] });
          done++;
          if (done % 16 === 0 || done === total) {
            console.log(`[${done}/${total}] ${job.frame} (${job.asset} ${job.shot}) tris=${stats?.tris ?? "?"} errs=${errors.length}`);
          }
        }
      }
    } catch (e) {
      console.error(`BATCH ERR at asset batch ${i}: ${e.message}`);
      for (const [, assetJobs] of slice) {
        for (const job of assetJobs) {
          if (!existsSync(path.join(args.out, job.frame))) {
            results.push({ frame: job.frame, asset: job.asset, shot: job.shot, ok: false, error: e.message });
            done++;
          }
        }
      }
    }
    await context.close();
  }

  // 2. Direct URL jobs (batch=16 sheets, custom queries)
  for (let i = 0; i < directJobs.length; i += 8) {
    const slice = directJobs.slice(i, i + 8);
    const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const page = await context.newPage();
    const errors = [];
    page.on("console", (msg) => {
      if (msg.type() === "error") errors.push(msg.text().slice(0, 180));
    });
    page.on("pageerror", (err) => errors.push(String(err).slice(0, 180)));

    for (const job of slice) {
      errors.length = 0;
      const q = job.query || `?object=${encodeURIComponent(job.asset)}&light=${job.light || "day"}&lod=${job.lod ?? 0}&batch=${job.batch || 1}&refcube=${job.refcube === false ? 0 : 1}${job.bbox ? "&bbox=1" : ""}`;
      const url = `${args.base}/objectlab${q}`;
      try {
        await page.goto(url, { waitUntil: "domcontentloaded", timeout: 30000 });
        await page.waitForFunction(() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready), { timeout: 30000 });
        await page.waitForTimeout(Math.max(args.wait, 700));
        const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
        await page.screenshot({ path: path.join(args.out, job.frame) });
        results.push({ frame: job.frame, asset: job.asset, shot: job.shot, ok: true, stats, errors: [...errors] });
        done++;
        console.log(`[${done}/${total}] ${job.frame} (${job.asset} ${job.shot}) tris=${stats?.tris ?? "?"} inst=${stats?.instances ?? "?"}`);
      } catch (e) {
        console.error(`DIRECT ERR ${job.frame}: ${e.message}`);
        results.push({ frame: job.frame, asset: job.asset, shot: job.shot, ok: false, error: e.message });
        done++;
      }
    }
    await context.close();
  }

  await browser.close();
  writeFileSync(path.join(args.out, "capture-results.json"), JSON.stringify(results, null, 2) + "\n");
  console.log(`Captured ${results.filter((r) => r.ok).length}/${results.length} frames.`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
