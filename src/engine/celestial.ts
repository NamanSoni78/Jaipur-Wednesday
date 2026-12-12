/**
 * celestial.ts — Real Jaipur astronomical engine (Part 2 W33: Sky, Sun, Moon & Stars).
 *
 * Computes:
 *  1. Real Jaipur-latitude (26.9408°N, 75.8193°E, IST = UTC+5.5) solar position
 *     with Spencer/NOAA declination & Equation of Time (real analemma).
 *  2. Real 29.53059-day synodic lunar phase cycle, lunar ecliptic-to-horizontal
 *     position, illumination fraction, and phase naming.
 *  3. Exact Local Sidereal Time (LST) and J2000 equatorial-to-horizontal rotation
 *     matrix for Jaipur's latitude.
 *  4. Real J2000 bright star & constellation catalog (Orion, Ursa Major,
 *     Cassiopeia, Ursa Minor / Polaris, Canis Major, Taurus, Gemini, Auriga,
 *     Leo, Cygnus, Lyra, Aquila, Scorpius, Pegasus, Perseus, Boötes, Virgo, etc.)
 *     plus Galactic-plane Milky Way point distribution.
 *  5. Jaipur Walled-City → Aravalli wilderness light-pollution gradient (Bortle
 *     9 urban core to Bortle 2-3 Aravalli dark skies).
 *
 * Coordinate convention (matches engine/freeCam compass):
 *   +X = East, +Y = Up, -Z = North, +Z = South.
 *   Azimuth 0° = North (-Z), 90° = East (+X), 180° = South (+Z), 270° = West (-X).
 */

import * as THREE from "three";

export const JAIPUR_LAT_DEG = 26.940778;
export const JAIPUR_LON_DEG = 75.819335;
export const IST_MERIDIAN_DEG = 82.5; // UTC+5:30
export const SYNODIC_MONTH_DAYS = 29.530588853;

/** Default Day of Year: Feb 15 (DOY 46) — Jaipur winter-spring golden light
 *  (17:30 IST = ~10° golden-hour sun, Orion + Cassiopeia + Ursa Major visible at night). */
export const DEFAULT_DAY_OF_YEAR = 46;

/** Default lunar phase: 0.41 (~85% illuminated waxing gibbous, high in evening/night sky
 *  with a crisp phase terminator). */
export const DEFAULT_LUNAR_PHASE = 0.41;

export type AtmosphereMode = "clear" | "monsoon" | "kite_festival";

const DEG2RAD = Math.PI / 180;
const RAD2DEG = 180 / Math.PI;
const LAT_RAD = JAIPUR_LAT_DEG * DEG2RAD;
const SIN_LAT = Math.sin(LAT_RAD);
const COS_LAT = Math.cos(LAT_RAD);
const OBLIQUITY_RAD = 23.439291 * DEG2RAD;

export interface SolarPosition {
  direction: THREE.Vector3;
  elevationDeg: number;
  azimuthDeg: number;
  declinationDeg: number;
  equationOfTimeMin: number;
  sunriseIST: number;
  sunsetIST: number;
  solarNoonIST: number;
}

export interface LunarPosition {
  direction: THREE.Vector3;
  elevationDeg: number;
  azimuthDeg: number;
  /** 0 = New Moon, 0.25 = First Quarter, 0.5 = Full Moon, 0.75 = Last Quarter */
  phase: number;
  /** 0..29.53 days */
  ageDays: number;
  /** 0..1 illuminated disc fraction */
  illumination: number;
  phaseName: string;
}

export interface AnalemmaPoint {
  dayOfYear: number;
  azimuthDeg: number;
  elevationDeg: number;
  declinationDeg: number;
  equationOfTimeMin: number;
}

export interface LightPollutionSample {
  /** 0.0 = pristine Aravalli dark sky (Bortle 2), 1.0 = Walled City core (Bortle 9) */
  level: number;
  /** Approximate visual limiting magnitude (6.4 in Aravalli -> 1.7 in Walled City) */
  limitingMag: number;
  /** Normalized world XZ direction from observer toward Walled City glow center */
  cityGlowDirX: number;
  cityGlowDirZ: number;
  /** 0..1 strength of directional horizon glow toward Jaipur from current position */
  horizonGlowStrength: number;
}

/** Convert compass azimuth (0=N, 90=E, 180=S, 270=W) and elevation (deg) to unit Vector3. */
export function azElToVector(azimuthDeg: number, elevationDeg: number, out: THREE.Vector3): THREE.Vector3 {
  const az = azimuthDeg * DEG2RAD;
  const el = elevationDeg * DEG2RAD;
  const cosEl = Math.cos(el);
  return out.set(Math.sin(az) * cosEl, Math.sin(el), -Math.cos(az) * cosEl).normalize();
}

/**
 * Compute real solar position at Jaipur (26.9408°N, 75.8193°E, IST) using
 * Spencer (1971) / NOAA solar declination and Equation of Time.
 */
