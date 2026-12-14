import * as THREE from "three";

/**
 * Refine rectangular faces of authored carriageways for terrain sampling.
 * Do this once per recipe at the GPU boundary, never per placement. Vertices
 * interpolate authored UVs, flat normals, winding and material ids, including
 * mirrored kerbs. Preserve non-quad recipes verbatim.
 */
export function roadGrid(g: THREE.BufferGeometry, lod: number): THREE.BufferGeometry {
  if (lod === 2 || g.userData.roadGrid) return g;
  const idx = g.index?.array;
  if (!idx || idx.length % 6 || idx.length > 3600) return g;
  const src = g.attributes.position.array,
    normal = g.attributes.normal.array,
    uv = g.attributes.uv.array,
    style = g.attributes.aStyle.array;
  const vertices: number[] = [],
    normals: number[] = [],
    uvs: number[] = [],
    styles: number[] = [],
    indices: number[] = [];
  const steps = (a: number, b: number) => {
    // Bottom faces are below the DEM. Preserve their winding and avoid
    // tessellating hidden area. Share top and side edge step counts.
    if (normal[3 * a + 1] < -0.5) return 1;
    const m = Math.hypot(src[3 * b] - src[3 * a], src[3 * b + 2] - src[3 * a + 2]);
    return Math.min(14, Math.max(1, Math.ceil(m / (lod === 0 ? 2.6 : 5.2))));
  };
  for (let i = 0; i < idx.length; i += 6) {
    let p = -1,
      q = -1;
    for (let j = 0; j < 3; j++) {
      const f = idx[i + j],
        s = idx[i + j + 3];
      if (f !== idx[i + 3] && f !== idx[i + 4] && f !== idx[i + 5]) p = j;
      if (s !== idx[i] && s !== idx[i + 1] && s !== idx[i + 2]) q = j;
    }
    if (p < 0 || q < 0) return g;
    const a = idx[i + ((p + 2) % 3)],
      b = idx[i + p],
      c = idx[i + ((p + 1) % 3)],
      d = idx[i + 3 + q];
    if (a !== idx[i + 3 + ((q + 1) % 3)] || c !== idx[i + 3 + ((q + 2) % 3)]) return g;
    if (style[a] !== style[b] || style[a] !== style[c] || style[a] !== style[d]) return g;
    const nx = steps(a, b),
      ny = steps(a, d);
    const offset = styles.length;
    for (let t = 0; t <= ny; t++)
      for (let s = 0; s <= nx; s++) {
        const u = s / nx,
          v = t / ny,
          wa = (1 - u) * (1 - v),
          wb = u * (1 - v),
          wc = u * v,
          wd = (1 - u) * v;
        for (let k = 0; k < 3; k++) {
          vertices.push(
            src[a * 3 + k] * wa + src[b * 3 + k] * wb + src[c * 3 + k] * wc + src[d * 3 + k] * wd,
          );
          normals.push(normal[a * 3 + k]);
        }
        for (let k = 0; k < 2; k++)
          uvs.push(uv[a * 2 + k] * wa + uv[b * 2 + k] * wb + uv[c * 2 + k] * wc + uv[d * 2 + k] * wd);
        styles.push(style[a]);
        if (s < nx && t < ny) {
          const j = offset + t * (nx + 1) + s;
          indices.push(j, j + 1, j + nx + 2, j, j + nx + 2, j + nx + 1);
        }
      }
  }
  g.setAttribute("position", new THREE.Float32BufferAttribute(vertices, 3));
  g.setAttribute("normal", new THREE.Float32BufferAttribute(normals, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
  g.setAttribute("aStyle", new THREE.Uint16BufferAttribute(styles, 1));
  g.setIndex(indices);
  g.userData.roadGrid = true;
  return g;
}

export const roadGradeGLSL = `
uniform highp sampler2D uGroundGrid;
uniform int uGroundStride;
varying vec4 vRoad;
float gradeAt(vec2 xz) {
  float scale=float(uGroundStride);
  vec2 p=clamp((xz + 4000.) / (8.*scale),vec2(0.),vec2(1000./scale));
  ivec2 i=min(ivec2(p),ivec2(1000/uGroundStride-1));
  vec2 f=p-vec2(i);
  i*=uGroundStride;
  float a=texelFetch(uGroundGrid,i,0).r;
  float b=texelFetch(uGroundGrid,i+ivec2(uGroundStride,0),0).r;
  float c=texelFetch(uGroundGrid,i+ivec2(0,uGroundStride),0).r;
  float d=texelFetch(uGroundGrid,i+ivec2(uGroundStride),0).r;
  if(f.x+f.y<=1.)return a+(b-a)*f.x+(c-a)*f.y;
  return d+(c-d)*(1.-f.x)+(b-d)*(1.-f.y);
}`;

export const gradeVertex = `
vRoad = vec4(0.);
#ifdef USE_BATCHING
  float useRoad = surface(2).a;
  if (useRoad > .5) {
    vec3 pivot = batchingMatrix[3].xyz;
    vec2 at = (batchingMatrix*vec4(position,1.)).xz;
    if (abs(pivot.y - gradeAt(pivot.xz)) < 1.25) {
      float centre=gradeAt(at);
      // Retain the vertical profile, including the top of the kerb.
      float bias=useRoad > 1.5 && position.y > .041 ? .016 : .003;
      transformed.y += (centre - pivot.y + bias) / max(.01,batchingMatrix[1].y);
    }
    vRoad = vec4(at, position.x, useRoad);
  }
#endif`;

export const roadColor = `
if((vRoad.w>.5 && vRoad.w<1.5) || vRoad.w>2.5) {
  // Temper the tile-to-tile colour jumps between fresh and worn asphalt.
  vec2 coord=vRoad.xy;
  float wheel=1.-smoothstep(.14,.53,abs(abs(vRoad.z)-.92));
  float base=dot(diffuseColor.rgb,vec3(.23,.65,.12));
  float grit=fract(52.982*fract(dot(floor(coord*35.),vec2(.06711056,.00583715))))-.5;
  float detail=1.-smoothstep(9.,56.,length(vViewPosition));
  vec3 tar=vec3(.059,.065,.071)*(1.+.17*grit*detail-.14*wheel);
  diffuseColor.rgb=mix(tar,diffuseColor.rgb,.27) + .012*clamp(base-.04,-.04,.16);
  if(vRoad.w>2.5) diffuseColor.rgb=tar*.79;
  diffuseColor.rgb*=1.-.27*uRoadWet;
}`;
