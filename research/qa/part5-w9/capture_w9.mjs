#!/usr/bin/env node
/**
 * Zero-dependency Node 22 CDP headless Chromium capture harness for Part 5 W9 (z13).
 * Connects to Next.js dev server at http://127.0.0.2:3009 (bypasses Chromium localhost block).
 */
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const BASE_URL = process.env.W9_URL || 'http://127.0.0.2:3009';
const CHROMIUM = '/usr/bin/chromium';

// 26 Fixed Grid Cameras covering all 15 chunks (c0_8..c4_10) + corridors + heroes
export const GRID_CAMERAS = [
  { id: 's01_rpa_north',        chunk: 'c0_8',  x: -3780, z: -610, alt: 1.8, h: 165, p: -4,  note: 'RPA Road north bazaar corridor' },
  { id: 's02_rpa_central',      chunk: 'c0_9',  x: -3740, z: -210, alt: 1.8, h: 175, p: -4,  note: 'RPA Road central bazaar' },
  { id: 's03_rpa_junction',     chunk: 'c0_9',  x: -3660, z: -50,  alt: 2.2, h: 120, p: -6,  note: 'RPA Road / cross lane junction' },
  { id: 's04_sarua_haveli',     chunk: 'c0_10', x: -3630, z: 185,  alt: 2.0, h: 0,   p: -2,  note: 'Sarua Haveli gatehouse & courtyard approach' },
  { id: 's05_rpa_south',        chunk: 'c0_10', x: -3790, z: 260,  alt: 1.8, h: 85,  p: -4,  note: 'RPA Road south bazaar shops' },

  { id: 's06_vdn_west_north',   chunk: 'c1_8',  x: -3390, z: -620, alt: 1.8, h: 95,  p: -4,  note: 'Vidyadhar Nagar Sector 1 north street' },
  { id: 's07_vdn_sec2_slope',   chunk: 'c1_9',  x: -3490, z: -90,  alt: 2.0, h: 65,  p: -5,  note: 'Vidyadhar Nagar c1_9 slope street (former +0.75m float)' },
  { id: 's08_vdn_sec3_corner',  chunk: 'c1_9',  x: -3320, z: -220, alt: 1.8, h: 130, p: -4,  note: 'Vidyadhar Nagar Sector 3 bazaar intersection' },
  { id: 's09_rpa_mid_bazaar',   chunk: 'c1_10', x: -3380, z: 190,  alt: 1.8, h: 90,  p: -4,  note: 'RPA Road mid bazaar strip & vibes' },
  { id: 's10_rpa_mid_elev',     chunk: 'c1_10', x: -3260, z: 290,  alt: 14,  h: 310, p: -18, note: 'Elevated overview of c1_10 bazaar belt' },

  { id: 's11_vdn_central_n',    chunk: 'c2_8',  x: -3010, z: -590, alt: 1.8, h: 170, p: -4,  note: 'Vidyadhar Nagar north arterial' },
  { id: 's12_sikar_core_w',     chunk: 'c2_9',  x: -3040, z: -180, alt: 1.8, h: 90,  p: -4,  note: 'Sikar Road central bazaar west' },
  { id: 's13_sikar_core_e',     chunk: 'c2_9',  x: -2880, z: -120, alt: 1.8, h: 255, p: -4,  note: 'Sikar Road central bazaar east' },
  { id: 's14_sikar_core_elev',  chunk: 'c2_9',  x: -2960, z: -260, alt: 18,  h: 175, p: -20, note: 'Elevated overview of Sikar Road core' },
  { id: 's15_shastri_west',     chunk: 'c2_10', x: -2980, z: 210,  alt: 1.8, h: 100, p: -4,  note: 'Shastri Nagar west market lane' },

  { id: 's16_nahari_ka_naka',   chunk: 'c3_8',  x: -2610, z: -580, alt: 1.8, h: 115, p: -4,  note: 'Nahari Ka Naka bazaar corridor' },
  { id: 's17_nahari_lane',      chunk: 'c3_8',  x: -2520, z: -480, alt: 1.8, h: 220, p: -4,  note: 'Nahari Ka Naka inner residential-bazaar lane' },
  { id: 's18_vdn_east_mid',     chunk: 'c3_9',  x: -2620, z: -190, alt: 1.8, h: 85,  p: -4,  note: 'Vidyadhar Nagar east bazaar avenue' },
  { id: 's19_vdn_east_plaza',   chunk: 'c3_9',  x: -2490, z: -70,  alt: 2.0, h: 310, p: -5,  note: 'Vidyadhar Nagar east corner & market stalls' },
  { id: 's20_shastri_central',  chunk: 'c3_10', x: -2600, z: 220,  alt: 1.8, h: 95,  p: -4,  note: 'Shastri Nagar central commercial row' },

  { id: 's21_bhatta_foothills', chunk: 'c4_8',  x: -2350, z: -710, alt: 2.2, h: 75,  p: -6,  note: 'Bhatta Basti Aravalli slope & retaining wall' },
  { id: 's22_bhatta_elev',      chunk: 'c4_8',  x: -2280, z: -560, alt: 16,  h: 320, p: -18, note: 'Bhatta Basti hillside overview' },
  { id: 's23_ram_nagar',        chunk: 'c4_9',  x: -2220, z: -180, alt: 1.8, h: 185, p: -4,  note: 'Ram Nagar Shastri Nagar market street' },
  { id: 's24_kanwatia_circle',  chunk: 'c4_10', x: -2146, z: 215,  alt: 2.2, h: 0,   p: -4,  note: 'Kanwatia Circle roundabout & hero fountain' },
  { id: 's25_imperial_hosp',    chunk: 'c4_10', x: -2195, z: 348,  alt: 2.0, h: 0,   p: -2,  note: 'Imperial Hospital facade & pharmacy row' },
  { id: 's26_kanwatia_elev',    chunk: 'c4_10', x: -2100, z: 185,  alt: 20,  h: 325, p: -20, note: 'Kanwatia Circle + Imperial Hospital elevated overview' },
];