export function computeJaipurSun(
  hoursIST: number,
  dayOfYear: number = DEFAULT_DAY_OF_YEAR,
  outDir: THREE.Vector3 = new THREE.Vector3(),
): SolarPosition {
  const h = ((hoursIST % 24) + 24) % 24;
  const doy = THREE.MathUtils.clamp(Math.floor(dayOfYear), 1, 365);

  // Fractional year (radians)
  const gamma = ((2 * Math.PI) / 365) * (doy - 1 + (h - 12) / 24);

  // Equation of Time in minutes (real analemma east-west excursion, -14.2 to +16.4 min)
  const eotMin =
    229.18 *
    (0.000075 +
      0.001868 * Math.cos(gamma) -
      0.032077 * Math.sin(gamma) -
      0.014615 * Math.cos(2 * gamma) -
      0.040849 * Math.sin(2 * gamma));

  // Solar declination in radians (-23.44° winter solstice to +23.44° summer solstice)
  const declRad =
    0.006918 -
    0.399912 * Math.cos(gamma) +
    0.070257 * Math.sin(gamma) -
    0.006758 * Math.cos(2 * gamma) +
    0.000907 * Math.sin(2 * gamma) -
    0.002697 * Math.cos(3 * gamma) +
    0.00148 * Math.sin(3 * gamma);

  const sinDecl = Math.sin(declRad);
  const cosDecl = Math.cos(declRad);

  // Jaipur longitude offset relative to IST meridian (82.5°E): -26.72 minutes
  const timeOffsetMin = eotMin + 4 * (JAIPUR_LON_DEG - IST_MERIDIAN_DEG);
  const trueSolarTimeMin = h * 60 + timeOffsetMin;
  const hourAngleDeg = trueSolarTimeMin / 4 - 180;
  const haRad = hourAngleDeg * DEG2RAD;

  // Solar altitude (elevation)
  const sinAlt = THREE.MathUtils.clamp(
    SIN_LAT * sinDecl + COS_LAT * cosDecl * Math.cos(haRad),
    -1,
    1,
  );
  const altRad = Math.asin(sinAlt);
  const cosAlt = Math.max(1e-5, Math.cos(altRad));

  // Solar azimuth clockwise from North (0=N, 90=E, 180=S, 270=W)
  const cosAz = THREE.MathUtils.clamp((sinDecl - SIN_LAT * sinAlt) / (COS_LAT * cosAlt), -1, 1);
  let azimuthDeg = Math.acos(cosAz) * RAD2DEG;
  if (Math.sin(haRad) > 0) {
    azimuthDeg = 360 - azimuthDeg;
  }

  const elevationDeg = altRad * RAD2DEG;
  azElToVector(azimuthDeg, elevationDeg, outDir);

  // Sunrise / sunset / solar noon in IST (standard -0.833° refraction + solar disc radius)
  const cosH0 = THREE.MathUtils.clamp(
    (Math.sin(-0.833 * DEG2RAD) - SIN_LAT * sinDecl) / (COS_LAT * cosDecl),
    -1,
    1,
  );
  const halfDayHours = (Math.acos(cosH0) * RAD2DEG) / 15;
  const solarNoonIST = (720 - timeOffsetMin) / 60;
  const sunriseIST = solarNoonIST - halfDayHours;
  const sunsetIST = solarNoonIST + halfDayHours;

  return {
    direction: outDir,
    elevationDeg,
    azimuthDeg,
    declinationDeg: declRad * RAD2DEG,
    equationOfTimeMin: eotMin,
    sunriseIST,
    sunsetIST,
    solarNoonIST,
  };
}

/** Compute the full 365-day Jaipur solar analemma at a fixed IST clock hour. */
export function computeJaipurAnalemma(hoursIST: number = 12.5): AnalemmaPoint[] {
  const pts: AnalemmaPoint[] = [];
  const tmp = new THREE.Vector3();
  for (let doy = 1; doy <= 365; doy++) {
    const s = computeJaipurSun(hoursIST, doy, tmp);
    pts.push({
      dayOfYear: doy,
      azimuthDeg: s.azimuthDeg,
      elevationDeg: s.elevationDeg,
      declinationDeg: s.declinationDeg,
      equationOfTimeMin: s.equationOfTimeMin,
    });
  }
  return pts;
}

/**
 * Local Sidereal Time (radians) for Jaipur at (hoursIST, dayOfYear).
 * Uses J2000 vernal equinox reference (~DOY 80, March 21) so real seasonal
 * constellations appear at the right hours of night.
 */
export function computeLocalSiderealTimeRad(
  hoursIST: number,
  dayOfYear: number = DEFAULT_DAY_OF_YEAR,
): number {
  const h = ((hoursIST % 24) + 24) % 24;
  // UTC hours
  const utcHours = h - 5.5;
  // Days since J2000.0 (approx epoch 2026 Jan 0 + dayOfYear)
  // Jan 1 2026 00:00 UTC is JD 2461041.5 -> d = JD - 2451545.0 = 9496.5
  const d = 9495.5 + dayOfYear + utcHours / 24;
  // GMST in degrees (USNO high-precision linear formula)
  const gmstDeg = 280.46061837 + 360.98564736629 * d;
  const lstDeg = (((gmstDeg + JAIPUR_LON_DEG) % 360) + 360) % 360;
  return lstDeg * DEG2RAD;
}

/**
 * Build the 3x3 equatorial-to-horizontal rotation matrix for Jaipur (26.94°N).
 * Transforms J2000 equatorial unit vector:
 *   e = (cos(dec)*cos(ra), cos(dec)*sin(ra), sin(dec))
 * into world-space horizontal vector (+X=East, +Y=Up, -Z=North, +Z=South).
 */
