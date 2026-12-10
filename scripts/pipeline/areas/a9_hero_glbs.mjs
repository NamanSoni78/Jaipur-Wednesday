/**
 * a9_hero_glbs.mjs — W9 Galtaji hero GLB builder.
 *
 * Procedurally builds 3 pink-sandstone Rajput pavilion meshes for the
 * Galtaji temple complex (real site: 18th-c. haveli-style temple group in a
 * gorge 10 km east of Jaipur; pink Dholpur sandstone, scalloped arches,
 * fluted pillars, jharokha balconies, domed chhatris, stepped kunds fed by
 * a spring; Sun Temple on the ridge above):
 *
 *   a9_galta_main.glb  — main haveli temple (Sitaram Ji style): 3-tier
 *                        stepped pavilion ~30m wide x ~18m tall, 7-bay
 *                        scalloped-arch facade, chhatris, jharokhas.
 *   a9_galta_kund.glb  — kund terrace: stepped water tank with ghats,
 *                        4 corner pavilions + Gaumukh spout wall.
 *   a9_galta_surya.glb — Sun Temple: ridge-top shrine with mandapa +
 *                        small shikhara spire.
 *
 * Materials: MeshStandardMaterial with flat colors close to the chunk
 * palette (worker tints vertices; GLB heroes carry their own material —
 * colors chosen to sit inside the world's sandstone range so chunk-data
 * red_sandstone neighbors + hero GLBs read as one complex).
 *
 * Budget: each GLB well under 100k triangles (see printed counts).
 * Usage: node scripts/pipeline/areas/a9_hero_glbs.mjs
 */
import * as THREE from "three";
import { GLTFExporter } from "three/examples/jsm/exporters/GLTFExporter.js";
import { writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// Node polyfills for GLTFExporter (browser APIs)
if (typeof globalThis.FileReader === "undefined") {
  globalThis.FileReader = class {
    readAsArrayBuffer(blob) {
      blob.arrayBuffer().then((b) => {
        this.result = b;
        this.onloadend?.({ target: this });
      });
    }
  };
}
if (typeof globalThis.Blob === "undefined") {
  const { Blob: NodeBlob } = await import("node:buffer");
  globalThis.Blob = NodeBlob;
}

const __dirname = dirname(fileURLToPath(import.meta.url));
const OUT_DIR = join(__dirname, "..", "..", "..", "public", "world", "heroes");

// ---- palette (pink Dholpur sandstone, measured from Jaipur references) ---
const PINK = 0xc9926f; // main sandstone body
const PINK_DARK = 0xa9785a; // shaded banding / plinth
const PINK_LIGHT = 0xdba984; // parapets / chhatri rims
const CREAM = 0xe6d2b8; // inlay accents
const WATER = 0x2e5a66; // kund water

const mats = {
  stone: new THREE.MeshStandardMaterial({ color: PINK, roughness: 0.92, metalness: 0.0 }),
  stoneDark: new THREE.MeshStandardMaterial({ color: PINK_DARK, roughness: 0.95, metalness: 0.0 }),
  stoneLight: new THREE.MeshStandardMaterial({ color: PINK_LIGHT, roughness: 0.88, metalness: 0.0 }),
  cream: new THREE.MeshStandardMaterial({ color: CREAM, roughness: 0.85, metalness: 0.0 }),
  water: new THREE.MeshStandardMaterial({ color: WATER, roughness: 0.15, metalness: 0.1 }),
};

const group = new THREE.Group();

function box(w, h, d, x, y, z, mat, ry = 0) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z);
  m.rotation.y = ry;
  return m;
}

function cyl(rt, rb, h, seg, x, y, z, mat) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat);
  m.position.set(x, y, z);
  return m;
}

