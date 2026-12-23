// Build research/qa/part6-w7/n01-lots/ledger.jsonl from captured PNG+JSON pairs
// and print a baseline-vs-final telemetry comparison table.
import { createHash } from "node:crypto";
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { join, basename } from "node:path";

const CAPROOT = process.env.CAPROOT || "/tmp/caps_n01";
const BUCKETS = [
  ["base_holdouts", "base_n01-lots", "holdouts"],
  ["final_holdouts", "final_n01-lots", "holdouts"],
  ["final_orbits", "final_n01-lots", "orbits"],
  ["perf_base_high", "base_n01-lots", "perf_high"],
  ["perf_final_high", "final_n01-lots", "perf_high"],
  ["perf_base_potato", "base_n01-lots", "perf_potato"],
  ["perf_final_potato", "final_n01-lots", "perf_potato"],
];

function ihdr(buf) {
  return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
}

function collect(dir, phase, bucket, rows) {
  if (!existsSync(dir)) return;
  for (const f of readdirSync(dir).sort()) {
    if (!f.endsWith(".png")) continue;
    const pngPath = join(dir, f);
    const jsonPath = pngPath.replace(/\.png$/, ".json");
    const buf = readFileSync(pngPath);
    const { w, h } = ihdr(buf);
    const sha256 = createHash("sha256").update(buf).digest("hex");
    let meta = {};
    if (existsSync(jsonPath)) {
      try {
        meta = JSON.parse(readFileSync(jsonPath, "utf8"));
      } catch {
        // ignore
      }
    }
    rows.push({
      phase,
      bucket,
      viewId: basename(f, ".png"),
      width: w,
      height: h,
      bytes: statSync(pngPath).size,
      sha256,
      draws: meta.drawCalls ?? meta.draws ?? null,
      tris: meta.triangles ?? meta.tris ?? null,
      frameMs: meta.renderMsPerFrame ?? meta.frameMs ?? null,
      l50: meta.metrics?.l50 ?? meta.L50 ?? null,
      darkPct: meta.metrics?.darkPct ?? meta.darkPct ?? null,
      errors: meta.pageErrors ?? meta.errors ?? 0,
    });
  }
}

// Preserve existing committed ledger rows for earlier phases, then append/upsert new runs
const existingPath = "research/qa/part6-w7/n01-lots/ledger.jsonl";
const byKey = new Map();
if (existsSync(existingPath)) {
  for (const line of readFileSync(existingPath, "utf8").trim().split("\n")) {
    if (!line) continue;
    const r = JSON.parse(line);
    byKey.set(`${r.phase}/${r.bucket}/${r.viewId}`, r);
  }
}

const fresh = [];
for (const [sub, phase, bucket] of BUCKETS) {
  collect(join(CAPROOT, sub), phase, bucket, fresh);
}
for (const r of fresh) {
  byKey.set(`${r.phase}/${r.bucket}/${r.viewId}`, r);
}

const all = [...byKey.values()];
writeFileSync(existingPath, all.map((r) => JSON.stringify(r)).join("\n") + "\n");
console.log(`Wrote ${all.length} total rows (${fresh.length} fresh) to ${existingPath}`);

const baseMap = new Map(all.filter((r) => r.phase === "base_n01-lots").map((r) => [`${r.bucket}/${r.viewId}`, r]));
const finalRows = all.filter((r) => r.phase === "final_n01-lots");
let matched = 0,
  maxDrawPct = -Infinity,
  maxTriPct = -Infinity;
for (const fr of finalRows) {
  const br = baseMap.get(`${fr.bucket}/${fr.viewId}`);
  if (!br || !br.draws || !fr.draws) continue;
  matched++;
  const dPct = ((fr.draws - br.draws) / br.draws) * 100;
  const tPct = ((fr.tris - br.tris) / br.tris) * 100;
  if (dPct > maxDrawPct) maxDrawPct = dPct;
  if (tPct > maxTriPct) maxTriPct = tPct;
}
console.log(
  `Matched base-vs-final telemetry views: ${matched}, maxDrawDeltaPct=${maxDrawPct.toFixed(2)}%, maxTriDeltaPct=${maxTriPct.toFixed(2)}%`,
);