export function computeCelestialMatrix(
  hoursIST: number,
  dayOfYear: number = DEFAULT_DAY_OF_YEAR,
  outMat: THREE.Matrix3 = new THREE.Matrix3(),
): THREE.Matrix3 {
  const lst = computeLocalSiderealTimeRad(hoursIST, dayOfYear);
  const cosT = Math.cos(lst);
  const sinT = Math.sin(lst);

  // Row-major entries for THREE.Matrix3.set(n11, n12, n13, n21, n22, n23, n31, n32, n33):
  //   x = -sinT * ex + cosT * ey + 0 * ez
  //   y =  (COS_LAT*cosT) * ex + (COS_LAT*sinT) * ey + SIN_LAT * ez
  //   z =  (SIN_LAT*cosT) * ex + (SIN_LAT*sinT) * ey - COS_LAT * ez
  return outMat.set(
    -sinT,
    cosT,
    0,
    COS_LAT * cosT,
    COS_LAT * sinT,
    SIN_LAT,
    SIN_LAT * cosT,
    SIN_LAT * sinT,
    -COS_LAT,
  );
}

/** Human-readable lunar phase name from normalized phase [0, 1). */
export function lunarPhaseName(phase: number): string {
  const p = ((phase % 1) + 1) % 1;
  if (p < 0.03 || p >= 0.97) return "New Moon";
  if (p < 0.22) return "Waxing Crescent";
  if (p < 0.28) return "First Quarter";
  if (p < 0.47) return "Waxing Gibbous";
  if (p < 0.53) return "Full Moon";
  if (p < 0.72) return "Waning Gibbous";
  if (p < 0.78) return "Last Quarter";
  return "Waning Crescent";
}

/**
 * Compute real lunar position & phase at Jaipur.
 * Lunar ecliptic longitude advances by `phase * 360°` ahead of the Sun's ecliptic
 * longitude, inclined 5.145° to the ecliptic, then projected through Jaipur's LST
 * equatorial-to-horizontal matrix.
 */
export function computeJaipurMoon(
  hoursIST: number,
  dayOfYear: number = DEFAULT_DAY_OF_YEAR,
  lunarPhase: number = DEFAULT_LUNAR_PHASE,
  outDir: THREE.Vector3 = new THREE.Vector3(),
): LunarPosition {
  const phase = ((lunarPhase % 1) + 1) % 1;
  const ageDays = phase * SYNODIC_MONTH_DAYS;
  const illumination = 0.5 * (1 - Math.cos(2 * Math.PI * phase));

  // Sun's approximate ecliptic longitude (0° at vernal equinox ~DOY 80)
  const sunEclLon = (((dayOfYear - 80) / 365.2422) * 360) * DEG2RAD;
  // Moon's ecliptic longitude & 5.145° orbital latitude
  const moonEclLon = sunEclLon + phase * Math.PI * 2;
  const moonEclLat = 5.145 * DEG2RAD * Math.sin(moonEclLon - 1.2);

  const cosB = Math.cos(moonEclLat);
  const sinB = Math.sin(moonEclLat);
  const cosL = Math.cos(moonEclLon);
  const sinL = Math.sin(moonEclLon);
  const cosE = Math.cos(OBLIQUITY_RAD);
  const sinE = Math.sin(OBLIQUITY_RAD);

  // Ecliptic -> J2000 Equatorial unit vector
  const ex = cosB * cosL;
  const ey = cosB * sinL * cosE - sinB * sinE;
  const ez = cosB * sinL * sinE + sinB * cosE;

  const mat = computeCelestialMatrix(hoursIST, dayOfYear);
  outDir.set(ex, ey, ez).applyMatrix3(mat).normalize();

  const elevationDeg = Math.asin(THREE.MathUtils.clamp(outDir.y, -1, 1)) * RAD2DEG;
  let azimuthDeg = Math.atan2(outDir.x, -outDir.z) * RAD2DEG;
  if (azimuthDeg < 0) azimuthDeg += 360;

  return {
    direction: outDir,
    elevationDeg,
    azimuthDeg,
    phase,
    ageDays,
    illumination,
    phaseName: lunarPhaseName(phase),
  };
}

/**
 * Jaipur Walled-City → Aravalli wilderness light-pollution gradient.
 *
 * World coordinates (8 km x 8 km, -4000..+4000):
 *  - Walled City core (Hawa Mahal / Johari / City Palace): ~(1100, 1700)
 *  - MI Road / C-Scheme / Albert Hall: ~(850, 3050)
 *  - West urban / Jaipur Junction / Bani Park: ~(-1800, 2500)
 *  - East urban / Ghat Gate / Adarsh Nagar: ~(2500, 2400)
 *  - Aravalli Wilderness (Jaigarh / Nahargarh Biological Park / NW ridges): z < -1200
 */
