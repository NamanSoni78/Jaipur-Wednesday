// Compare the *same* cameras at the same size. Keep unsettled frames in
// view but don't claim speedups when the baseline didn't finish streaming.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { all, low } from "./poses.mjs";
const base = process.argv[2] ?? "research/qa/plan3/v020-prod";
const next = process.argv[3] ?? "research/qa/plan3/candidate19";
function load(path) {
  return new Map(
    readFileSync(join(path, "stats.jsonl"), "utf8")
      .trim()
      .split("\n")
      .map((line) => {
        const row = JSON.parse(line);
        return [row.name, row];
      }),
  );
}
const before = load(base),
  after = load(next);
function summary(d) {
  const { perf, pss, heap } = d;
  return [perf?.fps, perf?.p99, Math.round(heap / 1048576), Math.round(pss?.renderer / 1024)]
    .map((n) => (Number.isFinite(n) ? n : "—"))
    .join(" / ");
}
let regressed = 0,
  comparable = 0;
console.log("| Camera | V0.20 FPS / p99 ms / heap / PSS | Candidate FPS / p99 ms / heap / PSS | Status |");
console.log("| --- | --- | --- | --- |");
for (const pose of [...all, ...low]) {
  const id = pose.name,
    a = before.get(id),
    b = after.get(id);
  if (!a || !b) throw Error("Missing camera " + id);
  if (a.qs !== b.qs || a.metrics.width !== b.metrics.width || a.metrics.height !== b.metrics.height)
    throw Error("Camera mismatch " + id);
  let result = "baseline incomplete";
  if (b.status !== "settled" || b.errorCount || b.p?.fallbacks || !b.p?.activeBatchedMeshes) {
    result = "candidate incomplete";
    process.exitCode = 1;
  } else if (a.status === "settled" && !a.errorCount && a.p?.activeBatchedMeshes) {
    comparable++;
    if (b.perf.fps < a.perf.fps) {
      regressed++;
      result = "slower";
      process.exitCode = 1;
    } else result = "matched";
  }
  console.log("| " + id + " | " + summary(a) + " | " + summary(b) + " | " + result + " |");
}
console.log(
  "\nHeap and renderer PSS are in MiB and overlap. " +
    comparable +
    " settled pairs, " +
    regressed +
    " slower.",
);