export const CLOSEUP_CAMERAS = [
  { id: 'cu01_kerb_rpa',        chunk: 'c0_8',  x: -3775, z: -600, alt: 0.9, h: 155, p: -14, t: 10.0, note: 'Closeup: RPA Road clean kerb & Kota footpath seam' },
  { id: 'cu02_wall_gate_c09',   chunk: 'c0_9',  x: -3725, z: -205, alt: 1.5, h: 90,  p: -4,  t: 10.0, note: 'Closeup: Jaipur compound wall & iron gate continuity' },
  { id: 'cu03_sarua_plaza',     chunk: 'c0_10', x: -3630, z: 198,  alt: 1.4, h: 0,   p: -6,  t: 17.5, note: 'Closeup: Sarua Haveli sandstone plaza & plinth grounding' },
  { id: 'cu04_slope_c19',       chunk: 'c1_9',  x: -3495, z: -85,  alt: 1.1, h: 75,  p: -10, t: 10.0, note: 'Closeup: c1_9 slope road ground contact' },
  { id: 'cu05_canopy_c29',      chunk: 'c2_9',  x: -3025, z: -175, alt: 1.6, h: 45,  p: -2,  t: 17.5, note: 'Closeup: Sikar Road corrugated bazaar arcade canopy & signage' },
  { id: 'cu06_dhaba_night',     chunk: 'c2_9',  x: -2920, z: -135, alt: 1.5, h: 120, p: -4,  t: 21.5, note: 'Closeup: Open dhaba stall warm night glow' },
  { id: 'cu07_retaining_c48',   chunk: 'c4_8',  x: -2355, z: -718, alt: 1.6, h: 60,  p: -6,  t: 10.0, note: 'Closeup: Bhatta Basti Aravalli rubble retaining wall' },
  { id: 'cu08_fountain_c410',   chunk: 'c4_10', x: -2146, z: 238,  alt: 1.6, h: 0,   p: -4,  t: 17.5, note: 'Closeup: Kanwatia Circle hero sandstone fountain' },
  { id: 'cu09_imperial_night',  chunk: 'c4_10', x: -2195, z: 365,  alt: 1.8, h: 0,   p: -3,  t: 21.5, note: 'Closeup: Imperial Hospital night pharmacy & facade lighting' },
  { id: 'cu10_power_rooftop',   chunk: 'c3_8',  x: -2590, z: -565, alt: 5.5, h: 110, p: -4,  t: 17.5, note: 'Closeup: Power poles, overhead cables & rooftop tanks' },
];