export function computeLightPollution(worldX: number, worldZ: number): LightPollutionSample {
  const gauss = (cx: number, cz: number, sigma: number, w: number) => {
    const dx = worldX - cx;
    const dz = worldZ - cz;
    return w * Math.exp(-(dx * dx + dz * dz) / (2 * sigma * sigma));
  };

  // Sum of urban skyglow lobes
  const urban =
    gauss(1100, 1700, 1550, 0.98) +
    gauss(850, 3050, 1450, 0.78) +
    gauss(-1800, 2500, 1500, 0.65) +
    gauss(2500, 2400, 1300, 0.58) +
    gauss(1600, 200, 950, 0.28); // Jal Mahal / Amer road corridor

  // Smooth saturation curve into [0, 1]
  let level = 1 - Math.exp(-urban * 1.45);

  // Aravalli ridge terrain shielding north of z = -800 drops city skyglow sharply
  const northShield = THREE.MathUtils.smoothstep(-worldZ, 600, 2600);
  level *= 1 - 0.58 * northShield;
  level = THREE.MathUtils.clamp(level, 0.04, 1.0);

  // Limiting visual magnitude: Bortle 2 Aravalli (6.4) -> Bortle 9 Walled City (1.7)
  const limitingMag = THREE.MathUtils.lerp(6.4, 1.7, Math.pow(level, 0.85));

  // Direction from observer to Walled City urban glow center (1050, 1950)
  const gx = 1050 - worldX;
  const gz = 1950 - worldZ;
  const dist = Math.hypot(gx, gz);
  const cityGlowDirX = dist > 1 ? gx / dist : 0;
  const cityGlowDirZ = dist > 1 ? gz / dist : 1;

  // Even in the Aravalli hills (dist ~4-6 km), Jaipur's amber dome glows gently on the south horizon
  const horizonGlowStrength = THREE.MathUtils.clamp(0.28 + 0.72 * level, 0.25, 1.0);

  return {
    level,
    limitingMag,
    cityGlowDirX,
    cityGlowDirZ,
    horizonGlowStrength,
  };
}

/* ========================================================================== *
 *  REAL J2000 BRIGHT STAR & CONSTELLATION CATALOG                            *
 *  Format: [name, constellation, RA_hours, Dec_deg, Vmag, BV_color_index]    *
 * ========================================================================== */

export interface CatalogStar {
  name: string;
  constellation: string;
  raHours: number;
  decDeg: number;
  mag: number;
  bv: number;
}

