#!/usr/bin/env node
/**
 * capture_w6.mjs — W6 vegetation QA screenshots (adapted from
 * research/qa/part1-objectlab/capture_objectlab.mjs).
 *
 * Usage: node research/qa/part1-vegetation/capture_w6.mjs [baseURL] [shots.json]
 * Shots list defaults to w6_shots.json in the same directory.
 * Runs on SwiftShader WebGL (GPU-less sandbox) like previous agents.
 */
import { chromium } from "playwright";
import { mkdirSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const BASE = process.argv[2] || "http://localhost:3000";
const OUT = path.dirname(fileURLToPath(import.meta.url));
const SHOTS_FILE = process.argv[3] || path.join(OUT, "w6_shots.json");
const SHOTS = JSON.parse(readFileSync(SHOTS_FILE, "utf-8"));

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
    try {
      await page.waitForFunction(
        () => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready),
        { timeout: 30000 },
      );
    } catch {
      console.log("  WARN: ready flag never set — capturing anyway");
    }
    await page.waitForTimeout(2400); // texture + orbit settle
    const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
    const file = path.join(OUT, `${name}.png`);
    await page.screenshot({ path: file });
    console.log(
      `  -> ${path.basename(file)} stats:`,
      stats
        ? `fps=${stats.fps} tris=${stats.tris} calls=${stats.drawCalls} geom=${stats.geometries} tex=${stats.textures} inst=${stats.instances}`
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
  console.log(`done — ${SHOTS.length} shots, stats written to capture-stats.json`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
