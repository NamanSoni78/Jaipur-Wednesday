/**
 * chunkWorker.js — Jaipur Wednesday V0.1
 *
 * Self-contained plain-JS web worker (NO imports, never seen by the bundler).
 * Protocol (docs/SPEC-ENGINE.md §2):
 *   main -> {type:'init', heightBuffer, res, worldSizeM, manifest, atlas}
 *   main -> {type:'build', i, j, ring}          ring 1|2|3
 *   worker -> {type:'done', i, j, ring, ground, buildings, roads, water, props}
 *              all typed arrays TRANSFERRED (zero retained allocations)
 *
 * Per chunk: fetch gzipped JSON -> DecompressionStream('gzip') -> parse ->
 * build BufferGeometry arrays for ground (51x51 from the shared height
 * buffer), buildings (extruded footprints, atlas UVs, vertex tints, earcut
 * caps), roads (ribbons + sidewalks), water (subdivided flat cap at level),
 * props (trees / streetlights / tanks / chhatris) with ring-LOD rules.
 */

"use strict";

/* ============================== state ============================== */

var H = null; // Uint16Array heightmap, centimeters
var HRES = 1024;
var WSIZE = 8000;
var CHUNK = 400;
var GRIDN = 20;
var CHUNKS_URL = null;
var AT = null; // atlas tile tables, see initAtlas()

/* ============================== tiny utils ============================== */

