// Private N05 pose manifest targeting verified vPane.x == 1 residential buildings
// across multiple Jaipur chunks, plus 3-angle parallax + grazing + across-street,
// 2 holdout chunks, 5-frame forward/reverse traverse, and late-night adaptation.

export const N05_SLOTS = {
  day: 13.5,
  golden: 17.6,
  night: 21.5,
  late_night: 23.8,
};

function lookAtPose(bx, by, bz, rotYDeg, dist, angleOffsetDeg, heightAboveGround, pitchDeg) {
  const rad = ((rotYDeg + angleOffsetDeg) * Math.PI) / 180;
  const cx = bx + Math.sin(rad) * dist;
  const cz = bz + Math.cos(rad) * dist;
  const heading = ((Math.atan2(bx - cx, -(bz - cz)) * 180) / Math.PI + 360) % 360;
  return {
    x: Number(cx.toFixed(2)),
    y: Number((by + heightAboveGround).toFixed(2)),
    z: Number(cz.toFixed(2)),
    heading: Number(heading.toFixed(1)),
    pitch: pitchDeg,
  };
}

// Primary parallax target: z18/c0_12 handmade_z18.res.colony_apt_3f.a
// 28 residential panes (vPane.x == 1): 2.2x1.55m rooms + 1.6x9.2m stairwell
const Z18 = { x: -3811.4, y: 62.0, z: 1192.6, rotY: 205.1 };

// Apartment cluster: z24/c14_18 handmade_p5w19.bldg.apartment_6f.a
// 10 wide horizontal residential bands (13.65x1.525m), surrounded by 4f/5f blocks
const Z24 = { x: 1964.3, y: 60.8, z: 3245.1, rotY: 180.88 };

// Old City townhouse near Ramganj: z16/c12_9 handmade_z16.residential.townhouse_3f.a
const Z16 = { x: 825.0, y: 46.2, z: -166.6, rotY: 107.06 };

// Hillside colony house: z10/c5_7 handmade_p5w6.bldg.colony_house_1f
const Z10 = { x: -1716.0, y: 87.7, z: -1128.0, rotY: 200.0 };

// Holdout #1 (southern chunk): z30/c11_19 handmade_z30.bldg.apartment_4f.a
const Z30 = { x: 783.2, y: 50.0, z: 3884.6, rotY: 266.7 };

// Holdout #2 (western chunk): z26/c2_16 handmade_z26.bldg.apartment_4f.a
const Z26 = { x: -3072.2, y: 52.2, z: 2661.1, rotY: 106.5 };

// Forward/reverse 5-frame street traverse past z18 colony_apt_3f.a along its street tangent
function traversePoses(dir) {
  const rad = (Z18.rotY * Math.PI) / 180;
  const nx = Math.sin(rad), nz = Math.cos(rad);
  const tx = Math.cos(rad), tz = -Math.sin(rad);
  const offsets = dir === "fwd" ? [-16, -8, 0, 8, 16] : [16, 8, 0, -8, -16];
  return offsets.map((s, i) => {
    const cx = Z18.x + nx * 18 + tx * s;
    const cz = Z18.z + nz * 18 + tz * s;
    const heading = ((Math.atan2(Z18.x - cx, -(Z18.z - cz)) * 180) / Math.PI + 360) % 360;
    return {
      pose: `trav_${dir}_${i + 1}`,
      kind: "traverse",
      x: Number(cx.toFixed(2)),
      y: Number((Z18.y + 4.5).toFixed(2)),
      z: Number(cz.toFixed(2)),
      heading: Number(heading.toFixed(1)),
      pitch: 4,
    };
  });
}

