// Private pose manifest for Neon 04 (Residential Facade Depth Across LODs).
// Does not modify any canonical pose in tools/qa/v023/poses.mjs.
import { elev, SLOTS } from "../../v022/poses.mjs";

// Helper: camera at (cx, cz) looking at target (tx, tz)
function headingTo(cx, cz, tx, tz) {
  const dx = tx - cx;
  const dz = tz - cz;
  // Engine heading: 0 = -Z (North), 90 = +X (East), 180 = +Z (South), 270 = -X (West)
  return Math.round(((Math.atan2(dx, -dz) * 180) / Math.PI + 360) % 360);
}

const TARGETS = {
  // Affected residential recipes across 5 distinct zones
  z16_townhouse: { tx: 1049.2, tz: 243.4, dist: 16, angleDeg: 135, h: 3.2, pitch: 8, slot: "day" },
  z16_townhouse_w: { tx: 1049.2, tz: 243.4, dist: 16, angleDeg: 225, h: 3.2, pitch: 8, slot: "day" },
  z16_compact: { tx: 824.1, tz: 58.2, dist: 12, angleDeg: 100, h: 2.4, pitch: 8, slot: "day" },
  z20_mohalla2f: { tx: 78.4, tz: 465.0, dist: 14, angleDeg: 215, h: 1.8, pitch: 12, slot: "day" },
  z19_haveli2f: { tx: -690.5, tz: 1181.1, dist: 20, angleDeg: 140, h: 3.5, pitch: 4, slot: "golden" },
  z19_haveli2f_n: { tx: -690.5, tz: 1181.1, dist: 18, angleDeg: 320, h: 3.2, pitch: 6, slot: "golden" },
  z12_havelishop: { tx: 1191.9, tz: -1660.8, dist: 16, angleDeg: 60, h: 4.5, pitch: 8, slot: "day" },
  // Holdout #1 (z30)
  z30_townhouse3f: { tx: 323.9, tz: 3619.0, dist: 18, angleDeg: 135, h: 3.5, pitch: 6, slot: "day" },
  // Holdout #2 (z24)
  z24_sector2f: { tx: 1923.6, tz: 3314.7, dist: 24, angleDeg: 145, h: 5.0, pitch: 0, slot: "golden" },
  // Negative controls
  ctrl_glass: { tx: 157.1, tz: 3731.5, dist: 26, angleDeg: 210, h: 4.5, pitch: 4, slot: "day" },
  ctrl_temple: { tx: 1822.9, tz: 2281.2, dist: 20, angleDeg: 140, h: 3.0, pitch: 4, slot: "day" },
};

function makePose(location, pose, cfg, preset, slot, kind = "street") {
  const rad = (cfg.angleDeg * Math.PI) / 180;
  const x = +(cfg.tx + Math.sin(rad) * cfg.dist).toFixed(2);
  const z = +(cfg.tz - Math.cos(rad) * cfg.dist).toFixed(2);
  const y = +(elev(x, z) + cfg.h).toFixed(2);
  const heading = headingTo(x, z, cfg.tx, cfg.tz);
  const pitch = cfg.pitch;
  return {
    location,
    pose,
    kind,
    preset,
    slot,
    x,
    y,
    z,
    heading,
    pitch,
    name: [location, pose, preset, slot].join("__"),
    t: SLOTS[slot],
  };
}

export function buildN04Grid({ suite = "recipes", preset = "high", slotFilter = null } = {}) {
  const jobs = [];
  if (suite === "recipes") {
    for (const [key, cfg] of Object.entries(TARGETS)) {
      const slots = slotFilter ? ["day", "golden", "night"].filter((s) => new RegExp(slotFilter).test(s)) : [cfg.slot];
      const shots = slots.map((slot) => makePose(key, "oblique", cfg, preset, slot));
      if (shots.length) jobs.push({ location: key, preset, anchor: shots[0], shots });
    }
  } else if (suite === "lod_sweep") {
    // Forward (14m -> 150m) and reverse (150m -> 14m) LOD sweep on z16_townhouse (+X enriched flank)
    const base = TARGETS.z16_townhouse;
    const dists = [14, 38, 68, 108, 150];
    const shots = [];
    for (let i = 0; i < dists.length; i++) {
      const d = dists[i];
      shots.push(makePose("lod_sweep", `fwd_${i + 1}_${d}m`, { ...base, dist: d, h: 3 + d * 0.08, pitch: d < 40 ? 4 : -4 }, preset, "day"));
    }
    for (let i = dists.length - 1; i >= 0; i--) {
      const d = dists[i];
      shots.push(makePose("lod_sweep", `rev_${dists.length - i}_${d}m`, { ...base, dist: d, h: 3 + d * 0.08, pitch: d < 40 ? 4 : -4 }, preset, "day"));
    }
    jobs.push({ location: "lod_sweep", preset, anchor: shots[0], shots });
  }
  return jobs;
}