/** Rajput domed chhatri: octagonal drum + fluted dome + finial. */
function chhatri(x, y, z, radius = 1.6, mat = mats.stoneLight) {
  const g = new THREE.Group();
  // 4 pillars
  for (let k = 0; k < 4; k++) {
    const a = (k / 4) * Math.PI * 2 + Math.PI / 4;
    g.add(cyl(0.14, 0.16, 2.1, 8, Math.cos(a) * radius * 0.7, 1.05, Math.sin(a) * radius * 0.7, mats.cream));
  }
  // octagonal drum
  g.add(cyl(radius * 0.95, radius * 0.95, 0.42, 8, 0, 2.3, 0, mats.stone));
  // dome (hemisphere, slightly pointed)
  const dome = new THREE.Mesh(
    new THREE.SphereGeometry(radius * 0.92, 16, 10, 0, Math.PI * 2, 0, Math.PI * 0.55),
    mat,
  );
  dome.position.y = 2.5;
  dome.scale.y = 1.35;
  g.add(dome);
  // finial
  g.add(cyl(0.05, 0.05, 0.6, 6, 0, 3.9, 0, mats.cream));
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.14, 8, 6), mats.cream);
  knob.position.y = 4.25;
  g.add(knob);
  g.position.set(x, y, z);
  return g;
}

/** Crenellated parapet strip (merlon boxes) along +X. */
function parapet(len, y, mat = mats.stoneLight, merlonW = 0.55, gap = 0.35, h = 0.55) {
  const g = new THREE.Group();
  const n = Math.max(2, Math.round(len / (merlonW + gap)));
  const step = len / n;
  for (let k = 0; k < n; k++) {
    g.add(box(step * 0.62, h, 0.42, -len / 2 + step * (k + 0.5), y, 0, mat));
  }
  return g;
}

/** Scalloped (multifoil) arch facade bay: wall with an arch cut illusion.
 *  We build: side piers, arch ring made of small wedge boxes (cheap + reads
 *  at game distance), and a recessed dark backing. */
function archBay(w, h, x, y, z, mat = mats.stone) {
  const g = new THREE.Group();
  const pierW = 0.5;
  const archW = w - pierW * 2;
  const springY = h * 0.55;
  // piers
  g.add(box(pierW, h, 0.7, x - w / 2 + pierW / 2, y + h / 2, z, mat));
  g.add(box(pierW, h, 0.7, x + w / 2 - pierW / 2, y + h / 2, z, mat));
  // spandrel above arch spring
  g.add(box(archW, h - springY, 0.7, x, y + springY + (h - springY) / 2, z, mat));
  // arch ring: 9 wedges approximating a multifoil scallop
  const R = archW / 2;
  const cx = x, cy = y + springY;
  const scallops = 9;
  for (let k = 0; k < scallops; k++) {
    const a0 = Math.PI * (k / scallops);
    const a1 = Math.PI * ((k + 1) / scallops);
    const am = (a0 + a1) / 2;
    const wr = new THREE.Mesh(new THREE.BoxGeometry(2 * R * Math.sin(Math.PI / scallops) * 1.25, 0.3, 0.78), mats.cream);
    wr.position.set(cx - R * Math.cos(am), cy + R * Math.sin(am) * 0.72, z);
    wr.rotation.z = am - Math.PI / 2;
    g.add(wr);
  }
  // recessed backing (dark opening)
  const back = box(archW * 0.86, springY, 0.5, x, y + springY / 2 - 0.1, z - 0.28, mats.stoneDark);
  g.add(back);
  return g;
}

/** Fluted pillar (cheap: 8-sided cylinder with slight taper + base + cap). */
function pillar(x, y, z, h = 3.2, r = 0.26, mat = mats.cream) {
  const g = new THREE.Group();
  g.add(cyl(r * 1.45, r * 1.55, 0.35, 8, x, y + 0.18, z, mats.stone));
  g.add(cyl(r, r * 1.12, h - 0.7, 8, x, y + h / 2, z, mat));
  g.add(cyl(r * 1.5, r * 1.35, 0.35, 8, x, y + h - 0.18, z, mats.stoneLight));
  return g;
}