export const SKYLINE_CAMERAS = [
  { id: 'sky01_from_east',      chunk: 'ext',   x: -1820, z: -150, alt: 28,  h: 270, p: -10, t: 17.5, note: 'External skyline looking west into z13 Sikar Road Bazaar' },
  { id: 'sky02_from_south',     chunk: 'ext',   x: -2950, z: 580,  alt: 32,  h: 0,   p: -11, t: 17.5, note: 'External skyline looking north across Shastri Nagar into z13' },
  { id: 'sky03_from_north_nt',  chunk: 'ext',   x: -2850, z: -960, alt: 30,  h: 180, p: -11, t: 21.5, note: 'External night skyline looking south into z13 lit bazaar grid' },
];

export const DEBT_CAMERAS = [
  { id: 'debt01_market_spices',   chunk: 'c0_9',  x: -3732, z: -215, alt: 1.4, h: 110, p: -8,  t: 10.0, note: 'Debt(market): spice/produce bazaar stall ensemble' },
  { id: 'debt02_market_paan',     chunk: 'c1_10', x: -3372, z: 196,  alt: 1.4, h: 135, p: -6,  t: 17.5, note: 'Debt(market): paan & chai kiosk with customer bench' },
  { id: 'debt03_market_textile',  chunk: 'c2_9',  x: -3012, z: -178, alt: 1.5, h: 80,  p: -6,  t: 10.0, note: 'Debt(market): textile display rack & bazaar awning' },
  { id: 'debt04_market_cart',     chunk: 'c3_8',  x: -2602, z: -572, alt: 1.4, h: 140, p: -8,  t: 17.5, note: 'Debt(market): Nahari Ka Naka roadside fruit handcart' },
  { id: 'debt05_micro_electrical',chunk: 'c2_9',  x: -2950, z: -145, alt: 1.3, h: 95,  p: -6,  t: 10.0, note: 'Debt(micro_details): junction box, bollard, dustbin cluster' },
  { id: 'debt06_micro_plumbing',  chunk: 'c3_9',  x: -2612, z: -182, alt: 1.3, h: 120, p: -8,  t: 10.0, note: 'Debt(micro_details): water meter, standpipe, AC condenser' },
  { id: 'debt07_micro_streetwear',chunk: 'c4_9',  x: -2215, z: -175, alt: 1.2, h: 200, p: -10, t: 17.5, note: 'Debt(micro_details): grate, curb stones, stacked crates' },
  { id: 'debt08_kb_dhaba_stove',  chunk: 'c2_9',  x: -2916, z: -138, alt: 1.3, h: 115, p: -10, t: 21.5, note: 'Debt(kitchen_bath): open dhaba tandoor/stove & brass counter' },
  { id: 'debt09_kb_wash_basin',   chunk: 'c1_10', x: -3365, z: 188,  alt: 1.3, h: 60,  p: -10, t: 10.0, note: 'Debt(kitchen_bath): bazaar courtyard handwash sink & matka' },
  { id: 'debt10_kb_hospital_util',chunk: 'c4_10', x: -2182, z: 372,  alt: 1.3, h: 35,  p: -8,  t: 10.0, note: 'Debt(kitchen_bath): pharmacy/clinic utility sink & water dispenser' },
];

const TOD_MAP = { day: 10.0, golden: 17.5, night: 21.5 };

const BEFORE_SUBSET = [
  's01_rpa_north', 's02_rpa_central', 's04_sarua_haveli', 's07_vdn_sec2_slope',
  's09_rpa_mid_bazaar', 's12_sikar_core_w', 's16_nahari_ka_naka',
  's21_bhatta_foothills', 's24_kanwatia_circle', 's25_imperial_hosp'
];

