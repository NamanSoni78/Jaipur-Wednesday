import { intervalViews } from "./intervals.mjs";
import { readFileSync } from "node:fs";
import { triads } from "./triads.mjs";
import { buildGrid as legacy, elev, SLOTS } from "../v022/poses.mjs";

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
  if (process.env.CORRIDORS) return corridors(options);
  if (options.replay) {
    const ledger = process.env.W7 ? "w7.jsonl" : "ledger.jsonl";
    const rows = readFileSync("tools/qa/ledger-v023/" + ledger, "utf8")
      .trim()
      .split("\n")
      .map((line) => JSON.parse(line));
    const jobs = new Map();
    for (const r of rows) {
      if (!new RegExp(options.replay).test(r.path)) continue;
      const { location, pose, kind, preset, slot, camera } = r;
      const name = [location, pose, preset, slot].join("__");
      const [x, y, z, heading, pitch] = camera;
      const shot = { location, pose, kind, preset, slot, x, y, z, heading, pitch, name, t: SLOTS[slot] };
      const key = location + "/" + preset;
      if (!jobs.has(key)) jobs.set(key, { location, preset, anchor: shot, shots: [] });
      const group = jobs.get(key);
      if (group.shots.some((s) => s.name === name)) throw Error("Narrow REPLAY to one run per pose");
      group.shots.push(shot);
    }
    return Array.from(jobs.values());
  }
  if (options.mode === "triads" || options.mode === "iron") return triads(options);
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
          shop_screen: [1370.6, 1477, 1.85, 270, -12],
          shop_screen_oblique: [1370.6, 1473, 1.8, 241, -12],
          lane_north: [1399, 1509, 2.25, 353, -4],
          lane_south: [1402, 1449, 2.15, 173, -5],
          lane_center: [1400, 1493, 2.5, 355, -5],
          shop_arcade: [1409, 1455, 2, 32, -9],
        },
        tonk_road: { lane_metro: [968, 3674, 2.35, 346, -4], lane_south: [966, 3631, 2.6, 166, -4] },
        statue_circle: { lane_ring: [42, 3920, 2.6, 169, -6] },
        nahargarh: { lane_fort: [-354, 575, 2.4, 38, -3], shop_palace: [-317, 547, 2.3, 322, -6] },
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
  if (process.env.VISITORS) return visitorGrid(jobs);
  return process.env.W7 ? w7Grid(jobs) : jobs;
}

// W7 keeps historical replay and every W6 camera intact. New positions are
// applied to BOTH phases, including the two replacement contact cameras.
const battery = {
  jal_mahal: ["contact_wall","ghat_walk","promenade","water_glint"],
  statue_circle: ["contact_plinth","plaza_north","plaza_south","lane_ring"],
  nahargarh: ["shop_palace","lane_fort","switchback_low","shadow_ridge"],
  tonk_road: ["contact_pier","viaduct_north","corridor_wide","lane_metro"],
  ramganj: ["shop_ne","lane_cross","lane_east","diagonal_plaza"],
  hawa_mahal: ["shop_screen","lane_south","lane_north","badi_chaupar"],
};
const revised = {
  ramganj__shop_ne: [2239,1447,2,42,-9],
  nahargarh__shop_palace: [-334,541,2.4,67,-6],
  nahargarh__palace_landing: [-342,546,3.2,62,-3],
  hawa_mahal__establishing: [1416,1484,8,261,2],
  ramganj__establishing: [2228,1512,9,0,-6],
  statue_circle__establishing: [4,3923,8,90,-6],
  nahargarh__establishing: [-366,558,10,64,-7],
};
function w7Grid(jobs) {
  if (process.env.W7 === "withLife") {
    for (const v of visitorGrid(jobs)) {
      const job = jobs.find(j => j.location === v.location && j.preset === v.preset);
      job.shots.push(...v.shots);
    }
  }
  for (const job of jobs) {
    job.shots = job.shots.filter(s => s.pose === "establishing" ?
      s.preset === "high" || s.slot !== "night" :
      s.preset === "high" && (battery[s.location].includes(s.pose) || s.pose === "visitors"));
    for (const shot of job.shots) {
      if (shot.pose === "shop_palace" && process.env.W7 !== "first") {
        shot.name = shot.name.replace("shop_palace", "palace_landing");
        shot.pose = "palace_landing";
      }
      const coord = revised[shot.location+"__"+shot.pose];
      if (!coord) continue;
      const [x,z,h,heading,pitch] = coord;
      Object.assign(shot,{x,z,y:+(elev(x,z)+h).toFixed(2),heading,pitch});
    }
  }
  return jobs.filter(j => j.shots.length);
}
const visitors = {
  statue_circle: [36,3932,4,51,-11],
  nahargarh: [-352,544,3.6,73,-10],
  jal_mahal: [2180,-2209,4.4,154,-10],
};
export function visitorGrid(jobs) {
  return jobs.filter(j => j.preset === "high" && visitors[j.location]).map(j => {
    const [x,z,h,heading,pitch] = visitors[j.location];
    const shots = j.shots.filter(s => s.pose === "establishing").map(s => ({
      ...s,x,z,y:+(elev(x,z)+h).toFixed(2),heading,pitch,
      kind:"street",pose:"visitors",name:s.name.replace("establishing","visitors")
    }));
    return {...j, shots};
  });
}

