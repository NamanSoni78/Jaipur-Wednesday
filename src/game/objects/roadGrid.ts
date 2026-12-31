import * as THREE from "three";
import type { Buckets, RenderRecipe } from "./packedCity";

// Five road kits carry two rectangular overlays and a separate cutout
// crack mesh. Their silhouettes and cracks restart on every repetition.
// The shared world-space aggregate replaces only those small flat decals.
// Test actual material slots and dimensions for both packing paths. Never
// remove the base, line paint, a median or an unrelated cutout.
export function retireTarDecals(recipe: RenderRecipe, base: number, buckets: Buckets) {
  if (!recipe.id.startsWith("roads.seg.") || !recipe.id.endsWith("_patched")) return;
  for (const key of ["opaque", "cutout"] as const) {
    const g = buckets[key];
    if (!g?.index || g.index.count % 6) continue;
    const { position, aStyle } = g.attributes;
    const indices = g.index.array;
    const keep: number[] = [];
    for (let i = 0; i < indices.length; i += 6) {
      const first = indices[i],
        style = aStyle.getX(first),
        tex = recipe.materials[style - base]?.tex;
      let decal = style > base && (tex === "roads/asphalt_fresh_a" || tex === "roads/crack_net_cutout");
      if (decal) {
        const x = position.getX(first), z = position.getZ(first), y = position.getY(first);
        for (let j = i; j < i + 6; j++) {
          const k = indices[j];
          if (aStyle.getX(k) !== style || Math.abs(position.getY(k) - y) > 0.0001 ||
              Math.abs(position.getX(k) - x) > 1.65 || Math.abs(position.getZ(k) - z) > 1.65) {
            decal = false;
            break;
          }
        }
      }
      if (!decal) for (let j = i; j < i + 6; j++) keep.push(indices[j]);
    }
    if (keep.length === indices.length) continue;
    if (keep.length) g.setIndex(keep);
    else if (key === "cutout") {
      g.dispose();
      delete buckets[key];
    }
  }
}

/**
 * Refine rectangular faces of authored carriageways for terrain sampling.
 * Do this once per recipe at the GPU boundary, never per placement. Vertices
 * interpolate authored UVs, flat normals, winding and material ids, including
 * mirrored kerbs. Preserve non-quad recipes verbatim.
 */
export function roadGrid(g: THREE.BufferGeometry, lod: number, splitLane = false): THREE.BufferGeometry {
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
    // Four bends use this shared 10 m recipe. Match the longitudinal
    // knots on kerb, line and deck without subdividing across the lane.
    if (splitLane && Math.abs(src[3*b+2]-src[3*a+2])>9.9) return lod===0 ? 8 : 4;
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
uniform highp sampler2D uInterior;
uniform vec2 uInteriorOrigin;
uniform float uInteriorSpan;
varying float vCrossing;
varying float vKerbMetres;
flat varying float vDeckEnd;
varying vec4 vRoad;
flat varying float vHalfWidth;
varying vec3 vPavedSlope;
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
}

