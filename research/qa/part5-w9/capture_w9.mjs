#!/usr/bin/env node
/**
 * Zero-dependency Node 22 CDP headless Chromium capture harness for Part 5 W9 (z13).
 * Connects to Next.js dev server at http://127.0.0.2:3009 (bypasses Chromium localhost block).
 * Reuses a persistent Chromium process so WASM/JS/textures stay cached and SwiftShader gets full CPU.
 */
import { spawn, execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const BASE_URL = process.env.W9_URL || 'http://127.0.0.2:3009';
const CHROMIUM = '/usr/bin/chromium';

const HM_PATH = path.resolve('public/world/heightmap.bin');
const HM_RAW = fs.readFileSync(HM_PATH);
const HM_N = Math.round(Math.sqrt(HM_RAW.length / 2));

function hmCell(ix, iz) {
  const cx = Math.max(0, Math.min(HM_N - 1, ix));
  const cz = Math.max(0, Math.min(HM_N - 1, iz));
  return HM_RAW.readUInt16LE((cz * HM_N + cx) * 2) * 0.01;
}

export function groundAt(x, z) {
  const gx = ((x + 4000) / 8000) * (HM_N - 1);
  const gz = ((z + 4000) / 8000) * (HM_N - 1);
  const x0 = Math.max(0, Math.min(HM_N - 2, Math.floor(gx)));
  const z0 = Math.max(0, Math.min(HM_N - 2, Math.floor(gz)));
  const fx = Math.max(0, Math.min(1, gx - x0));
  const fz = Math.max(0, Math.min(1, gz - z0));
  const h00 = hmCell(x0, z0);
  const h10 = hmCell(x0 + 1, z0);
  const h01 = hmCell(x0, z0 + 1);
  const h11 = hmCell(x0 + 1, z0 + 1);
  return h00 * (1 - fx) * (1 - fz) + h10 * fx * (1 - fz) + h01 * (1 - fx) * fz + h11 * fx * fz;
}

// 26 Fixed Grid Cameras snapped to verified unobstructed road centerlines across all 15 z13 chunks
// `alt` is height ABOVE GROUND (AGL) in meters.
export const GRID_CAMERAS = [
  { id: 's01_rpa_north',        chunk: 'c0_8',  x: -3951, z: -538, alt: 2.2, h: 147, p: -4,  note: 'RPA Road north bazaar corridor' },
  { id: 's02_rpa_central',      chunk: 'c0_9',  x: -3810, z: -200, alt: 2.2, h: 212, p: -4,  note: 'RPA Road central bazaar arterial' },
  { id: 's03_rpa_junction',     chunk: 'c0_9',  x: -3959, z: -70,  alt: 2.4, h: 70,  p: -5,  note: 'RPA Road / cross lane junction' },
  { id: 's04_sarua_haveli',     chunk: 'c0_10', x: -3630, z: 185,  alt: 2.4, h: 180,   p: -3,  note: 'Sarua Haveli gatehouse & courtyard approach' },
  { id: 's05_rpa_south',        chunk: 'c0_10', x: -3787, z: 161,  alt: 2.2, h: 347, p: -4,  note: 'RPA Road south bazaar shops' },

  { id: 's06_vdn_west_north',   chunk: 'c1_8',  x: -3259, z: -530, alt: 2.2, h: 317, p: -4,  note: 'Vidyadhar Nagar Sector 1 north street' },
  { id: 's07_vdn_sec2_slope',   chunk: 'c1_9',  x: -3552, z: -130, alt: 2.4, h: 354, p: -5,  note: 'Vidyadhar Nagar c1_9 slope street' },
  { id: 's08_vdn_sec3_corner',  chunk: 'c1_9',  x: -3560, z: -246, alt: 2.2, h: 120, p: -4,  note: 'Vidyadhar Nagar Sector 3 bazaar intersection' },
  { id: 's09_rpa_mid_bazaar',   chunk: 'c1_10', x: -3459, z: 339,  alt: 2.2, h: 287, p: -4,  note: 'RPA Road mid bazaar strip & vibes' },
  { id: 's10_rpa_mid_elev',     chunk: 'c1_10', x: -3400, z: 260,  alt: 16,  h: 310, p: -18, note: 'Elevated overview of c1_10 bazaar belt' },

  { id: 's11_vdn_central_n',    chunk: 'c2_8',  x: -3105, z: -477, alt: 2.2, h: 78,  p: -4,  note: 'Vidyadhar Nagar north arterial' },
  { id: 's12_sikar_core_w',     chunk: 'c2_9',  x: -2859, z: -50,  alt: 2.2, h: 316, p: -4,  note: 'Sikar Road central bazaar west' },
  { id: 's13_sikar_core_e',     chunk: 'c2_9',  x: -3129, z: -354, alt: 2.2, h: 153, p: -4,  note: 'Sikar Road central bazaar east' },
  { id: 's14_sikar_core_elev',  chunk: 'c2_9',  x: -2960, z: -220, alt: 18,  h: 175, p: -20, note: 'Elevated overview of Sikar Road core' },
  { id: 's15_shastri_west',     chunk: 'c2_10', x: -3105, z: 266,  alt: 2.2, h: 35,  p: -4,  note: 'Shastri Nagar west market arterial' },

  { id: 's16_nahari_ka_naka',   chunk: 'c3_8',  x: -2453, z: -667, alt: 2.2, h: 180, p: -4,  note: 'Nahari Ka Naka bazaar corridor' },
  { id: 's17_nahari_lane',      chunk: 'c3_8',  x: -2466, z: -554, alt: 2.2, h: 148, p: -4,  note: 'Nahari Ka Naka inner residential-bazaar lane' },
  { id: 's18_vdn_east_mid',     chunk: 'c3_9',  x: -2506, z: -57,  alt: 2.2, h: 31,  p: -4,  note: 'Vidyadhar Nagar east bazaar avenue' },
  { id: 's19_vdn_east_plaza',   chunk: 'c3_9',  x: -2531, z: -217, alt: 2.4, h: 93,  p: -5,  note: 'Vidyadhar Nagar east corner & market stalls' },
  { id: 's20_shastri_central',  chunk: 'c3_10', x: -2578, z: 62,   alt: 2.2, h: 185, p: -4,  note: 'Shastri Nagar central commercial row' },

  { id: 's21_bhatta_foothills', chunk: 'c4_8',  x: -2180, z: -641, alt: 2.5, h: 156, p: -5,  note: 'Bhatta Basti Aravalli slope & retaining wall' },
  { id: 's22_bhatta_elev',      chunk: 'c4_8',  x: -2280, z: -560, alt: 16,  h: 320, p: -18, note: 'Bhatta Basti hillside overview' },
  { id: 's23_ram_nagar',        chunk: 'c4_9',  x: -2117, z: -286, alt: 2.2, h: 218, p: -4,  note: 'Ram Nagar Shastri Nagar market street' },
  { id: 's24_kanwatia_circle',  chunk: 'c4_10', x: -2146, z: 222,  alt: 2.6, h: 180,   p: -4,  note: 'Kanwatia Circle roundabout & hero fountain' },
  { id: 's25_imperial_hosp',    chunk: 'c4_10', x: -2195, z: 348,  alt: 2.4, h: 180,   p: -2,  note: 'Imperial Hospital facade & pharmacy row' },
  { id: 's26_kanwatia_elev',    chunk: 'c4_10', x: -2100, z: 185,  alt: 22,  h: 325, p: -20, note: 'Kanwatia Circle + Imperial Hospital elevated overview' },
  { id: 's27_c0_8_v1', chunk: 'c0_8', x: -3900, z: -796, alt: 2.2, h: 109, p: -4, note: 'Bazaar street view #1 in c0_8' },
  { id: 's28_c0_8_v2', chunk: 'c0_8', x: -3778, z: -445, alt: 2.2, h: 34, p: -4, note: 'Bazaar street view #2 in c0_8' },
  { id: 's29_c0_9_v1', chunk: 'c0_9', x: -3808, z: -297, alt: 2.2, h: 36, p: -4, note: 'Bazaar street view #1 in c0_9' },
  { id: 's30_c0_9_v2', chunk: 'c0_9', x: -3772, z: -14, alt: 2.2, h: 29, p: -4, note: 'Bazaar street view #2 in c0_9' },
  { id: 's31_c0_10_v1', chunk: 'c0_10', x: -3725, z: 60, alt: 2.2, h: 193, p: -4, note: 'Bazaar street view #1 in c0_10' },
  { id: 's32_c0_10_v2', chunk: 'c0_10', x: -3993, z: 264, alt: 2.2, h: 242, p: -4, note: 'Bazaar street view #2 in c0_10' },
  { id: 's33_c1_8_v1', chunk: 'c1_8', x: -3550, z: -725, alt: 2.2, h: 18, p: -4, note: 'Bazaar street view #1 in c1_8' },
  { id: 's34_c1_8_v2', chunk: 'c1_8', x: -3327, z: -792, alt: 2.2, h: 179, p: -4, note: 'Bazaar street view #2 in c1_8' },
  { id: 's35_c1_9_v1', chunk: 'c1_9', x: -3596, z: -11, alt: 2.2, h: 201, p: -4, note: 'Bazaar street view #1 in c1_9' },
  { id: 's36_c1_9_v2', chunk: 'c1_9', x: -3552, z: -362, alt: 2.2, h: 319, p: -4, note: 'Bazaar street view #2 in c1_9' },
  { id: 's37_c1_10_v1', chunk: 'c1_10', x: -3585, z: 98, alt: 2.2, h: 218, p: -4, note: 'Bazaar street view #1 in c1_10' },
  { id: 's38_c1_10_v2', chunk: 'c1_10', x: -3241, z: 180, alt: 2.2, h: 122, p: -4, note: 'Bazaar street view #2 in c1_10' },
  { id: 's39_c2_8_v1', chunk: 'c2_8', x: -3197, z: -717, alt: 2.2, h: 7, p: -4, note: 'Bazaar street view #1 in c2_8' },
  { id: 's40_c2_8_v2', chunk: 'c2_8', x: -3129, z: -641, alt: 2.2, h: 246, p: -4, note: 'Bazaar street view #2 in c2_8' },
  { id: 's41_c2_9_v1', chunk: 'c2_9', x: -3158, z: -220, alt: 2.2, h: 251, p: -4, note: 'Bazaar street view #1 in c2_9 (aligned down lane)' },
  { id: 's42_c2_9_v2', chunk: 'c2_9', x: -3054, z: -178, alt: 2.2, h: 77, p: -4, note: 'Bazaar street view #2 in c2_9' },
  { id: 's43_c2_10_v1', chunk: 'c2_10', x: -3153, z: 167, alt: 2.2, h: 258, p: -4, note: 'Bazaar street view #1 in c2_10' },
  { id: 's44_c2_10_v2', chunk: 'c2_10', x: -3090, z: 65, alt: 2.2, h: 43, p: -4, note: 'Bazaar street view #2 in c2_10' },
  { id: 's45_c3_8_v1', chunk: 'c3_8', x: -2749, z: -433, alt: 2.2, h: 344, p: -4, note: 'Bazaar street view #1 in c3_8' },
  { id: 's46_c3_9_v1', chunk: 'c3_9', x: -2798, z: -317, alt: 2.2, h: 157, p: -4, note: 'Bazaar street view #1 in c3_9' },
  { id: 's47_c3_10_v1', chunk: 'c3_10', x: -2789, z: 38, alt: 2.2, h: 134, p: -4, note: 'Bazaar street view #1 in c3_10' },
  { id: 's48_c4_8_v1', chunk: 'c4_8', x: -2400, z: -780, alt: 2.2, h: 202, p: -4, note: 'Bazaar street view #1 in c4_8' },
  { id: 's49_c4_9_v1', chunk: 'c4_9', x: -2395, z: -321, alt: 2.2, h: 129, p: -4, note: 'Bazaar street view #1 in c4_9' },
  { id: 's50_c4_10_v1', chunk: 'c4_10', x: -2397, z: 6, alt: 2.2, h: 94, p: -4, note: 'Bazaar street view #1 in c4_10' },
];

export const CLOSEUP_CAMERAS = [
  { id: 'cu01_kerb_rpa',        chunk: 'c0_8',  x: -3951, z: -532, alt: 1.4, h: 147, p: -14, t: 10.0, note: 'Closeup: RPA Road clean kerb & Kota footpath seam' },
  { id: 'cu02_wall_gate_c09',   chunk: 'c0_9',  x: -3805, z: -195, alt: 1.8, h: 122, p: -4,  t: 10.0, note: 'Closeup: Jaipur compound wall & iron gate continuity' },
  { id: 'cu03_sarua_plaza',     chunk: 'c0_10', x: -3630, z: 196,  alt: 1.8, h: 180,   p: -6,  t: 17.5, note: 'Closeup: Sarua Haveli sandstone plaza & plinth grounding' },
  { id: 'cu04_slope_c19',       chunk: 'c1_9',  x: -3552, z: -130, alt: 1.5, h: 354, p: -12, t: 10.0, note: 'Closeup: c1_9 slope road ground contact' },
  { id: 'cu05_canopy_c29',      chunk: 'c2_9',  x: -2859, z: -54,  alt: 1.8, h: 226, p: -2,  t: 17.5, note: 'Closeup: Sikar Road corrugated bazaar arcade canopy & signage' },
  { id: 'cu06_dhaba_night',     chunk: 'c2_9',  x: -2865, z: -62,  alt: 1.8, h: 45,  p: -4,  t: 21.5, note: 'Closeup: Open dhaba stall warm night glow' },
  { id: 'cu07_retaining_c48',   chunk: 'c4_8',  x: -2185, z: -644, alt: 1.9, h: 66,  p: -6,  t: 10.0, note: 'Closeup: Bhatta Basti Aravalli rubble retaining wall' },
  { id: 'cu08_fountain_c410',   chunk: 'c4_10', x: -2146, z: 238,  alt: 1.9, h: 180,   p: -4,  t: 17.5, note: 'Closeup: Kanwatia Circle hero sandstone fountain' },
  { id: 'cu09_imperial_night',  chunk: 'c4_10', x: -2195, z: 365,  alt: 2.0, h: 180,   p: -3,  t: 21.5, note: 'Closeup: Imperial Hospital night pharmacy & facade lighting' },
  { id: 'cu10_power_rooftop',   chunk: 'c3_8',  x: -2453, z: -655, alt: 12.0, h: 180, p: -12, t: 17.5, note: 'Closeup: Power poles, overhead cables & rooftop tanks (clear rooftop vantage)' },
];

export const SKYLINE_CAMERAS = [
  { id: 'sky01_from_east',      chunk: 'ext',   x: -1840, z: -150, alt: 32,  h: 270, p: -10, t: 17.5, note: 'External skyline looking west into z13 Sikar Road Bazaar' },
  { id: 'sky02_from_south',     chunk: 'ext',   x: -2950, z: 540,  alt: 36,  h: 0,   p: -11, t: 17.5, note: 'External skyline looking north across Shastri Nagar into z13' },
  { id: 'sky03_from_north_nt',  chunk: 'ext',   x: -2850, z: -920, alt: 34,  h: 180, p: -11, t: 21.5, note: 'External night skyline looking south into z13 lit bazaar grid' },
];

export const DEBT_CAMERAS = [
  { id: 'debt01_market_spices',   chunk: 'c0_9',  x: -3808, z: -198, alt: 1.6, h: 120, p: -8,  t: 10.0, note: 'Debt(market): spice/produce bazaar stall ensemble' },
  { id: 'debt02_market_paan',     chunk: 'c1_10', x: -3456, z: 336,  alt: 1.6, h: 200, p: -6,  t: 17.5, note: 'Debt(market): paan & chai kiosk with customer bench' },
  { id: 'debt03_market_textile',  chunk: 'c2_9',  x: -2862, z: -54,  alt: 1.7, h: 45,  p: -6,  t: 10.0, note: 'Debt(market): textile display rack & bazaar awning' },
  { id: 'debt04_market_cart',     chunk: 'c3_8',  x: -2455, z: -662, alt: 1.6, h: 90,  p: -8,  t: 17.5, note: 'Debt(market): Nahari Ka Naka roadside fruit handcart' },
  { id: 'debt05_micro_electrical',chunk: 'c2_9',  x: -2856, z: -46,  alt: 1.5, h: 225, p: -6,  t: 10.0, note: 'Debt(micro_details): junction box, bollard, dustbin cluster' },
  { id: 'debt06_micro_plumbing',  chunk: 'c3_9',  x: -2508, z: -59,  alt: 1.5, h: 120, p: -8,  t: 10.0, note: 'Debt(micro_details): water meter, standpipe, AC condenser' },
  { id: 'debt07_micro_streetwear',chunk: 'c4_9',  x: -2119, z: -284, alt: 1.4, h: 130, p: -10, t: 17.5, note: 'Debt(micro_details): grate, curb stones, stacked crates' },
  { id: 'debt08_kb_dhaba_stove',  chunk: 'c2_9',  x: -2866, z: -60,  alt: 1.5, h: 45,  p: -10, t: 21.5, note: 'Debt(kitchen_bath): open dhaba tandoor/stove & brass counter' },
  { id: 'debt09_kb_wash_basin',   chunk: 'c1_10', x: -3462, z: 341,  alt: 1.5, h: 20,  p: -10, t: 10.0, note: 'Debt(kitchen_bath): bazaar courtyard handwash sink & matka' },
  { id: 'debt10_kb_hospital_util',chunk: 'c4_10', x: -2186, z: 368,  alt: 1.5, h: 35,  p: -8,  t: 10.0, note: 'Debt(kitchen_bath): pharmacy/clinic utility sink & water dispenser' },
];

const TOD_MAP = { day: 10.0, golden: 17.5, night: 21.5 };

const BEFORE_SUBSET = [
  's01_rpa_north', 's02_rpa_central', 's04_sarua_haveli', 's07_vdn_sec2_slope',
  's09_rpa_mid_bazaar', 's12_sikar_core_w', 's16_nahari_ka_naka',
  's21_bhatta_foothills', 's24_kanwatia_circle', 's25_imperial_hosp'
];

function parseArgs() {
  const args = process.argv.slice(2);
  const opts = { set: 'grid_day', out: 'research/qa/part5-w9/pass1', only: null, tods: null, waitMs: 65000, skipExisting: false, offset: 0, limit: 999 };
  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--set') opts.set = args[++i];
    else if (args[i] === '--out') opts.out = args[++i];
    else if (args[i] === '--only') opts.only = args[++i].split(',');
    else if (args[i] === '--tods') opts.tods = args[++i].split(',');
    else if (args[i] === '--wait') opts.waitMs = parseInt(args[++i], 10) || 65000;
    else if (args[i] === '--skip-existing') opts.skipExisting = true;
    else if (args[i] === '--offset') opts.offset = parseInt(args[++i], 10) || 0;
    else if (args[i] === '--limit') opts.limit = parseInt(args[++i], 10) || 999;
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

async function launchBrowser(port) {
  const profDir = `/tmp/chrome_w9_${process.pid}_${Date.now()}`;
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
  ], { stdio: 'ignore', detached: true });
  const wsUrl = await waitForDevTools(port);
  const { ws, send, errors } = await connectCDP(wsUrl);
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Log.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false });
  return {
    proc, ws, send, errors, profDir,
    close: async () => {
      try { ws.close(); } catch {}
      try { process.kill(-proc.pid, 'SIGKILL'); } catch {}
      try { proc.kill('SIGKILL'); } catch {}
      await new Promise(r => setTimeout(r, 250));
      try { fs.rmSync(profDir, { recursive: true, force: true }); } catch {}
    }
  };
}

