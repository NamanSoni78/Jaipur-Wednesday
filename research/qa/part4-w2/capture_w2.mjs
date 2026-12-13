#!/usr/bin/env node
/**
 * capture_w2.mjs — Reliable headless /objectlab QA capture harness for Part 4 W2 (doors).
 *
 * Uses playwright-core + Playwright headless shell with SwiftShader WebGL.
 * Uses rAF-pausing before CDP Page.captureScreenshot so SwiftShader never starves
 * Chromium's compositor. Loads /objectlab once per batch of <=16 assets, switches
 * objects via sidebar search, and relaunches Chromium after every batch for RAM discipline.
 */

import { createRequire } from "node:module";
import { mkdirSync, readdirSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require("/tmp/pw/node_modules/playwright-core");

const BASE = process.env.BASE_URL || "http://localhost:3022";
const CATALOG_DIR = path.resolve("public/assets/objects/catalog/doors");

function parseArgs(argv) {
  const args = {
    family: null,
    ids: null,
    out: "/tmp/w2_raw",
    sheets: false,
    resume: false,
    batchSize: 16,
    startIdx: 0,
    limit: 0,
    shots: "day,alt",
    refcube: 1,
    bbox: 0,
    lod: 0,
  };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    if (k === "--family") args.family = argv[++i];
    else if (k === "--ids") args.ids = argv[++i].split(",").filter(Boolean);
    else if (k === "--out") args.out = argv[++i];
    else if (k === "--sheets") args.sheets = true;
    else if (k === "--resume") args.resume = true;
    else if (k === "--batch-size") args.batchSize = Math.min(16, Number(argv[++i]) || 16);
    else if (k === "--start") args.startIdx = Number(argv[++i]) || 0;
    else if (k === "--limit") args.limit = Number(argv[++i]) || 0;
    else if (k === "--shots") args.shots = argv[++i];
    else if (k === "--bbox") args.bbox = Number(argv[++i]) || 0;
    else if (k === "--lod") args.lod = Number(argv[++i]) || 0;
  }
  return args;
}

function isEmissiveRecipe(id) {
  const fp = path.join(CATALOG_DIR, `${id}.json`);
  if (!existsSync(fp)) return false;
  try {
    const r = JSON.parse(readFileSync(fp, "utf8"));
    return (r.materials || []).some((m) => m.emissive && (m.emissiveIntensity ?? 0) > 0);
  } catch {
    return false;
  }
}

function getIds(args) {
  if (args.ids) return args.ids;
  const all = readdirSync(CATALOG_DIR)
    .filter((f) => f.endsWith(".json"))
    .map((f) => f.slice(0, -5))
    .sort();
  let filtered = args.family ? all.filter((id) => id.startsWith(`doors.${args.family}.`)) : all;
  if (args.startIdx > 0) filtered = filtered.slice(args.startIdx);
  if (args.limit > 0) filtered = filtered.slice(0, args.limit);
  return filtered;
}

async function launchContext() {
  const browser = await chromium.launch({
    args: [
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader",
      "--disable-gpu-sandbox",
      "--no-sandbox",
      "--disable-dev-shm-usage",
    ],
  });
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  await context.addInitScript(() => {
    const origRAF = window.requestAnimationFrame.bind(window);
    window.__W2_RAF_PAUSED__ = false;
    window.__W2_RAF_QUEUE__ = [];
    window.__W2_FRAME_COUNT__ = 0;
    window.requestAnimationFrame = (cb) => {
      if (window.__W2_RAF_PAUSED__) {
        window.__W2_RAF_QUEUE__.push(cb);
        return 0;
      }
      return origRAF((ts) => {
        window.__W2_FRAME_COUNT__++;
        cb(ts);
      });
    };
    window.__W2_RESUME_RAF__ = () => {
      window.__W2_RAF_PAUSED__ = false;
      const q = window.__W2_RAF_QUEUE__.splice(0);
      for (const cb of q) origRAF((ts) => { window.__W2_FRAME_COUNT__++; cb(ts); });
    };
  });
  const page = await context.newPage();
  const cdp = await context.newCDPSession(page);
  return { browser, context, page, cdp };
}

async function renderFramesAndSnap(page, cdp, fp, frames = 2) {
  await page.evaluate(() => { window.__W2_RESUME_RAF__?.(); });
  const fc = await page.evaluate(() => window.__W2_FRAME_COUNT__ || 0);
  await page.waitForFunction((n) => (window.__W2_FRAME_COUNT__ || 0) >= n, fc + frames, { timeout: 25000 }).catch(() => {});
  await page.evaluate(() => { window.__W2_RAF_PAUSED__ = true; });
  const { data } = await cdp.send("Page.captureScreenshot", { format: "png", fromSurface: true });
  writeFileSync(fp, Buffer.from(data, "base64"));
}

async function waitReady(page) {
  await page.waitForFunction(
    () => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready),
    { timeout: 30000 },
  ).catch(() => {});
}

async function clickLightButton(page, targetLight) {
  const label = targetLight.toUpperCase();
  await page.evaluate((lbl) => {
    const btns = Array.from(document.querySelectorAll("button"));
    const b = btns.find((el) => el.textContent && el.textContent.trim().toUpperCase() === lbl);
    if (b) b.click();
  }, label);
}

async function selectInSidebar(page, id) {
  await page.evaluate(() => { window.__W2_RAF_PAUSED__ = true; });
  const input = page.locator("input.lab-search");
  if ((await input.count()) === 0) return false;
  await input.fill(id);
  await page.waitForTimeout(80);
  const btn = page.locator(`button.lab-obj[title^="${id} "]`).first();
  if ((await btn.count()) === 0) return false;
  await btn.click();
  await page.evaluate(() => document.activeElement?.blur());
  await page.waitForTimeout(250);
  return true;
}