function parseArgs() {
  const args = process.argv.slice(2);
  const opts = { set: 'grid_day', out: 'research/qa/part5-w9/pass1', only: null, tods: null, concurrency: 2, waitMs: 22000 };
  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--set') opts.set = args[++i];
    else if (args[i] === '--out') opts.out = args[++i];
    else if (args[i] === '--only') opts.only = args[++i].split(',');
    else if (args[i] === '--tods') opts.tods = args[++i].split(',');
    else if (args[i] === '--concurrency') opts.concurrency = parseInt(args[++i], 10) || 2;
    else if (args[i] === '--wait') opts.waitMs = parseInt(args[++i], 10) || 22000;
  }
  return opts;
}

function buildJobs(opts) {
  const jobs = [];
  const pushGrid = (tods) => {
    for (const cam of GRID_CAMERAS) {
      if (opts.only && !opts.only.includes(cam.id)) continue;
      for (const tod of tods) {
        jobs.push({ ...cam, tod, t: TOD_MAP[tod], filename: `${cam.id}_${tod}.png` });
      }
    }
  };
  if (opts.set === 'before') {
    for (const cam of GRID_CAMERAS) {
      if (!BEFORE_SUBSET.includes(cam.id)) continue;
      jobs.push({ ...cam, tod: 'day', t: 10.0, filename: `${cam.id}_day.png` });
      if (['s02_rpa_central', 's12_sikar_core_w', 's24_kanwatia_circle', 's25_imperial_hosp'].includes(cam.id)) {
        jobs.push({ ...cam, tod: 'night', t: 21.5, filename: `${cam.id}_night.png` });
      }
    }
    return jobs;
  }
  if (opts.set === 'grid_day') pushGrid(['day']);
  else if (opts.set === 'grid_golden') pushGrid(['golden']);
  else if (opts.set === 'grid_night') pushGrid(['night']);
  else if (opts.set === 'grid_all') pushGrid(['day', 'golden', 'night']);
  else if (opts.set === 'closeups') {
    for (const c of CLOSEUP_CAMERAS) {
      if (opts.only && !opts.only.includes(c.id)) continue;
      const tod = c.t >= 20 ? 'night' : c.t >= 16 ? 'golden' : 'day';
      jobs.push({ ...c, tod, filename: `${c.id}.png` });
    }
  } else if (opts.set === 'skylines') {
    for (const c of SKYLINE_CAMERAS) {
      if (opts.only && !opts.only.includes(c.id)) continue;
      const tod = c.t >= 20 ? 'night' : c.t >= 16 ? 'golden' : 'day';
      jobs.push({ ...c, tod, filename: `${c.id}.png` });
    }
  } else if (opts.set === 'debt') {
    for (const c of DEBT_CAMERAS) {
      if (opts.only && !opts.only.includes(c.id)) continue;
      const tod = c.t >= 20 ? 'night' : c.t >= 16 ? 'golden' : 'day';
      jobs.push({ ...c, tod, filename: `${c.id}.png` });
    }
  } else if (opts.set === 'all') {
    pushGrid(opts.tods || ['day', 'golden', 'night']);
    for (const c of [...CLOSEUP_CAMERAS, ...SKYLINE_CAMERAS, ...DEBT_CAMERAS]) {
      if (opts.only && !opts.only.includes(c.id)) continue;
      const tod = c.t >= 20 ? 'night' : c.t >= 16 ? 'golden' : 'day';
      jobs.push({ ...c, tod, filename: `${c.id}.png` });
    }
  }
  return jobs;
}

async function waitForDevTools(port, timeoutMs = 15000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      const list = await res.json();
      const page = list.find(t => t.type === 'page' && t.webSocketDebuggerUrl);
      if (page) return page.webSocketDebuggerUrl;
    } catch {}
    await new Promise(r => setTimeout(r, 250));
  }
  throw new Error(`DevTools port ${port} did not open`);
}