async function captureInBrowser(browser, job, outDir, waitMs) {
  const outPath = path.join(outDir, job.filename);
  const gY = groundAt(job.x, job.z);
  const worldAlt = (gY + job.alt).toFixed(2);
  const rd = job.chunk === 'ext' ? 560 : 240;
  const url = `${BASE_URL}/?pos=${job.x},${job.z}&alt=${worldAlt}&heading=${job.h}&pitch=${job.p}&t=${job.t}&tier=high&rd=${rd}&auto=1&pr=0.75`;
  browser.errors.length = 0;
  const t0 = Date.now();
  await browser.send('Page.navigate', { url });
  await new Promise(r => setTimeout(r, 4500));

  const deadline = t0 + waitMs;
  let lastState = {};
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
    await new Promise(r => setTimeout(r, 1200));
  }

  const shot = await browser.send('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync(outPath, Buffer.from(shot.data, 'base64'));
  const dt = ((Date.now() - t0) / 1000).toFixed(1);
  const sz = (fs.statSync(outPath).size / 1024).toFixed(0);
  console.log(`[OK] ${job.filename} (gY=${gY.toFixed(1)}, alt=${worldAlt}, chunks=${lastState.chunks || 0}, splash=${!!lastState.splash}, ${sz} KB, ${dt}s, errs=${browser.errors.length})`);
  return { ok: !lastState.splash, filename: job.filename, chunks: lastState.chunks || 0, errs: browser.errors.length };
}

async function main() {
  const opts = parseArgs();
  fs.mkdirSync(opts.out, { recursive: true });
  const allJobs = buildJobs(opts).slice(opts.offset, opts.offset + opts.limit);
  const jobs = opts.skipExisting ? allJobs.filter(j => { const p = path.join(opts.out, j.filename); return !fs.existsSync(p) || fs.statSync(p).size < 220000; }) : allJobs;
  console.log(`Capture W9: set=${opts.set}, jobs=${jobs.length}, out=${opts.out}`);
  const port = 9310 + (process.pid % 100);
  let browser = null;
  try {
    for (let i = 0; i < jobs.length; i++) {
      if (i % 5 === 0) {
        if (browser) await browser.close();
        browser = await launchBrowser(port);
      }
      try {
        await captureInBrowser(browser, jobs[i], opts.out, opts.waitMs);
      } catch (e) {
        console.error(`[FAIL] ${jobs[i].filename}: ${e.message} — restarting browser`);
        await browser.close();
        browser = await launchBrowser(port);
        await captureInBrowser(browser, jobs[i], opts.out, opts.waitMs);
      }
    }
  } finally {
    if (browser) await browser.close();
  }
  console.log('Done.');
}

if (import.meta.url === `file://${process.argv[1]}`) main();