// Same centred differences as the ground generator. Interpolate three
// normals from the same DEM triangle instead of one flat face normal.
// Fetch per visible top vertex using the existing terrain heights.
float dem(ivec2 p){
  return texelFetch(uGroundGrid,clamp(p,ivec2(0),ivec2(1000)),0).r;
}
vec2 gradeSlope(vec2 xz) {
  vec2 t=clamp((xz+4000.)*.125,vec2(0.),vec2(999.999));
  ivec2 i=ivec2(t);
  vec2 f=fract(t);
  int signStep=1;
  if(f.x+f.y>1.) { i+=ivec2(1); f=1.-f; signStep=-1; }
  ivec2 x=ivec2(signStep,0), y=ivec2(0,signStep);
  float a=dem(i), d=dem(i+x+y);
  vec2 s=vec2(dem(i-x)-dem(i+x),dem(i-y)-dem(i+y));
  vec2 u=vec2(a-dem(i+2*x),dem(i+x-y)-d);
  vec2 v=vec2(dem(i+y-x)-d,a-dem(i+2*y));
  return (s+f.x*(u-s)+f.y*(v-s))*(float(signStep)/16.);
}`;

export const gradeVertex = `
vCrossing=0.;
vKerbMetres=0.;
vDeckEnd=0.;
vPavedSlope=vec3(0.);
vRoad = vec4(0.);
vHalfWidth=surface(3).a;
#ifdef USE_BATCHING
  float useRoad = surface(2).a;
  if (useRoad > .5) {
    vec3 pivot = batchingMatrix[3].xyz;
    // Generated split-road connectors are the only sheared 7 m
    // carriageways. Ease their transverse displacement at both cuts,
    // including kerbs and paint. Keep authored orthogonal spans exact.
    vec2 across=batchingMatrix[0].xz;
    float shift=dot(across,batchingMatrix[2].xz);
    if(abs(vHalfWidth-3.5)<.001 && abs(shift)>.01){
      float t=clamp(position.z*.1+.5,0.,1.);
      transformed.x+=10.*shift*(smoothstep(0.,1.,t)-t);
    }
    vec2 at = (batchingMatrix*vec4(transformed,1.)).xz;
    if (abs(pivot.y - gradeAt(pivot.xz)) < 1.25) {
      float centre=gradeAt(at);
      if((useRoad<1.5||abs(useRoad-3.)<.5)&&normal.y> .85) {
        float range=distance(at,cameraPosition.xz);
        if(range<195.)vPavedSlope=vec3(gradeSlope(at),1.-smoothstep(142.,195.,range));
      }
      // A five-centimetre return on a short module used to catch a
      // different sky and sun at each butt joint, like a black slit.
      // Keep the solid skirt and the vertical normals on raised decks.
      if(useRoad<1.5 && abs(normal.z)>.99) vDeckEnd=1.;
      // Sample at the carriageway edge, including the outer side of a
      // mirrored kerb. Fade the relief out before the mask boundary.
      if (abs(position.x) >= vHalfWidth-.01 && vHalfWidth>0.) {
        vec2 edge=at-batchingMatrix[0].xz*(position.x-sign(position.x)*vHalfWidth);
        vec2 uv=(edge-uInteriorOrigin)/uInteriorSpan;
        float border=max(abs(uv.x-.5),abs(uv.y-.5));
        vCrossing=smoothstep(.085,.32,texture2D(uInterior,uv).r)*(1.-smoothstep(.38,.48,border));
        if(useRoad>4.5) transformed.y-=vCrossing*max(0.,position.y-surface(3).g-.026);
      }
      // Retain the vertical profile, including the top of the kerb.
      float bias=useRoad > 1.5 && position.y > .041 ? .009 : .003;
      // Bury the exposed slab skirt. Carry the paint and kerb down by
      // exactly the same distance. Decks above grade bypass this branch.
      bias -= surface(3).g * batchingMatrix[1].y;
      transformed.y += (centre - pivot.y + bias) / max(.01,batchingMatrix[1].y);
    }
    if(useRoad>4.5 || vHalfWidth>=3.45){
      // Use a common longitudinal origin across slabs, including scaled
      // and reversed instances. Symmetric joints are invariant to sign.
      vec2 axis=batchingMatrix[2].xz;
      vKerbMetres=dot(at,axis)/max(.001,length(axis));
    }
    float acrossScale=length(across);
    vHalfWidth*=acrossScale;
    vRoad = vec4(at, position.x*acrossScale, useRoad);
  }
#endif`;

