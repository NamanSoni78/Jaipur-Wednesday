import test from "node:test";
import assert from "node:assert/strict";
import * as THREE from "three";
import { roadWear, asphaltGLSL } from "../../../../src/game/objects/roadWear.ts";

const N = 512;

function seamRatio(data, channel) {
  let xSeam = 0, xInt = 0, ySeam = 0, yInt = 0;
  for (let y = 0; y < N; y++) {
    xSeam += Math.abs(data[(y * N + (N - 1)) * 4 + channel] - data[(y * N) * 4 + channel]);
    for (let x = 0; x < N - 1; x++) {
      xInt += Math.abs(data[(y * N + x + 1) * 4 + channel] - data[(y * N + x) * 4 + channel]);
    }
  }
  for (let x = 0; x < N; x++) {
    ySeam += Math.abs(data[((N - 1) * N + x) * 4 + channel] - data[x * 4 + channel]);
    for (let y = 0; y < N - 1; y++) {
      yInt += Math.abs(data[((y + 1) * N + x) * 4 + channel] - data[(y * N + x) * 4 + channel]);
    }
  }
  const xSeamMae = xSeam / N;
  const xIntMae = xInt / (N * (N - 1));
  const ySeamMae = ySeam / N;
  const yIntMae = yInt / (N * (N - 1));
  return {
    xRatio: xSeamMae / Math.max(xIntMae, 1e-5),
    yRatio: ySeamMae / Math.max(yIntMae, 1e-5),
  };
}

function mipRetention(data, channel) {
  let cur = new Float32Array(N * N);
  for (let i = 0; i < N * N; i++) cur[i] = data[i * 4 + channel] / 255;
  const stdOf = (arr) => {
    let mean = 0;
    for (let i = 0; i < arr.length; i++) mean += arr[i];
    mean /= arr.length;
    let v = 0;
    for (let i = 0; i < arr.length; i++) v += (arr[i] - mean) * (arr[i] - mean);
    return Math.sqrt(v / arr.length);
  };
  const s0 = stdOf(cur);
  let size = N;
  for (let level = 0; level < 4; level++) {
    const nextSize = size >> 1;
    const next = new Float32Array(nextSize * nextSize);
    for (let y = 0; y < nextSize; y++) {
      for (let x = 0; x < nextSize; x++) {
        next[y * nextSize + x] =
          0.25 *
          (cur[(2 * y) * size + 2 * x] +
            cur[(2 * y) * size + 2 * x + 1] +
            cur[(2 * y + 1) * size + 2 * x] +
            cur[(2 * y + 1) * size + 2 * x + 1]);
      }
    }
    cur = next;
    size = nextSize;
  }
  return stdOf(cur) / Math.max(s0, 1e-6);
}

function maxQuarterRepeatCorr(data, channel) {
  const f = new Float32Array(N * N);
  let mean = 0;
  for (let i = 0; i < N * N; i++) {
    f[i] = data[i * 4 + channel];
    mean += f[i];
  }
  mean /= N * N;
  let denom = 0;
  for (let i = 0; i < N * N; i++) {
    f[i] -= mean;
    denom += f[i] * f[i];
  }
  let worst = 0;
  for (const shift of [64, 128, 192, 256]) {
    let sx = 0, sy = 0;
    for (let y = 0; y < N; y++) {
      const yShift = ((y + shift) & (N - 1)) * N;
      const row = y * N;
      for (let x = 0; x < N; x++) {
        const v = f[row + x];
        sx += v * f[row + ((x + shift) & (N - 1))];
        sy += v * f[yShift + x];
      }
    }
    worst = Math.max(worst, Math.abs(sx / denom), Math.abs(sy / denom));
  }
  return worst;
}

function evalRoughness(wet, polish, binder) {
  const mDry = asphaltGLSL.match(/float dry = ([\d.]+) \+ ([\d.]+)\*\(binder-\.5\) - ([\d.]+)\*polish;/);
  const mMix = asphaltGLSL.match(/clamp\(mix\(dry,([\d.]+)-([\d.]+)\*polish,wet\),([\d.]+),([\d.]+)\)/);
  assert.ok(mDry && mMix, "asphaltRoughness formula must remain parseable");
  const dry = Number(mDry[1]) + Number(mDry[2]) * (binder - 0.5) - Number(mDry[3]) * polish;
  const wetR = Number(mMix[1]) - Number(mMix[2]) * polish;
  const mixed = dry * (1 - wet) + wetR * wet;
  return Math.max(Number(mMix[3]), Math.min(Number(mMix[4]), mixed));
}

