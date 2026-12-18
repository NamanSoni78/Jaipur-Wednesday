#!/usr/bin/env node
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { GRID_CAMERAS, groundAt } from './capture_w9.mjs';

const BASE_URL = process.env.W9_URL || 'http://127.0.0.2:3011';
const CHROMIUM = '/usr/bin/chromium';
const OUT = path.resolve('research/qa/part5-w9/pass6');
fs.mkdirSync(OUT, { recursive: true });

const byId = Object.fromEntries(GRID_CAMERAS.map(c => [c.id, c]));

const JOBS = [
  { ...byId.s24_kanwatia_circle, t: 11.0, filename: 's24_kanwatia_circle_day.png' },
  { ...byId.s24_kanwatia_circle, t: 21.5, filename: 's24_kanwatia_circle_night.png' },
  { ...byId.s04_sarua_haveli,    t: 11.0, filename: 's04_sarua_haveli_day.png' },
  { ...byId.s04_sarua_haveli,    t: 17.5, filename: 's04_sarua_haveli_golden.png' },
  { ...byId.s25_imperial_hosp,   t: 11.0, filename: 's25_imperial_hosp_day.png' },
  { ...byId.s25_imperial_hosp,   t: 21.5, filename: 's25_imperial_hosp_night.png' },
  { ...byId.s02_rpa_central,     t: 11.0, filename: 's02_rpa_central_day.png' },
  { ...byId.s02_rpa_central,     t: 21.5, filename: 's02_rpa_central_night.png' },
  { ...byId.s09_rpa_mid_bazaar,  t: 11.0, filename: 's09_rpa_mid_bazaar_day.png' },
  { ...byId.s12_sikar_core_w,    t: 11.0, filename: 's12_sikar_core_w_day.png' },
  { ...byId.s12_sikar_core_w,    t: 21.5, filename: 's12_sikar_core_w_night.png' },
  { ...byId.s01_rpa_north,       t: 11.0, filename: 's01_rpa_north_day.png' },
  { ...byId.s07_vdn_sec2_slope,  t: 11.0, filename: 's07_vdn_sec2_slope_day.png' },
  { id: 's41_c2_9_v1',  chunk: 'c2_9',  x: -3104, z: -262, alt: 2.2, h: 120, p: -4, t: 11.0, filename: 's41_c2_9_v1_day.png' },
  { id: 's44_c2_10_v2', chunk: 'c2_10', x: -2922, z: 185,  alt: 2.2, h: 25,  p: -4, t: 11.0, filename: 's44_c2_10_v2_day.png' },
  { id: 'cu10_power_rooftop', chunk: 'c4_10', x: -2146, z: 256, alt: 28, h: 220, p: -24, t: 11.0, filename: 'cu10_kanwatia_overview.png' },
];

async function launchBrowser(port) {
  const proc = spawn(CHROMIUM, [
    '--headless=new', '--no-sandbox', '--disable-dev-shm-usage',
    '--use-gl=angle', '--use-angle=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist',
    '--window-size=1280,720', `--remote-debugging-port=${port}`, 'about:blank'
  ], { stdio: 'ignore' });
  let wsUrl = null;
  for (let i = 0; i < 40; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${port}/json`);
      const list = await r.json();
      const page = list.find(t => t.type === 'page');
      if (page?.webSocketDebuggerUrl) { wsUrl = page.webSocketDebuggerUrl; break; }
    } catch {}
    await new Promise(r => setTimeout(r, 250));
  }
  if (!wsUrl) throw new Error('Chromium CDP failed to start');
  const ws = new WebSocket(wsUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let nextId = 1;
  const pending = new Map();
  ws.onmessage = ev => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      const { res, rej } = pending.get(msg.id);
      pending.delete(msg.id);
      msg.error ? rej(new Error(msg.error.message)) : res(msg.result);
    }
  };
  const send = (method, params = {}) => new Promise((res, rej) => {
    const id = nextId++;
    pending.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method, params }));
  });
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false });
  return { send, close: async () => { try { ws.close(); } catch {} try { proc.kill('SIGKILL'); } catch {} } };
}

async function capture(browser, job) {
  const t0 = Date.now();
  const gY = groundAt(job.x, job.z);
  const worldAlt = +(gY + job.alt).toFixed(2);
  const url = `${BASE_URL}/?pos=${job.x},${job.z}&alt=${worldAlt}&heading=${job.h}&pitch=${job.p}&t=${job.t}&tier=high&rd=2&auto=1&pr=1`;
  await browser.send('Page.navigate', { url });
  let lastState = {};
  const deadline = Date.now() + 35000;
  while (Date.now() < deadline) {
    try {
      const r = await browser.send('Runtime.evaluate', {
        expression: `(() => {
          const c = document.querySelector('canvas');
          const txt = document.body.innerText || '';
          const splash = /STREAMING WORLD/i.test(txt);
          const mC = txt.match(/CHUNKS\\s+(\\d+)\\s*\\/\\s*(\\d+)\\s*\\/\\s*(\\d+)/);
          const mS = txt.match(/STREAM\\s+(\\d+)\\s*UP\\s*\\/\\s*(\\d+)\\s*Q/);
          const chunks = mC ? parseInt(mC[1], 10) : 0;
          const up = mS ? parseInt(mS[1], 10) : 1;
          const q = mS ? parseInt(mS[2], 10) : 1;
          return { hasCanvas: !!c, w: c?.width || 0, splash, chunks, up, q };
        })()`,
        returnByValue: true
      });
      const v = r.result?.value || {};
      lastState = v;
      if (v.hasCanvas && v.w > 0 && !v.splash && v.chunks >= 1 && v.up === 0 && v.q === 0) {
        await new Promise(r => setTimeout(r, 1500));
        break;
      }
    } catch {}
    await new Promise(r => setTimeout(r, 1000));
  }
  const shot = await browser.send('Page.captureScreenshot', { format: 'png' });
  const outPath = path.join(OUT, job.filename);
  fs.writeFileSync(outPath, Buffer.from(shot.data, 'base64'));
  const dt = ((Date.now() - t0) / 1000).toFixed(1);
  const sz = (fs.statSync(outPath).size / 1024).toFixed(0);
  console.log(`[OK] ${job.filename} (gY=${gY.toFixed(1)}, chunks=${lastState.chunks||0}, splash=${!!lastState.splash}, ${sz} KB, ${dt}s)`);
}

let browser = null;
try {
  for (let i = 0; i < JOBS.length; i++) {
    if (i % 4 === 0) {
      if (browser) await browser.close();
      browser = await launchBrowser(9355 + (i % 5));
    }
    await capture(browser, JOBS[i]);
  }
} finally {
  if (browser) await browser.close();
}
console.log('ALL PASS-6 CAPTURES COMPLETE.');
