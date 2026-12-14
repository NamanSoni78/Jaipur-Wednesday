#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/tmp/pw_w7/package.json');
const { chromium } = require('playwright-core');

const args = process.argv.slice(2);
const getArg = (flag, def = null) => {
  const i = args.indexOf(flag);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : def;
};
const hasFlag = (flag) => args.includes(flag);

const baseUrl = getArg('--url', 'http://objectlab.local:3078/objectlab');
const outDir = getArg('--out', '/dev/shm/w7_raw/bench');
const shots = (getArg('--shots', 'day,golden') || 'day,golden').split(',').map((s) => s.trim()).filter(Boolean);
const idsArg = getArg('--ids', '');
const fileArg = getArg('--file', '');
const skipExisting = hasFlag('--skip-existing');
const batchSize = parseInt(getArg('--batch-size', '16'), 10);
const waitMs = parseInt(getArg('--wait-ms', '650'), 10);

let ids = [];
if (idsArg) ids = idsArg.split(',').map((s) => s.trim()).filter(Boolean);
else if (fileArg) ids = fs.readFileSync(fileArg, 'utf8').split(/\r?\n/).map((s) => s.trim()).filter(Boolean);

if (!ids.length) {
  console.error('Usage: node capture_w7.mjs --ids a,b | --file list.txt --out dir --shots day,golden,night,lod2,batch16');
  process.exit(1);
}

fs.mkdirSync(outDir, { recursive: true });

function shotParams(id, shot) {
  if (shot === 'day') return `?object=${encodeURIComponent(id)}&light=day&lod=0&bbox=1&refcube=1`;
  if (shot === 'golden') return `?object=${encodeURIComponent(id)}&light=golden&lod=0&bbox=0&refcube=0`;
  if (shot === 'night') return `?object=${encodeURIComponent(id)}&light=night&lod=0&bbox=0&refcube=0`;
  if (shot === 'lod2') return `?object=${encodeURIComponent(id)}&light=day&lod=2&bbox=0&refcube=0`;
  if (shot === 'batch16') return `?object=${encodeURIComponent(id)}&light=golden&lod=0&bbox=0&refcube=0&batch=16`;
  if (shot === 'batch16_day') return `?object=${encodeURIComponent(id)}&light=day&lod=0&bbox=0&refcube=0&batch=16`;
  if (shot === 'batch16_night') return `?object=${encodeURIComponent(id)}&light=night&lod=0&bbox=0&refcube=0&batch=16`;
  return `?object=${encodeURIComponent(id)}&light=day&lod=0&bbox=0&refcube=0`;
}

async function launchBrowser() {
  return chromium.launch({
    executablePath: '/usr/bin/chromium',
    headless: true,
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-dev-shm-usage',
      '--use-gl=angle',
      '--use-angle=swiftshader',
      '--enable-webgl',
      '--ignore-gpu-blocklist',
      '--host-resolver-rules=MAP objectlab.local 127.0.0.1',
    ],
  });
}

let captured = 0;
let skipped = 0;

for (let b = 0; b < ids.length; b += batchSize) {
  const chunk = ids.slice(b, b + batchSize);
  // Check if all shots in chunk already exist
  const pending = [];
  for (const id of chunk) {
    for (const shot of shots) {
      const outFile = path.join(outDir, `${id}__${shot}.png`);
      if (skipExisting && fs.existsSync(outFile)) {
        skipped++;
      } else {
        pending.push({ id, shot, outFile });
      }
    }
  }
  if (!pending.length) continue;

  const browser = await launchBrowser();
  try {
    const context = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
    let page = await context.newPage();
    page.setDefaultTimeout(25000);

    for (const { id, shot, outFile } of pending) {
      const url = `${baseUrl}${shotParams(id, shot)}`;
      let ok = false;
      for (let attempt = 0; attempt < 2 && !ok; attempt++) {
        try {
          await page.goto(url, { waitUntil: 'domcontentloaded' });
          await page.waitForSelector('canvas', { timeout: 15000 });
          await page.waitForTimeout(shot.startsWith('batch16') ? waitMs + 450 : waitMs);
          await page.screenshot({ path: outFile, type: 'png' });
          captured++;
          ok = true;
        } catch (err) {
          if (attempt === 1) throw err;
          try { await page.close(); } catch {}
          page = await context.newPage();
          page.setDefaultTimeout(25000);
        }
      }
    }
    await context.close();
  } finally {
    await browser.close();
  }
}

console.log(`Done: captured=${captured}, skipped=${skipped}, out=${outDir}`);
