import * as THREE from "three";

// Seamless 12 m road sample. Pack multi-scale crushed aggregate (R), smooth
// bitumen/oxidation & roughness-coupled binder field (G), anti-aliased sealant
// fractures (B), and irregular tar repair patches (A) so mipmaps filter cleanly.
export function roadWear() {
  const n = 512,
    mask = n - 1,
    pixels = new Uint8Array(n * n * 4);
  let seed = 2147;
  const random = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
  const at = (x: number, y: number) => (((y | 0) & mask) * n + ((x | 0) & mask)) * 4;

  // Periodic quintic-smoothstep value noise for binder oxidation (eliminates
  // bilinear diamond creases and guarantees C2 continuity across tile wraps).
  const field = new Float32Array(n * n);
  const microField = new Float32Array(n * n);
  const smooth = (t: number) => t * t * t * (t * (t * 6 - 15) + 10);
  const octaves: Array<[number, number, boolean]> = [
    [128, 0.34, false],
    [64, 0.28, false],
    [32, 0.20, false],
    [16, 0.14, true],
    [8, 0.09, true],
    [4, 0.06, true],
  ];
  for (const [step, amp, isMicro] of octaves) {
    const side = n / step;
    const grid = new Float32Array(side * side);
    for (let k = 0; k < grid.length; k++) grid[k] = random() - 0.5;
    const sLut = new Float32Array(step);
    for (let k = 0; k < step; k++) sLut[k] = smooth(k / step);
    const inv = 1 / step;
    for (let j = 0; j < n; j++) {
      const y = (j * inv) | 0;
      const y1 = (y + 1) % side;
      const ty = sLut[j - y * step];
      const row0 = y * side;
      const row1 = y1 * side;
      const dst = j * n;
      for (let i = 0; i < n; i++) {
        const x = (i * inv) | 0;
        const x1 = (x + 1) % side;
        const tx = sLut[i - x * step];
        const a = grid[row0 + x];
        const b = grid[row0 + x1];
        const c = grid[row1 + x];
        const d = grid[row1 + x1];
        const top = a + (b - a) * tx;
        const bot = c + (d - c) * tx;
        const v = (top + (bot - top) * ty) * amp * 2.15;
        field[dst + i] += v;
        if (isMicro) microField[dst + i] += v;
      }
    }
  }

  // Build decorrelated multi-scale crushed aggregate in R:
  // Uses only micro octaves (<= 16 px) + fine triangular grit + stone chips,
  // avoiding double-counting the broad oxidation clouds already carried in G.
  const agg = new Float32Array(n * n);
  for (let i = 0; i < n * n; i++) {
    const grit = (random() + random()) * 0.5 - 0.5;
    agg[i] = 0.5 + grit * 0.52 + microField[i] * 0.45;
  }

  // Stamp periodic crushed limestone/quartzite chips & dark air-void pits.
  // Uses squared-distance falloff (zero Math.sqrt) for fast generation.
  const chipCount = 13500;
  for (let c = 0; c < chipCount; c++) {
    const cx = random() * n;
    const cy = random() * n;
    const isLight = random() < 0.62;
    const rad = random() < 0.76 ? 1.2 + random() * 0.85 : 2.15 + random() * 1.1;
    const delta = isLight ? 0.17 + random() * 0.25 : -(0.15 + random() * 0.22);
    const ri = Math.ceil(rad);
    const invR2 = 1 / (rad * rad);
    const bx = Math.floor(cx);
    const by = Math.floor(cy);
    for (let dy = -ri; dy <= ri; dy++) {
      const py = (by + dy) & mask;
      const row = py * n;
      const dy2 = dy * dy;
      for (let dx = -ri; dx <= ri; dx++) {
        const u = 1 - (dx * dx + dy2) * invR2;
        if (u <= 0) continue;
        const px = (bx + dx) & mask;
        agg[row + px] += delta * u * u;
      }
    }
  }

  for (let i = 0; i < n * n; i++) {
    pixels[4 * i] = Math.max(0, Math.min(255, Math.round(agg[i] * 255)));
    pixels[4 * i + 1] = Math.max(0, Math.min(255, Math.round(128 + field[i] * 114)));
  }

  // Anti-aliased tapered sealant cracks (B channel) with soft cross-section.
  function stampCrack(cx: number, cy: number, strength: number, radius: number) {
    const ri = Math.ceil(radius);
    const bx = Math.floor(cx);
    const by = Math.floor(cy);
    const invR2 = 1 / (radius * radius);
    for (let dy = -ri; dy <= ri; dy++) {
      const py = (by + dy) & mask;
      const row = py * n;
      const oy = by + dy - cy;
      const oy2 = oy * oy;
      for (let dx = -ri; dx <= ri; dx++) {
        const ox = bx + dx - cx;
        const u = 1 - (ox * ox + oy2) * invR2;
        if (u <= 0) continue;
        const val = Math.round(strength * u);
        const px = (bx + dx) & mask;
        const idx = (row + px) * 4;
        if (val > pixels[idx + 2]) pixels[idx + 2] = val;
      }
    }
  }

  function fracture(x: number, y: number, angle: number, length: number, fork: boolean) {
    let curAngle = angle;
    for (let i = 0; i < length; i++) {
      if (i % 5 === 0) curAngle += (random() - 0.5) * 0.62;
      x += Math.cos(curAngle);
      y += Math.sin(curAngle);
      const taper = Math.min(1, i * 0.14) * Math.min(1, (length - i) * 0.09);
      const strength = (fork ? 175 : 245) * taper;
      const radius = fork ? 1.25 : 1.7;
      stampCrack(x, y, strength, radius);
      if (!fork && i > 10 && i < length - 14 && random() < 0.023) {
        const sign = random() < 0.5 ? 1 : -1;
        fracture(x, y, curAngle + sign * (0.72 + random() * 0.58), 16 + random() * 40, true);
      }
    }
  }
  for (let i = 0; i < 9; i++) {
    fracture(random() * n, random() * n, random() * Math.PI * 2, 52 + random() * 112, false);
  }

  // Organic rotated, noise-warped irregular bitumen repair patches (A channel).
  const patches: Array<{ x: number; y: number; r: number }> = [];
  let attempts = 0;
  while (patches.length < 4 && attempts < 48) {
    attempts++;
    const x = random() * n;
    const y = random() * n;
    const w = 18 + random() * 22;
    const h = 15 + random() * 20;
    const r = Math.hypot(w, h) + 12;
    let overlaps = false;
    for (const p of patches) {
      let dx = Math.abs(x - p.x);
      let dy = Math.abs(y - p.y);
      if (dx > n * 0.5) dx = n - dx;
      if (dy > n * 0.5) dy = n - dy;
      if (Math.hypot(dx, dy) < r + p.r) {
        overlaps = true;
        break;
      }
    }
    if (overlaps) continue;
    patches.push({ x, y, r });
    const theta = random() * Math.PI;
    const ct = Math.cos(theta);
    const st = Math.sin(theta);
    const span = Math.ceil(Math.max(w, h) + 12);
    for (let dy = -span; dy <= span; dy++) {
      for (let dx = -span; dx <= span; dx++) {
        const lx = dx * ct + dy * st;
        const ly = -dx * st + dy * ct;
        const idx = at(x + dx, y + dy);
        const f = field[idx >> 2];
        const qx = Math.abs(lx) / w;
        const qy = Math.abs(ly) / h;
        const dist = Math.pow(qx * qx * qx * qx + qy * qy * qy * qy, 0.25) + f * 0.34;
        if (dist < 1.06) {
          const inner = Math.max(0, Math.min(1, (1.06 - dist) / 0.16));
          const edgeBead = Math.exp(-Math.pow((dist - 0.94) / 0.08, 2)) * 0.22;
          const val = Math.round(Math.min(255, inner * 168 + edgeBead * 145));
          if (val > pixels[idx + 3]) pixels[idx + 3] = val;
        }
      }
    }
  }

  // Couple fresh bitumen patches and poured crack sealant subtly into G so
  // asphaltRoughness() gives them smoother grazing-angle specular contrast
  // against dusty rough aggregate with zero extra texture fetches or loops.
  for (let i = 0; i < n * n; i++) {
    const idx = i * 4;
    const crackSmooth = (pixels[idx + 2] / 255) * 34;
    const patchSmooth = (pixels[idx + 3] / 255) * 44;
    if (crackSmooth > 0 || patchSmooth > 0) {
      pixels[idx + 1] = Math.max(24, Math.round(pixels[idx + 1] - Math.max(crackSmooth, patchSmooth)));
    }
  }

  const texture = new THREE.DataTexture(pixels, n, n);
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  texture.minFilter = THREE.LinearMipmapLinearFilter;
  texture.magFilter = THREE.LinearFilter;
  texture.generateMipmaps = true;
  texture.needsUpdate = true;
  return texture;
}

// The terrain infill and every slab use the same phase and reflectance.
// Only lane-relative tyre polishing and kerb dust fade at a crossing.
export const asphaltGLSL = `
uniform sampler2D uRoadWear;
vec3 asphaltAt(float wet, float polish, float detail, vec4 wear, float fleck) {
  float binder = wear.g-.5;
  float repair = wear.a;
  vec3 base = vec3(.074,.073,.075)*(1.+.38*binder+.56*fleck);
  float chip = clamp((fleck-.05)*2.8,0.,1.);
  base = mix(base, base*vec3(1.06,1.01,.93), chip*.55*detail);
  float dust = clamp((.48-.68*polish)*(.14+max(0.,binder)),0.,.30)*(1.-wet);
  base += vec3(.011,.0095,.0075)*dust;
  return base*(1.-.18*polish-.30*repair-.58*wear.b*detail)*(1.-.36*wet);
}
float asphaltRoughness(float wet, float polish, float binder) {
  float dry = .86 + .14*(binder-.5) - .27*polish;
  return clamp(mix(dry,.23-.08*polish,wet),.15,.94);
}`;
