#!/usr/bin/env node
/**
 * capture_w3.mjs — Fast headless ObjectLab QA capture harness for Part 4 W3 (windows).
 *
 * Uses playwright-core + Playwright Chromium headless shell with SwiftShader WebGL.
 * RAM discipline: opens a fresh page per BATCH_SIZE (<=16) assets, switches objects &
 * lighting in-page via sidebar search + controls. Filters index.json in-flight to
 * windows+samples so the React sidebar mounts 374 items instead of 6,104.
 */

import { mkdirSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import path from "node:path";

const PW_PATH = process.env.PW_PATH || "/tmp/pw-tools/node_modules/playwright-core/index.mjs";
const BASE = process.env.OBJECTLAB_URL || "http://localhost:3033";
const BATCH_SIZE = 16;

function parseArgs(argv) {
  const args = {
    ids: [],
    family: null,
    file: null,
    shots: "auto",
    outdir: "/tmp/w3_captures/default",
    batch16: null,
    lod: "0",
    refcube: "1",
    bbox: "0",
    waitMs: 400,
    skipExisting: false,
  };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    const v = argv[i + 1];
    if (k === "--ids") { args.ids = v.split(",").filter(Boolean); i++; }
    else if (k === "--family") { args.family = v; i++; }
    else if (k === "--file") { args.file = v; i++; }
    else if (k === "--shots") { args.shots = v; i++; }
    else if (k === "--outdir") { args.outdir = v; i++; }
    else if (k === "--batch16") { args.batch16 = v; i++; }
    else if (k === "--lod") { args.lod = v; i++; }
    else if (k === "--refcube") { args.refcube = v; i++; }
    else if (k === "--bbox") { args.bbox = v; i++; }
    else if (k === "--wait") { args.waitMs = Number(v); i++; }
    else if (k === "--skip-existing") { args.skipExisting = true; }
  }
  return args;
}

function hasEmissive(id) {
  const p = path.join("public/assets/objects/catalog/windows", `${id}.json`);
  if (!existsSync(p)) return false;
  try {
    const d = JSON.parse(readFileSync(p, "utf8"));
    return (d.materials || []).some((m) => Boolean(m.emissive));
  } catch {
    return false;
  }
}

function loadFilteredIndexJson() {
  const idx = JSON.parse(readFileSync("public/assets/objects/index.json", "utf8"));
  const keepCats = new Set(["windows", "samples"]);
  const categories = {};
  const objects = {};
  for (const [cat, info] of Object.entries(idx.categories)) {
    if (!keepCats.has(cat)) continue;
    categories[cat] = info;
    for (const id of info.ids) {
      if (idx.objects[id]) objects[id] = idx.objects[id];
    }
  }
  return JSON.stringify({ ...idx, categories, objects });
}

function getIdsForFamily(family) {
  const idx = JSON.parse(readFileSync("public/assets/objects/index.json", "utf8"));
  const ids = idx.categories?.windows?.ids || [];
  return ids.filter((id) => family === "all" || id.split(".")[1] === family).sort();
}

async function setupFastPage(browser, filteredIndexBody) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  await page.addInitScript(() => {
    const origRAF = window.requestAnimationFrame.bind(window);
    window.requestAnimationFrame = (cb) => setTimeout(() => origRAF(cb), 90);
  });
  page.on("pageerror", (err) => console.error("  [pageerror]", String(err).slice(0, 160)));
  await page.route("**/assets/objects/index.json", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: filteredIndexBody,
    });
  });
  return page;
}

async function clickControlButton(page, text) {
  await page.evaluate((lbl) => {
    const btns = Array.from(document.querySelectorAll(".lab-controls button.lab-btn"));
    const b = btns.find((el) => el.textContent?.trim() === lbl);
    if (b) b.click();
  }, text);
}

async function setToggle(page, text, wantActive) {
  await page.evaluate(({ lbl, want }) => {
    const btns = Array.from(document.querySelectorAll(".lab-controls button.lab-btn"));
    const b = btns.find((el) => el.textContent?.trim() === lbl);
    if (b && b.classList.contains("active") !== want) b.click();
  }, { lbl: text, want: wantActive });
}

async function selectObjectInSidebar(page, id) {
  await page.evaluate((targetId) => {
    const btns = Array.from(document.querySelectorAll("button.lab-obj"));
    const b = btns.find((el) => el.querySelector(".lab-obj-id")?.textContent?.trim() === targetId);
    if (!b) throw new Error("Object button not found in sidebar: " + targetId);
    b.click();
  }, id);
}

