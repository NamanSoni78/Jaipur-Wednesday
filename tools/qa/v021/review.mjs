import { readFileSync, appendFileSync, existsSync } from "node:fs";
import { createHash } from "node:crypto";
const [dir, ledger = "tools/qa/ledger-v021/ledger.jsonl"] = process.argv.slice(2);
const pass = dir.split("/").at(-1);
const held = existsSync(ledger)
  ? readFileSync(ledger, "utf8")
      .trim()
      .split("\n")
      .filter(Boolean)
      .map((v) => JSON.parse(v))
  : [];
const entries = [];
for (const row of readFileSync(0, "utf8").trim().split("\n")) {
  const [name, codes, note, fix = ""] = row.trim().split("|");
  if (!name || !note || (codes && !fix)) throw Error("review missing fields " + row);
  const fails = codes ? codes.split(",") : [];
  const file = dir + "/" + name;
  const data = JSON.parse(readFileSync(file + ".json", "utf8"));
  const sha256 = createHash("sha256")
    .update(readFileSync(file + ".webp"))
    .digest("hex");
  if (sha256 !== data.sha256) throw Error("mismatch " + file);
  if ([...held, ...entries].some((v) => v.sha256 === sha256)) throw Error("duplicate " + file);
  entries.push({
    frame: "research/qa/plan3/" + pass + "/" + name + ".webp",
    pass: !fails.length,
    fails,
    note,
    fix,
    ts: new Date().toISOString(),
    sha256,
  });
}
appendFileSync(ledger, entries.map((s) => JSON.stringify(s) + "\n").join(""));
console.log(
  pass,
  entries.length,
  "reviewed",
  entries.filter((s) => s.pass).length,
  "pass",
  held.length + entries.length,
  "total",
);
