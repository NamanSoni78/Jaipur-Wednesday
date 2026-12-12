import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import sharp from "sharp";

const round = (n) => Math.round(n * 100) / 100;
const percentile = (arr, q) => arr[Math.max(0, Math.ceil(arr.length * q) - 1)];
const linear = Array.from({ length: 256 }, (_, i) => {
  const n = i / 255;
  return n <= 0.04045 ? n / 12.92 : ((n + 0.055) / 1.055) ** 2.4;
});

// Compute values on the original RGB screenshot before lossy encoding.
export async function photograph(png) {
  const pic = sharp(png).removeAlpha();
  const { data, info } = await pic.clone().raw().toBuffer({ resolveWithObject: true });
  const n = info.width * info.height;
  const hist = new Uint32Array(256);
  let low = 0,
    crushed = 0,
    clipped = 0,
    white = 0,
    ev = 0,
    mean = 0,
    red = 0,
    blue = 0;
  for (let i = 0; i < data.length; i += 3) {
    const r = data[i],
      g = data[i + 1],
      b = data[i + 2];
    const luma = 0.2126 * r + 0.7152 * g + 0.0722 * b;
    ev += Math.log2(Math.max(0.0003, 0.2126 * linear[r] + 0.7152 * linear[g] + 0.0722 * linear[b]));
    mean += luma;
    red += r;
    blue += b;
    ++hist[Math.round(luma)];
    if (Math.min(r, g, b) < 12) ++low;
    if (Math.max(r, g, b) < 12) ++crushed;
    if (Math.max(r, g, b) >= 254) ++clipped;
    if (Math.min(r, g, b) >= 254) ++white;
  }
  const quantile = (q) => {
    let count = 0;
    for (let i = 0; i <= 255; ++i) if ((count += hist[i]) >= q * n) return i;
    return 255;
  };
  const bytes = await pic.webp({ quality: 94, effort: 4, smartSubsample: true }).toBuffer();
  const sha256 = createHash("sha256").update(bytes).digest("hex");
  const metrics = {
    width: info.width,
    height: info.height,
    ev: round(ev / n),
    mean: round(mean / n),
    l01: quantile(0.01),
    l10: quantile(0.1),
    l50: quantile(0.5),
    l90: quantile(0.9),
    l99: quantile(0.99),
    anyBelow12: round((100 * low) / n),
    allBelow12: round((100 * crushed) / n),
    anyClipped: round((100 * clipped) / n),
    white: round((100 * white) / n),
    rb: round((red - blue) / n),
  };
  return { bytes, sha256, metrics };
}

export async function pssKiB(cdp) {
  // Proportional set sizes are Linux process estimates, not VRAM or a portable JS tab counter.
  const pss = {};
  for (const proc of (await cdp.send("SystemInfo.getProcessInfo")).processInfo) {
    try {
      const s = readFileSync("/proc/" + proc.id + "/smaps_rollup", "utf8");
      const n = Number(s.match(/^Pss:\s+(\d+)/m)[1]);
      pss[proc.type] = (pss[proc.type] || 0) + n;
    } catch {
      /* Non-Linux host, or a short-lived process exited. */
    }
  }
  return pss;
}

export function frameStats(intervals) {
  if (!intervals.length) return null;
  const a = intervals.slice().sort((x, y) => x - y);
  return {
    frames: a.length,
    fps: round((1000 * a.length) / a.reduce((x, y) => x + y, 0)),
    p50: round(percentile(a, 0.5)),
    p99: round(percentile(a, 0.99)),
    max: round(a.at(-1)),
    over100: a.filter((x) => x > 100).length,
  };
}