/** Jharokha: projecting balcony box on a facade. */
function jharokha(x, y, z, w = 1.5, ry = 0) {
  const g = new THREE.Group();
  g.add(box(w, 1.15, 0.9, 0, 0, 0.35, mats.stoneLight));
  g.add(box(w + 0.3, 0.16, 1.1, 0, 0.62, 0.4, mats.cream)); // hood ledge
  const dom = new THREE.Mesh(
    new THREE.SphereGeometry(w * 0.42, 12, 8, 0, Math.PI * 2, 0, Math.PI * 0.55),
    mats.stoneLight,
  );
  dom.position.set(0, 0.66, 0.35);
  dom.scale.y = 1.2;
  g.add(dom);
  g.position.set(x, y, z);
  g.rotation.y = ry;
  return g;
}

// ============================ GLB 1: MAIN TEMPLE ============================
// 3-tier haveli pavilion, faces -Z (west toward the approach), 30m x 18m.
function buildMain() {
  const g = new THREE.Group();
  g.name = "galta_main";

  // plinth (2 steps)
  g.add(box(30, 1.2, 22, 0, 0.6, 0, mats.stoneDark));
  g.add(box(28.4, 0.6, 20.4, 0, 1.5, 0, mats.stone));

  // TIER 1 (ground hall): 7-bay arched facade on the west (-Z) side
  const t1h = 5.6;
  g.add(box(26, t1h, 17, 0, 1.8 + t1h / 2, 1.5, mats.stone)); // hall mass
  const bayW = 3.6;
  const startX = -((7 - 1) / 2) * bayW;
  for (let k = 0; k < 7; k++) {
    g.add(archBay(bayW, t1h - 1.2, startX + k * bayW, 1.8, -7.02));
  }
  // side niches (simplified arch bays) on E, N, S
  for (let k = 0; k < 4; k++) {
    g.add(archBay(3.4, t1h - 1.4, -5.4 + k * 3.6, 1.8, 10.02));
  }
  // tier-1 cornice + parapet
  g.add(box(27.6, 0.5, 18.6, 0, 1.8 + t1h + 0.25, 1.5, mats.stoneLight));
  const p1n = parapet(27.6, 1.8 + t1h + 0.75);
  p1n.position.set(0, 0, -7.3);
  g.add(p1n);
  const p1s = parapet(27.6, 1.8 + t1h + 0.75);
  p1s.position.set(0, 0, 10.3);
  g.add(p1s);
  // jharokhas on tier-1 west facade between bays
  for (let k = 0; k < 3; k++) {
    g.add(jharokha(-9 + k * 9, 5.6, -7.35, 1.6, 0));
  }

  // TIER 2 (set back, 19m x 11m)
  const t2y = 1.8 + t1h + 0.5;
  const t2h = 5.2;
  g.add(box(19, t2h, 11, 0, t2y + t2h / 2, 3.5, mats.stone));
  for (let k = 0; k < 5; k++) {
    g.add(archBay(3.4, t2h - 1.2, -6.8 + k * 3.4, t2y, -2.02));
  }
  for (let k = 0; k < 3; k++) {
    g.add(archBay(3.4, t2h - 1.2, -3.4 + k * 3.4, t2y, 9.02));
  }
  g.add(box(20.4, 0.45, 12.4, 0, t2y + t2h + 0.22, 3.5, mats.stoneLight));
  const p2n = parapet(20.4, t2y + t2h + 0.65);
  p2n.position.set(0, 0, -2.3);
  g.add(p2n);
  // tier-2 chhatris: 4 on corners
  g.add(chhatri(-8.4, t2y + t2h + 0.45, -1.4, 1.7));
  g.add(chhatri(8.4, t2y + t2h + 0.45, -1.4, 1.7));
  g.add(chhatri(-8.4, t2y + t2h + 0.45, 8.6, 1.7));
  g.add(chhatri(8.4, t2y + t2h + 0.45, 8.6, 1.7));

  // TIER 3 (sanctum block, 11m x 7m) + big central chhatris
  const t3y = t2y + t2h + 0.45;
  const t3h = 4.4;
  g.add(box(11, t3h, 7, 0, t3y + t3h / 2, 4.5, mats.stone));
  for (let k = 0; k < 3; k++) {
    g.add(archBay(3.2, t3h - 1.0, -3.2 + k * 3.2, t3y, 0.98));
  }
  g.add(box(12.2, 0.4, 8.2, 0, t3y + t3h + 0.2, 4.5, mats.stoneLight));
  // main crowning chhatris: 3 across the roof
  g.add(chhatri(-4, t3y + t3h + 0.4, 4.5, 2.0));
  g.add(chhatri(0, t3y + t3h + 0.4, 4.5, 2.4));
  g.add(chhatri(4, t3y + t3h + 0.4, 4.5, 2.0));
  // flanking small chhatris on tier-2 roof corners (rear)
  g.add(chhatri(-8.4, t3y + 0.1, 8.6, 1.1));
  g.add(chhatri(8.4, t3y + 0.1, 8.6, 1.1));

  // front colonnade: 6 pillars on plinth west edge (porch)
  for (let k = 0; k < 6; k++) {
    g.add(pillar(-11.5 + k * 4.6, 1.5, -9.4, 4.6, 0.3));
  }
  // porch roof
  g.add(box(25, 0.5, 4.6, 0, 6.6, -7.5, mats.stoneLight));
  const porchCh = chhatri(0, 6.85, -7.5, 1.8);
  g.add(porchCh);
  g.add(chhatri(-11, 6.85, -7.5, 1.4));
  g.add(chhatri(11, 6.85, -7.5, 1.4));

  return g;
}

