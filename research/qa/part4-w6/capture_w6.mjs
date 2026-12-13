#!/usr/bin/env node
/**
 * Part 4 W6 (rooftop) headless ObjectLab capture script.
 * Uses fast in-page sidebar selection (input.lab-search -> button.lab-obj) with 16-asset context recycling.
 */
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('/tmp/w6/pw/node_modules/playwright-core');

function parseArgs(argv) {
  const args = {
    base: 'http://127.0.0.2:3016',
    list: '',
    out: '/tmp/w6/raw/out',
    shots: 'auto',
    prefix: 'w6',
    startIdx: 1,
    waitMs: 220,
    manifest: '',
    batchSize: 16,
    mode: 'single', // single | batch16
    light: 'day',
    lod: '0',
    refcube: '1',
    bbox: '0',
  };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i], v = argv[i + 1];
    if (k === '--base') { args.base = v; i++; }
    else if (k === '--list') { args.list = v; i++; }
    else if (k === '--out') { args.out = v; i++; }
    else if (k === '--shots') { args.shots = v; i++; }
    else if (k === '--prefix') { args.prefix = v; i++; }
    else if (k === '--start-idx') { args.startIdx = parseInt(v, 10); i++; }
    else if (k === '--wait-ms') { args.waitMs = parseInt(v, 10); i++; }
    else if (k === '--manifest') { args.manifest = v; i++; }
    else if (k === '--batch-size') { args.batchSize = parseInt(v, 10); i++; }
    else if (k === '--mode') { args.mode = v; i++; }
    else if (k === '--light') { args.light = v; i++; }
    else if (k === '--lod') { args.lod = v; i++; }
    else if (k === '--refcube') { args.refcube = v; i++; }
    else if (k === '--bbox') { args.bbox = v; i++; }
  }
  return args;
}

function isEmissiveId(id) {
  return id.startsWith('rooftop.antenna.telecom.') || id.startsWith('rooftop.solar.light.');
}

async function waitRender(page, ms = 220) {
  await page.waitForTimeout(ms);
  await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
}

async function setLight(page, shot, ms) {
  const label = shot === 'night' ? 'Night' : shot === 'golden' ? 'Golden' : 'Day';
  const btn = page.locator('button', { hasText: new RegExp(`^${label}$`, 'i') }).first();
  if (await btn.count() > 0) {
    await btn.click();
    await waitRender(page, ms);
  }
}

async function snap(page, cdp, outPath) {
  try {
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(outPath, Buffer.from(data, 'base64'));
  } catch {
    await page.screenshot({ path: outPath });
  }
}

async function main() {
  const args = parseArgs(process.argv);
  fs.mkdirSync(args.out, { recursive: true });
  const ids = fs.readFileSync(args.list, 'utf8').split(/\r?\n/).map(s => s.trim()).filter(Boolean);

  const browser = await chromium.launch({
    executablePath: '/usr/bin/chromium',
    args: [
      '--no-sandbox', '--disable-setuid-sandbox',
      '--use-gl=angle', '--use-angle=swiftshader',
      '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--disable-dev-shm-usage',
    ],
  });

  let idx = args.startIdx;
  const manifestLines = [];
  let captured = 0;

  try {
    if (args.mode === 'batch16') {
      const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
      const page = await context.newPage();
      const cdp = await context.newCDPSession(page);
      for (const line of ids) {
        const [name, firstId, light = args.light, batchN = '16'] = line.split('|');
        const url = `${args.base}/objectlab?object=${encodeURIComponent(firstId)}&light=${light}&lod=${args.lod}&batch=${batchN}&refcube=0`;
        await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
        await page.waitForSelector('canvas', { timeout: 25000 });
        await waitRender(page, Math.max(args.waitMs, 900));
        const fname = `${args.prefix}-${String(idx++).padStart(4, '0')}_${name}_${light}.png`;
        await snap(page, cdp, path.join(args.out, fname));
        manifestLines.push(JSON.stringify({ frame: fname, asset: firstId, label: name, shot: light === 'night' ? 'night' : 'batch' }));
        captured++;
        process.stdout.write('.');
      }
      await context.close();
      console.log(`\nDone batch16: ${captured} frames -> ${args.out}`);
    } else {
      const totalBatches = Math.ceil(ids.length / args.batchSize);
      for (let b = 0; b < totalBatches; b++) {
        const chunk = ids.slice(b * args.batchSize, (b + 1) * args.batchSize);
        const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
        const page = await context.newPage();
        const cdp = await context.newCDPSession(page);

        // Load page ONCE per batch of 16
        const url = `${args.base}/objectlab?object=${encodeURIComponent(chunk[0])}&light=day&lod=${args.lod}&refcube=${args.refcube}&bbox=${args.bbox}`;
        await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
        await page.waitForSelector('canvas', { timeout: 25000 });
        await page.waitForSelector('input.lab-search', { timeout: 25000 });
        await waitRender(page, 600);

        for (let ci = 0; ci < chunk.length; ci++) {
          const id = chunk[ci];
          if (ci > 0) {
            await page.fill('input.lab-search', id);
            await page.waitForTimeout(60);
            const itemBtn = page.locator('button.lab-obj', { hasText: id }).first();
            if (await itemBtn.count() > 0) {
              await itemBtn.click();
            } else {
              await page.goto(`${args.base}/objectlab?object=${encodeURIComponent(id)}&light=day&lod=${args.lod}&refcube=${args.refcube}&bbox=${args.bbox}`, { waitUntil: 'domcontentloaded', timeout: 30000 });
              await page.waitForSelector('canvas', { timeout: 25000 });
            }
          }

          const shotsList = args.shots === 'auto'
            ? ['day', isEmissiveId(id) ? 'night' : 'golden']
            : args.shots.split(',');

          for (const shot of shotsList) {
            await setLight(page, shot, args.waitMs);
            const fname = `${args.prefix}-${String(idx++).padStart(4, '0')}_${id}_${shot}.png`;
            await snap(page, cdp, path.join(args.out, fname));
            manifestLines.push(JSON.stringify({ frame: fname, asset: id, shot }));
            captured++;
            process.stdout.write('.');
          }
        }
        await context.close();
        console.log(` [batch ${b + 1}/${totalBatches} done, ${captured} frames]`);
      }
      console.log(`Done: ${captured} frames for ${ids.length} assets -> ${args.out}`);
    }
  } finally {
    await browser.close();
  }

  if (args.manifest) {
    fs.writeFileSync(args.manifest, manifestLines.join('\n') + '\n');
  }
}

main().catch(err => { console.error(err); process.exit(1); });
