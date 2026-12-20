import { buildGrid as legacy, elev } from "../v022/poses.mjs";

// Keep historical captures reproducible. Corrections affect the new battery only.
const fixes = {
  tonk_road__corridor_wide: [998,3650,17,205,-18],
  ramganj__diagonal_plaza: [2208,1474,7.5,42,-12],
  ramganj__contact_corner: [2215,1444.5,1.6,325,-17],
  nahargarh__establishing: [-346,554,7,52,-6],
  nahargarh__contact_wall: [-332,538,1.8,80,-14],
  nahargarh__stone_rampart: [-294,504,7,95,-5],
  hawa_mahal__contact_base: [1374,1476,2,270,-16],
  jal_mahal__contact_ghat: [2163,-2154,1.8,307,-18],
  jal_mahal__contact_wall: [2164,-2184,1.8,49,-15],
  statue_circle__contact_plinth: [40.6,3923,2,90,-16],
};
export function buildGrid(options) {
  const jobs = legacy({...options, mode:"full"});
  for (const job of jobs) {
    job.shots = job.shots.filter(s=>new RegExp(process.env.SHOT || ".").test(s.pose));
    for (const shot of job.shots) {
      const fix = fixes[shot.location+"__"+shot.pose];
      if (fix && options.mode !== "audit") {
        const [x,z,h,heading,pitch] = fix;
        Object.assign(shot,{x,z,y:+(elev(x,z)+h).toFixed(2),heading,pitch});
      }
    }
  }
  return jobs;
}
