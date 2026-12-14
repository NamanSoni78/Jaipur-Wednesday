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
const target = process.argv[2] || "final";
const names = new Map(all.map((s) => [s.name, s]));
const hashes = new Set();
const stats = new Map();
const entries = new Map();
for (const row of ledger) {
  const d = dirname(row.frame),
    name = basename(row.frame, ".webp");
  if (!stats.has(d)) stats.set(d, new Map(read(d + "/stats.jsonl").map((r) => [r.name, r])));
  const digest = createHash("sha256").update(readFileSync(row.frame)).digest("hex");
  if (hashes.has(digest) || digest !== row.sha256 || digest !== stats.get(d).get(name)?.sha256)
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
    if (row.pass && (sample.status !== "settled" || sample.errorCount || !sample.p?.activeBatchedMeshes))
      throw Error("Passing frame has incomplete scene " + row.frame);
    entries.set(name, row);
  }
}
const misses = [...names.keys()].filter((name) => !entries.has(name));
const fails = [...entries].filter(([, row]) => !row.pass);
const nightFails = fails.filter(
  ([name, r]) => names.get(name).period === "night" && r.fails.includes("night-readable"),
);
const waterFails = fails.filter(
  ([name, r]) =>
    ["water", "jal"].includes(names.get(name).area) && r.fails.some((x) => x.startsWith("water")),
);
const passRate = (100 * (entries.size - fails.length)) / names.size;
console.log({
  distinct: hashes.size,
  target,
  reviewed: entries.size,
  missing: misses.length,
  passed: entries.size - fails.length,
  passRate,
  nightReviewed: [...entries.keys()].filter((name) => names.get(name).period === "night").length,
  waterReviewed: [...entries.keys()].filter((name) => ["water", "jal"].includes(names.get(name).area)).length,
  nightFails: nightFails.length,
  waterFails: waterFails.length,
});
if (hashes.size < 300 || misses.length || passRate < 90 || nightFails.length || waterFails.length)
  process.exitCode = 1;
