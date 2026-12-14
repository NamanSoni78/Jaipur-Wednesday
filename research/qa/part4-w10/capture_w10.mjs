#!/usr/bin/env node
import { createRequire } from "node:module";
import { mkdirSync, readFileSync, existsSync } from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
const pwPaths = [
  "/tmp/w9-tools/node_modules/playwright-core",
  "/tmp/pw_w7/node_modules/playwright-core",
  "/tmp/w8_pw/node_modules/playwright-core",
];
let chromium;
for (const p of pwPaths) {
  if (existsSync(p)) {
    ({ chromium } = require(p));
    break;
  }
}

function parseArgs(argv) {
  const args = { base: "http://127.0.0.2:3010", out: "/tmp/w10_raw", jobs: null, batchSize: 12 };
  for (let i = 2; i < argv.length; i++) {
    if (argv[i] === "--base") args.base = argv[++i];
    else if (argv[i] === "--out") args.out = argv[++i];
    else if (argv[i] === "--jobs") args.jobs = argv[++i];
    else if (argv[i] === "--batch-size") args.batchSize = Number(argv[++i]);
  }
  return args;
}

async function run() {
  const args = parseArgs(process.argv);
  mkdirSync(args.out, { recursive: true });
  const jobs = JSON.parse(readFileSync(args.jobs, "utf-8"));
  const browser = await chromium.launch({
    executablePath: "/usr/bin/chromium",
    headless: true,
    args: [
      "--no-sandbox",
      "--disable-dev-shm-usage",
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-webgl",
      "--ignore-gpu-blocklist",
    ],
  });

  let page = null;
  let ok = 0, fail = 0;
  try {
    for (let i = 0; i < jobs.length; i++) {
      if (!page || i % args.batchSize === 0) {
        if (page) await page.close().catch(() => {});
        page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
      }
      const j = jobs[i];
      const url = `${args.base}/objectlab?${j.query}`;
      try {
        await page.goto(url, { waitUntil: "domcontentloaded", timeout: 20000 });
        await page.waitForFunction(() => window.__LAB_READY === true || window.__LAB_ERROR, { timeout: 15000 });
        const err = await page.evaluate(() => window.__LAB_ERROR || null);
        if (err) throw new Error(err);
        await page.waitForTimeout(180);
        await page.screenshot({ path: path.join(args.out, j.name) });
        ok++;
      } catch (e) {
        fail++;
        console.error(`FAIL ${j.name}: ${e.message}`);
        await page.close().catch(() => {});
        page = null;
      }
    }
  } finally {
    if (page) await page.close().catch(() => {});
    await browser.close();
  }
  console.log(`Captured ${ok}/${jobs.length} (fail=${fail})`);
}
run();
