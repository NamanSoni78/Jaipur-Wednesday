import * as THREE from "three";

// Seamless 12 m road sample. Pack stone, binder variation, sealant and
// tar repairs together so the mip chain filters all four at street level.
export function roadWear() {
  const n = 512,
    pixels = new Uint8Array(n * n * 4);
  let seed = 2147;
  const random = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
  const at = (x: number, y: number) => ((y & 511) * n + (x & 511)) * 4;
  const field = new Float32Array(n * n);
  for (const step of [64, 32, 16, 8, 4]) {
    const side = n / step;
    const grid = Float32Array.from({ length: side * side }, () => random() - 0.5);
    const value = (x: number, y: number) => grid[(y % side) * side + (x % side)];
    for (let j = 0; j < n; j++)
      for (let i = 0; i < n; i++) {
        const x = Math.floor(i / step),
          y = Math.floor(j / step);
        const s = i / step - x,
          t = j / step - y;
        field[j * n + i] +=
          ((1 - t) * ((1 - s) * value(x, y) + s * value(x + 1, y)) +
            t * ((1 - s) * value(x, y + 1) + s * value(x + 1, y + 1))) *
          Math.sqrt(step / 64);
      }
  }
  for (let i = 0; i < n * n; i++) {
    pixels[4 * i] = random() * 255;
    pixels[4 * i + 1] = Math.max(0, Math.min(255, 128 + field[i] * 101));
  }
  function fracture(x: number, y: number, angle: number, length: number, fork: boolean) {
    for (let i = 0; i < length; i++) {
      if (i % 6 === 0) angle += (random() - 0.5) * 0.78;
      x += Math.cos(angle);
      y += Math.sin(angle);
      const idx = at(Math.floor(x), Math.floor(y));
      pixels[idx + 2] = Math.max(pixels[idx + 2], (fork ? 180 : 248) * Math.min(1, (length - i) * 0.08));
      if (!fork && random() < 0.022) fracture(x, y, angle + 1.1, 10 + random() * 44, true);
    }
  }
  for (let i = 0; i < 11; i++)
    fracture(random() * n, random() * n, random() * 6.28, 50 + random() * 140, false);
  // Worn binder follows the stones. Feather the edge over about 15 cm.
  // A perfectly straight edge in this channel used to repeat as a dark
  // rectangular sticker every 12 metres, including through junctions.
  for (let i = 0; i < 8; i++) {
    const x = Math.floor(random() * n),
      y = Math.floor(random() * n),
      length = 17 + random() * 31,
      width = 9 + random() * 14,
      angle = random() * Math.PI,
      c = Math.cos(angle),
      s = Math.sin(angle);
    for (let j = -60; j <= 60; j++)
      for (let k = -60; k <= 60; k++) {
        const idx = at(x + k, y + j);
        const u = (k * c - j * s) / length,
          v = (k * s + j * c) / width;
        const rim = u * u + v * v + field[idx / 4] * 0.68 + pixels[idx] / 1150;
        const amount = Math.min(1, Math.max(0, (1.05 - rim) * 1.3));
        pixels[idx + 3] = Math.max(pixels[idx + 3], 218 * amount * amount * (3 - 2 * amount));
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
  vec3 base = vec3(.061,.065,.072)*(1.+.42*binder+.58*fleck);
  return base*(1.-.20*polish-(.125*repair+.50*wear.b)*detail)*(1.-.34*wet);
}
float lanePolish(float transverse, vec4 wear) {
  float binder=wear.g-.5;
  float wheel=abs(transverse+.11*binder-.78);
  return clamp((1.-smoothstep(.065,.53,wheel))*(.86+.57*binder)*(1.-.52*wear.a),0.,1.);
}
float asphaltRoughness(float wet, float polish, float binder) {
  // Keep broad dry highlights at a high sun angle. Wet asphalt
  // retains the tighter reflection and wheel-track contrast.
  float dry = .633 + .129*(binder-.5) - .108*polish;
  return clamp(mix(max(.30,dry),.255-.09*polish,wet),.16,.78);
}`;
