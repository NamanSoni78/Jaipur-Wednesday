// 54 fixed cameras covering all 8 chunks of z20 (Chandpole & West Walled City),
// 4 hero landmarks, 4 intersections, 4 rooftops, 3 edge-in skylines, 3 outside-rect skylines,
// 4 ground-level closeups, 3 water/garden views, 10+ micro_details closeups, market & kitchen_bath closeups,
// and lighting/signage closeups.
import { readFileSync } from "node:fs";

const h = readFileSync("public/world/heightmap.bin");
export function elev(x, z) {
  const fx = ((x + 4000) * 1023) / 8000;
  const fz = ((z + 4000) * 1023) / 8000;
  const i = Math.max(0, Math.min(1022, Math.floor(fx)));
  const j = Math.max(0, Math.min(1022, Math.floor(fz)));
  const u = Math.max(0, Math.min(1, fx - i));
  const v = Math.max(0, Math.min(1, fz - j));
  const at = (ii, jj) => h.readUInt16LE(2 * (1024 * jj + ii)) * 0.01;
  return (
    ((1 - u) * at(i, j) + u * at(i + 1, j)) * (1 - v) +
    ((1 - u) * at(i, j + 1) + u * at(i + 1, j + 1)) * v
  );
}

// [id, category, chunk, x, z, dy, heading, pitch, beforePair]
export const CAMERAS = [
  // --- 4 HERO LANDMARKS (all 4 in BEFORE/AFTER pairs) ---
  ["lm_chandpol_gate_west", "landmark", "c10_13", 312.0, 1554.5, 4.2, 90, 4, true],
  ["lm_chandpol_gate_east", "landmark", "c10_13", 362.0, 1555.0, 4.2, 270, 4, true],
  ["lm_choti_chaupar", "landmark", "c11_14", 545.0, 1690.0, 5.5, 90, -5, true],
  ["lm_iswari_lat", "landmark", "c11_14", 748.0, 1638.0, 6.0, 62, 16, true],
  ["lm_ishwar_chhatri", "landmark", "c11_12", 704.0, 1171.0, 4.0, 90, 3, true],

  // --- 10 STREET-LEVEL VIEWS (across all 8 chunks) ---
  ["st_chandpole_bazaar_w", "street", "c10_13", 385.0, 1565.0, 3.2, 100, -2, true],
  ["st_chandpole_bazaar_e", "street", "c11_14", 510.0, 1685.0, 3.2, 98, -2, false],
  ["st_purani_basti_lane", "street", "c10_12", 352.0, 1188.0, 2.8, 15, -2, true],
  ["st_gangauri_bazaar", "street", "c11_13", 696.0, 1245.0, 3.2, 178, -2, false],
  ["st_nahargarh_road", "street", "c10_13", 102.6, 1455.3, 3.2, 189, -2, false],
  ["st_topkhana_desh", "street", "c10_14", 190.0, 1645.0, 3.2, 187, -2, false],
  ["st_kishanpole_link", "street", "c11_14", 578.5, 1805.0, 3.5, 188, -3, false],
  ["st_brahmpuri_shrine", "street", "c11_11", 412.0, 695.0, 3.0, 325, -2, false],
  ["st_kachhi_basti_slope", "street", "c10_11", 165.0, 718.0, 3.5, 310, -4, true],
  ["st_jai_niwas_west_rd", "street", "c11_12", 620.0, 1060.0, 3.2, 130, -2, false],

  // --- 4 INTERSECTIONS ---
  ["ix_chandpol_chowk", "intersection", "c10_13", 318.0, 1522.0, 5.0, 155, -8, false],
  ["ix_choti_chaupar_4way", "intersection", "c11_14", 568.8, 1722.0, 6.5, 0, -10, false],
  ["ix_gangauri_choti", "intersection", "c11_13", 572.0, 1585.0, 4.5, 180, -6, false],
  ["ix_purani_basti_sq", "intersection", "c10_12", 260.0, 1080.0, 4.5, 95, -6, false],

  // --- 4 ROOFTOPS / TERRACES ---
  ["rf_chandpole_roofs", "rooftop", "c10_13", 345.0, 1585.0, 14.5, 75, -14, false],
  ["rf_purani_basti_haveli", "rooftop", "c10_12", 320.0, 1140.0, 14.0, 135, -12, false],
  ["rf_sargasuli_parapet", "rooftop", "c11_14", 760.0, 1615.0, 22.0, 240, -16, false],
  ["rf_jai_niwas_terrace", "rooftop", "c11_12", 680.0, 1150.0, 13.0, 110, -12, false],

  // --- 3 TERRITORY-EDGE SKYLINES LOOKING IN ---
  ["sk_edge_west_in", "skyline_in", "c10_13", 18.0, 1560.0, 22.0, 90, -10, true],
  ["sk_edge_north_foothill", "skyline_in", "c10_11", 220.0, 430.0, 32.0, 155, -14, false],
  ["sk_edge_south_in", "skyline_in", "c11_14", 560.0, 1985.0, 22.0, 0, -10, false],

  // --- 3 OUTSIDE-RECT SKYLINES LOOKING INTO Z20 ---
  ["sk_out_west", "skyline_out", "outside", -55.0, 1555.0, 26.0, 90, -11, false],
  ["sk_out_south", "skyline_out", "outside", 568.0, 2065.0, 26.0, 0, -11, false],
  ["sk_out_east", "skyline_out", "outside", 855.0, 1620.0, 28.0, 270, -12, false],

  // --- 4 GROUND-LEVEL CLOSEUPS (incl. worst spots c10_14[75] & c11_12[138]) ---
  ["gr_worst_c10_14_75", "ground", "c10_14", 362.0, 1710.0, 1.8, 30, -22, true],
  ["gr_worst_c11_12_138", "ground", "c11_12", 554.0, 974.0, 1.8, 45, -22, false],
  ["gr_kerb_chandpole", "ground", "c10_13", 348.0, 1558.0, 1.5, 95, -24, false],
  ["gr_wall_base_seam", "ground", "c11_13", 468.0, 1332.0, 1.6, 260, -18, false],

  // --- 3 WATER / GARDEN / COURTYARD VIEWS ---
  ["wg_choti_fountain", "water_garden", "c11_14", 559.0, 1689.7, 2.8, 90, -14, false],
  ["wg_chhatri_garden", "water_garden", "c11_12", 735.0, 1171.3, 3.0, 270, -6, false],
  ["wg_jai_niwas_court", "water_garden", "c11_12", 710.0, 1145.0, 3.2, 165, -8, false],

  // --- 10 MICRO_DETAILS CLOSEUPS (w13 debt duty) ---
  ["md_01_bazaar_entrance", "micro_details", "c10_13", 342.0, 1548.0, 2.0, 0, -8, false],
  ["md_02_electric_meter", "micro_details", "c10_13", 374.0, 1560.0, 1.9, 180, -8, false],
  ["md_03_gali_utility", "micro_details", "c10_12", 350.0, 1182.0, 1.9, 90, -10, false],
  ["md_04_downpipe_base", "micro_details", "c11_13", 464.0, 1340.0, 1.6, 90, -16, false],
  ["md_05_pavement_drain", "micro_details", "c11_14", 555.0, 1705.0, 1.5, 110, -22, false],
  ["md_06_leaking_ac", "micro_details", "c10_14", 188.0, 1635.0, 2.2, 270, -5, false],
  ["md_07_damp_moss_wall", "micro_details", "c11_12", 715.0, 1165.0, 1.6, 90, -14, false],
  ["md_08_stairwell_wear", "micro_details", "c10_13", 322.0, 1562.0, 2.0, 180, -10, false],
  ["md_09_jugaad_electric", "micro_details", "c11_14", 580.0, 1680.0, 2.1, 270, -6, false],
  ["md_10_rooftop_clutter", "micro_details", "c11_13", 520.0, 1420.0, 10.5, 45, -14, false],

  // --- 4 MARKET & KITCHEN_BATH IN-SITU CLOSEUPS (w15 & w10 debt duties) ---
  ["mk_chandpole_veg_fruit", "market", "c10_13", 365.0, 1558.0, 2.2, 85, -10, false],
  ["mk_choti_chai_sweets", "market", "c11_14", 556.0, 1696.0, 2.2, 120, -10, false],
  ["kb_dhaba_basin_balti", "kitchen_bath", "c10_13", 358.0, 1546.0, 2.0, 355, -12, false],
  ["kb_purani_courtyard_tap", "kitchen_bath", "c10_12", 354.0, 1186.0, 1.9, 270, -12, false],

  // --- 4 LIGHTING / SIGNAGE / NIGHT LIFE CLOSEUPS ---
  ["lt_chandpole_signage", "lighting_signage", "c10_13", 355.0, 1554.0, 2.8, 160, 4, false],
  ["lt_choti_lamp_pool", "lighting_signage", "c11_14", 562.0, 1680.0, 3.2, 145, -10, false],
  ["lt_bazaar_window_wall", "lighting_signage", "c11_14", 535.0, 1690.0, 4.0, 10, 6, false],
  ["lt_gangauri_power_lines", "lighting_signage", "c11_13", 692.0, 1265.0, 5.2, 175, 8, false],
];

export const HOURS = { day: 10, golden: 17.5, night: 21.5 };

export function buildShot(cam, period, opts = {}) {
  const [id, category, chunk, x, z, dy, heading, pitch, beforePair] = cam;
  const alt = +(elev(x, z) + dy).toFixed(2);
  const t = HOURS[period];
  const params = {
    auto: 1,
    pos: `${x},${z}`,
    alt,
    heading,
    pitch,
    tier: opts.tier || "high",
    t,
    pr: 1,
    rd: opts.rd || 700,
    doy: 80,
    lunar: 0.5,
  };
  return {
    name: `${id}_${period}`,
    id,
    category,
    chunk,
    period,
    beforePair,
    x,
    z,
    alt,
    heading,
    pitch,
    t,
    qs: "/?" + new URLSearchParams(params).toString(),
  };
}