test("roadWear() preserves exact sampler, dimension, wrap and determinism contracts", () => {
  const a = roadWear();
  const b = roadWear();
  assert.equal(a.image.width, 512);
  assert.equal(a.image.height, 512);
  assert.equal(a.image.data.byteLength, 512 * 512 * 4);
  assert.equal(a.wrapS, THREE.RepeatWrapping);
  assert.equal(a.wrapT, THREE.RepeatWrapping);
  assert.equal(a.minFilter, THREE.LinearMipmapLinearFilter);
  assert.equal(a.magFilter, THREE.LinearFilter);
  assert.equal(a.generateMipmaps, true);
  assert.deepEqual(a.image.data, b.image.data);
  a.dispose();
  b.dispose();
});

test("seam wrap transects stay continuous across all four channels (fixes baseline 5.87x crack jump)", () => {
  const tex = roadWear();
  const d = tex.image.data;
  for (const ch of [0, 1, 2, 3]) {
    const r = seamRatio(d, ch);
    assert.ok(r.xRatio <= 1.25, `channel ${ch} X seam ratio too high: ${r.xRatio.toFixed(3)}`);
    assert.ok(r.yRatio <= 1.25, `channel ${ch} Y seam ratio too high: ${r.yRatio.toFixed(3)}`);
  }
  tex.dispose();
});

test("multi-scale aggregate in R retains mip variance and G avoids macro-tiling repeat", () => {
  const tex = roadWear();
  const retention = mipRetention(tex.image.data, 0);
  // Baseline white noise collapsed to 0.062 at mip 4.
  assert.ok(retention > 0.18, `expected mip4 R retention > 0.18, got ${retention.toFixed(4)}`);
  // Try B had 0.445 autocorrelation at 64px; refined Try C keeps all quarter-tile shifts < 0.20.
  const repeat = maxQuarterRepeatCorr(tex.image.data, 1);
  assert.ok(repeat < 0.20, `expected G quarter-tile repeat corr < 0.20, got ${repeat.toFixed(4)}`);
  tex.dispose();
});

test("asphaltGLSL keeps exact signatures, distance fade, zero fragment loops and bounded roughness", () => {
  assert.match(asphaltGLSL, /uniform sampler2D uRoadWear;/);
  assert.match(asphaltGLSL, /vec3 asphaltAt\(float wet, float polish, float detail, vec4 wear, float fleck\)/);
  assert.match(asphaltGLSL, /float asphaltRoughness\(float wet, float polish, float binder\)/);
  assert.match(asphaltGLSL, /mix\([^)]*detail\)\*fleck/);
  assert.doesNotMatch(asphaltGLSL, /\b(for|while)\s*\(/);

  // Dry untracked asphalt should read matte, not glossy plastic.
  const dryUntracked = evalRoughness(0, 0, 0.5);
  assert.ok(dryUntracked >= 0.76 && dryUntracked <= 0.88, `dry untracked=${dryUntracked}`);
  // Dry polished wheel track catches grazing sun/lamp sheen without turning wet.
  const dryRut = evalRoughness(0, 1, 0.5);
  assert.ok(dryRut >= 0.50 && dryRut <= 0.65, `dry rut=${dryRut}`);
  assert.ok(dryRut < dryUntracked - 0.18, "wheel polish must visibly lower dry roughness");
  // Wet control stays reflective and bounded.
  const wetRut = evalRoughness(1, 1, 0.5);
  assert.ok(wetRut >= 0.14 && wetRut <= 0.24, `wet rut=${wetRut}`);
  // Negative control: extreme inputs stay clamped inside [0.14, 0.94].
  assert.ok(evalRoughness(0, -1, 2) <= 0.94);
  assert.ok(evalRoughness(1, 3, -1) >= 0.14);
});