const RAW_STARS: readonly [string, string, number, number, number, number][] = [
  // --- ORION (Dominant winter/spring Jaipur evening sky) ---
  ["Betelgeuse", "Ori", 5.9195, 7.4071, 0.42, 1.85],
  ["Rigel", "Ori", 5.2423, -8.2016, 0.13, -0.03],
  ["Bellatrix", "Ori", 5.4189, 6.3497, 1.64, -0.22],
  ["Alnilam", "Ori", 5.6036, -1.2019, 1.69, -0.18],
  ["Alnitak", "Ori", 5.6793, -1.9426, 1.77, -0.21],
  ["Mintaka", "Ori", 5.5334, -0.2991, 2.23, -0.22],
  ["Saiph", "Ori", 5.7959, -9.6696, 2.09, -0.17],
  ["Hatysa", "Ori", 5.5906, -5.9099, 2.77, -0.24],
  ["Meissa", "Ori", 5.5856, 9.9342, 3.33, -0.18],
  ["Tabit", "Ori", 4.8306, 6.9613, 3.19, 0.45],
  ["Eta Ori", "Ori", 5.4079, -2.3971, 3.35, -0.17],
  ["M42 Core", "Ori", 5.5881, -5.3911, 3.50, -0.10],

  // --- URSA MAJOR (The Big Dipper / Saptarishi) ---
  ["Alioth", "UMa", 12.9005, 55.9598, 1.77, -0.02],
  ["Dubhe", "UMa", 11.0621, 61.7510, 1.79, 1.07],
  ["Alkaid", "UMa", 13.7923, 49.3133, 1.86, -0.19],
  ["Mizar", "UMa", 13.3988, 54.9254, 2.23, 0.02],
  ["Merak", "UMa", 11.0307, 56.3824, 2.37, -0.02],
  ["Phecda", "UMa", 11.8972, 53.6948, 2.44, 0.00],
  ["Megrez", "UMa", 12.2571, 57.0326, 3.31, 0.08],
  ["Talitha", "UMa", 8.9869, 48.0418, 3.14, 0.19],
  ["Tania Australis", "UMa", 10.3722, 41.4995, 3.05, 1.59],
  ["Muscida", "UMa", 8.5042, 60.7182, 3.36, 0.84],
  ["Psi UMa", "UMa", 11.1610, 44.4985, 3.01, 1.14],
  ["Alula Borealis", "UMa", 11.3075, 33.0943, 3.48, 1.40],
  ["Alula Australis", "UMa", 11.3031, 31.5292, 3.79, 0.59],

  // --- CASSIOPEIA (The iconic 'W') ---
  ["Schedar", "Cas", 0.6751, 56.5373, 2.24, 1.17],
  ["Caph", "Cas", 0.1529, 59.1498, 2.28, 0.34],
  ["Gamma Cas", "Cas", 0.9451, 60.7167, 2.15, -0.15],
  ["Ruchbah", "Cas", 1.4303, 60.2353, 2.68, 0.13],
  ["Segin", "Cas", 1.9066, 63.6701, 3.38, -0.15],
  ["Achird", "Cas", 0.8184, 57.8152, 3.44, 0.58],

  // --- URSA MINOR (Polaris at 26.94° due North) ---
  ["Polaris", "UMi", 2.5303, 89.2641, 1.98, 0.60],
  ["Kochab", "UMi", 14.8451, 74.1555, 2.08, 1.47],
  ["Pherkad", "UMi", 15.3455, 71.8340, 3.05, 0.05],
  ["Yildun", "UMi", 17.5369, 86.5864, 4.35, 0.02],
  ["Urodelus", "UMi", 16.7662, 82.0373, 4.23, 0.89],
  ["Zeta UMi", "UMi", 15.7344, 77.7945, 4.32, 0.04],

  // --- CANIS MAJOR & CANIS MINOR ---
  ["Sirius", "CMa", 6.7525, -16.7161, -1.46, 0.00],
  ["Adhara", "CMa", 6.9771, -28.9721, 1.50, -0.21],
  ["Wezen", "CMa", 7.1399, -26.3932, 1.84, 0.67],
  ["Mirzam", "CMa", 6.3783, -17.9559, 1.98, -0.24],
  ["Aludra", "CMa", 7.4016, -29.3031, 2.45, -0.08],
  ["Furud", "CMa", 6.3385, -30.0634, 3.02, -0.19],
  ["Procyon", "CMi", 7.6550, 5.2250, 0.34, 0.42],
  ["Gomeisa", "CMi", 7.4525, 8.2893, 2.89, -0.09],

  // --- TAURUS & PLEIADES ---
  ["Aldebaran", "Tau", 4.5987, 16.5093, 0.85, 1.54],
  ["Elnath", "Tau", 5.4382, 28.6075, 1.65, -0.13],
  ["Alcyone", "Tau", 3.7914, 24.1051, 2.87, -0.09],
  ["Tianguan", "Tau", 5.6274, 21.1425, 3.00, -0.19],
  ["Ain", "Tau", 4.4769, 19.1804, 3.53, 1.01],
  ["Hyadum I", "Tau", 4.3299, 15.6276, 3.65, 0.99],
  ["Atlas", "Tau", 3.8195, 24.0534, 3.63, -0.09],
  ["Electra", "Tau", 3.7478, 24.1133, 3.70, -0.11],
  ["Maia", "Tau", 3.7639, 24.3677, 3.87, -0.07],
  ["Merope", "Tau", 3.7721, 23.9483, 4.18, -0.06],

  // --- GEMINI ---
  ["Pollux", "Gem", 7.7553, 28.0262, 1.14, 1.00],
  ["Castor", "Gem", 7.5767, 31.8883, 1.58, 0.03],
  ["Alhena", "Gem", 6.6285, 16.3993, 1.93, 0.00],
  ["Tejat", "Gem", 6.3827, 22.5136, 2.88, 1.64],
  ["Mebsuta", "Gem", 6.7322, 25.1311, 2.98, 1.40],
  ["Wasat", "Gem", 7.3354, 21.9823, 3.53, 0.34],
  ["Propus", "Gem", 6.2480, 22.5068, 3.28, 1.60],

  // --- AURIGA ---
  ["Capella", "Aur", 5.2782, 45.9980, 0.08, 0.80],
  ["Menkalinan", "Aur", 5.9921, 44.9474, 1.90, 0.03],
  ["Mahasim", "Aur", 5.9955, 37.2126, 2.62, -0.08],
  ["Hassaleh", "Aur", 4.9499, 33.1661, 2.69, 1.53],
  ["Almaaz", "Aur", 5.0329, 43.8233, 2.99, 0.54],

  // --- LEO ---
  ["Regulus", "Leo", 10.1395, 11.9672, 1.35, -0.11],
  ["Denebola", "Leo", 11.8177, 14.5721, 2.14, 0.09],
  ["Algieba", "Leo", 10.3329, 19.8415, 2.01, 1.15],
  ["Zosma", "Leo", 11.2351, 20.5237, 2.56, 0.12],
  ["Chertan", "Leo", 11.2373, 15.4296, 3.34, -0.01],
  ["Adhafera", "Leo", 10.2782, 23.4173, 3.44, 0.31],
  ["Rasalas", "Leo", 9.8794, 26.0070, 3.88, 1.22],
  ["Epsilon Leo", "Leo", 9.7642, 23.7743, 2.98, 0.80],

  // --- CYGNUS, LYRA, AQUILA (Summer Triangle) ---
  ["Vega", "Lyr", 18.6156, 38.7837, 0.03, 0.00],
  ["Sheliak", "Lyr", 18.8347, 33.3627, 3.45, 0.00],
  ["Sulafat", "Lyr", 18.9824, 32.6896, 3.24, -0.05],
  ["Deneb", "Cyg", 20.6905, 45.2803, 1.25, 0.09],
  ["Sadr", "Cyg", 20.3705, 40.2567, 2.20, 0.67],
  ["Gienah", "Cyg", 20.7702, 33.9703, 2.46, 1.03],
  ["Fawaris", "Cyg", 19.7496, 45.1308, 2.87, -0.03],
  ["Albireo", "Cyg", 19.5120, 27.9597, 3.08, 1.13],
  ["Altair", "Aql", 19.8464, 8.8683, 0.76, 0.22],
  ["Tarazed", "Aql", 19.7710, 10.6133, 2.72, 1.52],
  ["Alshain", "Aql", 19.9219, 6.4068, 3.71, 0.86],

  // --- BOÖTES & VIRGO ---
  ["Arcturus", "Boo", 14.2610, 19.1824, -0.05, 1.23],
  ["Izar", "Boo", 14.7498, 27.0742, 2.35, 0.97],
  ["Muphrid", "Boo", 13.9114, 18.3977, 2.68, 0.58],
  ["Seginus", "Boo", 14.5346, 38.3083, 3.03, 0.19],
  ["Nekkar", "Boo", 15.0323, 40.3906, 3.50, 0.97],
  ["Spica", "Vir", 13.4199, -11.1613, 0.97, -0.23],
  ["Porrima", "Vir", 12.6943, -1.4494, 2.74, 0.36],
  ["Vindemiatrix", "Vir", 13.0363, 10.9591, 2.83, 0.94],

  // --- SCORPIUS & SAGITTARIUS ---
  ["Antares", "Sco", 16.4901, -26.4320, 0.96, 1.83],
  ["Shaula", "Sco", 17.5601, -37.1038, 1.63, -0.22],
  ["Sargas", "Sco", 17.6220, -42.9978, 1.87, 0.40],
  ["Dschubba", "Sco", 16.0056, -22.6217, 2.32, -0.12],
  ["Larawag", "Sco", 16.8362, -34.2932, 2.29, 1.15],
  ["Graffias", "Sco", 16.0906, -19.8055, 2.62, -0.07],
  ["Lesath", "Sco", 17.5127, -37.2958, 2.69, -0.22],
  ["Kaus Australis", "Sgr", 18.4029, -34.3846, 1.85, -0.03],
  ["Nunki", "Sgr", 18.9211, -26.2967, 2.05, -0.22],
  ["Ascella", "Sgr", 19.0435, -29.8801, 2.60, 0.08],
  ["Kaus Media", "Sgr", 18.3499, -29.8281, 2.70, 1.38],

  // --- PEGASUS, ANDROMEDA, PERSEUS, ARIES ---
  ["Alpheratz", "And", 0.1398, 29.0904, 2.06, -0.11],
  ["Mirach", "And", 1.1622, 35.6206, 2.05, 1.58],
  ["Almach", "And", 2.0650, 42.3297, 2.10, 1.37],
  ["Markab", "Peg", 23.0793, 15.2053, 2.49, -0.04],
  ["Scheat", "Peg", 23.0629, 28.0828, 2.42, 1.67],
  ["Algenib", "Peg", 0.2206, 15.1836, 2.83, -0.23],
  ["Enif", "Peg", 21.7364, 9.8750, 2.38, 1.53],
  ["Mirfak", "Per", 3.4054, 49.8612, 1.79, 0.48],
  ["Algol", "Per", 3.1361, 40.9556, 2.12, -0.05],
  ["Zeta Per", "Per", 3.9022, 31.8836, 2.85, 0.12],
  ["Epsilon Per", "Per", 3.9642, 40.0102, 2.89, -0.18],
  ["Delta Per", "Per", 3.7153, 47.7875, 3.01, -0.13],
  ["Hamal", "Ari", 2.1196, 23.4624, 2.00, 1.15],
  ["Sheratan", "Ari", 1.9107, 20.8080, 2.64, 0.13],

  // --- OTHER ICONIC BRIGHT STARS VISIBLE FROM 26.94°N ---
  ["Canopus", "Car", 6.3992, -52.6957, -0.74, 0.15],
  ["Fomalhaut", "PsA", 22.9608, -29.6222, 1.16, 0.09],
  ["Alphard", "Hya", 9.4598, -8.6586, 1.98, 1.44],
  ["Diphda", "Cet", 0.7265, -17.9866, 2.04, 1.02],
  ["Menkar", "Cet", 3.0380, 4.0897, 2.54, 1.64],
  ["Rasalhague", "Oph", 17.5822, 12.5600, 2.08, 0.15],
  ["Sabik", "Oph", 17.1730, -15.7249, 2.43, 0.06],
  ["Alphecca", "CrB", 15.5781, 26.7147, 2.22, -0.02],
  ["Eltanin", "Dra", 17.9434, 51.4889, 2.23, 1.52],
  ["Rastaban", "Dra", 17.5072, 52.3014, 2.79, 0.98],
  ["Thuban", "Dra", 14.0732, 64.3758, 3.65, -0.05],
  ["Cor Caroli", "CVn", 12.9338, 38.3184, 2.89, -0.12],
  ["Unukalhai", "Ser", 15.7378, 6.4256, 2.63, 1.17],
  ["Alderamin", "Cep", 21.3096, 62.5856, 2.45, 0.22],
];

