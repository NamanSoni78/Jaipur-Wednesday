import { createRequire } from "module";
import fs from "fs";
import path from "path";

const require = createRequire("/tmp/w9-tools/package.json");
const { chromium } = require("playwright-core");

const jobsPath = process.argv[2];
const outDir = process.argv[3];
fs.mkdirSync(outDir, { recursive: true });
const jobs = JSON.parse(fs.readFileSync(jobsPath, "utf8"));

const PUBLIC_DIR = "/tmp/jw-w9-decor/public";
const LAB_DIR = "/tmp/w9-lab";

const MIME = {
  ".html": "text/html",
  ".js": "application/javascript",
  ".json": "application/json",
  ".png": "image/png",
  ".jpg": "image/jpeg",
};

const browser = await chromium.launch({
  executablePath: "/usr/bin/chromium",
  headless: true,
  args: [
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--ignore-gpu-blocklist",
    "--no-sandbox",
    "--disable-dev-shm-usage",
  ],
});

let ok = 0, err = 0;
const BATCH = 32;

for (let i = 0; i < jobs.length; i += BATCH) {
  const slice = jobs.slice(i, i + BATCH);
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage();

  await page.route("http://objectlab.local/**", async (route) => {
    const url = new URL(route.request().url());
    const p = url.pathname;
    let filePath;
    if (p.startsWith("/__lab/")) {
      filePath = path.join(LAB_DIR, p.slice(7));
    } else {
      filePath = path.join(PUBLIC_DIR, p);
    }
    if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
      const ext = path.extname(filePath).toLowerCase();
      await route.fulfill({
        status: 200,
        contentType: MIME[ext] || "application/octet-stream",
        body: fs.readFileSync(filePath),
      });
    } else {
      await route.fulfill({ status: 404, body: "Not found: " + p });
    }
  });

  await page.goto("http://objectlab.local/__lab/index.html", { waitUntil: "load" });
  await page.waitForFunction(() => Boolean(window.__LAB), { timeout: 15000 });

  for (const job of slice) {
    try {
      if (job.mode === "grid") {
        await page.evaluate((j) => window.__LAB.showGrid(j), job);
      } else if (job.mode === "scene") {
        await page.evaluate((j) => window.__LAB.showScene(j), job);
      } else {
        await page.evaluate((j) => window.__LAB.show(j), job);
      }
      await page.screenshot({ path: path.join(outDir, job.out), type: "png" });
      ok++;
    } catch (e) {
      console.error("ERR", job.out, e.message);
      err++;
    }
  }
  await ctx.close();
  console.log(`Progress: ${Math.min(i + BATCH, jobs.length)}/${jobs.length} (ok=${ok}, err=${err})`);
}

await browser.close();
console.log(`Done: ok=${ok} err=${err}`);
process.exit(err > 0 ? 1 : 0);
