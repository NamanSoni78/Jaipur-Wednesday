// Part-6 W1 (V0.22 -> V0.23 Fidelity Pass) canonical 1280x800 capture grid.
// 6 canonical Jaipur locations x 9 poses (incl. 12+ close-contact wall/kerb seams)
// x 4 time slots (dawn/day/golden/night) x 2 presets (potato/high) = 432 distinct frames.
import { readFileSync } from "node:fs";

const h = readFileSync(
  process.env.JW_ROOT ? process.env.JW_ROOT + "/public/world/heightmap.bin" : "public/world/heightmap.bin",
);

export function elev(x, z) {
  const fx = Math.max(0, Math.min(1022.999, ((x + 4000) * 1023) / 8000));
  const fz = Math.max(0, Math.min(1022.999, ((z + 4000) * 1023) / 8000));
  const i = Math.floor(fx);
  const j = Math.floor(fz);
  const u = fx - i;
  const v = fz - j;
  const at = (ii, jj) => h.readUInt16LE(2 * (1024 * jj + ii)) * 0.01;
  return (
    ((1 - u) * at(i, j) + u * at(i + 1, j)) * (1 - v) +
    ((1 - u) * at(i, j + 1) + u * at(i + 1, j + 1)) * v
  );
}

export const SLOTS = {
  dawn: 7.55,
  day: 10.5,
  golden: 17.45,
  night: 21.5,
};

export const SLOT_NAMES = ["dawn", "day", "golden", "night"];
export const BASELINE_SLOTS = ["day", "golden", "night"];
export const PRESETS = ["potato", "high"];