export const BRIGHT_STARS: readonly CatalogStar[] = RAW_STARS.map(
  ([name, constellation, raHours, decDeg, mag, bv]) => ({
    name,
    constellation,
    raHours,
    decDeg,
    mag,
    bv,
  }),
);

/** Convert B-V color index (-0.3..+2.0) to linear sRGB star color. */
export function bvToLinearRGB(bv: number, out: [number, number, number]): void {
  const t = THREE.MathUtils.clamp(bv, -0.35, 2.0);
  let r: number;
  let g: number;
  let b: number;
  if (t < 0.0) {
    // O/B blue-white
    const k = (t + 0.35) / 0.35;
    r = THREE.MathUtils.lerp(0.62, 0.84, k);
    g = THREE.MathUtils.lerp(0.76, 0.90, k);
    b = 1.0;
  } else if (t < 0.45) {
    // A/F crisp white to cream
    const k = t / 0.45;
    r = THREE.MathUtils.lerp(0.84, 1.0, k);
    g = THREE.MathUtils.lerp(0.90, 0.97, k);
    b = THREE.MathUtils.lerp(1.0, 0.91, k);
  } else if (t < 1.15) {
    // G/K warm yellow-gold
    const k = (t - 0.45) / 0.7;
    r = 1.0;
    g = THREE.MathUtils.lerp(0.97, 0.80, k);
    b = THREE.MathUtils.lerp(0.91, 0.58, k);
  } else {
    // K/M amber-orange (Betelgeuse, Aldebaran, Antares)
    const k = (t - 1.15) / 0.85;
    r = 1.0;
    g = THREE.MathUtils.lerp(0.80, 0.58, k);
    b = THREE.MathUtils.lerp(0.58, 0.36, k);
  }
  out[0] = r;
  out[1] = g;
  out[2] = b;
}

