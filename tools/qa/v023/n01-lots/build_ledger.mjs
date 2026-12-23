// Build research/qa/part6-w7/n01-lots/ledger.jsonl from captured PNG+JSON pairs
// and print a baseline-vs-final telemetry comparison table.
import { createHash } from "node:crypto";
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { join, basename } from "node:path";

const CAPROOT = process.env.CAPROOT || "/tmp/caps_n01";
const PHASES = ["base_n01-lots", "tryA_n01-lots", "tryB_n01-lots", "final_n01-lots"];

function ihdr(buf) {
  // PNG IHDR starts at byte 16 (4-byte width, 4-byte height)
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
      draws: meta.draws ?? meta.render?.draws ?? null,
      tris: meta.tris ?? meta.render?.triangles ?? null,
      frameMs: meta.frameMs ?? meta.ms ?? null,
      l50: meta.L50 ?? meta.luma?.p50 ?? null,
      darkPct: meta.darkPct ?? meta.luma?.darkPct ?? null,
      errors: meta.errors ?? meta.pageErrors ?? 0,
    });
  }
}

const rows = [];
for (const phase of PHASES) {
  for (const bucket of ["high", "potato", "extra"]) {
    collect(join(CAPROOT, phase, bucket), phase, bucket, rows);
  }
}

writeFileSync(
  "research/qa/part6-w7/n01-lots/ledger.jsonl",
  rows.map((r) => JSON.stringify(r)).join("\n") + "\n",
);
console.log(`Wrote ${rows.length} rows to research/qa/part6-w7/n01-lots/ledger.jsonl`);

// Print matched baseline vs final summary
const baseMap = new Map(rows.filter((r) => r.phase === "base_n01-lots").map((r) => [`${r.bucket}/${r.viewId}`, r]));
const finalRows = rows.filter((r) => r.phase === "final_n01-lots");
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
  `Matched base-vs-final views: ${matched}, maxDrawDeltaPct=${maxDrawPct.toFixed(2)}%, maxTriDeltaPct=${maxTriPct.toFixed(2)}%`,
);
