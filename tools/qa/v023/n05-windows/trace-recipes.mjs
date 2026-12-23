#!/usr/bin/env node
// Trace real catalog recipes through SurfaceTable classification logic to identify
// residential panes (vPane.x=1), shop panes (2), unlit glass (3), broad ribbons (4),
// and palace piers (vPane.z>0), plus inspect pane UV bounds and aspect ratios.
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { join } from "node:path";

const OBJ_DIR = "public/assets/objects";
const indexPath = join(OBJ_DIR, "index.json");
const idx = JSON.parse(readFileSync(indexPath, "utf8"));
const entries = Array.isArray(idx) ? idx : (idx.objects || idx.recipes || Object.values(idx));

const counts = { 0: 0, 1: 0, 2: 0, 3: 0, 4: 0 };
const samples = { 1: [], 2: [], 3: [], 4: [] };
const categoriesByPane1 = new Map();
const texByPane1 = new Map();

function classifyMaterial(recipe, m) {
  const building =
    recipe.tags?.includes("building") ||
    /\.bldg\.|\.building\.|hawamahal|hawa_mahal/.test(recipe.id);
  const retail = /showroom|highway_plaza/.test(recipe.id);
  const shop =
    retail ||
    /bazaar|shop|retail|market|store|office/.test(recipe.id) ||
    recipe.tags?.some((t) => /bazaar|retail|shop/.test(t));

  const backing = recipe.category === "windows" && /^#(161210|181614)$/i.test(m.color ?? "");
  const glass = /glass_tinted|glass_pane|glass\/pane/.test(m.tex ?? "");
  const polished =
    building &&
    m.tex === "theme/stone_granite_black_polished" &&
    (m.roughness ?? 1) < 0.16 &&
    /^#1[8bcd]2[34]2[bce]$/i.test(m.color ?? "");
  let sign = false;
  if (m.emissive && /^#[0-9a-f]{6}$/i.test(m.emissive)) {
    const r = parseInt(m.emissive.slice(1, 3), 16);
    const b = parseInt(m.emissive.slice(5, 7), 16);
    sign = b > r * 1.5;
  }
  const pane =
    backing ||
    polished ||
    ((recipe.category || "").startsWith("handmade_") &&
      !sign &&
      !!m.emissive &&
      (building || /residential|craft|villa|house/.test(recipe.id)));
  return pane ? (retail ? 4 : shop ? 2 : 1) : glass ? 3 : 0;
}

let scanned = 0;
const walk = (dir) => {
  for (const ent of readdirSync(dir, { withFileTypes: true })) {
    const p = join(dir, ent.name);
    if (ent.isDirectory()) {
      if (ent.name !== "tex" && ent.name !== "lods") walk(p);
    } else if (ent.name.endsWith(".json") && ent.name !== "index.json") {
      try {
        const recipe = JSON.parse(readFileSync(p, "utf8"));
        if (!recipe.id || !Array.isArray(recipe.materials)) continue;
        scanned++;
        for (let i = 0; i < recipe.materials.length; i++) {
          const m = recipe.materials[i];
          const cls = classifyMaterial(recipe, m);
          counts[cls]++;
          if (cls === 1) {
            categoriesByPane1.set(recipe.category, (categoriesByPane1.get(recipe.category) || 0) + 1);
            const t = m.tex || "(none)";
            texByPane1.set(t, (texByPane1.get(t) || 0) + 1);
          }
          if (cls > 0 && samples[cls].length < 15) {
            // Find part dimensions using material i
            const parts = (recipe.parts || []).filter((pt) => pt.mat === i);
            const sizes = parts.slice(0, 3).map((pt) => pt.size || pt.radius || null);
            samples[cls].push({
              id: recipe.id,
              cat: recipe.category,
              matIdx: i,
              color: m.color,
              tex: m.tex,
              emissive: m.emissive,
              partCount: parts.length,
              sampleSizes: sizes,
            });
          }
        }
      } catch {
        // skip non-recipe json
      }
    }
  }
};

walk(OBJ_DIR);
console.log(`Scanned ${scanned} recipe JSONs`);
console.log("Material counts by vPane.x:", counts);
console.log("vPane.x=1 categories:", Object.fromEntries(categoriesByPane1));
console.log("vPane.x=1 textures:", Object.fromEntries(texByPane1));
for (const cls of [1, 2, 3, 4]) {
  console.log(`\n=== Sample vPane.x=${cls} ===`);
  for (const s of samples[cls].slice(0, 8)) {
    console.log(`  ${s.id} (cat=${s.cat}, parts=${s.partCount}, tex=${s.tex || "-"}, col=${s.color || "-"}, em=${s.emissive || "-"}, sizes=${JSON.stringify(s.sampleSizes)})`);
  }
}