// ============================ GLB 2: KUND TERRACE ===========================
// Stepped water tank with ghats + 4 corner chhatri pavilions + spout wall.
function buildKund() {
  const g = new THREE.Group();
  g.name = "galta_kund";

  // terrace plinth 26 x 20
  g.add(box(26, 1.4, 20, 0, 0.7, 0, mats.stoneDark));
  // tank basin: outer rim, inner water plane sunk 1.6m
  const rim = new THREE.Mesh(new THREE.BoxGeometry(18, 2.2, 12), mats.stone);
  rim.position.y = 2.0;
  g.add(rim);
  // carve illusion: dark inner walls + water
  g.add(box(15.6, 0.35, 9.6, 0, 1.35, 0, mats.water));
  g.add(box(16.4, 1.7, 0.5, 0, 2.0, -5.6, mats.stoneDark));
  g.add(box(16.4, 1.7, 0.5, 0, 2.0, 5.6, mats.stoneDark));
  g.add(box(0.5, 1.7, 11, -8.0, 2.0, 0, mats.stoneDark));
  g.add(box(0.5, 1.7, 11, 8.0, 2.0, 0, mats.stoneDark));
  // ghat steps into the tank (south side)
  for (let k = 0; k < 5; k++) {
    g.add(box(6, 0.35, 1.1, 0, 1.0 + k * 0.32, 4.4 - k * 1.05, mats.stoneLight));
  }
  // corner chhatri pavilions on the rim
  g.add(chhatri(-9.6, 3.1, -6.6, 1.5));
  g.add(chhatri(9.6, 3.1, -6.6, 1.5));
  g.add(chhatri(-9.6, 3.1, 6.6, 1.5));
  g.add(chhatri(9.6, 3.1, 6.6, 1.5));
  // corner pavilion bases
  for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
    g.add(box(4.2, 1.0, 4.2, sx * 9.6, 2.6, sz * 6.6, mats.stone));
  }
  // Gaumukh spout wall on the east rim (spring source side, +X)
  g.add(box(3.2, 4.6, 1.4, 7.2, 3.3, 0, mats.stone));
  g.add(box(3.6, 0.4, 1.8, 7.2, 5.7, 0, mats.stoneLight));
  g.add(chhatri(7.2, 5.9, 0, 1.2));
  // arched opening in spout wall facing the water (west face)
  const spoutArch = archBay(2.0, 2.6, 7.2, 2.2, -0.75);
  spoutArch.rotation.y = Math.PI / 2;
  g.add(spoutArch);
  return g;
}

