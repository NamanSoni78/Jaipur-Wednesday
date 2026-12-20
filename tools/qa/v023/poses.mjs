import { triads } from "./triads.mjs";
import { buildGrid as legacy, elev } from "../v022/poses.mjs";

// Keep historical captures reproducible. Corrections affect the new battery only.
const fixes = {
  tonk_road__corridor_wide: [998, 3650, 17, 205, -18],
  ramganj__diagonal_plaza: [2208, 1474, 15, 42, -22],
  ramganj__contact_corner: [2215, 1444.5, 1.6, 325, -17],
  nahargarh__establishing: [-346, 554, 7, 52, -6],
  nahargarh__contact_wall: [-332, 538, 1.8, 80, -14],
  nahargarh__stone_rampart: [-294, 504, 7, 95, -5],
  hawa_mahal__contact_base: [1374, 1476, 2, 270, -16],
  jal_mahal__contact_ghat: [2163, -2154, 1.8, 307, -18],
  jal_mahal__contact_wall: [2164, -2184, 1.8, 49, -15],
  statue_circle__contact_plinth: [40.6, 3923, 2, 90, -16],
};
export function buildGrid(options) {
  if (options.mode === "triads") return triads(options);
  const jobs = legacy({ ...options, mode: "full" });
  for (const job of jobs) {
    if (options.mode !== "audit") {
      const extra = {
        ramganj: {
          shop_nw: [2214.6, 1442.2, 1.55, 315, -18],
          shop_ne: [2243, 1442.2, 1.6, 45, -18],
          shop_sw: [2214.6, 1470.6, 1.65, 225, -18],
          shop_se: [2243, 1470.6, 1.65, 135, -18],
          lane_east: [2253, 1475, 2.6, 357, -6],
          lane_cross: [2207, 1474, 2.4, 0, -5],
        },
        hawa_mahal: {
          shop_screen: [1364, 1477, 1.65, 270, -15],
          shop_screen_oblique: [1364, 1473, 1.7, 241, -13],
          lane_north: [1399, 1509, 2.25, 353, -4],
          lane_south: [1402, 1449, 2.15, 173, -5],
          lane_center: [1400, 1493, 2.5, 355, -5],
          shop_arcade: [1409, 1455, 2, 32, -9],
        },
        tonk_road: { lane_metro: [968, 3674, 2.35, 346, -4], lane_south: [966, 3631, 2.6, 166, -4] },
        statue_circle: { lane_ring: [42, 3920, 2.6, 169, -6] },
        nahargarh: { lane_fort: [-354, 575, 2.4, 38, -3], shop_palace: [-331.5, 542, 2.3, 73, -9] },
        jal_mahal: { lane_lake: [2188, -2140, 2.3, 47, -5] },
      };
      for (const base of job.shots.filter((s) => s.kind === "wide")) {
        for (const [pose, [x, z, h, heading, pitch]] of Object.entries(extra[job.location] || {})) {
          job.shots.push({
            ...base,
            pose,
            name: base.name.replace(base.pose, pose),
            x,
            z,
            y: +(elev(x, z) + h).toFixed(2),
            heading,
            pitch,
            kind: pose.startsWith("shop") ? "contact" : "street",
          });
        }
      }
      job.shots.sort((a, b) => a.t - b.t);
    }
    job.shots = job.shots.filter((s) => new RegExp(process.env.SHOT || ".").test(s.pose));
    for (const shot of job.shots) {
      const fix = fixes[shot.location + "__" + shot.pose];
      if (fix && options.mode !== "audit") {
        const [x, z, h, heading, pitch] = fix;
        Object.assign(shot, { x, z, y: +(elev(x, z) + h).toFixed(2), heading, pitch });
      }
    }
  }
  return jobs;
}
