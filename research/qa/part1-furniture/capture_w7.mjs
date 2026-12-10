#!/usr/bin/env node
/**
 * capture_w7.mjs — W7 furniture visual QA screenshots.
 * Usage: node research/qa/part1-furniture/capture_w7.mjs [baseURL] [shotsFile] [outPrefix]
 * Shots file: JSON array of [name, querySuffix]. Default: a rotating sample.
 * WebGL on SwiftShader (software) — same flags as the repo's capture_objectlab.mjs.
 */
import { chromium } from "playwright";
import { mkdirSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { readFileSync } from "node:fs";

const BASE = process.argv[2] || "http://localhost:3000";
const SHOTS_FILE = process.argv[3] || null;
const PREFIX = process.argv[4] || "";
const OUT = path.join(path.dirname(fileURLToPath(import.meta.url)), "shots");
mkdirSync(OUT, { recursive: true });

let SHOTS = [["smoke", "?object=furniture.chair.mono.classic.a&light=day&lod=0"]];
if (SHOTS_FILE) {
  SHOTS = JSON.parse(readFileSync(SHOTS_FILE, "utf-8"));
}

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
  const page = await browser.newPage({ viewport: { width: 1000, height: 760 } });
  page.on("console", (msg) => {
    if (msg.type() === "error") console.log("  [console.error]", msg.text().slice(0, 160));
  });
  page.on("pageerror", (err) => console.log("  [pageerror]", String(err).slice(0, 160)));

  const summary = [];
  for (const [name, query] of SHOTS) {
    const url = `${BASE}/objectlab${query}`;
    process.stdout.write(`== ${name} `);
    await page.goto(url, { waitUntil: "domcontentloaded" });
    try {
      await page.waitForSelector("canvas", { timeout: 20000 });
    } catch {
      console.log("NO CANVAS");
      continue;
    }
    await page.waitForTimeout(2600); // load + settle + first frames
    const file = path.join(OUT, `${PREFIX}${name}.jpg`);
    await page.screenshot({ path: file, type: "jpeg", quality: 72 });
    summary.push({ name, url });
    console.log("ok");
  }
  await browser.close();
  writeFileSync(
    path.join(OUT, `${PREFIX}shots.json`),
    JSON.stringify(summary, null, 2)
  );
  console.log(`\n${summary.length} screenshots -> ${OUT}`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