// Follow-up road inspection. Absolute world positions, heights above the DEM.
function corridors(options) {
  // Street entries measured after lot fitting. Capture just "outside"
  // against older engines. KITS=1 also exercises G, R and the return view.
  const colonies = process.env.COLONIES ? {
    ...(process.env.INSETS ? {
      indrapuri_north:[1350.04,-2012.65,82.3,"salon","c13_4/5"],
      valley_row:[1296.62,-2724.65,-4.1,"bedroom","c13_3/187"],
      corner_study:[1586.69,2375.5,171.5,"study","c13_15/609"],
      east_study:[3002.55,-135.09,66.9,"study","c17_9/297"],
    } : {}),
    ...(process.env.COURTYARDS ? {
      storefront:[1224.609,2054.105,-8.245,"salon","c13_15/176"],
      jamwa_study:[3825.759,2179.616,75.59,"study","c19_15/52"],
      ridge_salon:[3757.743,-2803.611,66.60,"salon","c19_2/1"],
      fort_study:[3463.976,-2562.469,49.389,"study","c18_3/173"],
    } : {}),
    micro_gali: [-1974.834,1741.903,75.99,"bedroom","c5_14/36"],
    park_flats: [-2972.061,1516.947,76.07,"salon","c2_13/50"],
    shastri: [985.779,-886.11,-87.55,"study","c12_7/22"],
    subhash: [1133.613,539.764,-98.61,"bedroom","c12_11/60"],
    railway: [-3119.197,416.487,174.05,"bedroom","c2_11/81"],
    waterworks_west: [-3958.811,2503.605,167.6,"study","c0_16/4"],
    bani_villa: [-1675.697,1677.089,3.21,"bedroom","c5_14/215"],
    artisan_row: [-1884.494,2869.303,148.3,"salon","c5_17/70"],
    sindhi: [-849.025,1153.739,-2.34,"salon","c7_12/217"],
  } : {};
  const routes = {
    ...(process.env.INTERVALS ? intervalViews(JSON.parse(readFileSync("fleet/part6/w7/city-check.json"))) : {}),
    ...(process.env.CONTOURS ? {
      check_c10_8_0: { interval:[395.72,-535.85,28,323.02,-60.75] },
      check_c1_13_7: { interval:[-3356.4,1361.12,28,222.21,-60.75] },
      check_c3_11_2: { interval:[-2707.41,560.78,61.06,254.63,-60.75] },
      check_c1_14_0: { interval:[-3573.56,1767.53,28,238.55,-60.75] },
      check_c3_15_2: { interval:[-2458.95,2000.82,29.24,171.71,-60.76] },
      check_c4_15_4: { interval:[-2132.34,2268.79,28,292.89,-60.75] },
      check_c4_16_0: { interval:[-2240.36,2601.49,40.22,193.68,-60.75] },
      check_c11_19_0: { interval:[470.8,3994.52,80.09,93.42,-60.75] },
      contour_lane: { uphill:[396.09,-535.36,2.05,323,-8], reverse:[378.52,-559.97,2.45,144,-10] },
      west_bend: { approach:[-3570.39,1765.67,2.15,238.6,-7] },
    } : {}),
    ...(process.env.RECHECK ? {
      check_c12_13_10: { interval:[828.59,1340.17,110,171.5,-60.75] },
      check_c2_14_3: { interval:[-3086.89,1635.45,72.01,159.54,-60.75] },
      hill_access: { climb:[-3085,1640,2.6,160,-7], descent:[-3062.6,1700,2.7,340,-7] },
    } : {}),
    ...Object.fromEntries(Object.entries(colonies).map(([location,[x,z,h]])=>{
      const angle=h*Math.PI/180, c=Math.cos(angle), s=Math.sin(angle);
      const close = [x,z,1.55,h,-6];
      return [location,{
        frontage:[x-7*s+2*c,z+7*c+2*s,3.05,h-12,4],
        outside:close,
        ...(process.env.KITS ? {inside:close,seat:close,stand:close,return:close}:{}),
      }];
    })),
    ...(process.env.PLANS ? Object.fromEntries(Object.entries({
      salon:[157.75,342.1,1.56,358,-7],
      study:[148.48,336.18,1.55,317.6,-7],
      bedroom:[159.06,332.6,1.55,261.6,-7],
    }).map(([name,pose])=>[name,{
      ...(name==="salon"?{approach:[157.63,345.8,1.56,358,-7]}:{}),
      outside:pose,inside:pose,
      ...(process.env.DRAPES ? {drawn:pose,opened:pose} : {}),
      ...(process.env.READING && name==="study" ? {reading:pose,unlit:pose} : {}),
      seat:pose,
      ...(process.env.BEDSIDE && name==="bedroom" ? {bedside:pose,bedsideOff:pose} : {}),
      stand:pose,
      ...(process.env.KITCHEN ? {
        kitchen:pose,worktop:pose,cupboard:pose,breakfast:pose,rise:pose,
        basin:pose,tap:pose,dry:pose,restore:pose,passage:pose,latched:pose,
        reveal:pose,walkKitchen:pose,backKitchen:pose
      } : {}),
      return:pose
    }])) : {}),
    ...(process.env.STEP ? { doorstep: { west: [128.82,216.62,1.55,121,-34] } } : {}),
    // Independent streaming anchors for sites up to 870 m apart.
    ...(process.env.BANKS ? {
      banks: { south: [276.5,87.84,1.7,328.6,-10] },
      bank_north: { north: [170.18,-258.27,1.7,186.8,-10] },
      bank_ridge: { ridge: [606.61,-714.13,1.7,257.3,-10] },
    } : {}),
    ...(process.env.SILLS ? { slope: { east: [279.91,41.68,1.55,330,-9], west:[128.82,216.62,1.55,121,-9] } } : {}),
    ...(process.env.VISIT ? {
      home: Object.fromEntries(["outside","inside","shut","dark","return","again","walk"].map(p=>[p,[157.75,342.1,1.56,358,-7]])),
    } : {}),
    brahmapuri: {
      shopfront: [156,284,3,262,-3],
      upper: [157,325,6,305,-2],
      courts: [166,328,19,320,-43],
      junction: [157,359,14,355,-32],
    },
    divided: { driver: [985,3750,4,172,-7], overhead: [968,3744,35,129,-47], reverse: [1001,3789,3.2,348,-6], approach: [985,3743,1.8,170,-3] },
    hillside: { saddle: [270,53,24,318,-48], terraces: [276,91,25,326,-48], alley: [157,359,17,355,-37] },
    brass_lane: { kits: [554,-107,24,310,-51] },
    north_lots: { bend: [157,325,21,305,-40], pair: [370,255,19,325,-39], facades: [153,315,5,280,-9], ridge: [345,227,10,125,-20] },
    east_seam: { boundary: [2711,2012,19,308,-40], roofs: [2684,1982,11,151,-21] },
    ward15: { roofscape: [157,281,23,254,-32], row: [156,284,3,262,-3], courtyard: [216,394,18,324,-34], stack: [88,405,11,303,-26] },
    // One independent streaming anchor per measured carriageway conflict.
    ...(process.env.SETBACKS ? {
      science_park: { apartments: [-2984,1536,26,35,-38], approach: [-2978,1535,4,27,-6] },
      civil_lines: { corner: [-1942,1582,23,119,-38] },
      sanganer: { compact: [-1909,2802,22,74,-41] },
      malviya: { sidestreet: [1587,2042,25,41,-39], shops: [1591,2054,20,143,-31] },
      gopalpura: { kiosk: [2652,2064,23,47,-39] },
      chandpole: { haveli: [104,1854,20,135,-36] },
      bani_park: { homes: [2372,14,26,295,-43] },
      west_yards: { lane: [-3764,418,19,314,-38] },
    } : {}),
    ...(process.env.AVENUES ? {
      waterworks_lane: {
        south:[-2932.57,1771.55,1.62,166.6,-7],
        north:[-2922.03,1768.21,1.85,346.6,-8],
        shoulder:[-2941.19,1761.47,2.15,126,-10],
        ribbon:[-2939.3,1722.94,24,162,-33],
        boards:[-2928.6,1764.44,2.4,166.6,7],
        opposite:[-2917.5,1811.68,2.2,346.6,7],
        showroom:[-2925.86,1785.8,1.75,254.5,6],
        ...(process.env.GALLERY ? {
          counter:[-2930.40,1787.88,1.47,262.6,2],
          through_glass:[-2932.11,1785.17,1.59,224.7,-3],
          upper_office:[-2933.37,1754.70,2.1,252.5,17],
          portico:[-2941.22,1757.63,1.52,253.15,4],
        } : {}),
        plaza_front:[-2936.2,1754.5,2,254,12],
        gantry:[-2929.74,1757.98,27,166.6,-30],
        level:[-2921.42,1789.55,1.62,166.6,-5],
        verge:[-2905.82,1858.73,18.5,166.7,-30],
        edge:[-2874.12,1983.09,14,168.7,-30],
      },
      west_avenue: {
        northbound:[-2829.84,2175.09,14,346.6,-30],
        eastbound:[-2349.72,2309.7,26.5,287,-30],
        turn:[-2772.6,2355.95,14,157.1,-30],
      },
    } : {}),
    ...(process.env.FRONTAGES ? {
      johari_shop: { north:[1222,2060,2.12,9,-3], roofs:[1215,2061,16,28,-41], bay:[1221.8,2057,1.82,15,7] },
      jamwa_lots: { shops:[3814,2161,3.3,139,-5], corner:[3822,2166,15,147,-36] },
      east_houses: { near:[3754,-2797,2.25,42,-4], block:[3756,-2794,14,40,-32] },
      fort_road: { flank:[3463,-2553,2.1,20,-3], climb:[3474,-2550,19,333,-34] },
    } : {}),
    ...(process.env.CARRIAGEWAYS ? {
      jamwa_pass: { switchback:[3659,-2854,30,201,-35], driver:[3663.2,-2855.6,1.86,201,-5] },
      jamwa_south: { water:[2732,-199,32,168,-33], median:[2736,-198,1.86,168,-5] },
      jamwa_east: { cutting:[3795,2108,26,170,-32], curve:[3799,2109,2,170,-6] },
      meera_marg: { crossing:[-1804,1594,28,274,-36], kerb:[-1804,1598,1.8,274,-5] },
      mirza_ismail: { west:[-1244,3016,24,89,-32] },
      mirza_ismail_east: { east:[1117,2519,26,82,-34] },
      ajmer_road: { highway:[-1075,3441,31,230,-36], driver:[-1072,3444,2.1,230,-5] },
      agra_road: { gates:[2582,2378,27,114,-33], sweep:[2139,2359,24,264,-37] },
      station_road: { bridges:[-1260,2749,31,48,-39] },
      ram_mandir_road: { avenue:[-2513,2950,31,157,-33] },
    } : {}),
    ...(process.env.PROMENADES ? {
      man_sagar_south:{walk:[1495.1,-1781,2.2,-3,-8],line:[1497,-1782,21,-5,-36]},
      man_sagar_east:{walk:[1656,-1905,1.8,84,-8],loop:[1650,-1900,34,92,-34]},
    } : {}),
    ...(process.env.PATCHES ? {
      gap_civil: { diagonal:[-1977,1556,30,125,-43], approach:[-1973,1572,2.3,101,-6] },
      gap_north: { ribbon:[595,349,31,254,-30], ground:[570,332,2.16,269,-7] },
      gap_marg: { overhead:[-1479,1829,32,219,-46], along:[-1488,1812,3.3,220,-8] },
      gap_east: { mall:[2014,2391,36,29,-41], approach:[1996,2371,3.2,82,-7] },
      gap_fort: { bridge:[3428,-2421,39,270,-32], slope:[3393,-2450,3.1,242,-8] },
      gap_colony: { curve:[-2790,562,27,100,-33], approach:[-2772,578,2.1,75,-6] },
      gap_west: { shops:[-534,2260,28,182,-35], along:[-535,2273,3.1,196,-6] },
      gap_depot: { road:[-3390,2099,32,62,-27], ground:[-3389,2079,2.4,92,-7] },
      gap_garden: { verge:[-3732,3464,29,346,-34], path:[-3747,3448,3.2,6,-7] },
      gap_ridge: { curve:[3782,3068,31,159,-28], highway:[3788,3086,3.4,159,-7] },
      old_city_east: {
        service: [1574,2188,26,54,-44], at_grade: [1606,2173,1.8,271,-7],
        bend: [1588.6,2191,2.3,352,-12], turn: [1596,2165,19,219,-51],
      },
      old_city_market: {
        ribbon: [1198,2073,27,67,-31], along: [1210,2058,2,82,-6],
        cross: [1286,2064,22,342,-44],
      },
    } : {}),
    ...(process.env.LOTSEAMS ? { waterworks: { compound: [-2937,1777,26,319,-37] }, market_edge: { arcade: [-1971,770,28,316,-42] }, east_corner: { plaza: [1582,2178,22,44,-37] } } : {}),
    ...(process.env.JAMBS ? { portals: { narrow: [314.33,244.56,1.48,87,-10], carved: [124.16,375.18,1.53,101.3,-8] } } : {}),
    tonk_road: { median: [985,3750,4,172,-7], highway: [1015,3800,22,325,-24], pier: [968,3644,3,166,-5] },
    west_highway: { crossing: [-1080,3017,3,270,-5], seam: [-1180,3006,13,244,-18] },
    ramganj: { market: [2228,1494,8,0,-8], corner: [2208,1474,15,42,-22] },
  };
  const jobs = [];
  for (const [location, cameras] of Object.entries(routes)) {
    if (!new RegExp(options.locFilter || ".").test(location)) continue;
    const preset = options.presetFilter || "high";
    const shots = [];
    for (const slot of ["day","golden","night"]) {
      if (!new RegExp(options.slotFilter || ".").test(slot)) continue;
      for (const [pose,[x,z,h,heading,pitch]] of Object.entries(cameras)) {
        if (!new RegExp(process.env.SHOT || ".").test(pose)) continue;
        shots.push({location,pose,kind:"street",preset,slot,x,z,y:+(elev(x,z)+h).toFixed(2),heading,pitch,
          name:[location,pose,preset,slot].join("__"),t:SLOTS[slot]});
      }
    }
    const visit = process.env.KITS && colonies[location]
      ? { homePlan: colonies[location][3], homeKey: colonies[location][4] } : {};
    if (shots.length) jobs.push({location,preset,anchor:shots[0],shots,...visit});
  }
  return jobs;
}