// ============================ GLB 3: SUN TEMPLE ==============================
// Ridge-top Surya Mandir: mandapa + sanctum + shikhara spire.
function buildSurya() {
  const g = new THREE.Group();
  g.name = "galta_surya";

  // plinth
  g.add(box(14, 1.0, 10, 0, 0.5, 0, mats.stoneDark));
  // mandapa (porch hall) facing west
  g.add(box(8, 4.4, 6, -2.5, 3.2, 0, mats.stone));
  for (let k = 0; k < 3; k++) {
    g.add(archBay(2.4, 3.6, -5.4 + k * 2.9, 1.0, -3.02));
  }
  // porch columns
  for (let k = 0; k < 4; k++) {
    g.add(pillar(-6.2 + k * 2.4, 1.0, -2.6, 3.4, 0.24));
    g.add(pillar(-6.2 + k * 2.4, 1.0, 2.6, 3.4, 0.24));
  }
  g.add(box(9, 0.4, 6.8, -2.5, 5.6, 0, mats.stoneLight));
  const pS = parapet(9, 6.0);
  pS.position.set(-2.5, 0, -2.9);
  g.add(pS);
  // sanctum
  g.add(box(5.5, 5.2, 5.5, 3.2, 3.6, 0, mats.stone));
  g.add(archBay(2.2, 3.4, 3.2, 1.0, -2.77));
  // shikhara: 4 stacked tiers + amalaka + kalash
  const tiers = 5;
  for (let k = 0; k < tiers; k++) {
    const s = 4.6 - k * 0.78;
    g.add(box(s, 0.9, s, 3.2, 6.4 + k * 0.95 + 0.45, 0, mats.stone));
  }
  // amalaka disc
  g.add(cyl(1.1, 1.1, 0.4, 16, 3.2, 6.4 + tiers * 0.95 + 0.2, 0, mats.stoneLight));
  // kalash finial
  g.add(cyl(0.09, 0.09, 0.9, 8, 3.2, 6.4 + tiers * 0.95 + 0.85, 0, mats.cream));
  const kal = new THREE.Mesh(new THREE.SphereGeometry(0.22, 10, 8), mats.cream);
  kal.position.set(3.2, 6.4 + tiers * 0.95 + 1.4, 0);
  g.add(kal);
  // small chhatris on mandapa corners
  g.add(chhatri(-6.4, 5.8, -2.6, 1.0));
  g.add(chhatri(-6.4, 5.8, 2.6, 1.0));
  g.add(chhatri(0.6, 5.8, -2.6, 1.0));
  g.add(chhatri(0.6, 5.8, 2.6, 1.0));
  return g;
}

// ============================== export ======================================
function triCount(obj) {
  let n = 0;
  obj.traverse((o) => {
    if (o.isMesh) {
      const gp = o.geometry.parameters;
      if (o.geometry.index) n += o.geometry.index.count / 3;
      else n += o.geometry.attributes.position.count / 3;
      void gp;
    }
  });
  return Math.round(n);
}

function exportGLB(obj, file) {
  return new Promise((resolve, reject) => {
    const exporter = new GLTFExporter();
    exporter.parse(obj, (buf) => {
      const p = join(OUT_DIR, file);
      writeFileSync(p, Buffer.from(buf));
      console.log(`${file}: ${(buf.byteLength / 1024).toFixed(0)} KB, ${triCount(obj)} tris`);
      resolve(p);
    }, (err) => reject(err), { binary: true });
  });
}

mkdirSync(OUT_DIR, { recursive: true });
await exportGLB(buildMain(), "a9_galta_main.glb");
await exportGLB(buildKund(), "a9_galta_kund.glb");
await exportGLB(buildSurya(), "a9_galta_surya.glb");
console.log("done");