function connectCDP(wsUrl) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(wsUrl);
    let nextId = 1;
    const pending = new Map();
    const errors = [];
    ws.addEventListener('open', () => {
      const send = (method, params = {}) => new Promise((res, rej) => {
        const id = nextId++;
        pending.set(id, { res, rej });
        ws.send(JSON.stringify({ id, method, params }));
      });
      resolve({ ws, send, errors });
    });
    ws.addEventListener('message', (ev) => {
      const msg = JSON.parse(ev.data.toString());
      if (msg.id && pending.has(msg.id)) {
        const { res, rej } = pending.get(msg.id);
        pending.delete(msg.id);
        if (msg.error) rej(new Error(msg.error.message));
        else res(msg.result);
      } else if (msg.method === 'Runtime.exceptionThrown') {
        errors.push(msg.params?.exceptionDetails?.text || 'exception');
      } else if (msg.method === 'Log.entryAdded' && msg.params?.entry?.level === 'error') {
        errors.push(msg.params.entry.text);
      }
    });
    ws.addEventListener('error', reject);
  });
}

async function captureOne(job, outDir, port, waitMs) {
  const outPath = path.join(outDir, job.filename);
  const profDir = `/tmp/chrome_prof_${process.pid}_${port}_${Date.now()}`;
  const url = `${BASE_URL}/?pos=${job.x},${job.z}&alt=${job.alt}&heading=${job.h}&pitch=${job.p}&t=${job.t}&tier=high&rd=2&auto=1&pr=1`;
  const proc = spawn(CHROMIUM, [
    '--headless=new',
    '--no-sandbox',
    '--disable-setuid-sandbox',
    '--disable-dev-shm-usage',
    '--use-gl=angle',
    '--use-angle=swiftshader',
    '--enable-unsafe-swiftshader',
    '--ignore-gpu-blocklist',
    '--window-size=1280,720',
    `--remote-debugging-port=${port}`,
    `--user-data-dir=${profDir}`,
    'about:blank'
  ], { stdio: 'ignore' });

  const t0 = Date.now();
  try {
    const wsUrl = await waitForDevTools(port);
    const { ws, send, errors } = await connectCDP(wsUrl);
    await send('Page.enable');
    await send('Runtime.enable');
    await send('Log.enable');
    await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false });
    await send('Page.navigate', { url });

    await new Promise(r => setTimeout(r, 8000));
    const deadline = t0 + waitMs;
    while (Date.now() < deadline) {
      const r = await send('Runtime.evaluate', {
        expression: `(() => {
          const c = document.querySelector('canvas');
          const txt = document.body.innerText || '';
          const loading = /loading|streaming/i.test(txt);
          return { hasCanvas: !!c, w: c?.width || 0, loading };
        })()`,
        returnByValue: true
      });
      const v = r.result?.value;
      if (v && v.hasCanvas && v.w > 0 && !v.loading && (Date.now() - t0) >= 14000) break;
      await new Promise(r => setTimeout(r, 1500));
    }
    await new Promise(r => setTimeout(r, 3000));

    const shot = await send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(outPath, Buffer.from(shot.data, 'base64'));
    ws.close();
    const dt = ((Date.now() - t0) / 1000).toFixed(1);
    const sz = (fs.statSync(outPath).size / 1024).toFixed(0);
    console.log(`[OK] ${job.filename} (${sz} KB, ${dt}s, errs=${errors.length})`);
    return { ok: true, filename: job.filename, errs: errors.length };
  } catch (e) {
    console.error(`[FAIL] ${job.filename}: ${e.message}`);
    return { ok: false, filename: job.filename, error: e.message };
  } finally {
    try { proc.kill('SIGKILL'); } catch {}
    await new Promise(r => setTimeout(r, 200));
    try { fs.rmSync(profDir, { recursive: true, force: true }); } catch {}
  }
}

async function main() {
  const opts = parseArgs();
  fs.mkdirSync(opts.out, { recursive: true });
  const jobs = buildJobs(opts);
  console.log(`Capture W9: set=${opts.set}, jobs=${jobs.length}, out=${opts.out}, concurrency=${opts.concurrency}`);
  let idx = 0;
  const basePort = 9310 + (process.pid % 100);
  const worker = async (wId) => {
    while (idx < jobs.length) {
      const myIdx = idx++;
      const job = jobs[myIdx];
      await captureOne(job, opts.out, basePort + wId, opts.waitMs);
    }
  };
  await Promise.all(Array.from({ length: opts.concurrency }, (_, i) => worker(i)));
  console.log('Done.');
}

main();