async function captureBatchSheets(outDir) {
  const SHEET_TARGETS = [
    ["sheet_01_panel_haveli_golden", "doors.panel.carved.haveli_double_portal", "golden", 0],
    ["sheet_02_panel_teak_day", "doors.panel.four.teak_classic", "day", 0],
    ["sheet_03_panel_arched_golden", "doors.panel.arched.mughal_cusped_teak", "golden", 0],
    ["sheet_04_flush_painted_day", "doors.flush.painted.jaipur_worn", "day", 0],
    ["sheet_05_flush_laminate_golden", "doors.flush.laminate.teak_digital_lock", "golden", 0],
    ["sheet_06_special_collapsible_golden", "doors.special.collapsible.johari_heavy", "golden", 0],
    ["sheet_07_special_jaali_day", "doors.special.jaali.mughal_double", "day", 0],
    ["sheet_08_special_fire_night", "doors.special.fire.single_panic", "night", 0],
    ["sheet_09_frame_sandstone_golden", "doors.frame.stone.haveli_bracket", "golden", 0],
    ["sheet_10_frame_steel_day", "doors.frame.steel.pressed_single", "day", 0],
    ["sheet_11_hw_knocker_golden", "doors.hw.knocker.lion_brass", "golden", 0],
    ["sheet_12_hw_aldrop_day", "doors.hw.lock.aldrop_brass", "day", 0],
    ["sheet_13_indian_toran_golden", "doors.indian.toran.marigold", "golden", 0],
    ["sheet_14_indian_nameplate_night", "doors.indian.nameplate.led_villa", "night", 0],
    ["sheet_15_panel_lod2_day", "doors.panel.carved.haveli_double_portal", "day", 2],
  ];
  const { browser, page, cdp } = await launchContext();
  const results = [];
  for (const [name, id, light, lod] of SHEET_TARGETS) {
    const url = `${BASE}/objectlab?object=${encodeURIComponent(id)}&light=${light}&lod=${lod}&batch=16`;
    await page.goto(url, { waitUntil: "domcontentloaded" });
    await waitReady(page);
    const fp = path.join(outDir, `${name}.png`);
    await renderFramesAndSnap(page, cdp, fp, 3);
    const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
    console.log(`[sheet] ${name} -> tris=${stats?.tris ?? "?"} calls=${stats?.drawCalls ?? "?"}`);
    results.push({ name, id, light, lod, batch: 16, file: `${name}.png`, stats });
  }
  await browser.close();
  writeFileSync(path.join(outDir, "sheets_manifest.json"), JSON.stringify(results, null, 2) + "\n");
}

async function main() {
  const args = parseArgs(process.argv);
  mkdirSync(args.out, { recursive: true });

  if (args.sheets) {
    await captureBatchSheets(args.out);
    return;
  }

  const ids = getIds(args);
  const shotModes = args.shots.split(",").filter(Boolean);

  const pending = args.resume
    ? ids.filter((id) => {
        const altLight = isEmissiveRecipe(id) ? "night" : "golden";
        return shotModes.some((sm) => {
          const mode = sm === "alt" ? altLight : sm;
          return !existsSync(path.join(args.out, `${id}__${mode}_lod${args.lod}.png`));
        });
      })
    : ids;

  console.log(`Capturing ${pending.length}/${ids.length} assets in batches of ${args.batchSize} -> ${args.out}`);

  const manifestPath = path.join(args.out, "manifest.json");
  let manifest = [];
  if (args.resume && existsSync(manifestPath)) {
    try { manifest = JSON.parse(readFileSync(manifestPath, "utf8")); } catch {}
  }

  for (let b = 0; b < pending.length; b += args.batchSize) {
    const slice = pending.slice(b, b + args.batchSize);
    const { browser, page, cdp } = await launchContext();
    let pageErrors = 0;
    page.on("pageerror", (err) => {
      pageErrors++;
      console.error("  [pageerror]", String(err).slice(0, 150));
    });

    const firstId = slice[0];
    const initUrl = `${BASE}/objectlab?object=${encodeURIComponent(firstId)}&light=day&lod=${args.lod}&refcube=${args.refcube}&bbox=${args.bbox}`;
    await page.goto(initUrl, { waitUntil: "domcontentloaded" });
    await waitReady(page);
    await page.waitForSelector("button.lab-obj", { timeout: 25000 }).catch(() => {});

    for (let idx = 0; idx < slice.length; idx++) {
      const id = slice[idx];
      const emissive = isEmissiveRecipe(id);
      const altLight = emissive ? "night" : "golden";

      if (idx > 0) {
        const ok = await selectInSidebar(page, id);
        if (!ok) {
          const fallbackUrl = `${BASE}/objectlab?object=${encodeURIComponent(id)}&light=day&lod=${args.lod}&refcube=${args.refcube}&bbox=${args.bbox}`;
          await page.goto(fallbackUrl, { waitUntil: "domcontentloaded" });
          await waitReady(page);
        }
      }

      for (const sm of shotModes) {
        const mode = sm === "alt" ? altLight : sm;
        await clickLightButton(page, mode);
        const fname = `${id}__${mode}_lod${args.lod}.png`;
        const fp = path.join(args.out, fname);
        await renderFramesAndSnap(page, cdp, fp, 2);
        const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
        manifest.push({ id, shot: mode, lod: args.lod, file: fname, stats, emissive });
      }
      process.stdout.write(".");
    }
    console.log(` batch ${Math.floor(b / args.batchSize) + 1}/${Math.ceil(pending.length / args.batchSize)} done (pageErrors=${pageErrors})`);
    await browser.close();
    writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + "\n");
  }

  console.log(`Done! ${pending.length} assets processed -> ${args.out}`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
