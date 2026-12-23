// Generate research/qa/part6-w7/n01-lots/casebook.md comparing baseline (stock)
// vs final overlap.csv across all 50 positive stock afterM pairs.
import { readFileSync, writeFileSync } from "node:fs";

const cb = JSON.parse(readFileSync("research/qa/part6-w7/n01-lots/casebook.json", "utf8"));
const csvLines = readFileSync("fleet/part6/w7/overlap.csv", "utf8").trim().split("\n").slice(1);
const afterMap = new Map();
for (const line of csvLines) {
  const cols = line.split(",");
  const key = `${cols[0]}/${cols[1]}:${cols[2]}|${cols[4]}/${cols[5]}:${cols[6]}`;
  afterMap.set(key, {
    beforeM: Number(cols[8]),
    afterM: Number(cols[9]),
    fixedA: cols[10] === "true",
    fixedB: cols[11] === "true",
    exampleA: cols[3],
    exampleB: cols[7],
  });
}

function nextAction(cat, finalAfter, fixedA, fixedB) {
  if (finalAfter <= 0.001) return "Resolved (0.000m) by N01 connected-cluster solver";
  if (cat === "heritage_aabb_false_positive")
    return "Keep fixed (0 real 3D part hits; L-shaped/courtyard OBB envelope false positive); optional future polygon-OBB decomposition";
  if (cat === "obb_courtyard_false_positive")
    return "Keep fixed (0 real 3D part hits; concave/courtyard OBB false positive); optional multi-box decomposition";
  if (cat === "untagged_attachment_as_anonymous_building")
    return fixedA && fixedB
      ? "Keep fixed; untagged attachment needs host source tagging in authored world data (outside N01 write scope)"
      : "Unresolvable without tagging untagged attachment to host source in world JSON (outside N01 write scope)";
  if (cat === "stacked_attachment_no_3d_hit")
    return "Keep as-is (0 real 3D hits; vertical separation on upper storey)";
  if (cat === "heritage_compound_or_protected")
    return "Protected heritage compound — refuse movement by policy";
  if (cat === "true_occupied_volume")
    return "Reduced to shallow (<0.20m) in dense z15 block; further separation requires authored lot-footprint edit";
  return "Inspect in future world-data pass";
}

const out = [
  "# Neon 01 Overlap Casebook (All 50 Stock Positive `afterM` Pairs)",
  "",
  "Keyed by `(zoneA/chunkA:sourceA, zoneB/chunkB:sourceB)` using the original `overlap-audit.mjs` scorer.",
  "Each pair records its geometric classification (verified against transformed 3D part bboxes, vertical Y-extents, and road boundaries), stock `afterM`, N01 final `afterM`, exclusion/residual evidence, and next action.",
  "",
  "| # | Side A | Side B | Seam | Fixed (A/B) | Before (m) | Stock After (m) | N01 After (m) | Category | 3D Part Hits | Fixed / Exclusion Evidence | Next Action |",
  "|---:|---|---|---|:---:|---:|---:|---:|---|---:|---|---|",
];

for (const r of cb) {
  const k = `${r.sideA.id}|${r.sideB.id}`;
  const cur = afterMap.get(k);
  const n01After = cur ? cur.afterM : r.afterM;
  const seam = r.seam ? "YES" : "";
  const fixStr = `${r.sideA.fixed ? "T" : "F"}/${r.sideB.fixed ? "T" : "F"}`;
  const hits3d = r.part3D?.pairs3D ?? 0;
  const reasons = [...(r.sideA.fixedReasons ?? []), ...(r.sideB.fixedReasons ?? [])].slice(0, 2).join("; ") || "movable";
  const action = nextAction(r.category, n01After, r.sideA.fixed, r.sideB.fixed);
  out.push(
    `| ${r.rank} | \`${r.sideA.id}\` | \`${r.sideB.id}\` | ${seam} | ${fixStr} | ${r.beforeM.toFixed(4)} | ${r.afterM.toFixed(4)} | ${n01After.toFixed(4)} | \`${r.category}\` | ${hits3d} | ${reasons} | ${action} |`,
  );
}

writeFileSync("research/qa/part6-w7/n01-lots/casebook.md", out.join("\n") + "\n");
console.log("Wrote research/qa/part6-w7/n01-lots/casebook.md with", cb.length, "rows");
