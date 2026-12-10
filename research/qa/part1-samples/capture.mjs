#!/usr/bin/env node
/**
 * capture.mjs — TASK D headless QA screenshots for the 12 gold-standard
 * sample objects via /objectlab deep links.
 *
 * Same harness as research/qa/part1-objectlab/capture_objectlab.mjs (Task B):
 * playwright + SwiftShader WebGL, wait for window.__OBJECTLAB__.ready.
 * (playwright resolves from the shared global install via createRequire.)
 *
 * Usage:  node research/qa/part1-samples/capture.mjs [baseURL] [nameFilter]
 * Shots -> research/qa/part1-samples/shots/
 *   - all 12 objects: DAY, lod=0, bbox=1 (containment visible)
 *   - rickshaw + neem + street lamp: also GOLDEN + NIGHT lod=0, DAY lod=2
 *   - variant proofs: rickshaw variant=1 (yellow_top), sofa variant=0 (mustard)
 */
import { createRequire } from "node:module";
import { mkdirSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const BASE = process.argv[2] || "http://localhost:3000";
const FILTER = process.argv[3] || "";
const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(HERE, "shots");
mkdirSync(OUT, { recursive: true });

const slug = (id) => id.replace("samples.", "");

const SHOTS = [];
// 1) every object: DAY lod0 with bbox
for (const id of [
  "samples.window.jaali.a",
  "samples.tree.neem.a",
  "samples.road.straight.a",
  "samples.light.street.lamp.a",
  "samples.vehicle.auto.rickshaw.a",
  "samples.furniture.sofa.a",
  "samples.decor.painting.a",
  "samples.market.thela.cart.a",
  "samples.rooftop.tank.a",
  "samples.street.dustbin.a",
  "samples.kitchen.gas.stove.a",
  "samples.sign.shop.board.a",
]) {
  SHOTS.push([`${slug(id)}.day.lod0`, `?object=${id}&light=day&lod=0&bbox=1`]);
}
// 2) three representative objects: GOLDEN + NIGHT lod0, DAY lod2 silhouette
for (const id of [
  "samples.vehicle.auto.rickshaw.a",
  "samples.tree.neem.a",
  "samples.light.street.lamp.a",
]) {
  SHOTS.push([`${slug(id)}.golden.lod0`, `?object=${id}&light=golden&lod=0`]);
  SHOTS.push([`${slug(id)}.night.lod0`, `?object=${id}&light=night&lod=0`]);
  SHOTS.push([`${slug(id)}.day.lod2`, `?object=${id}&light=day&lod=2`]);
}
// 3) variant proofs
SHOTS.push([
  "vehicle.auto.rickshaw.variant1.day.lod0",
  "?object=samples.vehicle.auto.rickshaw.a&light=day&lod=0&variant=1",
]);
SHOTS.push([
  "furniture.sofa.variant0.day.lod0",
  "?object=samples.furniture.sofa.a&light=day&lod=0&variant=0",
]);

async function main() {
  const browser = await chromium.launch({
    args: [
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader",
      "--disable-gpu-sandbox",
      "--no-sandbox",
    ],
  });
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  page.on("console", (msg) => {
    if (msg.type() === "error") console.log("  [console.error]", msg.text().slice(0, 200));
  });
  page.on("pageerror", (err) => console.log("  [pageerror]", String(err).slice(0, 200)));

  const summary = [];
  for (const [name, query] of SHOTS) {
    if (FILTER && !name.includes(FILTER)) continue;
    const url = `${BASE}/objectlab${query}`;
    console.log(`== ${name}`);
    await page.goto(url, { waitUntil: "domcontentloaded" });
    try {
      await page.waitForFunction(
        () => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready),
        { timeout: 45000 },
      );
    } catch {
      console.log("  WARN: ready flag never set — capturing anyway");
    }
    await page.waitForTimeout(2500); // texture + orbit settle
    const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
    const file = path.join(OUT, `${name}.png`);
    await page.screenshot({ path: file });
    console.log(
      `  -> shots/${path.basename(file)}`,
      stats
        ? `fps=${stats.fps} tris=${stats.tris} calls=${stats.drawCalls} geom=${stats.geometries} tex=${stats.textures}`
        : "stats n/a",
    );
    summary.push({ name, url, stats });
  }
  await browser.close();
  writeFileSync(
    path.join(HERE, "capture-stats.json"),
    JSON.stringify(summary, null, 2) + "\n",
  );
  console.log(`done — ${summary.length} shots, stats written to capture-stats.json`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
