import { elev, SLOTS } from "../v022/poses.mjs";

// Existing charbagh ceramic channels, heritage lamps and adjacent wall sections.
const views = {
  north_garden: [
    [655, -3533, 1.8, 348, -13],
    [658, -3536, 1.8, 305, -14],
    [652, -3543, 2, 343, -15],
    [655, -3546, 1.65, 309, -15],
  ],
  hillside_garden: [
    [1036, -2101, 2, 31, -11],
    [1033, -2106, 1.8, 71, -12],
    [1039, -2102, 1.9, 15, -12],
    [1042, -2093, 2, 5, -14],
    [1018, -2099, 1.8, 117, -13],
    [1022, -2103, 2.1, 168, -10],
  ],
  lakeside_garden: [
    [2210, -2117, 1.85, 321, -13],
    [2209, -2115, 1.65, 312, -14],
    [2204, -2118, 1.9, 4, -13],
    [2202, -2113, 1.7, 83, -13],
  ],
};
export function triads({ locFilter, slotFilter, presetFilter }) {
  const jobs = [];
  for (const [location, poses] of Object.entries(views)) {
    if (locFilter && !new RegExp(locFilter).test(location)) continue;
    const preset = presetFilter || "high";
    const shots = [];
    for (const slot of Object.keys(SLOTS).filter((s) => new RegExp(slotFilter || "day").test(s))) {
      poses.forEach(([x, z, h, heading, pitch], i) => {
        const pose = "ceramic_" + (i + 1);
        shots.push({
          x,
          z,
          y: +(elev(x, z) + h).toFixed(2),
          heading,
          pitch,
          location,
          pose,
          preset,
          slot,
          t: SLOTS[slot],
          kind: "material",
          name: [location, pose, preset, slot].join("__"),
        });
      });
    }
    jobs.push({ location, preset, shots, anchor: shots[0] });
  }
  return jobs;
}