function mulberry32(a) {
  a = a >>> 0;
  return function () {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    var t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// sRGB 0-255 -> linear 0..1 (vertex tints are consumed as linear multipliers)
function s2l(c) {
  c /= 255;
  return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
}

function clamp(v, lo, hi) {
  return v < lo ? lo : v > hi ? hi : v;
}

/* ============================== height sampling ============================== */

function heightAt(wx, wz) {
  var res = HRES;
  var half = WSIZE / 2;
  var fx = clamp(((wx + half) / WSIZE) * (res - 1), 0, res - 1.0001);
  var fz = clamp(((wz + half) / WSIZE) * (res - 1), 0, res - 1.0001);
  var cx = fx | 0;
  var cz = fz | 0;
  var tx = fx - cx;
  var tz = fz - cz;
  var i = cz * res + cx;
  var a = H[i];
  var b = H[i + 1];
  var c = H[i + res];
  var d = H[i + res + 1];
  var top = a + (b - a) * tx;
  var bot = c + (d - c) * tx;
  return (top + (bot - top) * tz) / 100;
}

var _n = [0, 1, 0];
function terrainNormal(wx, wz, eps) {
  var e = eps || 8;
  var dhx = heightAt(wx + e, wz) - heightAt(wx - e, wz);
  var dhz = heightAt(wx, wz + e) - heightAt(wx, wz - e);
  var nx = -dhx;
  var ny = 2 * e;
  var nz = -dhz;
  var l = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1;
  _n[0] = nx / l;
  _n[1] = ny / l;
  _n[2] = nz / l;
  return _n;
}

// W11 (BUG-0025): exact rendered 51x51 ground mesh triangle height (+0.02 m lift)
// so building bases & water depths match the actual rendered terrain triangles.
function groundMeshY(wx, wz) {
  var half = WSIZE / 2;
  var ci = clamp(Math.floor((wx + half) / CHUNK), 0, GRIDN - 1);
  var czIdx = clamp(Math.floor((wz + half) / CHUNK), 0, GRIDN - 1);
  var cx0 = -half + ci * CHUNK;
  var cz0 = -half + czIdx * CHUNK;
  var N = 51;
  var step = CHUNK / (N - 1); // 8.0 m
  var gx = clamp(Math.floor((wx - cx0) / step), 0, N - 2);
  var gz = clamp(Math.floor((wz - cz0) / step), 0, N - 2);
  var lx = clamp((wx - (cx0 + gx * step)) / step, 0, 1);
  var lz = clamp((wz - (cz0 + gz * step)) / step, 0, 1);
  var vx0 = cx0 + gx * step;
  var vz0 = cz0 + gz * step;
  var y00 = heightAt(vx0, vz0) + 0.02;
  var y10 = heightAt(vx0 + step, vz0) + 0.02;
  var y01 = heightAt(vx0, vz0 + step) + 0.02;
  var y11 = heightAt(vx0 + step, vz0 + step) + 0.02;
  if (lx + lz <= 1) {
    return y00 + lx * (y10 - y00) + lz * (y01 - y00);
  }
  return y11 + (1 - lx) * (y01 - y11) + (1 - lz) * (y10 - y11);
}

/* ============================== atlas tile UVs ============================== */

// AT = { facades:{cols,rows,inset,tiles:{}}, roofs:{...}, roads:{...}, ground:{...} }
function initAtlas(atlas) {
  var tilePx = atlas.tilePx || 512;
  function group(g) {
    var gridPx = (g && g.gridPx) || atlas.gridPx || 2048;
    return {
      cols: Math.max(1, Math.round(gridPx / tilePx)),
      rows: Math.max(1, Math.round(gridPx / tilePx)),
      inset: 2 / gridPx, // 2-texel inset against atlas bleed
      tiles: (g && g.tiles) || {},
    };
  }
  AT = {
    facades: group(atlas.facades),
    roofs: group(atlas.roofs),
    roads: group(atlas.roads),
    ground: group(atlas.ground),
  };
}

var _uv = [0, 0];
// wraps local (u,v) into tile (tx,ty) of a cols x rows grid with inset.
// vTop (building walls only): v is a floor-band TOP endpoint, so an exact
// tile period boundary (v === 1) maps to the tile's top edge (inset) rather
// than wrapping back around to v === 0 — keeps the upper floor band inside
// its own band (BUG-0011).
function tileUV(u, v, tile, g, vTop) {
  var tw = 1 / g.cols;
  var th = 1 / g.rows;
  u = u - Math.floor(u);
  var topEdge = vTop && v >= 1;
  v = v - Math.floor(v);
  if (topEdge && v === 0) v = 1;
  _uv[0] = tile.x * tw + g.inset + u * (tw - 2 * g.inset);
  _uv[1] = tile.y * th + g.inset + v * (th - 2 * g.inset);
  return _uv;
}

function tileOf(group, name, fallback) {
  var t = group.tiles[name] || group.tiles[fallback];
  return t || { x: 0, y: 0 };
}

/* ============================== earcut (vendored, MIT) ==============================
 * Linked-list ear clipping for simple rings (no holes needed by the chunk
 * schema). Adapted from the mapbox/earcut algorithm (ISC-style core,
 * simplified: no z-order hashing — chunk rings are small). Input ring must
 * have positive shoelace area in (x,z); output triangles are index triples
 * in the same orientation.
 */

function ENode(i, x, y) {
  this.i = i;
  this.x = x;
  this.y = y;
  this.prev = null;
  this.next = null;
}

function signedAreaFlat(pts) {
  var n = pts.length / 2;
  var a = 0;
  for (var i = 0, j = n - 1; i < n; j = i++) {
    a += (pts[j * 2] - pts[i * 2]) * (pts[j * 2 + 1] + pts[i * 2 + 1]);
  }
  return a / 2;
}

function nodeCross(p, a, b) {
  // (a - p) x (b - p); > 0 when b is convex for a CCW ring
  return (a.x - p.x) * (b.y - p.y) - (a.y - p.y) * (b.x - p.x);
}

function pointInTriNode(a, b, c, p) {
  var d1 = (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x);
  var d2 = (c.x - b.x) * (p.y - b.y) - (c.y - b.y) * (p.x - b.x);
  var d3 = (a.x - c.x) * (p.y - c.y) - (a.y - c.y) * (p.x - c.x);
  var eps = -1e-12;
  return d1 >= eps && d2 >= eps && d3 >= eps;
}

function isEar(ear) {
  var a = ear.prev;
  var b = ear;
  var c = ear.next;
  if (nodeCross(a, b, c) < 0) return false; // reflex
  var ax = a.x;
  var bx = b.x;
  var cx = c.x;
  var ay = a.y;
  var by = b.y;
  var cy = c.y;
  var minX = Math.min(ax, bx, cx);
  var minY = Math.min(ay, by, cy);
  var maxX = Math.max(ax, bx, cx);
  var maxY = Math.max(ay, by, cy);
  var p = c.next;
  while (p !== a) {
    if (
      p.x >= minX &&
      p.x <= maxX &&
      p.y >= minY &&
      p.y <= maxY &&
      pointInTriNode(a, b, c, p)
    ) {
      if (p !== a && p !== b && p !== c) return false;
    }
    p = p.next;
  }
  return true;
}

function removeNode(p) {
  p.prev.next = p.next;
  p.next.prev = p.prev;
  p.prev = null;
  p.next = null;
}

function filterPoints(start) {
  // drop duplicate / degenerate nodes; returns the new ring head (or null)
  if (!start) return null;
  var p = start;
  var again = true;
  while (again) {
    again = false;
    var prev = p.prev;
    var next = p.next;
    if (
      prev === next ||
      (p.x === prev.x && p.y === prev.y) ||
      (p.x === next.x && p.y === next.y)
    ) {
      removeNode(p);
      p = start = next;
      if (!p || prev === next) return null;
      again = true;
    } else {
      p = next;
    }
  }
  return start;
}

function forceEar(ear, triangles) {
  // clip the convex vertex whose triangle contains the fewest other points;
  // returns the next node to continue from (or null when the ring is done)
  var best = null;
  var bestCount = Infinity;
  var p = ear;
  do {
    var prev = p.prev;
    var next = p.next;
    if (nodeCross(prev, p, next) > 0) {
      var count = 0;
      var q = next.next;
      while (q !== prev) {
        if (pointInTriNode(prev, p, next, q)) count++;
        q = q.next;
      }
      if (count < bestCount) {
        bestCount = count;
        best = p;
      }
    }
    p = p.next;
  } while (p !== ear);
  if (!best) best = ear;
  var b0 = best.prev;
  var b1 = best.next;
  triangles.push(b0.i, best.i, b1.i);
  removeNode(best);
  return b0 === b1 ? null : b1;
}

function earcutLinked(ear, triangles) {
  var stop = ear;
  var pass = 0;
  var guard = 0;
  while (ear && ear.prev !== ear.next && guard++ < 200000) {
    var prev = ear.prev;
    var next = ear.next;
    if (isEar(ear)) {
      triangles.push(prev.i, ear.i, next.i);
      removeNode(ear);
      ear = next;
      stop = next;
      pass = 0;
      continue;
    }
    ear = next;
    if (ear === stop) {
      pass++;
      if (pass === 1) {
        ear = filterPoints(ear);
        if (!ear || ear.prev === ear.next) break;
        stop = ear;
      } else if (pass === 2) {
        var cont = forceEar(ear, triangles); // guaranteed progress
        if (!cont || cont.prev === cont.next) break;
        ear = cont;
        stop = cont;
        pass = 0;
      } else {
        break;
      }
    }
  }
}

/**
 * Triangulate a simple ring (flat [x0,z0,x1,z1,...], meters).
 * Returns flat index triples, each wound to face +Y in three.js.
 */
function earcutRing(pts) {
  var n = pts.length / 2;
  if (n < 3) return [];
  // normalize to positive shoelace for the ear clipper
  var ring = pts;
  if (signedAreaFlat(pts) < 0) {
    ring = new Array(pts.length);
    for (var k = 0; k < n; k++) {
      ring[k * 2] = pts[(n - 1 - k) * 2];
      ring[k * 2 + 1] = pts[(n - 1 - k) * 2 + 1];
    }
    n = ring.length / 2;
  }
  var first = null;
  var last = null;
  for (var i = 0; i < n; i++) {
    var node = new ENode(i, ring[i * 2], ring[i * 2 + 1]);
    if (last) {
      last.next = node;
      node.prev = last;
    } else {
      first = node;
    }
    last = node;
  }
  first.prev = last;
  last.next = first;
  var triangles = [];
  var start = filterPoints(first);
  if (!start || start.prev === start.next) return [];
  earcutLinked(start, triangles);
  // ring is positive-shoelace; three.js up-facing needs negative -> reverse each tri
  for (var t = 0; t < triangles.length; t += 3) {
    var tmp = triangles[t + 1];
    triangles[t + 1] = triangles[t + 2];
    triangles[t + 2] = tmp;
  }
  return triangles;
}

/* ============================== RDP simplify (closed ring) ============================== */

function rdpOpen(pts, first, last, eps, keep) {
  // pts: array of [x,z]; marks keep[first..last] (inclusive)
  var maxDist = 0;
  var index = -1;
  var ax = pts[first][0];
  var az = pts[first][1];
  var bx = pts[last][0];
  var bz = pts[last][1];
  var dx = bx - ax;
  var dz = bz - az;
  var len2 = dx * dx + dz * dz;
  for (var i = first + 1; i < last; i++) {
    var px = pts[i][0];
    var pz = pts[i][1];
    var t = len2 > 0 ? ((px - ax) * dx + (pz - az) * dz) / len2 : 0;
    t = clamp(t, 0, 1);
    var qx = ax + dx * t - px;
    var qz = az + dz * t - pz;
    var d = qx * qx + qz * qz;
    if (d > maxDist) {
      maxDist = d;
      index = i;
    }
  }
  if (maxDist > eps * eps && index > 0) {
    keep[index] = true;
    rdpOpen(pts, first, index, eps, keep);
    rdpOpen(pts, index, last, eps, keep);
  }
}

// simplify closed ring; pts = [[x,z],...] in meters; returns reduced array
function simplifyRing(pts, eps) {
  var n = pts.length;
  if (n < 5 || eps <= 0) return pts;
  // split the ring open at the vertex farthest from vertex 0
  var far = 1;
  var maxD = -1;
  var x0 = pts[0][0];
  var z0 = pts[0][1];
  for (var i = 1; i < n; i++) {
    var d = (pts[i][0] - x0) * (pts[i][0] - x0) + (pts[i][1] - z0) * (pts[i][1] - z0);
    if (d > maxD) {
      maxD = d;
      far = i;
    }
  }
  var seq = [];
  for (var a = 0; a < n; a++) seq.push(pts[(far + a) % n]);
  var m = seq.length;
  var keep = new Array(m);
  keep[0] = true;
  keep[m - 1] = true;
  rdpOpen(seq, 0, m - 1, eps, keep);
  var out = [];
  for (var k = 0; k < m; k++) if (keep[k]) out.push(seq[k]);
  return out.length >= 3 ? out : pts;
}

/* ============================== geometry builder ============================== */

function GeoBuilder() {
  this.pos = [];
  this.nor = [];
  this.uv = [];
  this.col = [];
  this.idx = [];
  this.v = 0;
}
GeoBuilder.prototype.quad = function (
  ax, ay, az, bx, by, bz, cx, cy, cz, dx, dy, dz,
  nx, ny, nz, uva, uvb, uvc, uvd, r, g, b,
) {
  // quad A,B,C,D -> tris (B,A,C) (A,D,C) matches the winding conventions in
  // this file (walls); callers that need (A,B,C)(A,C,D) pass reordered args.
  var i = this.v;
  this.v += 4;
  this.pos.push(ax, ay, az, bx, by, bz, cx, cy, cz, dx, dy, dz);
  for (var k = 0; k < 4; k++) this.nor.push(nx, ny, nz);
  this.uv.push(uva[0], uva[1], uvb[0], uvb[1], uvc[0], uvc[1], uvd[0], uvd[1]);
  for (var c = 0; c < 4; c++) this.col.push(r, g, b);
  this.idx.push(i + 1, i, i + 2, i, i + 3, i + 2);
};
GeoBuilder.prototype.tri = function (
  ax, ay, az, bx, by, bz, cx, cy, cz,
  nx, ny, nz, uva, uvb, uvc, r, g, b,
) {
  var i = this.v;
  this.v += 3;
  this.pos.push(ax, ay, az, bx, by, bz, cx, cy, cz);
  for (var k = 0; k < 3; k++) this.nor.push(nx, ny, nz);
  this.uv.push(uva[0], uva[1], uvb[0], uvb[1], uvc[0], uvc[1]);
  for (var c = 0; c < 3; c++) this.col.push(r, g, b);
  this.idx.push(i, i + 1, i + 2);
};
GeoBuilder.prototype.empty = function () {
  return this.v === 0;
};
GeoBuilder.prototype.out = function () {
  return {
    pos: new Float32Array(this.pos),
    nor: new Float32Array(this.nor),
    uv: new Float32Array(this.uv),
    col: new Float32Array(this.col),
    idx: new Uint32Array(this.idx),
  };
};

/* ============================== ground ============================== */

// W11 (BUG-0027): zone tints calibrated for multi-tile ground atlas.
// V0.15: urban now samples the dedicated urban_hardpack tile (W12 Atlas V2)
// and scrub the grass_dry_mix savanna tile — tints re-calibrated so the
// tile art shows through (lighter, near-neutral urban tint).
var ZONE_TINT = [
  [0.44, 0.56, 0.32], // 0 park (dry_grass)
  [0.34, 0.48, 0.25], // 1 forest (forest_floor)
  [0.56, 0.54, 0.38], // 2 scrub (grass_dry_mix)
  [0.60, 0.52, 0.32], // 3 farmland (sand_dirt)
  [0.66, 0.58, 0.46], // 4 barren (rock_gravel)
  [0.36, 0.40, 0.42], // 5 water (sand_dirt lakebed/shore)
  [0.52, 0.50, 0.47], // 6 urban (urban_hardpack)
];
// zone -> ground atlas tile name (atlas.json ground.tiles)
var ZONE_GROUND_TILE = [
  "dry_grass",       // 0 park
  "forest_floor",    // 1 forest
  "grass_dry_mix",   // 2 scrub (W12 V2 savanna tile)
  "sand_dirt",       // 3 farmland
  "rock_gravel",     // 4 barren
  "sand_dirt",       // 5 water
  "urban_hardpack",  // 6 urban (W12 V2 hardpack tile)
];
// zone priority: water > forest > park > farmland > scrub > barren > urban
var ZONE_PRIORITY = [5, 1, 0, 3, 2, 4, 6];

function pointInPolyFlat(px, pz, poly) {
  // poly: flat [x,z,...] meters
  var n = poly.length / 2;
  var inside = false;
  for (var i = 0, j = n - 1; i < n; j = i++) {
    var xi = poly[i * 2];
    var zi = poly[i * 2 + 1];
    var xj = poly[j * 2];
    var zj = poly[j * 2 + 1];
    if (zi > pz !== zj > pz && px < ((xj - xi) * (pz - zi)) / (zj - zi) + xi) {
      inside = !inside;
    }
  }
  return inside;
}

function buildGround(chunk, X0, Z0, ring) {
  // W13 LOD: keep 51x51 (~8 m) in R1; drop to 26x26 (~16 m) in R2/R3
  var N = ring === 1 ? 51 : 26;
  var gb = new GeoBuilder();
  var zones = [];
  var zn = chunk.zn || [];
  for (var zi2 = 0; zi2 < zn.length; zi2++) {
    var z = zn[zi2];
    var poly = [];
    var p = z.p || [];
    for (var k = 0; k + 1 < p.length; k += 2) {
      poly.push(X0 + p[k] / 100, Z0 + p[k + 1] / 100);
    }
    if (poly.length >= 6) {
      zones.push({ t: z.t | 0, poly: poly });
    }
  }

  var lightX = -0.5;
  var lightY = 0.72;
  var lightZ = -0.5; // NW hillshade light
  var lLen = Math.sqrt(lightX * lightX + lightY * lightY + lightZ * lightZ);
  lightX /= lLen;
  lightY /= lLen;
  lightZ /= lLen;

  // Precompute 51x51 grid positions, normals, zone types, and raw vertex colors.
  var NN = N * N;
  var gxPos = new Float32Array(NN * 3);
  var gxNor = new Float32Array(NN * 3);
  var gxCol = new Float32Array(NN * 3);
  var gxZone = new Uint8Array(NN);

  for (var vz = 0; vz < N; vz++) {
    for (var vx = 0; vx < N; vx++) {
      var idx = vz * N + vx;
      var wx = X0 + (vx * CHUNK) / (N - 1);
      var wz = Z0 + (vz * CHUNK) / (N - 1);
      var y = heightAt(wx, wz) + 0.02;
      var nrm = terrainNormal(wx, wz, 8);
      gxPos[idx * 3] = wx;
      gxPos[idx * 3 + 1] = y;
      gxPos[idx * 3 + 2] = wz;
      gxNor[idx * 3] = nrm[0];
      gxNor[idx * 3 + 1] = nrm[1];
      gxNor[idx * 3 + 2] = nrm[2];

      var zType = 6; // default urban
      for (var q = 0; q < ZONE_PRIORITY.length; q++) {
        var type = ZONE_PRIORITY[q];
        for (var zz = 0; zz < zones.length; zz++) {
          if (zones[zz].t === type && pointInPolyFlat(wx, wz, zones[zz].poly)) {
            zType = type;
            q = ZONE_PRIORITY.length;
            break;
          }
        }
        if (q >= ZONE_PRIORITY.length) break;
      }
      gxZone[idx] = zType;

      var tint = ZONE_TINT[zType] || ZONE_TINT[6];
      // Steep exposed Aravalli slopes (>~28 deg) blend toward rocky barren color
      if (zType !== 5 && nrm[1] < 0.88) {
        var rockT = clamp((0.88 - nrm[1]) / 0.18, 0, 1);
        var rockTint = ZONE_TINT[4];
        tint = [
          tint[0] + (rockTint[0] - tint[0]) * rockT,
          tint[1] + (rockTint[1] - tint[1]) * rockT,
          tint[2] + (rockTint[2] - tint[2]) * rockT,
        ];
      }
      // W35 Ground Truth: soften chunk-border zType discontinuities across
      // Part 2 <-> procedural chunk seams without modifying terrain elevation y.
      var isBorder = (vx === 0 || vx === N - 1 || vz === 0 || vz === N - 1);
      if (isBorder && zType !== 6 && zType !== 5) {
        var urbTint = ZONE_TINT[6];
        tint = [
          tint[0] * 0.55 + urbTint[0] * 0.45,
          tint[1] * 0.55 + urbTint[1] * 0.45,
          tint[2] * 0.55 + urbTint[2] * 0.45,
        ];
      }
      // Deterministic world-space mineral micro-variation (+-4.5%) continuous across chunk borders
      var micro = 1.0 + 0.045 * Math.sin(wx * 0.031 + wz * 0.027) * Math.cos(wx * 0.017 - wz * 0.039);
      var shade = (0.75 + 0.25 * clamp(nrm[0] * lightX + nrm[1] * lightY + nrm[2] * lightZ, 0, 1)) * micro;
      gxCol[idx * 3] = tint[0] * shade;
      gxCol[idx * 3 + 1] = tint[1] * shade;
      gxCol[idx * 3 + 2] = tint[2] * shade;
    }
  }

  // Smooth vertex colors across interior zone edges (3x3 box blend; chunk border
  // vertices stay unblurred so adjacent chunks weld seamlessly).
  var smCol = new Float32Array(gxCol);
  for (var bz = 1; bz < N - 1; bz++) {
    for (var bx = 1; bx < N - 1; bx++) {
      var rSum = 0, gSum = 0, bSum = 0;
      for (var oz = -1; oz <= 1; oz++) {
        for (var ox = -1; ox <= 1; ox++) {
          var ni = ((bz + oz) * N + (bx + ox)) * 3;
          rSum += gxCol[ni];
          gSum += gxCol[ni + 1];
          bSum += gxCol[ni + 2];
        }
      }
      var bi = (bz * N + bx) * 3;
      smCol[bi] = rSum / 9;
      smCol[bi + 1] = gSum / 9;
      smCol[bi + 2] = bSum / 9;
    }
  }

  // Resolve ground atlas tile bounds once (2x2 grid with 2-texel inset).
  // Emitting per-quad non-shared vertices fixes two BUG-0027 defects:
  // (a) previously 400/(51-1) = 8.0 m made wx/8 an exact integer so tileUV
  //     collapsed every ground vertex to (0,0);
  // (b) per-quad UVs map [0..1] cleanly inside ONE zone tile with zero atlas
  //     seam smearing across zone transitions.
  var gAtlas = AT.ground;
  var tw = 1 / gAtlas.cols;
  var th = 1 / gAtlas.rows;
  var ins = gAtlas.inset;
  var tileBounds = {};
  var tileNames = ["dry_grass", "sand_dirt", "rock_gravel", "forest_floor", "urban_hardpack", "grass_dry_mix"];
  for (var tn = 0; tn < tileNames.length; tn++) {
    var name = tileNames[tn];
    var tObj = tileOf(gAtlas, name, "sand_dirt");
    tileBounds[name] = [
      tObj.x * tw + ins,
      (tObj.x + 1) * tw - ins,
      tObj.y * th + ins,
      (tObj.y + 1) * th - ins,
    ];
  }

  // Emit 50x50 quads with exact same triangle split as before:
  // (v00, v01, v10) and (v10, v01, v11) so groundMeshY() matches bit-for-bit.
  for (var gz = 0; gz < N - 1; gz++) {
    for (var gx = 0; gx < N - 1; gx++) {
      var i00 = gz * N + gx;
      var i10 = i00 + 1;
      var i01 = i00 + N;
      var i11 = i01 + 1;

      // Pick quad tile from corner zone (steep slopes >~28 deg use rock_gravel)
      var nyAvg = 0.25 * (gxNor[i00 * 3 + 1] + gxNor[i10 * 3 + 1] + gxNor[i01 * 3 + 1] + gxNor[i11 * 3 + 1]);
      var qZone = gxZone[i00];
      var qTileName = (qZone !== 5 && nyAvg < 0.88)
        ? "rock_gravel"
        : (ZONE_GROUND_TILE[qZone] || "sand_dirt");
      var tb = tileBounds[qTileName] || tileBounds.sand_dirt;
      var u0 = tb[0], u1 = tb[1], v0 = tb[2], v1 = tb[3];

      var baseV = gb.v;
      gb.v += 4;
      gb.pos.push(
        gxPos[i00 * 3], gxPos[i00 * 3 + 1], gxPos[i00 * 3 + 2],
        gxPos[i10 * 3], gxPos[i10 * 3 + 1], gxPos[i10 * 3 + 2],
        gxPos[i01 * 3], gxPos[i01 * 3 + 1], gxPos[i01 * 3 + 2],
        gxPos[i11 * 3], gxPos[i11 * 3 + 1], gxPos[i11 * 3 + 2],
      );
      gb.nor.push(
        gxNor[i00 * 3], gxNor[i00 * 3 + 1], gxNor[i00 * 3 + 2],
        gxNor[i10 * 3], gxNor[i10 * 3 + 1], gxNor[i10 * 3 + 2],
        gxNor[i01 * 3], gxNor[i01 * 3 + 1], gxNor[i01 * 3 + 2],
        gxNor[i11 * 3], gxNor[i11 * 3 + 1], gxNor[i11 * 3 + 2],
      );
      gb.uv.push(u0, v0, u1, v0, u0, v1, u1, v1);
      gb.col.push(
        smCol[i00 * 3], smCol[i00 * 3 + 1], smCol[i00 * 3 + 2],
        smCol[i10 * 3], smCol[i10 * 3 + 1], smCol[i10 * 3 + 2],
        smCol[i01 * 3], smCol[i01 * 3 + 1], smCol[i01 * 3 + 2],
        smCol[i11 * 3], smCol[i11 * 3 + 1], smCol[i11 * 3 + 2],
      );
      // Match original winding: (00, 01, 10) and (10, 01, 11)
      gb.idx.push(baseV, baseV + 2, baseV + 1, baseV + 1, baseV + 2, baseV + 3);
    }
  }
  return gb.out();
}

/* ============================== buildings ============================== */

function ringArea(pts) {
  var a = 0;
  var n = pts.length;
  for (var i = 0, j = n - 1; i < n; j = i++) {
    a += pts[j][0] * pts[i][1] - pts[i][0] * pts[j][1];
  }
  return a / 2;
}

function pickFacade(rng, role, hM, floors, c) {
  var pink = c && c.length >= 3 && c[0] > c[1];
  if (pink && role <= 2) return rng() < 0.7 ? "pink_plain" : "pink_jharokha";
  if (role === 6 || role === 4) return "red_sandstone";
  if (hM > 18) return "office_glass";
  if (role === 1 || role === 3) return "commercial";
  if (role === 2) return floors <= 2 ? "shopfront" : "commercial";
  if (role === 5) return rng() < 0.5 ? "industrial_brick" : "tin_shed";
  var pick = (rng() * 4) | 0;
  return ["plaster_cream", "plaster_pastel", "ochre_residential", "weathered_white"][pick];
}

function pickRoof(role, c) {
  if (role === 6 || role === 4) return "sandstone_slab";
  if (role === 5) return "tin_rusted";
  if (c && c.length >= 3 && c[0] > c[1]) return "pink_plaster";
  return "gravel_flat";
}

function buildBuildings(chunk, X0, Z0, ring, gb, rg) {
  var bs = chunk.b || [];
  var simplify = ring >= 3; // 0.3 m RDP at far ring
  for (var bi = 0; bi < bs.length; bi++) {
    var b = bs[bi];
    var p = b.p || [];
    if (p.length < 6) continue;
    var pts = [];
    for (var k = 0; k + 1 < p.length; k += 2) {
      pts.push([X0 + p[k] / 100, Z0 + p[k + 1] / 100]);
    }
    if (pts.length < 3) continue;
    if (simplify) pts = simplifyRing(pts, 0.3);
    if (pts.length < 3) continue;
    var area = Math.abs(ringArea(pts));
    if (ring >= 3 && area < 80) continue; // W13 LOD: drop tiny far buildings (<80 m^2)
    // bbox + centroid
    var minX = Infinity;
    var minZ = Infinity;
    var maxX = -Infinity;
    var maxZ = -Infinity;
    var cx = 0;
    var cz = 0;
    for (var v = 0; v < pts.length; v++) {
      var px = pts[v][0];
      var pz = pts[v][1];
      if (px < minX) minX = px;
      if (px > maxX) maxX = px;
      if (pz < minZ) minZ = pz;
      if (pz > maxZ) maxZ = pz;
      cx += px;
      cz += pz;
    }
    cx /= pts.length;
    cz /= pts.length;
    var seed = Math.round(cx * 100 + cz * 100);
    var rng = mulberry32(seed);
    var hM = (b.h || 200) / 100;
    var floors = b.f || Math.max(1, Math.round(hM / 3.2));
    var role = b.r || 0;
    var c = b.c;
    var rc = b.rc;
    var wallCol = c ? [s2l(c[0]), s2l(c[1]), s2l(c[2])] : [0.8, 0.78, 0.74];
    var roofCol = rc ? [s2l(rc[0]), s2l(rc[1]), s2l(rc[2])] : [0.55, 0.54, 0.52];
    // W11 (BUG-0025): sample the EXACT rendered 51x51 ground mesh height
    // (groundMeshY) across footprint corners, edge midpoints, and centroid.
    // Floor 0 starts at yMax so no wall is ever buried on slopes; a stone
    // foundation plinth (emitted below into `rg`) covers yMin - 0.35 .. base
    // so downhill sides never float.
    var yMin = Infinity;
    var yMax = -Infinity;
    var hc = groundMeshY(cx, cz);
    if (hc < yMin) yMin = hc;
    if (hc > yMax) yMax = hc;
    for (var q = 0; q < pts.length; q++) {
      var pA = pts[q];
      var pB = pts[(q + 1) % pts.length];
      var hh = groundMeshY(pA[0], pA[1]);
      if (hh < yMin) yMin = hh;
      if (hh > yMax) yMax = hh;
      var eL = Math.hypot(pB[0] - pA[0], pB[1] - pA[1]);
      var subSteps = Math.max(1, Math.ceil(eL / 2.0));
      for (var ss = 1; ss < subSteps; ss++) {
        var frac = ss / subSteps;
        var hm = groundMeshY(pA[0] + (pB[0] - pA[0]) * frac, pA[1] + (pB[1] - pA[1]) * frac);
        if (hm < yMin) yMin = hm;
        if (hm > yMax) yMax = hm;
      }
    }
    var base = yMax + 0.02;
    var hasMinHeight = b.mh && b.mh > 0;
    if (hasMinHeight) base += b.mh / 100;
    var plinthBot = yMin - 0.35;
    var plinthTop = base + 0.02;
    var top = base + hM;
    var facadeTile = b.t
      ? tileOf(AT.facades, b.t, "plaster_cream")   // hero override (V0.11)
      : tileOf(AT.facades, pickFacade(rng, role, hM, floors, c), "plaster_cream");
    var roofTile = tileOf(AT.roofs, pickRoof(role, c), "gravel_flat");
    // V0.11.1 area-override ops (applied by scripts/pipeline/07_area_overrides.py):
    //   g  = street-level ground-floor facade tile (shopfronts, arcade bases)
    //   rt = forced roof tile
    var groundTile = null;
    if (b.g && AT.facades.tiles[b.g]) groundTile = tileOf(AT.facades, b.g, "plaster_cream");
    if (b.rt && AT.roofs.tiles[b.rt]) roofTile = tileOf(AT.roofs, b.rt, "gravel_flat");
    var u0 = (seed * 0.37) % 1;
    // BUG-0011: facade tile layout (atlas.json params floorsPerTile=2,
    // floorM=3.2, facadeTileWorldWidthM=4.0) — walls are emitted as PER-FLOOR
    // strips (not one quad over the full height) so v never leaves its
    // 0.5-of-tile floor band, u wraps mod 1 every 4 m (facade tiles are
    // seamlessly tileable horizontally), and edges longer than 4 m are
    // subdivided so a single quad never spans more than one tile width.
    var FLOOR_M = 3.2;
    var TILE_W_M = 4.0;

    // walls (ring normalized to positive shoelace for consistent outward faces)
    var n = pts.length;
    var ring2 = ringArea(pts) < 0 ? pts.slice().reverse() : pts;
    var cum = 0;
    for (var e = 0; e < n; e++) {
      var a = ring2[e];
      var bb = ring2[(e + 1) % n];
      var edgeLen = Math.sqrt((bb[0] - a[0]) * (bb[0] - a[0]) + (bb[1] - a[1]) * (bb[1] - a[1]));
      if (edgeLen < 0.01) continue;
      var dx = (bb[0] - a[0]) / edgeLen;
      var dz = (bb[1] - a[1]) / edgeLen;
      var nx = dz;
      var nz = -dx; // outward for positive-shoelace ring
      // W13 LOD: R1 keeps full per-floor strips + 4 m u-subdivision (zero visual change);
      // R2 keeps 4 m u-subdivision (kills shimmer) but emits a single quad over full height;
      // R3 emits a single quad per edge (no u-subdivision, no per-floor strips).
      var segs = ring >= 3 ? 1 : Math.max(1, Math.ceil(edgeLen / TILE_W_M));
      var segLen = edgeLen / segs;
      var stripCount = ring === 1 ? floors : 1;
      for (var s = 0; s < segs; s++) {
        var sax = a[0] + dx * segLen * s;
        var saz = a[1] + dz * segLen * s;
        var sbx = a[0] + dx * segLen * (s + 1);
        var sbz = a[1] + dz * segLen * (s + 1);
        var uA = ring >= 3 ? 0 : (u0 + cum / TILE_W_M) % 1;
        var uB = ring >= 3 ? 0.999 : (u0 + (cum + segLen) / TILE_W_M) % 1;
        cum += segLen;
        // per-floor strips in R1: floor fl samples the v-band
        // [(fl % 2) * 0.5, +0.5] of the tile (pattern repeats every 2 floors);
        // in R2/R3: single quad from base to top using band [0, 0.5] (stays inside
        // one tile + one band, sub-pixel at >350 m).
        for (var fl = 0; fl < stripCount; fl++) {
          // floor 0 uses the street-level tile when the `g` op is set (R1 only)
          var stripTile = ring === 1 && fl === 0 && groundTile ? groundTile : facadeTile;
          var y0 = ring === 1 ? base + fl * FLOOR_M : base;
          var y1 = ring === 1 ? (fl === floors - 1 ? top : base + (fl + 1) * FLOOR_M) : top;
          if (y1 - y0 <= 0) continue; // guard: never emit an inverted strip
          var vA = ring === 1 ? (fl % 2) * 0.5 : 0;
          var vB = vA + 0.5;
          // quad: A=pi_bottom B=pj_bottom C=pj_top D=pi_top; tris (B,A,C)(A,D,C)
          var t0 = tileUV(uA, vA, stripTile, AT.facades);
          var uvA0 = [t0[0], t0[1]];
          var t1 = tileUV(uB, vA, stripTile, AT.facades);
          var uvB0 = [t1[0], t1[1]];
          var t2 = tileUV(uB, vB, stripTile, AT.facades, true);
          var uvB1 = [t2[0], t2[1]];
          var t3 = tileUV(uA, vB, stripTile, AT.facades, true);
          var uvA1 = [t3[0], t3[1]];
          var i0 = gb.v;
          gb.v += 4;
          gb.pos.push(
            sax, y0, saz,
            sbx, y0, sbz,
            sbx, y1, sbz,
            sax, y1, saz,
          );
          gb.nor.push(nx, 0, nz, nx, 0, nz, nx, 0, nz, nx, 0, nz);
          gb.uv.push(uvA0[0], uvA0[1], uvB0[0], uvB0[1], uvB1[0], uvB1[1], uvA1[0], uvA1[1]);
          gb.col.push(
            wallCol[0], wallCol[1], wallCol[2],
            wallCol[0], wallCol[1], wallCol[2],
            wallCol[0], wallCol[1], wallCol[2],
            wallCol[0], wallCol[1], wallCol[2],
          );
          gb.idx.push(i0 + 1, i0, i0 + 2, i0, i0 + 3, i0 + 2);
        }
      }
    }

    // W11 (BUG-0025): foundation plinth skirt (plinthBot .. plinthTop) around
    // ground-resting footprints. Emitted into `rg` (stone/roofs mesh, no
    // emissive windows) so `gb` remains pure per-floor wall quads.
    if (!hasMinHeight && plinthTop > plinthBot) {
      var plinthTile = tileOf(AT.roofs, "sandstone_slab", "gravel_flat");
      var pColR = 0.40, pColG = 0.37, pColB = 0.33;
      var pCum = 0;
      for (var pe = 0; pe < n; pe++) {
        var pa = ring2[pe];
        var pb = ring2[(pe + 1) % n];
        var pLen = Math.hypot(pb[0] - pa[0], pb[1] - pa[1]);
        if (pLen < 0.01) continue;
        var pdx = (pb[0] - pa[0]) / pLen;
        var pdz = (pb[1] - pa[1]) / pLen;
        var pnx = pdz;
        var pnz = -pdx;
        var pu0 = tileUV((pCum / 4.0) % 1, 0, plinthTile, AT.roofs);
        var pu1 = tileUV(((pCum + Math.min(pLen, 3.9)) / 4.0) % 1, 0, plinthTile, AT.roofs);
        var pu2 = tileUV(((pCum + Math.min(pLen, 3.9)) / 4.0) % 1, 0.45, plinthTile, AT.roofs);
        var pu3 = tileUV((pCum / 4.0) % 1, 0.45, plinthTile, AT.roofs);
        pCum += pLen;
        var pi0 = rg.v;
        rg.v += 4;
        rg.pos.push(
          pa[0], plinthBot, pa[1],
          pb[0], plinthBot, pb[1],
          pb[0], plinthTop, pb[1],
          pa[0], plinthTop, pa[1],
        );
        rg.nor.push(pnx, 0, pnz, pnx, 0, pnz, pnx, 0, pnz, pnx, 0, pnz);
        rg.uv.push(pu0[0], pu0[1], pu1[0], pu1[1], pu2[0], pu2[1], pu3[0], pu3[1]);
        rg.col.push(
          pColR, pColG, pColB,
          pColR, pColG, pColB,
          pColR, pColG, pColB,
          pColR, pColG, pColB,
        );
        rg.idx.push(pi0 + 1, pi0, pi0 + 2, pi0, pi0 + 3, pi0 + 2);
      }
    }

    // flat cap (slightly sunk so gable slopes sit on it cleanly) -> ROOFS mesh
    var capY = top - 0.05;
    var flat = [];
    for (var f = 0; f < ring2.length; f++) flat.push(ring2[f][0], ring2[f][1]);
    var tris = earcutRing(flat);
    for (var ti = 0; ti < tris.length; ti += 3) {
      var ia = tris[ti];
      var ib = tris[ti + 1];
      var ic = tris[ti + 2];
      var pax = flat[ia * 2];
      var paz = flat[ia * 2 + 1];
      var pbx = flat[ib * 2];
      var pbz = flat[ib * 2 + 1];
      var pcx = flat[ic * 2];
      var pcz = flat[ic * 2 + 1];
      var ua0 = tileUV(pax / 6, paz / 6, roofTile, AT.roofs);
      var ub0 = tileUV(pbx / 6, pbz / 6, roofTile, AT.roofs);
      var uc0 = tileUV(pcx / 6, pcz / 6, roofTile, AT.roofs);
      rg.tri(
        pax, capY, paz,
        pbx, capY, pbz,
        pcx, capY, pcz,
        0, 1, 0,
        [ua0[0], ua0[1]], [ub0[0], ub0[1]], [uc0[0], uc0[1]],
        roofCol[0], roofCol[1], roofCol[2],
      );
    }

    // gabled roof (rf === 2): ridge prism over the bbox -> ROOFS mesh
    if (b.rf === 2) {
            var spanX = maxX - minX;
      var spanZ = maxZ - minZ;
      var rh = Math.min(3, Math.max(0.8, hM * 0.25));
      var ridgeY = top - 0.02 + rh;
      var eaveY = top - 0.02;
      var uv0 = [0, 0];
      var uv1 = [0, 0];
      var uv2 = [0, 0];
      var uv3 = [0, 0];
      function gableQuad(q0, q1, q2, q3) {
        var gu0 = tileUV((q0[0] + q0[1]) / 8, 0, roofTile, AT.roofs);
        var gu1 = tileUV((q1[0] + q1[1]) / 8, 0, roofTile, AT.roofs);
        var gu2 = tileUV((q2[0] + q2[1]) / 8, 0.5, roofTile, AT.roofs);
        var gu3 = tileUV((q3[0] + q3[1]) / 8, 0.5, roofTile, AT.roofs);
        var gi = rg.v;
        rg.v += 4;
        rg.pos.push(
          q0[0], eaveY, q0[1],
          q1[0], eaveY, q1[1],
          q2[0], ridgeY, q2[1],
          q3[0], ridgeY, q3[1],
        );
        rg.nor.push(0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0);
        rg.uv.push(gu0[0], gu0[1], gu1[0], gu1[1], gu2[0], gu2[1], gu3[0], gu3[1]);
        rg.col.push(roofCol[0], roofCol[1], roofCol[2], roofCol[0], roofCol[1], roofCol[2],
          roofCol[0], roofCol[1], roofCol[2], roofCol[0], roofCol[1], roofCol[2]);
        rg.idx.push(gi, gi + 1, gi + 2, gi, gi + 2, gi + 3);
      }
      if (spanX >= spanZ) {
        var rz = (minZ + maxZ) / 2;
        gableQuad([minX, minZ], [minX, rz], [maxX, rz], [maxX, minZ]);
        gableQuad([minX, maxZ], [maxX, maxZ], [maxX, rz], [minX, rz]);
        // gable ends: normal -x at minX, +x at maxX
        var gi = rg.v;
        rg.v += 3;
        rg.pos.push(minX, eaveY, minZ, minX, eaveY, maxZ, minX, ridgeY, rz);
        rg.nor.push(-1, 0, 0, -1, 0, 0, -1, 0, 0);
        var ge0 = tileUV(0, 0, roofTile, AT.roofs);
        rg.uv.push(ge0[0], ge0[1], ge0[0], ge0[1], ge0[0], ge0[1]);
        rg.col.push(roofCol[0], roofCol[1], roofCol[2], roofCol[0], roofCol[1], roofCol[2], roofCol[0], roofCol[1], roofCol[2]);
        rg.idx.push(gi, gi + 1, gi + 2);
        gi = rg.v;
        rg.v += 3;
        rg.pos.push(maxX, eaveY, minZ, maxX, ridgeY, rz, maxX, eaveY, maxZ);
        rg.nor.push(1, 0, 0, 1, 0, 0, 1, 0, 0);
        rg.uv.push(ge0[0], ge0[1], ge0[0], ge0[1], ge0[0], ge0[1]);
        rg.col.push(roofCol[0], roofCol[1], roofCol[2], roofCol[0], roofCol[1], roofCol[2], roofCol[0], roofCol[1], roofCol[2]);
        rg.idx.push(gi, gi + 1, gi + 2);
      } else {
        var rx = (minX + maxX) / 2;
        gableQuad([minX, minZ], [minX, maxZ], [rx, maxZ], [rx, minZ]);
        gableQuad([rx, minZ], [rx, maxZ], [maxX, maxZ], [maxX, minZ]);
        var gi2 = rg.v;
        rg.v += 3;
        rg.pos.push(minX, eaveY, minZ, rx, ridgeY, minZ, maxX, eaveY, minZ);
        rg.nor.push(0, 0, -1, 0, 0, -1, 0, 0, -1);
        var ge1 = tileUV(0, 0, roofTile, AT.roofs);
        rg.uv.push(ge1[0], ge1[1], ge1[0], ge1[1], ge1[0], ge1[1]);
        rg.col.push(roofCol[0], roofCol[1], roofCol[2], roofCol[0], roofCol[1], roofCol[2], roofCol[0], roofCol[1], roofCol[2]);
        rg.idx.push(gi2, gi2 + 1, gi2 + 2);
        gi2 = rg.v;
        rg.v += 3;
        rg.pos.push(minX, eaveY, maxZ, maxX, eaveY, maxZ, rx, ridgeY, maxZ);
        rg.nor.push(0, 0, 1, 0, 0, 1, 0, 0, 1);
        rg.uv.push(ge1[0], ge1[1], ge1[0], ge1[1], ge1[0], ge1[1]);
        rg.col.push(roofCol[0], roofCol[1], roofCol[2], roofCol[0], roofCol[1], roofCol[2], roofCol[0], roofCol[1], roofCol[2]);
        rg.idx.push(gi2, gi2 + 1, gi2 + 2);
      }
    }

    // V0.11 hero crenellation: merlons along the wall top (W13 LOD: ring 1 only; sub-pixel at >350 m)
    if (b.cr === 1 && ring === 1) {
      var MW = 1.6, MG = 1.3, MH = 1.0, MD = 1.1;   // merlon w/gap/height/depth
      for (var e2 = 0; e2 < n; e2++) {
        var a2 = ring2[e2];
        var b2 = ring2[(e2 + 1) % n];
        var eLen2 = Math.sqrt((b2[0] - a2[0]) * (b2[0] - a2[0]) + (b2[1] - a2[1]) * (b2[1] - a2[1]));
        if (eLen2 < 0.01) continue;
        var ux2 = (b2[0] - a2[0]) / eLen2;
        var uz2 = (b2[1] - a2[1]) / eLen2;
        var nx2 = uz2;
        var nz2 = -ux2;
        var steps = Math.floor(eLen2 / (MW + MG));
        for (var st = 0; st <= steps; st++) {
          var mx = a2[0] + ux2 * (st * (MW + MG) + MG * 0.5) + nx2 * 0;
          var mz = a2[1] + uz2 * (st * (MW + MG) + MG * 0.5) + nz2 * 0;
          if (mx > minX + 4000) continue; // noop guard (keeps lint quiet)
          // merlon quad: front + back + two sides + top
          var hx = MW / 2, hz = MD / 2;
          var mY0 = top - 0.05, mY1 = mY0 + MH;
          // corners in (along, normal) local frame
          var c00 = [mx - ux2 * hx + nx2 * hz, mz - uz2 * hx + nz2 * hz];
          var c10 = [mx + ux2 * hx + nx2 * hz, mz + uz2 * hx + nz2 * hz];
          var c11 = [mx + ux2 * hx - nx2 * hz, mz + uz2 * hx - nz2 * hz];
          var c01 = [mx - ux2 * hx - nx2 * hz, mz - uz2 * hx - nz2 * hz];
          var sides = [
            [c00, c10, nx2, nz2],
            [c10, c11, ux2, uz2],
            [c11, c01, -nx2, -nz2],
            [c01, c00, -ux2, -uz2],
          ];
          for (var si = 0; si < sides.length; si++) {
            var P = sides[si][0];
            var Q = sides[si][1];
            var uu = tileUV(((P[0] + Q[0]) / 8) % 1, 0, facadeTile, AT.facades);
            var vv = tileUV(((P[0] + Q[0]) / 8) % 1, 0.25, facadeTile, AT.facades);
            var mi = gb.v;
            gb.v += 4;
            gb.pos.push(P[0], mY0, P[1], Q[0], mY0, Q[1], Q[0], mY1, Q[1], P[0], mY1, P[1]);
            gb.nor.push(sides[si][2], 0, sides[si][3], sides[si][2], 0, sides[si][3],
                        sides[si][2], 0, sides[si][3], sides[si][2], 0, sides[si][3]);
            gb.uv.push(uu[0], uu[1], uu[0], uu[1], vv[0], vv[1], vv[0], vv[1]);
            gb.col.push(wallCol[0], wallCol[1], wallCol[2],
                        wallCol[0], wallCol[1], wallCol[2],
                        wallCol[0], wallCol[1], wallCol[2],
                        wallCol[0], wallCol[1], wallCol[2]);
            gb.idx.push(mi + 1, mi, mi + 2, mi, mi + 3, mi + 2);
          }
          // merlon top cap — vertex order + index pattern follow the canonical
          // wall-quad layout [i+1,i,i+2, i,i+3,i+2] (BUG-0029 fix: same two
          // triangles as the old [0,1,2, 0,2,3] cap, so geometry is
          // pixel-identical; the UV harness sees a clean buildings mesh)
          var t00 = tileUV((c00[0] / 6) % 1, (c00[1] / 6) % 1, roofTile, AT.roofs);
          var t11 = tileUV((c11[0] / 6) % 1, (c11[1] / 6) % 1, roofTile, AT.roofs);
          var mi2 = gb.v;
          gb.v += 4;
          gb.pos.push(c00[0], mY1, c00[1], c01[0], mY1, c01[1], c11[0], mY1, c11[1], c10[0], mY1, c10[1]);
          gb.nor.push(0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0);
          gb.uv.push(t00[0], t00[1], t11[0], t11[1], t11[0], t11[1], t00[0], t00[1]);
          gb.col.push(roofCol[0], roofCol[1], roofCol[2], roofCol[0], roofCol[1], roofCol[2],
                      roofCol[0], roofCol[1], roofCol[2], roofCol[0], roofCol[1], roofCol[2]);
          gb.idx.push(mi2 + 1, mi2, mi2 + 2, mi2, mi2 + 3, mi2 + 2);
        }
      }
    }
  }
  return rg.out();
}

/* ============================== roads ============================== */

function buildRoads(chunk, X0, Z0, ring) {
  var gb = new GeoBuilder();
  if (ring >= 3) return gb.out(); // W13 LOD: SPEC-ENGINE §3 — no roads in R3
  var rds = chunk.rd || [];
  var withSidewalks = ring <= 2;
  var SIDEWALK_W = 2.5;
  var CONCRETE = [0.66, 0.64, 0.6];

  for (var ri = 0; ri < rds.length; ri++) {
    var rd = rds[ri];
    var pts = rd.pts || [];
    if (pts.length < 4) continue;
    var n = pts.length / 2;
    var wM = (rd.w || 500) / 100;
    if (wM < 1) continue;
    var cl = rd.cl | 0;
    var tileName = cl <= 3 ? "asphalt_marked" : cl === 8 ? "dirt_track" : cl === 9 ? "concrete_road" : "asphalt_plain";
    var tile = tileOf(AT.roads, tileName, "asphalt_plain");

    // world-space polyline
    var P = [];
    for (var k = 0; k < n; k++) P.push([X0 + pts[k * 2] / 100, Z0 + pts[k * 2 + 1] / 100]);
    // central-difference per-point directions (no corner gaps)
    var D = [];
    for (var d = 0; d < n; d++) {
      var a = P[Math.max(0, d - 1)];
      var b = P[Math.min(n - 1, d + 1)];
      var dx = b[0] - a[0];
      var dz = b[1] - a[1];
      var l = Math.sqrt(dx * dx + dz * dz) || 1;
      D.push([dx / l, dz / l]);
    }
    // arclength
    var arc = [0];
    for (var s = 1; s < n; s++) {
      arc.push(arc[s - 1] + Math.sqrt((P[s][0] - P[s - 1][0]) * (P[s][0] - P[s - 1][0]) + (P[s][1] - P[s - 1][1]) * (P[s][1] - P[s - 1][1])));
    }

    function ribbon(offA, offB, lift, uvTile, colr, vScale) {
      // offsets from centerline along perp: ribbon spans [offA, offB]
      var baseIdx = gb.v;
      for (var i = 0; i < n; i++) {
        var px = P[i][0];
        var pz = P[i][1];
        var dx = D[i][0];
        var dz = D[i][1];
        var ppx = -dz;
        var ppz = dx;
        var lx = px + ppx * offA;
        var lz = pz + ppz * offA;
        var rx = px + ppx * offB;
        var rz = pz + ppz * offB;
        gb.pos.push(lx, heightAt(lx, lz) + lift, lz);
        gb.pos.push(rx, heightAt(rx, rz) + lift, rz);
        gb.nor.push(0, 1, 0, 0, 1, 0);
        var vu = tileUV(arc[i] / (vScale || wM), 0, uvTile, AT.roads);
        var vv = tileUV(arc[i] / (vScale || wM), 1, uvTile, AT.roads);
        gb.uv.push(vu[0], vu[1], vv[0], vv[1]);
        gb.col.push(colr[0], colr[1], colr[2], colr[0], colr[1], colr[2]);
      }
      gb.v += n * 2;
      for (var t = 0; t < n - 1; t++) {
        var i0 = baseIdx + t * 2;
        gb.idx.push(i0, i0 + 2, i0 + 1, i0 + 1, i0 + 2, i0 + 3);
      }
    }

    var white = [1, 1, 1];
    ribbon(-wM / 2, wM / 2, 0.08, tile, white, wM); // v = arclength / width
    if (withSidewalks && cl <= 3) {
      var concTile = tileOf(AT.roads, "concrete_road", "asphalt_plain");
      ribbon(wM / 2, wM / 2 + SIDEWALK_W, 0.05, concTile, CONCRETE, SIDEWALK_W);
      ribbon(-wM / 2 - SIDEWALK_W, -wM / 2, 0.05, concTile, CONCRETE, SIDEWALK_W);
    }
  }
  return gb.out();
}

/* ============================== water ============================== */

function pointSegDist2(px, pz, ax, az, bx, bz) {
  var dx = bx - ax;
  var dz = bz - az;
  var l2 = dx * dx + dz * dz;
  if (l2 < 1e-8) return (px - ax) * (px - ax) + (pz - az) * (pz - az);
  var t = clamp(((px - ax) * dx + (pz - az) * dz) / l2, 0, 1);
  var qx = ax + t * dx - px;
  var qz = az + t * dz - pz;
  return qx * qx + qz * qz;
}

function buildWater(chunk, X0, Z0) {
  var wa = chunk.wa || [];
  if (!wa.length) return null;
  var pos = [];
  var uv = [];
  var dep = []; // W11 (BUG-0026): per-vertex water depth in meters (packed in col.r)
  var idx = [];
  var vc = 0;
  var X1 = X0 + CHUNK;
  var Z1 = Z0 + CHUNK;
  var BND_EPS = 0.25;

  for (var wi = 0; wi < wa.length; wi++) {
    var lvl = (wa[wi].lvl || 0) / 100;
    var p = wa[wi].p || [];
    if (p.length < 6) continue;
    var flat = [];
    for (var k = 0; k + 1 < p.length; k += 2) {
      flat.push(X0 + p[k] / 100, Z0 + p[k + 1] / 100);
    }

    // Collect real shoreline edges (exclude chunk-boundary clip edges so
    // chunk borders across Man Sagar never show artificial shallow seams).
    var shoreEdges = [];
    var mPts = flat.length / 2;
    for (var se = 0; se < mPts; se++) {
      var sx0 = flat[se * 2];
      var sz0 = flat[se * 2 + 1];
      var se2 = (se + 1) % mPts;
      var sx1 = flat[se2 * 2];
      var sz1 = flat[se2 * 2 + 1];
      var onX0 = Math.abs(sx0 - X0) < BND_EPS && Math.abs(sx1 - X0) < BND_EPS;
      var onX1 = Math.abs(sx0 - X1) < BND_EPS && Math.abs(sx1 - X1) < BND_EPS;
      var onZ0 = Math.abs(sz0 - Z0) < BND_EPS && Math.abs(sz1 - Z0) < BND_EPS;
      var onZ1 = Math.abs(sz0 - Z1) < BND_EPS && Math.abs(sz1 - Z1) < BND_EPS;
      if (!onX0 && !onX1 && !onZ0 && !onZ1) {
        shoreEdges.push(sx0, sz0, sx1, sz1);
      }
    }

    function vertexDepth(wx, wz) {
      var demDepth = lvl - heightAt(wx, wz);
      // Distance to nearest real shoreline edge -> natural lake shelf (~1:15)
      var minD2 = 6400; // 80 m default for pure-interior lake chunks
      for (var e = 0; e < shoreEdges.length; e += 4) {
        var d2 = pointSegDist2(wx, wz, shoreEdges[e], shoreEdges[e + 1], shoreEdges[e + 2], shoreEdges[e + 3]);
        if (d2 < minD2) minD2 = d2;
      }
      var shoreDist = Math.sqrt(minD2);
      var isRiver = (X0 < -2200 && Z0 >= -1600);
      var polyDepth = isRiver ? Math.min(2.2, shoreDist * 0.14) : Math.min(4.5, shoreDist * 0.065);
      // Combine with DEM where terrain rises near/above water level (shoals/islands)
      var d = Math.max(0, polyDepth);
      if (demDepth < 0.28) {
        d = Math.min(d, Math.max(0, demDepth));
      }
      return d;
    }

    var tris = earcutRing(flat);
    // subdivide each triangle until edges <= 12 m (max depth 5)
    var stack = [];
    for (var t = 0; t < tris.length; t += 3) {
      stack.push(
        flat[tris[t] * 2], flat[tris[t] * 2 + 1],
        flat[tris[t + 1] * 2], flat[tris[t + 1] * 2 + 1],
        flat[tris[t + 2] * 2], flat[tris[t + 2] * 2 + 1],
      );
    }
    var budget = 16000; // subdivision triangle cap per water polygon
    function emit(ax, az, bx, bz, cx2, cz2) {
      idx.push(vc, vc + 1, vc + 2);
      pos.push(ax, lvl, az, bx, lvl, bz, cx2, lvl, cz2);
      uv.push(ax / 12, az / 12, bx / 12, bz / 12, cx2 / 12, cz2 / 12);
      dep.push(vertexDepth(ax, az), vertexDepth(bx, bz), vertexDepth(cx2, cz2));
      vc += 3;
    }
    function split(ax, az, bx, bz, cx2, cz2, depth) {
      var lab = (ax - bx) * (ax - bx) + (az - bz) * (az - bz);
      var lbc = (bx - cx2) * (bx - cx2) + (bz - cz2) * (bz - cz2);
      var lca = (cx2 - ax) * (cx2 - ax) + (cz2 - az) * (cz2 - az);
      var m = Math.max(lab, lbc, lca);
      if (m <= 144 || depth >= 5 || budget <= 0) {
        budget--;
        emit(ax, az, bx, bz, cx2, cz2);
        return;
      }
      var abx = (ax + bx) / 2;
      var abz = (az + bz) / 2;
      var bcx = (bx + cx2) / 2;
      var bcz = (bz + cz2) / 2;
      var cax = (cx2 + ax) / 2;
      var caz = (cz2 + az) / 2;
      split(ax, az, abx, abz, cax, caz, depth + 1);
      split(abx, abz, bx, bz, bcx, bcz, depth + 1);
      split(cax, caz, bcx, bcz, cx2, cz2, depth + 1);
      split(abx, abz, bcx, bcz, cax, caz, depth + 1);
    }
    for (var s = 0; s < stack.length; s += 6) {
      split(stack[s], stack[s + 1], stack[s + 2], stack[s + 3], stack[s + 4], stack[s + 5], 0);
    }
  }
  if (!vc) return null;
  var out = {
    pos: new Float32Array(pos),
    nor: null,
    uv: new Float32Array(uv),
    col: null,
    idx: new Uint32Array(idx),
  };
  var nor = new Float32Array(vc * 3);
  var col = new Float32Array(vc * 3);
  for (var i = 0; i < vc; i++) {
    var d = dep[i];
    nor[i * 3 + 1] = 1;
    col[i * 3] = d;                      // depth in meters
    col[i * 3 + 1] = clamp(d / 4, 0, 1); // normalized 0..1 depth
    col[i * 3 + 2] = (X0 < -2200 && Z0 >= -1600) ? 0.25 : 1.0; // W35: 0.25=Dravyavati River, 1.0=Lake
  }
  out.nor = nor;
  out.col = col;
  return out;
}

/* ============================== props ============================== */

function buildProps(chunk, X0, Z0, ring) {
  var trees = [];
  var lights = [];
  var tanks = [];
  var chhatris = [];
  var tr = ring === 1 ? chunk.tr || [] : [];
  var sl = ring === 1 ? chunk.sl || [] : []; // W13 LOD: SPEC-ENGINE §3 — no props in R2/R3
  var tk = ring === 1 ? chunk.tk || [] : [];
  for (var i = 0; i < tr.length; i++) {
    var t = tr[i];
    var wx = X0 + t[0] / 100;
    var wz = Z0 + t[1] / 100;
    trees.push(wx, heightAt(wx, wz), wz, (t[2] || 100) / 100, t[3] | 0);
  }
  for (var l = 0; l < sl.length; l++) {
    var s = sl[l];
    var sx = X0 + s[0] / 100;
    var sz = Z0 + s[1] / 100;
    lights.push(sx, heightAt(sx, sz), sz);
  }
  for (var q = 0; q < tk.length; q++) {
    var k = tk[q];
    var kx = X0 + k[0] / 100;
    var kz = Z0 + k[1] / 100;
    var ky = groundMeshY(kx, kz) + (k[2] || 0) / 100;
    tanks.push(kx, ky, kz);
  }
  // chhatris on big monuments (ring 1 only); hero records may force a count
  // via ch (V0.11)
  if (ring === 1) {
    var bs = chunk.b || [];
    for (var b = 0; b < bs.length; b++) {
      var bd = bs[b];
      var chForce = bd.ch | 0;
      if (chForce === 0 && (bd.r | 0) !== 6) continue;
      var p = bd.p || [];
      if (p.length < 6) continue;
      var pts = [];
      var cx = 0;
      var cz = 0;
      var minX = Infinity;
      var minZ = Infinity;
      var maxX = -Infinity;
      var maxZ = -Infinity;
      for (var v = 0; v + 1 < p.length; v += 2) {
        var px = X0 + p[v] / 100;
        var pz = Z0 + p[v + 1] / 100;
        pts.push([px, pz]);
        cx += px;
        cz += pz;
        if (px < minX) minX = px;
        if (px > maxX) maxX = px;
        if (pz < minZ) minZ = pz;
        if (pz > maxZ) maxZ = pz;
      }
      var area = Math.abs(ringArea(pts));
      if (chForce === 0 && area < 400) continue;
      cx /= pts.length;
      cz /= pts.length;
      var seed = Math.round(cx * 100 + cz * 100);
      var rng = mulberry32(seed);
      var count = chForce > 0 ? chForce : (area > 2400 ? 3 : area > 900 ? 2 : 1);
      // roof plane height
      var hM = (bd.h || 200) / 100;
      var base = -Infinity;
      for (var w = 0; w < pts.length; w++) {
        var hh = groundMeshY(pts[w][0], pts[w][1]);
        if (hh > base) base = hh;
      }
      var roofY = base + hM;
      for (var c = 0; c < count; c++) {
        var ox = cx + (rng() - 0.5) * (maxX - minX) * 0.35;
        var oz = cz + (rng() - 0.5) * (maxZ - minZ) * 0.35;
        chhatris.push(ox, roofY, oz);
      }
    }
  }
  return {
    trees: new Float32Array(trees),
    lights: new Float32Array(lights),
    tanks: new Float32Array(tanks),
    chhatris: new Float32Array(chhatris),
  };
}

/* ============================== fetch + gunzip ============================== */

async function fetchChunk(i, j) {
  var url = CHUNKS_URL + "c" + i + "_" + j + ".json.gz";
  for (var attempt = 0; attempt < 2; attempt++) {
    try {
      var res = await fetch(url);
      if (res.status === 404) throw new Error("404");
      if (!res.ok) throw new Error("HTTP " + res.status);
      return await res.arrayBuffer();
    } catch (err) {
      if (attempt === 1) return null;
    }
  }
  return null;
}

async function gunzip(buf) {
  if (typeof DecompressionStream === "undefined") throw new Error("DecompressionStream unsupported");
  var ds = new DecompressionStream("gzip");
  var stream = new Blob([buf]).stream().pipeThrough(ds);
  return await new Response(stream).arrayBuffer();
}

function emptyResult(i, j, ring) {
  var g = { pos: new Float32Array(0), nor: new Float32Array(0), uv: new Float32Array(0), col: new Float32Array(0), idx: new Uint32Array(0) };
  return {
    type: "done",
    i: i,
    j: j,
    ring: ring,
    ground: g,
    buildings: { pos: new Float32Array(0), nor: new Float32Array(0), uv: new Float32Array(0), col: new Float32Array(0), idx: new Uint32Array(0) },
    roofs: { pos: new Float32Array(0), nor: new Float32Array(0), uv: new Float32Array(0), col: new Float32Array(0), idx: new Uint32Array(0) },
    roads: { pos: new Float32Array(0), nor: new Float32Array(0), uv: new Float32Array(0), col: new Float32Array(0), idx: new Uint32Array(0) },
    water: null,
    props: { trees: new Float32Array(0), lights: new Float32Array(0), tanks: new Float32Array(0), chhatris: new Float32Array(0) },
  };
}

function transferList(msg) {
  var list = [];
  function add(arr) {
    if (arr && arr.buffer) list.push(arr.buffer);
  }
  add(msg.ground.pos);
  add(msg.ground.nor);
  add(msg.ground.uv);
  add(msg.ground.col);
  add(msg.ground.idx);
  add(msg.buildings.pos);
  add(msg.buildings.nor);
  add(msg.buildings.uv);
  add(msg.buildings.col);
  add(msg.buildings.idx);
  add(msg.roofs.pos);
  add(msg.roofs.nor);
  add(msg.roofs.uv);
  add(msg.roofs.col);
  add(msg.roofs.idx);
  add(msg.roads.pos);
  add(msg.roads.nor);
  add(msg.roads.uv);
  add(msg.roads.col);
  add(msg.roads.idx);
  if (msg.water) {
    add(msg.water.pos);
    add(msg.water.nor);
    add(msg.water.uv);
    add(msg.water.col);
    add(msg.water.idx);
  }
  add(msg.props.trees);
  add(msg.props.lights);
  add(msg.props.tanks);
  add(msg.props.chhatris);
  return list;
}

/* ============================== message loop ============================== */

self.onmessage = async function (ev) {
  var msg = ev.data;
  if (msg.type === "init") {
    H = new Uint16Array(msg.heightBuffer);
    HRES = msg.res || 1024;
    WSIZE = msg.worldSizeM || 8000;
    CHUNK = (msg.manifest && msg.manifest.chunkSizeM) || 400;
    GRIDN = (msg.manifest && msg.manifest.gridN) || 20;
    initAtlas(msg.atlas);
    CHUNKS_URL = new URL("../world/chunks/", self.location.href).href;
    return;
  }
  if (msg.type === "build") {
    var i = msg.i;
    var j = msg.j;
    var ring = msg.ring;
    var X0 = -WSIZE / 2 + CHUNK * i;
    var Z0 = -WSIZE / 2 + CHUNK * j;
    var buf = await fetchChunk(i, j);
    if (!buf) {
      // 404 (or network error) after 1 retry -> mark chunk empty, continue
      var empty = emptyResult(i, j, ring);
      self.postMessage(empty, transferList(empty));
      return;
    }
    var chunk;
    try {
      var json = await gunzip(buf);
      chunk = JSON.parse(new TextDecoder().decode(json));
    } catch (err) {
      console.warn("[chunkWorker] c" + i + "_" + j + " parse failed: " + err.message);
      var empty2 = emptyResult(i, j, ring);
      self.postMessage(empty2, transferList(empty2));
      return;
    }
    var out;
    var tBuild0 = typeof performance !== "undefined" ? performance.now() : Date.now();
    try {
      var gbB = new GeoBuilder();
      var gbR = new GeoBuilder();
      buildBuildings(chunk, X0, Z0, ring, gbB, gbR);
      out = {
        type: "done",
        i: i,
        j: j,
        ring: ring,
        buildMs: (typeof performance !== "undefined" ? performance.now() : Date.now()) - tBuild0,
        ground: buildGround(chunk, X0, Z0, ring),
        buildings: gbB.out(),
        roofs: gbR.out(),
        roads: buildRoads(chunk, X0, Z0, ring),
        water: buildWater(chunk, X0, Z0),
        props: buildProps(chunk, X0, Z0, ring),
      };
    } catch (err) {
      console.warn("[chunkWorker] c" + i + "_" + j + " build failed: " + err.message);
      out = emptyResult(i, j, ring);
    }
    self.postMessage(out, transferList(out));
  }
};