/** Deterministic PRNG (Mulberry32) so starfield is identical across reloads. */
function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Galactic-to-Equatorial basis vectors (J2000):
 *  - Galactic North Pole: RA = 192.85948°, Dec = +27.12825°
 *  - Galactic Center (Sagittarius): RA = 266.40500°, Dec = -28.93617°
 */
export function getGalacticBasis(): {
  galCenter: THREE.Vector3;
  galEast: THREE.Vector3;
  galNorth: THREE.Vector3;
} {
  const eqVec = (raDeg: number, decDeg: number) => {
    const ra = raDeg * DEG2RAD;
    const dec = decDeg * DEG2RAD;
    return new THREE.Vector3(Math.cos(dec) * Math.cos(ra), Math.cos(dec) * Math.sin(ra), Math.sin(dec)).normalize();
  };
  const galNorth = eqVec(192.85948, 27.12825);
  const galCenter = eqVec(266.405, -28.93617);
  // Ensure strict orthonormality
  const galEast = new THREE.Vector3().crossVectors(galNorth, galCenter).normalize();
  const galCenterOrtho = new THREE.Vector3().crossVectors(galEast, galNorth).normalize();
  return { galCenter: galCenterOrtho, galEast, galNorth };
}

export interface StarfieldBuffers {
  positions: Float32Array;
  colors: Float32Array;
  magnitudes: Float32Array;
  phases: Float32Array;
  layers: Float32Array; // 0 = catalog/field star, 1 = Milky Way micro-star
  count: number;
}

/**
 * Generate the complete instanced-point starfield in J2000 equatorial unit coordinates:
 *  - All ~140 real catalog stars (exact J2000 RA/Dec/Mag/B-V)
 *  - 2,600 realistic background field stars (Vmag 3.6..6.2)
 *  - 3,600 Milky Way band micro-stars along the real Galactic Plane with
 *    Cygnus/Sagittarius/Orion-arm density modulation and dark dust-rift carving
 */
