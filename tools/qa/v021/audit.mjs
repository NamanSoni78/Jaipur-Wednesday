// Recompute hashes from the checked-in images and reject incomplete rounds.
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { basename, dirname } from "node:path";
import { all } from "./poses.mjs";

const read = (file) =>
  readFileSync(file, "utf8")
    .trim()
    .split("\n")
    .map((line) => JSON.parse(line));
const ledger = read("tools/qa/ledger-v021/ledger.jsonl");
const target = process.argv[2] || "candidate19";
// A fixed camera may render byte-for-byte identically in two revisions.
// Keep the second observation outside the distinct ledger. Require an
// independent recapture and identical camera, pixels and verdict.
const repeats = read("tools/qa/ledger-v021/repeats.jsonl");
const recaptures = new Map(
  read("research/qa/plan3/runs/repeat19.jsonl").map((r) => [r.name, r]),
);
const originals = new Map(ledger.map((r) => [r.frame, r]));
const names = new Map(all.map((s) => [s.name, s]));
const hashes = new Set();
const stats = new Map();
const entries = new Map();
for (const row of [...ledger, ...repeats]) {
  const d = dirname(row.frame),
    name = basename(row.frame, ".webp");
  if (!stats.has(d))
    stats.set(d, new Map(read(d + "/stats.jsonl").map((r) => [r.name, r])));
  const digest = createHash("sha256")
    .update(readFileSync(row.frame))
    .digest("hex");
  if (repeats.includes(row)) {
    const ref = originals.get(row.repeatOf);
    const rerun = recaptures.get(name);
    const sample = stats.get(d).get(name);
    if (
      !ref ||
      !hashes.has(digest) ||
      ref.sha256 !== digest ||
      basename(ref.frame) !== basename(row.frame) ||
      dirname(ref.frame) === d ||
      originals.has(row.frame) ||
      stats.get(dirname(ref.frame))?.get(name)?.qs !== sample?.qs ||
      ref.pass !== row.pass ||
      JSON.stringify(ref.fails) !== JSON.stringify(row.fails) ||
      rerun?.sha256 !== digest ||
      rerun.qs !== sample?.qs ||
      rerun.status !== "settled" ||
      rerun.errorCount ||
      !rerun.p?.activeBatchedMeshes ||
      rerun.timestamp === sample.timestamp
    )
      throw Error("Invalid repeated observation " + row.frame);
  } else if (hashes.has(digest) || row.repeatOf) {
    throw Error("Duplicate in distinct ledger " + row.frame);
  }
  if (digest !== row.sha256 || digest !== stats.get(d).get(name)?.sha256)
    throw Error("Duplicate or inconsistent evidence " + row.frame);
  if (
    !Number.isFinite(Date.parse(row.ts)) ||
    !row.note ||
    row.pass !== !row.fails.length ||
    (!row.pass && !row.fix)
  )
    throw Error("Incomplete review " + row.frame);
  hashes.add(digest);
  if (basename(d) === target && names.has(name)) {
    const sample = stats.get(d).get(name);
    if (entries.has(name) || sample.qs !== "/" + names.get(name).qs)
      throw Error("Duplicate or moved camera " + row.frame);
    if (
      row.pass &&
      (sample.status !== "settled" ||
        sample.errorCount ||
        !sample.p?.activeBatchedMeshes)
    )
      throw Error("Passing frame has incomplete scene " + row.frame);
    entries.set(name, row);
  }
}
const misses = [...names.keys()].filter((name) => !entries.has(name));
const fails = [...entries].filter(([, row]) => !row.pass);
const nightFails = fails.filter(
  ([name, r]) =>
    names.get(name).period === "night" && r.fails.includes("night-readable"),
);
const waterFails = fails.filter(
  ([name, r]) =>
    ["water", "jal"].includes(names.get(name).area) &&
    r.fails.some((x) => x.startsWith("water")),
);
const passRate = (100 * (entries.size - fails.length)) / names.size;
console.log({
  distinct: hashes.size,
  target,
  repeated: repeats.filter((r) => basename(dirname(r.frame)) === target).length,
  reviewed: entries.size,
  missing: misses.length,
  passed: entries.size - fails.length,
  passRate,
  nightReviewed: [...entries.keys()].filter(
    (name) => names.get(name).period === "night",
  ).length,
  waterReviewed: [...entries.keys()].filter((name) =>
    ["water", "jal"].includes(names.get(name).area),
  ).length,
  nightFails: nightFails.length,
  waterFails: waterFails.length,
});
if (
  hashes.size < 300 ||
  misses.length ||
  passRate < 90 ||
  nightFails.length ||
  waterFails.length
)
  process.exitCode = 1;
