// Private pose manifest for Neon 01 (lot separation across colony & tile boundaries).
// Covers both remaining seam conflicts, cluster overlaps, holdout sites, orbits,
// and forward/reverse tile-boundary traverses. Never modifies canonical poses.
import { elev, SLOTS } from "../../v022/poses.mjs";

function makeShot(location, pose, preset, slot, [x, z, h, heading, pitch], kind = "street") {
  return {
    location,
    pose,
    kind,
    preset,
    slot,
    x,
    z,
    y: +(elev(x, z) + h).toFixed(2),
    heading,
    pitch,
    name: [location, pose, preset, slot].join("__"),
    t: SLOTS[slot],
  };
}

// Orbit helper: given target (tx, tz), returns front, oblique_l, oblique_r, rear, overhead
function orbitPoses(tx, tz, dist = 26, h = 11) {
  const dirs = [
    ["front", 0, dist, 0, -24],
    ["oblique_l", -dist * 0.78, dist * 0.78, 45, -24],
    ["oblique_r", dist * 0.78, dist * 0.78, 315, -24],
    ["rear", 0, -dist, 180, -24],
    ["overhead", 6, 10, 330, -58],
  ];
  const out = {};
  for (const [name, ox, oz, heading, pitch] of dirs) {
    out[name] = [
      +(tx + ox).toFixed(1),
      +(tz + oz).toFixed(1),
      name === "overhead" ? 28 : h,
      heading,
      pitch,
    ];
  }
  return out;
}

export const EXTRA_ROUTES = {
  // Seam #6: z18/c4_11:b218 (-1992.2, 751.2) <-> z14/c5_11:b6 (-1992.8, 738.0)
  seam_c4_c5: {
    ...orbitPoses(-1992.5, 745.0, 26, 10),
    ped_close: [-1978, 744, 1.8, 272, -6],
    wide_85m: [-1992, 830, 26, 0, -18],
    // Forward traverse (5 frames moving south -> north across x=-2000 seam)
    trav_f1: [-2028, 745, 4.5, 90, -10],
    trav_f2: [-2016, 745, 4.5, 90, -10],
    trav_f3: [-2004, 745, 4.5, 90, -10],
    trav_f4: [-1992, 745, 4.5, 90, -10],
    trav_f5: [-1980, 745, 4.5, 90, -10],
    // Reverse traverse (5 frames moving east -> west back across x=-2000 seam)
    trav_r1: [-1980, 745, 4.5, 270, -10],
    trav_r2: [-1992, 745, 4.5, 270, -10],
    trav_r3: [-2004, 745, 4.5, 270, -10],
    trav_r4: [-2016, 745, 4.5, 270, -10],
    trav_r5: [-2028, 745, 4.5, 270, -10],
  },
  // Seam #14: z23/c13_15:b691 (1597.6, 2161.4) <-> z24/c14_15:b248 (1603.3, 2154.4)
  seam_c13_c14: {
    ...orbitPoses(1600.0, 2158.0, 24, 10),
    ped_close: [1590, 2164, 1.8, 118, -6],
    wide_85m: [1525, 2158, 22, 90, -16],
  },
  // Cluster #13: z15/c10_10:b448 (373.9, 206.5) <-> b450 (369.9, 210.1)
  cluster_c10: {
    ...orbitPoses(372.0, 208.3, 22, 11),
    ped_close: [365, 218, 1.8, 35, -6],
  },
  // Cluster #20: z15/c10_10:b82 (142.7, 304.6) <-> b83 (140.2, 311.3)
  cluster_b82: {
    overview: [158, 318, 16, 305, -36],
    ped_close: [152, 308, 1.8, 272, -5],
  },
  // Holdout 1: z15/c11_10:b51 (457.1, 283.7) <-> b53 (455.3, 285.2)
  holdout_c11_10: {
    overview: [472, 298, 18, 315, -38],
    ped_close: [465, 289, 1.8, 295, -5],
  },
  // Holdout 2: z07/c13_3:anonymous-11 (1463.4, -2618.0) <-> b123 (1469.9, -2620.9)
  holdout_c13_3: {
    overview: [1484, -2604, 18, 310, -36],
    ped_close: [1476, -2614, 1.8, 295, -5],
  },
};

export function buildExtraGrid(options) {
  const jobs = [];
  for (const [location, cameras] of Object.entries(EXTRA_ROUTES)) {
    if (options.locFilter && !new RegExp(options.locFilter).test(location)) continue;
    const preset = options.presetFilter || "high";
    const shots = [];
    for (const slot of ["day", "golden", "night"]) {
      if (options.slotFilter && !new RegExp(options.slotFilter).test(slot)) continue;
      for (const [pose, coords] of Object.entries(cameras)) {
        if (options.shotFilter && !new RegExp(options.shotFilter).test(pose)) continue;
        shots.push(makeShot(location, pose, preset, slot, coords));
      }
    }
    if (shots.length) jobs.push({ location, preset, anchor: shots[0], shots });
  }
  return jobs;
}