export function buildStarfieldBuffers(): StarfieldBuffers {
  const FIELD_COUNT = 4500;
  const MW_COUNT = 6800;
  const total = BRIGHT_STARS.length + FIELD_COUNT + MW_COUNT;

  const positions = new Float32Array(total * 3);
  const colors = new Float32Array(total * 3);
  const magnitudes = new Float32Array(total);
  const phases = new Float32Array(total);
  const layers = new Float32Array(total);

  const rand = mulberry32(26940778); // Jaipur latitude seed
  const rgb: [number, number, number] = [1, 1, 1];
  let idx = 0;

  // 1. Real catalog stars (exact constellations)
  for (const s of BRIGHT_STARS) {
    const ra = s.raHours * 15 * DEG2RAD;
    const dec = s.decDeg * DEG2RAD;
    const cosD = Math.cos(dec);
    positions[idx * 3] = cosD * Math.cos(ra);
    positions[idx * 3 + 1] = cosD * Math.sin(ra);
    positions[idx * 3 + 2] = Math.sin(dec);

    bvToLinearRGB(s.bv, rgb);
    colors[idx * 3] = rgb[0];
    colors[idx * 3 + 1] = rgb[1];
    colors[idx * 3 + 2] = rgb[2];

    magnitudes[idx] = s.mag;
    phases[idx] = rand() * Math.PI * 2;
    layers[idx] = 0;
    idx++;
  }

  // 2. Background field stars (isotropic sphere, realistic magnitude power-law)
  for (let i = 0; i < FIELD_COUNT; i++) {
    const u = rand() * 2 - 1;
    const theta = rand() * Math.PI * 2;
    const r = Math.sqrt(Math.max(0, 1 - u * u));
    positions[idx * 3] = r * Math.cos(theta);
    positions[idx * 3 + 1] = r * Math.sin(theta);
    positions[idx * 3 + 2] = u;

    // Realistic stellar population B-V distribution (mostly F/G/K, some B/A and M)
    const bvPick = rand();
    const bv =
      bvPick < 0.14
        ? -0.15 + rand() * 0.25
        : bvPick < 0.65
          ? 0.15 + rand() * 0.75
          : 0.9 + rand() * 0.85;
    bvToLinearRGB(bv, rgb);
    colors[idx * 3] = rgb[0];
    colors[idx * 3 + 1] = rgb[1];
    colors[idx * 3 + 2] = rgb[2];

    // Power-law magnitude distribution: many more faint stars than bright ones
    const mag = 3.55 + Math.pow(rand(), 0.48) * 2.65;
    magnitudes[idx] = mag;
    phases[idx] = rand() * Math.PI * 2;
    layers[idx] = 0;
    idx++;
  }

  // 3. Milky Way band micro-stars along the real Galactic Plane
  const { galCenter, galEast, galNorth } = getGalacticBasis();
  const tmp = new THREE.Vector3();
  let placed = 0;
  let guard = 0;
  while (placed < MW_COUNT && guard < MW_COUNT * 4) {
    guard++;
    // Galactic longitude l in [0, 2pi)
    const l = rand() * Math.PI * 2;
    // Gaussian-ish galactic latitude b concentrated within ±11° (wider near Sagittarius bulge)
    const bulge = 0.5 + 0.5 * Math.cos(l);
    const spreadDeg = 5.8 + bulge * 7.2;
    const g1 = (rand() + rand() + rand() - 1.5) * 1.1;
    const bDeg = g1 * spreadDeg;

    // Carve the Great Rift & dark dust lanes along the Galactic equator
    const riftWave = Math.sin(l * 3.1 + 0.4) * 1.1 + Math.sin(l * 7.3) * 0.55;
    const riftLon = 0.35 + 0.65 * Math.exp(-Math.pow((l - 0.85) / 1.1, 2));
    const riftLat = Math.exp(-Math.pow((bDeg - riftWave) / 1.95, 2));
    if (rand() < riftLon * riftLat * 0.78) continue;

    // Density modulation: brighter in Sagittarius (l~0), Cygnus (l~75°), Orion/Perseus spur (l~180-210°)
    const armDensity =
      0.55 +
      0.45 * Math.cos(l) +
      0.28 * Math.exp(-Math.pow((l - 1.35) / 0.5, 2)) +
      0.22 * Math.exp(-Math.pow((l - 3.45) / 0.7, 2));
    if (rand() > Math.min(1, armDensity)) continue;

    const b = bDeg * DEG2RAD;
    const cosB = Math.cos(b);
    const sinB = Math.sin(b);
    const cosL = Math.cos(l);
    const sinL = Math.sin(l);

    tmp
      .set(0, 0, 0)
      .addScaledVector(galCenter, cosB * cosL)
      .addScaledVector(galEast, cosB * sinL)
      .addScaledVector(galNorth, sinB)
      .normalize();

    positions[idx * 3] = tmp.x;
    positions[idx * 3 + 1] = tmp.y;
    positions[idx * 3 + 2] = tmp.z;

    // Cool silver-blue-white with warm golden bulge tint toward Sagittarius
    const bv = bulge * 0.45 - 0.05 + (rand() - 0.5) * 0.45;
    bvToLinearRGB(bv, rgb);
    colors[idx * 3] = rgb[0];
    colors[idx * 3 + 1] = rgb[1];
    colors[idx * 3 + 2] = rgb[2];

    // Faint dense dust-star magnitudes (4.8..6.3) so they vanish completely in city light pollution
    magnitudes[idx] = 4.75 + Math.pow(rand(), 0.55) * 1.55;
    phases[idx] = rand() * Math.PI * 2;
    layers[idx] = 1;
    idx++;
    placed++;
  }

  return {
    positions: positions.subarray(0, idx * 3),
    colors: colors.subarray(0, idx * 3),
    magnitudes: magnitudes.subarray(0, idx),
    phases: phases.subarray(0, idx),
    layers: layers.subarray(0, idx),
    count: idx,
  };
}

/** Verify visibility of key constellations at (hoursIST, dayOfYear) for telemetry/QA. */
export function inspectKeyStars(
  hoursIST: number,
  dayOfYear: number = DEFAULT_DAY_OF_YEAR,
): { name: string; constellation: string; azimuthDeg: number; elevationDeg: number; mag: number }[] {
  const mat = computeCelestialMatrix(hoursIST, dayOfYear);
  const keys = new Set([
    "Polaris",
    "Betelgeuse",
    "Rigel",
    "Alnilam",
    "Sirius",
    "Dubhe",
    "Alioth",
    "Alkaid",
    "Schedar",
    "Caph",
    "Capella",
    "Aldebaran",
    "Vega",
    "Arcturus",
    "Antares",
  ]);
  const v = new THREE.Vector3();
  const out: { name: string; constellation: string; azimuthDeg: number; elevationDeg: number; mag: number }[] = [];
  for (const s of BRIGHT_STARS) {
    if (!keys.has(s.name)) continue;
    const ra = s.raHours * 15 * DEG2RAD;
    const dec = s.decDeg * DEG2RAD;
    const cosD = Math.cos(dec);
    v.set(cosD * Math.cos(ra), cosD * Math.sin(ra), Math.sin(dec)).applyMatrix3(mat).normalize();
    const elevationDeg = Math.asin(THREE.MathUtils.clamp(v.y, -1, 1)) * RAD2DEG;
    let azimuthDeg = Math.atan2(v.x, -v.z) * RAD2DEG;
    if (azimuthDeg < 0) azimuthDeg += 360;
    out.push({
      name: s.name,
      constellation: s.constellation,
      azimuthDeg: Math.round(azimuthDeg * 10) / 10,
      elevationDeg: Math.round(elevationDeg * 10) / 10,
      mag: s.mag,
    });
  }
  return out;
}