export const N05_GROUPS = [
  {
    suite: "parallax",
    loc: "z18_apt",
    slots: ["day", "golden", "night", "late_night"],
    poses: [
      { pose: "parallax_center", kind: "parallax", ...lookAtPose(Z18.x, Z18.y, Z18.z, Z18.rotY, 17, 0, 5.2, 3) },
      { pose: "parallax_left", kind: "parallax", ...lookAtPose(Z18.x, Z18.y, Z18.z, Z18.rotY, 17, -36, 5.2, 3) },
      { pose: "parallax_right", kind: "parallax", ...lookAtPose(Z18.x, Z18.y, Z18.z, Z18.rotY, 17, 36, 5.2, 3) },
      { pose: "parallax_grazing", kind: "parallax", ...lookAtPose(Z18.x, Z18.y, Z18.z, Z18.rotY, 16, 62, 4.5, 5) },
      { pose: "parallax_across", kind: "parallax", ...lookAtPose(Z18.x, Z18.y, Z18.z, Z18.rotY, 34, 8, 5.5, 4) },
    ],
  },
  {
    suite: "residential",
    loc: "z24_malviya",
    slots: ["day", "golden", "night"],
    poses: [
      { pose: "malviya_facade", kind: "affected", ...lookAtPose(Z24.x, Z24.y, Z24.z, Z24.rotY, 27, 0, 8.5, 5) },
      { pose: "malviya_oblique", kind: "affected", ...lookAtPose(Z24.x, Z24.y, Z24.z, Z24.rotY, 26, -38, 8.0, 5) },
    ],
  },
  {
    suite: "residential",
    loc: "z16_oldcity",
    slots: ["day", "golden", "night"],
    poses: [
      { pose: "oldcity_townhouse", kind: "affected", ...lookAtPose(Z16.x, Z16.y, Z16.z, Z16.rotY, 13, 0, 4.2, 6) },
    ],
  },
  {
    suite: "residential",
    loc: "z10_colony",
    slots: ["day", "night"],
    poses: [
      { pose: "hillside_colony", kind: "affected", ...lookAtPose(Z10.x, Z10.y, Z10.z, Z10.rotY, 13, 0, 2.2, 2) },
    ],
  },
  {
    suite: "holdout",
    loc: "holdout_z30",
    slots: ["day", "golden", "night"],
    poses: [
      { pose: "apt4f_front", kind: "holdout", ...lookAtPose(Z30.x, Z30.y, Z30.z, Z30.rotY, 21, 0, 5.8, 6) },
    ],
  },
  {
    suite: "holdout",
    loc: "holdout_z26",
    slots: ["day", "golden", "night"],
    poses: [
      { pose: "apt4f_front", kind: "holdout", ...lookAtPose(Z26.x, Z26.y, Z26.z, Z26.rotY, 21, 0, 5.8, 6) },
    ],
  },
  {
    suite: "traverse",
    loc: "z18_traverse",
    slots: ["night"],
    poses: [...traversePoses("fwd"), ...traversePoses("rev")],
  },
];

export function buildN05Grid({ suiteFilter, locFilter, presetFilter, slotFilter, shotFilter }) {
  const presets = (presetFilter || "high").split(",").map((s) => s.trim()).filter(Boolean);
  const suiteRe = suiteFilter ? new RegExp(suiteFilter) : null;
  const locRe = locFilter ? new RegExp(locFilter) : null;
  const slotRe = slotFilter ? new RegExp(slotFilter) : null;
  const shotRe = shotFilter ? new RegExp(shotFilter) : null;

  const jobs = [];
  for (const g of N05_GROUPS) {
    if (suiteRe && !suiteRe.test(g.suite)) continue;
    if (locRe && !locRe.test(g.loc)) continue;
    for (const preset of presets) {
      const shots = [];
      for (const p of g.poses) {
        for (const slot of g.slots) {
          if (slotRe && !slotRe.test(slot)) continue;
          const name = `${g.loc}__${p.pose}__${preset}__${slot}`;
          if (shotRe && !shotRe.test(name)) continue;
          shots.push({
            name,
            suite: g.suite,
            location: g.loc,
            pose: p.pose,
            kind: p.kind,
            preset,
            slot,
            t: N05_SLOTS[slot],
            x: p.x,
            y: p.y,
            z: p.z,
            heading: p.heading,
            pitch: p.pitch,
          });
        }
      }
      if (shots.length) {
        jobs.push({
          location: g.loc,
          suite: g.suite,
          preset,
          anchor: shots[0],
          shots,
        });
      }
    }
  }
  return jobs;
}
