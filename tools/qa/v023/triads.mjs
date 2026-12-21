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
export function triads({ mode, locFilter, slotFilter, presetFilter }) {
  const jobs = [];
  for (const [location, poses] of Object.entries(mode === "iron" ? ironViews : views)) {
    if (locFilter && !new RegExp(locFilter).test(location)) continue;
    const preset = presetFilter || "high";
    const shots = [];
    for (const slot of Object.keys(SLOTS).filter((s) => new RegExp(slotFilter || "day").test(s))) {
      poses.forEach(([x, z, h, heading, pitch], i) => {
        const pose = (mode === "iron" ? "iron_" : "ceramic_") + (i + 1);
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

// The chhatri lamp has a sandstone shaft. Target cast-iron posts separately.
const ironViews = {
  hillside_garden: [
    [1034, -2101, 1.6, 32, -12],
    [1036, -2103, 1.25, 26, -10],
    [1037.5, -2103.5, 1.7, 20, -14],
    [1038, -2104.4, 1.2, 16, -9],
    [1039.6, -2105.5, 1.55, 5, -13],
    [1041, -2105, 1.85, 345, -17],
    [1046.5, -2106, 1.7, 287, -11],
    [1044.5, -2104, 1.8, 313, -15],
  ],
  lakeside_garden: [
    [2212, -2117, 1.4, 310, -9],
    [2210.5, -2116, 1.25, 305, -10],
    [2209, -2115, 1.2, 303, -11],
    [2208, -2115, 1.65, 307, -17],
    [2207, -2116, 1.8, 315, -16],
    [2205.5, -2116, 1.4, 329, -11],
    [2213, -2115, 1.75, 297, -12],
    [2214, -2116, 1.2, 297, -8],
  ],
};
