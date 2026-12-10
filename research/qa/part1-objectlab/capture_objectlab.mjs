#!/usr/bin/env node
/**
 * capture_objectlab.mjs — headless QA screenshots for /objectlab (Task B).
 *
 * Usage:  node research/qa/part1-objectlab/capture_objectlab.mjs [baseURL]
 * Requires: playwright chromium installed (repo cache has chromium-1200).
 * WebGL runs on SwiftShader (software) via --use-angle=swiftshader.
 *
 * Shots:
 *   day      — door sample, LOD0, bbox on, DAY lighting
 *   golden   — door sample, LOD0, GOLDEN lighting
 *   night    — door sample, LOD0, NIGHT lighting (emissive pop)
 *   night-rickshaw — auto rickshaw, NIGHT (emissive headlight pops)
 *   batch64  — door sample, 64 instanced placements (proves draw-call batching)
 *   lod2     — door sample, LOD2 silhouette
 *   wall     — wall sample under GOLDEN (second gold standard)
 */

import { chromium } from "playwright";
import { mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const BASE = process.argv[2] || "http://localhost:3000";
const OUT = path.dirname(fileURLToPath(import.meta.url));

const SHOTS = [
  ["day", "?object=samples.door.wood.panel.a&light=day&lod=0&bbox=1&refcube=1"],
  ["golden", "?object=samples.door.wood.panel.a&light=golden&lod=0&bbox=1"],
  ["night", "?object=samples.door.wood.panel.a&light=night&lod=0&bbox=1"],
  ["night-rickshaw", "?object=samples.vehicle.auto.rickshaw.a&light=night&lod=0"],
  ["night-lamp", "?object=samples.light.street.lamp.a&light=night&lod=0"],
  ["batch64", "?object=samples.door.wood.panel.a&light=day&lod=1&batch=64"],
  ["batch64-wall", "?object=samples.wall.plaster.panel.a&light=golden&lod=1&batch=64"],
  ["lod2", "?object=samples.door.wood.panel.a&light=day&lod=2"],
  ["wall-golden", "?object=samples.wall.plaster.panel.a&light=golden&lod=0&bbox=1"],
];

async function main() {
  mkdirSync(OUT, { recursive: true });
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
    const url = `${BASE}/objectlab${query}`;
    console.log(`== ${name}: ${url}`);
    await page.goto(url, { waitUntil: "domcontentloaded" });
    // wait for the studio ready flag (set after a few rendered frames)
    try {
      await page.waitForFunction(
        () => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready),
        { timeout: 30000 },
      );
    } catch {
      console.log("  WARN: ready flag never set — capturing anyway");
    }
    await page.waitForTimeout(2200); // texture + orbit settle
    const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
    const file = path.join(OUT, `${name}.png`);
    await page.screenshot({ path: file });
    console.log(
      `  -> ${path.basename(file)} stats:`,
      stats
        ? `fps=${stats.fps} tris=${stats.tris} calls=${stats.drawCalls} geom=${stats.geometries} tex=${stats.textures} inst=${stats.instances} gpu=${stats.gpu}`
        : "n/a",
    );
    summary.push({ name, url, stats });
  }
  await browser.close();
  const { writeFileSync } = await import("node:fs");
  writeFileSync(
    path.join(OUT, "capture-stats.json"),
    JSON.stringify(summary, null, 2) + "\n",
  );
  console.log("done — stats written to capture-stats.json");
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