// 6 canonical QA locations, each with 9 poses:
//   establishing, street_a, street_b, contact_a (close-contact), contact_b (close-contact),
//   facade_detail, shadow_sweep, reverse_angle, skyline
export const LOCATIONS = [
  {
    id: "jal_mahal",
    label: "Jal Mahal Ghat",
    anchor: [2114, -2232],
    poses: [
      { id: "establishing", x: 2114, z: -2232, dy: 14, heading: 298, pitch: -5, kind: "wide" },
      { id: "ghat_walk", x: 2069, z: -2254, dy: 5.5, heading: 296, pitch: -3, kind: "street" },
      { id: "promenade", x: 2138, z: -2215, dy: 3.2, heading: 288, pitch: -2, kind: "street" },
      { id: "contact_ghat", x: 2088, z: -2242, dy: 1.7, heading: 305, pitch: -16, kind: "contact" },
      { id: "contact_wall", x: 2124, z: -2222, dy: 1.8, heading: 265, pitch: -14, kind: "contact" },
      { id: "water_glint", x: 2055, z: -2268, dy: 4.0, heading: 312, pitch: -7, kind: "material" },
      { id: "shadow_arcade", x: 2104, z: -2248, dy: 3.5, heading: 280, pitch: -4, kind: "shadow" },
      { id: "reverse_hills", x: 2075, z: -2220, dy: 8.0, heading: 215, pitch: 2, kind: "angle" },
      { id: "skyline", x: 2165, z: -2195, dy: 28.0, heading: 296, pitch: -9, kind: "skyline" },
    ],
  },
  {
    id: "ramganj",
    label: "Ramganj Chaupar",
    anchor: [2228, 1456],
    poses: [
      { id: "establishing", x: 2228, z: 1484, dy: 7.5, heading: 0, pitch: -6, kind: "wide" },
      { id: "fountain_axis", x: 2202, z: 1456, dy: 3.4, heading: 90, pitch: -2, kind: "street" },
      { id: "bazaar_east", x: 2254, z: 1456, dy: 3.6, heading: 270, pitch: -2, kind: "street" },
      { id: "contact_corner", x: 2216, z: 1446, dy: 1.6, heading: 325, pitch: -15, kind: "contact" },
      { id: "contact_kerb", x: 2241, z: 1447, dy: 1.6, heading: 35, pitch: -16, kind: "contact" },
      { id: "pink_plaster", x: 2224, z: 1444, dy: 3.0, heading: 350, pitch: 4, kind: "material" },
      { id: "shadow_cross", x: 2228, z: 1428, dy: 4.2, heading: 180, pitch: -5, kind: "shadow" },
      { id: "diagonal_plaza", x: 2208, z: 1474, dy: 4.5, heading: 42, pitch: -3, kind: "angle" },
      { id: "skyline", x: 2228, z: 1515, dy: 24.0, heading: 0, pitch: -12, kind: "skyline" },
    ],
  },
  {
    id: "statue_circle",
    label: "Statue Circle",
    anchor: [53, 3923],
    poses: [
      { id: "establishing", x: 18, z: 3923, dy: 7.0, heading: 90, pitch: -4, kind: "wide" },
      { id: "plaza_north", x: 56, z: 3888, dy: 3.8, heading: 175, pitch: -2, kind: "street" },
      { id: "plaza_south", x: 56, z: 3958, dy: 3.8, heading: 355, pitch: -2, kind: "street" },
      { id: "contact_plinth", x: 46, z: 3923, dy: 1.6, heading: 90, pitch: -14, kind: "contact" },
      { id: "contact_kerb", x: 76, z: 3932, dy: 1.7, heading: 300, pitch: -15, kind: "contact" },
      { id: "marble_detail", x: 54, z: 3915, dy: 3.2, heading: 135, pitch: 5, kind: "material" },
      { id: "shadow_ring", x: 88, z: 3923, dy: 4.5, heading: 270, pitch: -5, kind: "shadow" },
      { id: "diagonal_civic", x: 30, z: 3948, dy: 5.0, heading: 52, pitch: -3, kind: "angle" },
      { id: "skyline", x: 10, z: 3882, dy: 24.0, heading: 132, pitch: -12, kind: "skyline" },
    ],
  },
  {
    id: "hawa_mahal",
    label: "Hawa Mahal Bazaar",
    anchor: [1396, 1476],
    poses: [
      { id: "establishing", x: 1396, z: 1476, dy: 7.0, heading: 269, pitch: 5, kind: "wide" },
      { id: "bazaar_north", x: 1394, z: 1452, dy: 3.6, heading: 245, pitch: 6, kind: "street" },
      { id: "bazaar_south", x: 1396, z: 1508, dy: 3.6, heading: 298, pitch: 5, kind: "street" },
      { id: "contact_base", x: 1380, z: 1476, dy: 1.6, heading: 270, pitch: -14, kind: "contact" },
      { id: "contact_kerb", x: 1392, z: 1492, dy: 1.6, heading: 250, pitch: -15, kind: "contact" },
      { id: "jharokha_detail", x: 1384, z: 1472, dy: 5.0, heading: 268, pitch: 12, kind: "material" },
      { id: "shadow_arcade", x: 1404, z: 1464, dy: 4.0, heading: 210, pitch: -3, kind: "shadow" },
      { id: "badi_chaupar", x: 1418, z: 1476, dy: 6.0, heading: 270, pitch: 2, kind: "angle" },
      { id: "skyline", x: 1445, z: 1480, dy: 26.0, heading: 268, pitch: -10, kind: "skyline" },
    ],
  },
  {
    id: "nahargarh",
    label: "Nahargarh Ramp",
    anchor: [-326, 539],
    poses: [
      { id: "establishing", x: -326, z: 539, dy: 6.0, heading: 52, pitch: 4, kind: "wide" },
      { id: "switchback_low", x: -348, z: 556, dy: 4.0, heading: 50, pitch: 6, kind: "street" },
      { id: "ramp_mid", x: -302, z: 518, dy: 4.5, heading: 54, pitch: 3, kind: "street" },
      { id: "contact_wall", x: -316, z: 530, dy: 1.7, heading: 55, pitch: -14, kind: "contact" },
      { id: "contact_road", x: -332, z: 544, dy: 1.6, heading: 48, pitch: -16, kind: "contact" },
      { id: "stone_rampart", x: -286, z: 504, dy: 6.0, heading: 48, pitch: 8, kind: "material" },
      { id: "shadow_ridge", x: -310, z: 552, dy: 8.0, heading: 30, pitch: 0, kind: "shadow" },
      { id: "overlook_city", x: -275, z: 510, dy: 12.0, heading: 145, pitch: -8, kind: "angle" },
      { id: "skyline", x: -370, z: 580, dy: 24.0, heading: 52, pitch: -4, kind: "skyline" },
    ],
  },
  {
    id: "tonk_road",
    label: "Tonk Road Corridor",
    anchor: [976, 3670],
    poses: [
      { id: "establishing", x: 966, z: 3638, dy: 6.5, heading: 168, pitch: -4, kind: "wide" },
      { id: "viaduct_north", x: 974, z: 3662, dy: 3.6, heading: 168, pitch: 1, kind: "street" },
      { id: "viaduct_south", x: 988, z: 3732, dy: 3.6, heading: 348, pitch: 1, kind: "street" },
      { id: "contact_pier", x: 972, z: 3666, dy: 1.6, heading: 155, pitch: -14, kind: "contact" },
      { id: "contact_kerb", x: 982, z: 3710, dy: 1.6, heading: 182, pitch: -15, kind: "contact" },
      { id: "concrete_metal", x: 979, z: 3685, dy: 4.5, heading: 162, pitch: 6, kind: "material" },
      { id: "shadow_underpass", x: 962, z: 3695, dy: 3.8, heading: 110, pitch: -4, kind: "shadow" },
      { id: "corridor_wide", x: 998, z: 3650, dy: 8.5, heading: 205, pitch: -6, kind: "angle" },
      { id: "skyline", x: 952, z: 3598, dy: 24.0, heading: 166, pitch: -11, kind: "skyline" },
    ],
  },
];