export const roadColor = `
bool isAsphalt=vRoad.w>.5 && (vRoad.w<1.5 || abs(vRoad.w-3.)<.5);
float trackPolish=0.;
float roadVariation=.5;
vec2 aggregateSlope=vec2(0.);
if(vRoad.w>.5) {
  vec2 p=vRoad.xy;
  vec4 wear=texture2D(uRoadWear,p/12.);
  float fleck=wear.r-.5;
  roadVariation=wear.g;
  float binder=wear.g-.5;
  float detail=1.-smoothstep(14.,65.,length(vViewPosition));
  float gutter=vHalfWidth-abs(vRoad.z);
  float sand=1.-smoothstep(.02,.78,gutter+.46*binder+.11*fleck);
  if(isAsphalt) {
    // Axle paths follow each lane, with a shared alignment across slabs.
    // Both samples are anchored in world metres. Vary the glint with
    // aggregate size and let mipmaps extinguish it in distant views.
    vec4 aggregate=texture2D(uRoadWear,mat2(.8,.6,-.6,.8)*p/3.7);
    fleck=mix(fleck,aggregate.r-.5,.4);
    aggregateSlope=(vec2(wear.r,aggregate.r)-.5)*detail*(.068-.04*uRoadWet);
    roadVariation=clamp(wear.g+.24*fleck-.22*max(wear.a,wear.b)*detail,0.,1.);
    // 15 m divided slabs include a 1 m median. Measure from the
    // outer stripe to match the two 7 m roads on the other side.
    float width=abs(vHalfWidth-7.5)<.01 ? 7. : max(2.,vHalfWidth*2.);
    float pitch=width/max(1.,floor(width/3.35+.5));
    float lateral=mod(vHalfWidth-abs(vRoad.z),pitch)-pitch*.5;
    trackPolish=lanePolish(abs(lateral),wear);
    // Traffic burnishes the binder while loose fines collect at the
    // shoulder. Break up long highlights without another texture fetch.
    aggregateSlope*=1.-.45*trackPolish;
    roadVariation=clamp(roadVariation+.23*sand-.16*trackPolish,0.,1.);
    vec3 tar=asphaltAt(uRoadWet,trackPolish,detail,wear,fleck);
    tar=mix(tar,vec3(.28,.195,.123)*(.91+fleck),sand*.58*(1.-vCrossing));
    // A shallow dirty channel, with a worn stone lip along the edge.
    // Keep the shoulder treatment out of crossing interiors.
    float bed=gutter-.245-.046*binder;
    float drain=1.-smoothstep(.032,.16,abs(bed));
    float lip=1.-smoothstep(.012,.048,abs(bed-.155));
    tar*=1.+(.23*lip-.46*drain)*(1.-vCrossing)*detail;
    roadVariation+=.17*drain*(1.-vCrossing)*detail;
    tar*=mix(.62+.38*smoothstep(0.,.095,gutter),1.,vCrossing);
    // Channel grates every 8 m on wide road shoulders. Use the same
    // longitudinal origin as the kerbs so a slab seam never restarts them.
    if(vHalfWidth>=3.45){
      float along=abs(fract(vKerbMetres*.125+.5)-.5)*8.;
      // Outer paint is 12 cm wide at 22 cm from the kerb.
      // Fit a 14 cm slot drain entirely inside the 16 cm shoulder.
      float lateralGap=abs(gutter-.08);
      float edge=max(along-.405,lateralGap-.07);
      float aa=clamp(fwidth(edge),.003,.07);
      float frame=(1.-smoothstep(-aa,aa,edge))*detail*(1.-vCrossing)*(1.-smoothstep(.023,.055,aa));
      float slot=abs(fract(vKerbMetres*12.5)-.5);
      float hole=(1.-smoothstep(.13,.24,slot))*(1.-smoothstep(-.025,-.012,edge));
      hole=mix(hole,.32,smoothstep(.01,.045,aa));
      tar=mix(tar,vec3(.143,.134,.116)*(.84+.45*fleck)*(1.-.96*hole),frame);
      roadVariation=mix(roadVariation,.12,frame);
    }
    diffuseColor.rgb=tar;
  } else if(abs(vRoad.w-4.)<.5) {
    // Faded lime paint exposes the dark substrate at scuffed spots.
    float intact=smoothstep(-.32,.06,binder+.72*fleck);
    diffuseColor.rgb=mix(vec3(.073),diffuseColor.rgb*.81,.24+.72*intact);
  } else if(vRoad.w>4.5) {
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.069,.072,.075),vCrossing);
    float along=vKerbMetres*1.25;
    float aa=clamp(fwidth(along)*.5,.001,.2);
    float cut=abs(fract(along)-.5);
    float joint=(1.-smoothstep(.009-aa,.018+aa,cut))*(1.-smoothstep(.04,.19,aa));
    float stone=fract(abs(floor(along+.5))*.618);
    diffuseColor.rgb*= (.81+.24*stone+.34*binder+.3*fleck)*(1.-joint*.64*detail);
    // Dividers have a separate wear pattern from ordinary footpath
    // kerbs. Alternating mineral paint follows the same indexed joints.
    if(vHalfWidth>7.4 && abs(vRoad.z)<.55){
      float stripe=abs(fract(along*.5+.25)-.5);
      float yellow=1.-smoothstep(.245-aa*.5,.255+aa*.5,stripe);
      yellow=mix(yellow,.5,smoothstep(.08,.19,aa));
      vec3 enamel=mix(vec3(.022,.021,.02),vec3(.76,.455,.055),yellow);
      float chip=smoothstep(.31,.56,.78*binder+.53*fleck);
      float trim=smoothstep(.1,.25,vFacade.y);
      diffuseColor.rgb=enamel*(.72+.22*trim+.22*binder+.21*fleck);
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.18,.15,.116),chip);
      diffuseColor.rgb*=1.-.54*joint*detail;
    }
  }
}`;