async function main() {
  const args = parseArgs(process.argv);
  mkdirSync(args.outdir, { recursive: true });
  const filteredIndexBody = loadFilteredIndexJson();

  const { chromium } = await import(PW_PATH);
  const browser = await chromium.launch({
    ...(process.env.CHROMIUM_BIN ? { executablePath: process.env.CHROMIUM_BIN } : {}),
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

  if (args.batch16) {
    const ids = args.batch16.split(",").filter(Boolean);
    console.log(`Capture W3 batch-16: ${ids.length} sheets -> ${args.outdir}`);
    const page = await setupFastPage(browser, filteredIndexBody);
    for (let i = 0; i < ids.length; i++) {
      const id = ids[i];
      const outPath = path.join(args.outdir, `${id}__batch16_golden.png`);
      const url = `${BASE}/objectlab?object=${encodeURIComponent(id)}&light=golden&lod=0&batch=16`;
      try {
        await page.goto(url, { waitUntil: "domcontentloaded", timeout: 45000 });
        await page.waitForFunction(() => Boolean(window.__OBJECTLAB__?.ready), { timeout: 45000 });
        await page.waitForTimeout(900);
        const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
        await page.screenshot({ path: outPath, timeout: 60000 });
        results.push({ id, shot: "batch", filename: path.basename(outPath), stats, ok: true });
        console.log(`  [${i + 1}/${ids.length}] ${path.basename(outPath)} (inst=${stats?.instances} tris=${stats?.tris})`);
      } catch (e) {
        console.error(`  [FAIL] ${id}: ${e.message.split("\n")[0]}`);
        results.push({ id, shot: "batch", ok: false, error: e.message.split("\n")[0] });
      }
    }
    await page.close();
  } else {
    let ids = args.ids;
    if (args.family) ids = getIdsForFamily(args.family);
    else if (args.file) ids = readFileSync(args.file, "utf8").split(/\r?\n/).map((s) => s.trim()).filter(Boolean);

    const groups = [];
    for (let i = 0; i < ids.length; i += BATCH_SIZE) {
      groups.push(ids.slice(i, i + BATCH_SIZE));
    }

    console.log(`Capture W3: ${ids.length} assets in ${groups.length} batch(es) -> ${args.outdir}`);
    let doneAssets = 0;

    for (let g = 0; g < groups.length; g++) {
      const batchIds = groups[g];
      if (args.skipExisting) {
        const allExist = batchIds.every((id) => {
          const sl = args.shots === "auto" ? (hasEmissive(id) ? ["day", "night"] : ["day", "golden"]) : args.shots.split(",");
          return sl.every((s) => existsSync(path.join(args.outdir, `${id}__${s}.png`)));
        });
        if (allExist) {
          doneAssets += batchIds.length;
          continue;
        }
      }

      const page = await setupFastPage(browser, filteredIndexBody);
      const initUrl = `${BASE}/objectlab?object=${encodeURIComponent(batchIds[0])}&light=day&lod=${args.lod}&refcube=${args.refcube}&bbox=${args.bbox}`;
      await page.goto(initUrl, { waitUntil: "domcontentloaded", timeout: 45000 });
      await page.waitForFunction(() => Boolean(window.__OBJECTLAB__?.ready), { timeout: 45000 });
      await page.waitForFunction(() => document.querySelectorAll("button.lab-obj").length > 10, { timeout: 30000 });
      await page.waitForTimeout(500);

      for (let j = 0; j < batchIds.length; j++) {
        const id = batchIds[j];
        const shotList = args.shots === "auto"
          ? (hasEmissive(id) ? ["day", "night"] : ["day", "golden"])
          : args.shots.split(",").filter(Boolean);

        if (args.skipExisting && shotList.every((s) => existsSync(path.join(args.outdir, `${id}__${s}.png`)))) {
          doneAssets++;
          continue;
        }

        try {
          if (j > 0) {
            await selectObjectInSidebar(page, id);
            await page.waitForTimeout(args.waitMs + 250);
          }

          for (const shot of shotList) {
            const outPath = path.join(args.outdir, `${id}__${shot}.png`);
            if (args.skipExisting && existsSync(outPath)) continue;

            const isLod2 = shot === "lod2";
            const lightBtn = isLod2 ? "DAY" : shot.toUpperCase();
            const lodBtn = isLod2 ? "LOD2" : `LOD${args.lod}`;
            const wantRef = shot === "day" && args.refcube === "1";

            await clickControlButton(page, lightBtn);
            await clickControlButton(page, lodBtn);
            await setToggle(page, "1M", wantRef);
            await page.waitForTimeout(args.waitMs);

            const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
            await page.screenshot({ path: outPath, timeout: 60000 });
            results.push({ id, shot, filename: path.basename(outPath), stats, ok: true });
          }
        } catch (e) {
          console.error(`  [FAIL ${id}]: ${e.message.split("\n")[0]}`);
          results.push({ id, ok: false, error: e.message.split("\n")[0] });
        }
        doneAssets++;
      }

      console.log(`  batch ${g + 1}/${groups.length} complete (${doneAssets}/${ids.length} assets)`);
      await page.close();
    }
  }

  await browser.close();
  writeFileSync(path.join(args.outdir, "capture-meta.json"), JSON.stringify(results, null, 2) + "\n");
  console.log(`Done: ${results.filter((r) => r.ok).length} frames captured.`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