export function buildGrid({ mode = "full", locFilter = null, presetFilter = null, slotFilter = null } = {}) {
  const presets = presetFilter ? PRESETS.filter((x) => new RegExp(presetFilter).test(x)) : mode === "baseline" ? ["high"] : PRESETS;
  const slots = slotFilter ? SLOT_NAMES.filter((x) => new RegExp(slotFilter).test(x)) : mode === "baseline" ? BASELINE_SLOTS : SLOT_NAMES;
  const jobs = [];
  for (const loc of LOCATIONS) {
    if (locFilter && !new RegExp(locFilter).test(loc.id)) continue;
    const poses = mode === "baseline" ? [loc.poses[0]] : mode === "quick" ? [loc.poses[0], loc.poses[3]] : loc.poses;
    for (const preset of presets) {
      const groupShots = [];
      for (const slot of slots) {
        for (const pose of poses) {
          const alt = +(elev(pose.x, pose.z) + pose.dy).toFixed(2);
          const name = `${loc.id}__${pose.id}__${preset}__${slot}`;
          groupShots.push({
            name,
            location: loc.id,
            locationLabel: loc.label,
            pose: pose.id,
            kind: pose.kind,
            preset,
            slot,
            t: SLOTS[slot],
            x: pose.x,
            y: alt,
            z: pose.z,
            heading: pose.heading,
            pitch: pose.pitch,
          });
        }
      }
      jobs.push({
        location: loc.id,
        locationLabel: loc.label,
        preset,
        anchor: {
          x: poses[0].x,
          y: +(elev(poses[0].x, poses[0].z) + poses[0].dy).toFixed(2),
          z: poses[0].z,
          heading: poses[0].heading,
          pitch: poses[0].pitch,
          t: SLOTS[slots[0]],
        },
        shots: groupShots,
      });
    }
  }
  return jobs;
}
