#!/usr/bin/env node
/**
 * capture_w4.mjs — Part 4 W4 (interior_arch) headless QA capture harness.
 *
 * Captures /objectlab renders at 1280x800 using SwiftShader WebGL.
 * Uses direct DOM switching + CDP Page.captureScreenshot so SwiftShader's rAF
 * loop never starves Playwright actionability or screenshot waits.
 * RAM discipline: closes and recreates the browser page every <=16 assets.
 */

import { createRequire } from "node:module";
import { mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
let chromium;
try {
  ({ chromium } = require("playwright"));
} catch {
  ({ chromium } = require("/tmp/pw/node_modules/playwright-core"));
}

const BASE = process.env.OBJECTLAB_URL || "http://localhost:3044";
const CATALOG_DIR = path.resolve("public/assets/objects/catalog/interior_arch");

function parseArgs(argv) {
  const args = { family: null, ids: null, out: "/tmp/w4_raw", mode: "beauty", limit: 0, offset: 0, tag: "" };
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--family") args.family = argv[++i];
    else if (a === "--ids") args.ids = argv[++i].split(",").map((s) => s.trim()).filter(Boolean);
    else if (a === "--out") args.out = argv[++i];
    else if (a === "--mode") args.mode = argv[++i];
    else if (a === "--limit") args.limit = Number(argv[++i]);
    else if (a === "--offset") args.offset = Number(argv[++i]);
    else if (a === "--tag") args.tag = argv[++i];
  }
  return args;
}

function getTargetRecipes(args) {
  const files = readdirSync(CATALOG_DIR).filter((f) => f.endsWith(".json")).sort();
  let recipes = files.map((f) => {
    const raw = JSON.parse(readFileSync(path.join(CATALOG_DIR, f), "utf8"));
    const isEmissive = (raw.materials || []).some((m) => Boolean(m.emissive));
    return { id: raw.id, family: raw.id.split(".")[1], isEmissive, label: raw.label };
  });
  if (args.ids) {
    const want = new Set(args.ids);
    recipes = recipes.filter((r) => want.has(r.id));
  } else if (args.family && args.family !== "all") {
    recipes = recipes.filter((r) => r.family === args.family);
  }
  if (args.offset > 0) recipes = recipes.slice(args.offset);
  if (args.limit > 0) recipes = recipes.slice(0, args.limit);
  return recipes;
}

async function launchBrowser() {
  return chromium.launch({
    args: [
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader",
      "--disable-gpu-sandbox",
      "--no-sandbox",
      "--disable-dev-shm-usage",
    ],
  });
}

async function cdpSnap(cdp, outFile) {
  const { data } = await cdp.send("Page.captureScreenshot", { format: "png" });
  writeFileSync(outFile, Buffer.from(data, "base64"));
}

async function domClickBtn(page, label) {
  await page.evaluate((lbl) => {
    const btns = Array.from(document.querySelectorAll("button"));
    const target = btns.find((b) => b.textContent?.trim().toUpperCase() === lbl.toUpperCase());
    if (target) target.click();
  }, label);
  await page.waitForTimeout(400);
}

async function domSelectObject(page, id) {
  await page.evaluate((objId) => {
    const input = document.querySelector(".lab-search");
    if (input) {
      const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
      setter.call(input, objId);
      input.dispatchEvent(new Event("input", { bubbles: true }));
    }
  }, id);
  await page.waitForTimeout(250);
  const clicked = await page.evaluate((objId) => {
    const btns = Array.from(document.querySelectorAll("button.lab-obj"));
    const target = btns.find((b) => b.textContent?.includes(objId));
    if (target) {
      target.click();
      return true;
    }
    return false;
  }, id);
  if (!clicked) {
    throw new Error(`Sidebar item not found for ${id}`);
  }
  await page.waitForTimeout(700);
}

async function main() {
  const args = parseArgs(process.argv);
  const recipes = getTargetRecipes(args);
  if (recipes.length === 0) {
    console.error("No matching recipes found.");
    process.exit(1);
  }
  mkdirSync(args.out, { recursive: true });
  const browser = await launchBrowser();
  const manifest = [];
  const suffix = args.tag ? `_${args.tag}` : "";

  const BATCH_SIZE = 16;
  for (let start = 0; start < recipes.length; start += BATCH_SIZE) {
    const slice = recipes.slice(start, start + BATCH_SIZE);
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    // Throttle rAF slightly so SwiftShader doesn't starve CDP screenshot calls
    await page.addInitScript(() => {
      const origRAF = window.requestAnimationFrame.bind(window);
      window.requestAnimationFrame = (cb) => setTimeout(() => origRAF(cb), 80);
    });
    const cdp = await page.context().newCDPSession(page);
    page.on("pageerror", (err) => console.error("  [pageerror]", String(err).slice(0, 160)));

    if (args.mode === "beauty") {
      const bootUrl = `${BASE}/objectlab?object=${encodeURIComponent(slice[0].id)}&light=day&lod=0&refcube=1`;
      await page.goto(bootUrl, { waitUntil: "domcontentloaded" });
      await page.waitForFunction(
        () => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready && document.querySelector(".lab-search")),
        { timeout: 30000 },
      ).catch(() => {});
      await page.waitForTimeout(800);

      for (let i = 0; i < slice.length; i++) {
        const r = slice[i];
        if (i > 0) {
          await domClickBtn(page, "DAY");
          await domSelectObject(page, r.id);
        }
        const fileA = path.join(args.out, `${r.id}__day${suffix}.png`);
        const statsA = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
        await cdpSnap(cdp, fileA);
        manifest.push({ id: r.id, shot: "day", file: fileA, stats: statsA });

        const shotB = r.isEmissive ? "night" : "golden";
        await domClickBtn(page, shotB.toUpperCase());
        const fileB = path.join(args.out, `${r.id}__${shotB}${suffix}.png`);
        const statsB = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
        await cdpSnap(cdp, fileB);
        manifest.push({ id: r.id, shot: shotB, file: fileB, stats: statsB });
        console.log(`  OK ${r.id} [day + ${shotB}] tris=${statsA?.tris ?? "?"}`);
      }
    } else {
      for (const r of slice) {
        const q =
          args.mode === "batch16"
            ? `object=${encodeURIComponent(r.id)}&light=golden&lod=0&batch=16`
            : args.mode === "lod2"
              ? `object=${encodeURIComponent(r.id)}&light=day&lod=2&bbox=1`
              : `object=${encodeURIComponent(r.id)}&light=night&lod=0`;
        const shotType = args.mode === "batch16" ? "batch" : args.mode === "lod2" ? "detail" : "night";
        const file = path.join(args.out, `${r.id}__${args.mode}${suffix}.png`);
        await page.goto(`${BASE}/objectlab?${q}`, { waitUntil: "domcontentloaded" });
        await page.waitForFunction(
          () => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready),
          { timeout: 30000 },
        ).catch(() => {});
        await page.waitForTimeout(800);
        const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
        await cdpSnap(cdp, file);
        manifest.push({ id: r.id, shot: shotType, file, stats });
        console.log(`  OK ${r.id} [${args.mode}] tris=${stats?.tris ?? "?"} calls=${stats?.drawCalls ?? "?"}`);
      }
    }
    await page.close();
  }

  await browser.close();
  const manifestPath = path.join(args.out, `manifest_${args.mode}${suffix}.json`);
  writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + "\n");
  console.log(`Captured ${manifest.length} frames -> ${manifestPath}`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
