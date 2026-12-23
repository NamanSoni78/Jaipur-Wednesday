import { asphaltGLSL } from "./roadWear";
import { contactGLSL } from "@/engine/contact";
import { lightFieldGLSL } from "@/engine/nightField";
/** Shared BatchedMesh PBR and depth materials. Signed layer IDs select the
 * resident 64/128 BC7 arrays. A bounded PNG LRU remains usable without
 * delivery packs or BPTC support. Both paths use the same material table. */
import type { TerrainSystem } from "@/engine/terrain";
import { roadGradeGLSL, gradeVertex, roadColor } from "./roadGrid";
import type { PackedCity } from "./packedCity";
import { SurfaceTable } from "./surfaceTable";
import * as THREE from "three";

const styleVertex = `
attribute float aStyle;
uniform highp sampler2D uStyle;
vec4 surface(int lane) {
  int i = int(aStyle);
  return texelFetch(uStyle, ivec2((i % 256)*4 + lane, i / 256), 0);
}`;
// Deform the uppermost course continuously so adjacent triangles stay
// joined. Both colour and depth use the same instance origin and bounds.
const cornice = `
#ifdef USE_BATCHING
  float crown = surface(2).a;
  if (crown > 4.5) {
    float seed = fract(dot(batchingMatrix[3].xz,vec2(.173,.319)));
    transformed.y += (seed-.5)*.76*smoothstep(crown-1.35,crown,position.y);
  }
#endif`;
const sampleArray = `
uniform highp sampler2DArray uTexArray;
uniform highp sampler2DArray uLarge;
vec4 sampleLayer(float layer, vec2 uv) {
  if (layer < -0.5) return texture(uLarge, vec3(uv, -layer));
  return texture(uTexArray, vec3(uv, layer));
}`;

// Keep the same mineral tint on all the faces of a building. Weather
// streaks and brush marks use metres in recipe space, independent of UVs.
const facadeFinish = `
if(vFinish.x>.5){
  float seed=vFinish.y;
  float h=vFacade.y;
  float lateral=vFacade.x+vFacade.z;
  float nearWall=1.-smoothstep(30.,95.,length(vViewPosition));
  if(vFinish.x>2.5){
    float slat=fract(h*11.5);
    vec3 enamel=mix(vec3(.41,.61,.58),vec3(.95,.62,.38),seed);
    diffuseColor.rgb*=enamel*(1.-nearWall*.54*(1.-smoothstep(.035,.19,slat)));
  }else{
    vec3 mineral=mix(vec3(.68,.63,.59),vec3(1.21,1.08,.99),seed);
    mineral*=mix(vec3(.89,1.03,1.09),vec3(1.07,.92,.78),fract(seed*17.));
    diffuseColor.rgb*=mineral;
    if(nearWall>.01){
      float drip=.48+.24*sin(12.*lateral+seed*41.+.5*h)+.16*sin(25.*lateral-.15*h)+.12*sin(63.*lateral);
      float salt=(1.-smoothstep(.23,1.36,h+.38*drip))*nearWall;
      float run=smoothstep(.52,.88,drip)*(.07+.08*sin(h*.94+seed*8.));
      diffuseColor.rgb*=1.-nearWall*run;
      diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.64,.51,.37),salt);
      if(vFinish.x>1.5 && vFamily==1.){
        // Thin limewash bands and hand-painted cusps on bazaar walls.
        float course=mod(h+.16,3.0);
        float border=abs(course-2.65);
        float cusp=length(vec2(fract(lateral*1.6)-.5,(course-2.64)*2.35));
        float line=min(abs(border-.062),abs(cusp-.46)*.55+step(2.64,course));
        float paint=1.-smoothstep(.008,.028,line);
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.69,.49,.31),paint*nearWall*.57);
      }
    }
  }
}`;

const TEX_BASE = "/assets/objects/tex";

export type Part2Bucket = "opaque" | "cutout" | "transparent";

interface SlotEntry {
  texId: string;
  layer: number;
  refCount: number;
  loaded: boolean;
}

export interface Part2AtlasStats {
  tileSize: number;
  maxLayers: number;
  usedLayers: number;
  loadedLayers: number;
  evictions: number;
  vramMb: number;
  anisotropy: number;
}

/**
 * Bounded LRU DataArrayTexture atlas for Part-2 placeable object textures.
 * Layer 0 is permanently solid white (255,255,255,255) for untextured meshes
 * and textures still streaming in.
 */
export class Part2TextureArray {
  readonly tileSize: number;
  readonly maxLayers: number;
  readonly texture: THREE.DataArrayTexture | THREE.CompressedArrayTexture;
  readonly styles: SurfaceTable;
  private pending: SlotEntry[] = [];
  private requests = 0;
  private readonly data: Uint8Array;
  private readonly layerStride: number;

  /** insertion-ordered Map for O(1) true-LRU recency */
  private readonly slots = new Map<string, SlotEntry>();
  private readonly freeLayers: number[] = [];
  private readonly dirtyLayers = new Set<number>();
  private loadedCount = 0;
  private evictions = 0;
  private flushTimer: ReturnType<typeof setTimeout> | null = null;
  private disposed = false;

  private canvas: HTMLCanvasElement | null = null;
  private ctx2d: CanvasRenderingContext2D | null = null;

  private readonly streets = new Map<number, THREE.MeshStandardMaterial>();
  readonly materials: Record<Part2Bucket, THREE.MeshStandardMaterial>;
  /** Alpha-tested depth material so cutout jalis/foliage cast accurate shadows */
  readonly cutoutDepthMaterial: THREE.MeshDepthMaterial;

  constructor(
    tileSize = 64,
    maxLayers = 512,
    anisotropy = 4,
    private readonly packed?: PackedCity,
    private readonly terrain?: TerrainSystem,
  ) {
    this.styles = new SurfaceTable(packed);
    const arrays = packed?.arrays;
    this.tileSize = tileSize;
    // Layer 0 is reserved white; clamp to WebGL2 safe range
    this.maxLayers = arrays?.slots.size ?? Math.max(16, Math.min(1024, maxLayers));
    this.layerStride = tileSize * tileSize * 4;
    this.data = new Uint8Array(arrays ? 0 : this.layerStride * this.maxLayers);
    if (arrays) {
      this.texture = arrays.regular;
      this.loadedCount = arrays.slots.size;
      this.setAnisotropy(anisotropy);
    } else {
      // Fill layer 0 and initial layers with solid white so loading textures never flash black
      this.data.fill(255);

      // Populate free stack (1 .. maxLayers-1) in reverse so pop() yields 1, 2, 3...
      for (let l = this.maxLayers - 1; l >= 1; l--) {
        this.freeLayers.push(l);
      }

      const tex = new THREE.DataArrayTexture(this.data, tileSize, tileSize, this.maxLayers);
      tex.format = THREE.RGBAFormat;
      tex.type = THREE.UnsignedByteType;
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      tex.minFilter = THREE.LinearMipmapLinearFilter;
      tex.magFilter = THREE.LinearFilter;
      tex.generateMipmaps = true;
      tex.anisotropy = anisotropy;
      tex.needsUpdate = true;
      this.texture = tex;
    }

    this.materials = {
      opaque: this.createUberMaterial("opaque"),
      cutout: this.createUberMaterial("cutout"),
      transparent: this.createUberMaterial("transparent"),
    };
    this.cutoutDepthMaterial = this.createCutoutDepthMaterial();
  }

  setAnisotropy(aniso: number): void {
    const clamped = Math.max(1, Math.min(16, aniso));
    if (this.texture.anisotropy !== clamped) {
      this.texture.anisotropy = clamped;
      if (this.packed?.arrays) this.packed.arrays.large.anisotropy = clamped;
    }
  }

  roadMaterial(stride: 1 | 2) {
    if (!this.terrain) return this.materials.opaque;
    let material = this.streets.get(stride);
    if (!material) {
      material = this.createUberMaterial("opaque", stride);
      this.streets.set(stride, material);
    }
    return material;
  }

  private createUberMaterial(bucket: Part2Bucket, roadStride = 0): THREE.MeshStandardMaterial {
    const mat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 1.0,
      metalness: 1.0,
      vertexColors: false,
    });

    if (bucket === "cutout") {
      mat.alphaTest = 0.45;
      mat.side = THREE.DoubleSide;
    } else if (bucket === "transparent") {
      mat.transparent = true;
      mat.opacity = 1.0; // per-material opacity supplied via aPbr.w
      mat.depthWrite = false;
      mat.side = THREE.DoubleSide;
    }

    const texArray = this.texture;
    const isTransparent = bucket === "transparent";
    const enableMicroNormal = bucket !== "transparent";
    mat.customProgramCacheKey = () => `part2-uber-${bucket}-v7-${roadStride}`;
    mat.onBeforeCompile = (shader) => {
      this.terrain?.night.bind(shader.uniforms);
      this.terrain?.contact.bind(shader.uniforms);
      if (roadStride && this.terrain) {
        const interior = this.terrain.interior;
        shader.uniforms.uInterior = { value: interior.texture };
        shader.uniforms.uInteriorOrigin = { value: interior.origin };
        shader.uniforms.uInteriorSpan = { value: interior.span };
        shader.uniforms.uGroundGrid = { value: this.terrain.heights };
        shader.uniforms.uGroundStride = { value: roadStride };
        shader.uniforms.uRoadWear = { value: this.terrain.aggregate };
        shader.uniforms.uRoadWet = this.terrain.rain;
      }
      shader.uniforms.uTexArray = { value: texArray };
      shader.uniforms.uLarge = { value: this.packed?.arrays?.large ?? texArray };
      shader.uniforms.uStyle = { value: this.styles.texture };

      shader.vertexShader = shader.vertexShader
        .replace(
          "#include <common>",
          `#include <common>
${styleVertex}
attribute float aPane;
flat varying vec3 vPane;
flat varying float vFamily;
flat varying vec2 vFinish;
varying vec3 vFacade;
${roadStride ? roadGradeGLSL : ""}
varying vec4 vPbr;
varying vec3 vEmissive;
varying vec3 vSurfaceColor;
varying vec2 vAtlasUv;`,
        )
        .replace(
          "#include <begin_vertex>",
          `#include <begin_vertex>
${roadStride ? "" : cornice}
vFamily=surface(3).b;
vFinish=vec2(surface(3).a,0.);
vPane=vec3(surface(3).r,aPane,surface(3).g);
vFacade=position;
#ifdef USE_BATCHING
  vec3 address=fract(batchingMatrix[3].xyz*vec3(.1031,.11369,.13787));
  address+=dot(address,address.yzx+19.19);
  vFinish.y=fract((address.x+address.y)*address.z);
  vPane.y=fract(vFinish.y+aPane);
#endif
${roadStride ? gradeVertex : ""}`,
        )
        .replace(
          "#include <color_vertex>",
          `vec4 baseTint = surface(0);
vSurfaceColor = baseTint.rgb;
#ifdef USE_BATCHING_COLOR
  if (baseTint.a > 0.5) vSurfaceColor *= getBatchingColor(getIndirectIndex(gl_DrawID)).rgb;
#endif
vPbr = surface(1);
vEmissive = surface(2).rgb;
vAtlasUv = uv;`,
        );

      const opacityChunk = isTransparent ? `diffuseColor.a *= clamp(vPbr.w, 0.05, 1.0);` : "";

      const microNormalChunk = enableMicroNormal
        ? `if (abs(vPbr.z) > 0.5 && p2TexLuma >= 0.0) {
  float p2ViewDist = length(vViewPosition);
  float p2BumpFade = (1.0 - smoothstep(68.0, 170.0, p2ViewDist)) * (1.0 - metalnessFactor * 0.8);
  if (p2BumpFade > 0.01) {
    vec3 p2dPosX = dFdx(vViewPosition);
    vec3 p2dPosY = dFdy(vViewPosition);
    float p2dHdx = dFdx(p2TexLuma);
    float p2dHdy = dFdy(p2TexLuma);
    vec3 p2R1 = cross(p2dPosY, normal);
    vec3 p2R2 = cross(normal, p2dPosX);
    float p2Det = dot(p2dPosX, p2R1);
    if (abs(p2Det) > 1e-5) {
      vec3 p2SurfGrad = sign(p2Det) * (p2dHdx * p2R1 + p2dHdy * p2R2) / max(abs(p2Det), 1e-4);
      float p2BumpScale = (vFamily == 1. ? .44 : vFamily == 2. ? .24 : .09) * p2BumpFade * clamp(roughnessFactor, 0.25, 1.0);
      normal = normalize(normal - p2BumpScale * clamp(p2SurfGrad, vec3(-1.5), vec3(1.5)));
    }
  }
}`
        : "";

      shader.fragmentShader = shader.fragmentShader
        .replace(
          "#include <common>",
          `#include <common>
${sampleArray}
${lightFieldGLSL}
${contactGLSL}
flat varying vec3 vPane;
flat varying float vFamily;
flat varying vec2 vFinish;
varying vec3 vFacade;
${roadStride ? asphaltGLSL : ""}
${roadStride ? "varying float vCrossing; varying vec4 vRoad; flat varying float vHalfWidth; uniform float uRoadWet;" : ""}
varying vec3 vSurfaceColor;
varying vec4 vPbr;
varying vec3 vEmissive;
varying vec2 vAtlasUv;`,
        )
        .replace(
          "#include <color_fragment>",
          `diffuseColor.rgb *= vSurfaceColor;\n${roadStride ? roadColor : ""}
// P6W1 Material response: plinth contact-AO seam darkening + subtle masonry/plaster wear breakup
float p2H = max(0.0, vFacade.y);
${roadStride ? "float p2Wear = roadVariation;" : `vec2 p2Cell = floor(vFacade.xz * 0.42 + vec2(p2H * 0.31, -p2H * 0.19));
vec2 p2F = fract(vFacade.xz * 0.42 + vec2(p2H * 0.31, -p2H * 0.19));
p2F = p2F * p2F * (3.0 - 2.0 * p2F);
// Four lattice corners in parallel. Hash identical integer coordinates
// identically on either side of a cell boundary.
vec4 px = fract((p2Cell.x + vec4(0.,1.,0.,1.)) * .1031);
vec4 py = fract((p2Cell.y + vec4(0.,0.,1.,1.)) * .11369);
vec4 n = fract((px + py + .31) * (px * py + .27) * 43.731);
float p2Wear = mix(mix(n.x,n.y,p2F.x),mix(n.z,n.w,p2F.x),p2F.y);`}
// Shadowless tiers need a narrow occlusion foot. Keep horizontal road slabs out.
float p2BaseAO = mix(.72, 1., smoothstep(.04, .62, p2H));
${roadStride ? "" : `if (vFinish.x < -.5) {
  vec3 receiver = cameraPosition - vViewPosition * mat3(viewMatrix);
  p2BaseAO = groundContact(receiver.xz);
} else if (vFamily == 1. || vFamily == 2. || vFinish.x > .5) {
  p2BaseAO = mix(.30,1.,smoothstep(.04,.62,p2H));
  #ifndef FLAT_SHADED
    vec3 sideNormal=normalize(vNormal*mat3(viewMatrix));
    vec3 surfacePos=cameraPosition-vViewPosition*mat3(viewMatrix);
    p2BaseAO*=laneShade(surfacePos.xz,sideNormal,p2H);
  #endif
}`}
#if NUM_DIR_LIGHT_SHADOWS == 0
  p2BaseAO *= mix(.84, 1., smoothstep(0., .16, p2H));
#endif
${roadStride ? "if (vRoad.w > .5) p2BaseAO = groundContact(vRoad.xy);" : ""}
if (vPane.x < 0.5) {
  diffuseColor.rgb *= p2BaseAO * (0.93 + 0.12 * p2Wear);
}`,
        )
        .replace(
          "#include <map_fragment>",
          `#include <map_fragment>
float p2TexLuma = -1.0;
if (abs(vPbr.z) > 0.5 ${roadStride ? "&& !(vRoad.w>.5 && (vRoad.w<1.5 || abs(vRoad.w-3.)<.5))" : ""}) {
  vec2 atlasCoord = vFamily >= 4. ? vFacade.xz * (vFamily == 4. ? 1.11 : .64) : vAtlasUv;
  vec4 p2Sample;
  ${roadStride ? "" : `if (vFamily == 1. || vFamily == 2.) {
    vec2 shift = fract(vFinish.y*vec2(17.13,39.71));
    vec2 uvA = atlasCoord + shift;
    float patchMix = smoothstep(-.8,.8,sin(dot(vFacade,vec3(.73,.52,.86))+shift.x*6.28));
    p2Sample = mix(sampleLayer(vPbr.z,uvA),sampleLayer(vPbr.z,uvA*1.21+.43),patchMix);
    p2Sample.rgb *= mix(vec3(.71,.65,.61),vec3(1.23,1.15,1.06),vFinish.y);
  } else`}
  p2Sample = sampleLayer(vPbr.z, atlasCoord);
  diffuseColor *= p2Sample;
  p2TexLuma = dot(p2Sample.rgb, vec3(0.299, 0.587, 0.114));
}
${roadStride ? "" : facadeFinish}
float joint = 0.;
if (vFamily >= 4.) {
  // Four rows of blue ceramic across a 90 cm channel. Filter the joints
  // over the pixel footprint before they become subpixel at a distance.
  vec2 course = vFacade.xz * (vFamily == 4. ? vec2(4.5,4.44444) : vec2(1.25,1.66667));
  vec2 aa = max(fwidth(course), vec2(.0001));
  vec2 edge = abs(fract(course) - .5);
  vec2 grout = smoothstep(.485 - aa*.5, .495 + aa*.5, edge);
  joint = max(grout.x,grout.y) * (1.-smoothstep(.08,.4,max(aa.x,aa.y)));
  float kiln = fract(dot(floor(course), vec2(.75488,.56984)));
  diffuseColor.rgb *= .87 + .26*kiln;
  if (vFamily == 4.) {
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.24,.30,.27), joint*.75);
  } else {
    diffuseColor.rgb *= 1.-joint*.52;
  }
}
${opacityChunk}`,
        )
        .replace(
          "#include <roughnessmap_fragment>",
          `#include <roughnessmap_fragment>
float p2BaseRough = clamp(vPbr.x, 0.04, 1.0);
float p2Met = clamp(vPbr.y, 0.0, 1.0);
// Specular separation per material family: crisp metallic rooftops/poles vs dusty mineral lime plaster
float p2Polish = p2Wear - .5;
if (vPane.x > .5) {
  roughnessFactor = clamp(.55*p2BaseRough, .065, .16);
} else if (p2Met > .35) {
  roughnessFactor = clamp(.56*p2BaseRough + .12*p2Polish, .13, .45);
} else if (vFamily == 3. || vFamily == 4.) {
  roughnessFactor = mix(.20 + .08*p2Polish, .89, joint);
} else if (vFamily == 1. || vFamily == 5.) {
  roughnessFactor = clamp(.84 + .29*p2Polish, .68, .99);
} else if (vFamily == 2.) {
  roughnessFactor = .61 + .22*p2Polish;
} else {
  roughnessFactor = clamp(p2BaseRough + (p2Wear - 0.5) * 0.14 + (1.0 - p2BaseAO) * 0.10, 0.38, 0.98);
}
${roadStride ? "if (isAsphalt) roughnessFactor = asphaltRoughness(uRoadWet,trackPolish,roadVariation); else if (vRoad.w>3.5 && vRoad.w<4.5) roughnessFactor=mix(.48,.24,uRoadWet);" : ""}`,
        )
        .replace(
          "#include <metalnessmap_fragment>",
          `#include <metalnessmap_fragment>
metalnessFactor = clamp(vPbr.y, 0.0, 1.0);`,
        )
        .replace(
          "#include <normal_fragment_maps>",
          `#include <normal_fragment_maps>
${microNormalChunk}`,
        )
        .replace(
          "#include <lights_fragment_maps>",
          `// Scale only the PMREM specular contribution. Diffuse sky fill stays constant.
vec3 beforeIBL = radiance;
#include <lights_fragment_maps>
float grazing = pow(1. - saturate(dot(normal, normalize(vViewPosition))), 4.);
float familyGain = vPane.x > .5 ? 2.65 : p2Met > .35 ? 2.1 : (vFamily == 3. || vFamily == 4.) ? 1.8 : 1.;
radiance += (radiance - beforeIBL) * (familyGain - 1.) * (1. + grazing);`,
        )
        .replace(
          "#include <emissivemap_fragment>",
          `#include <emissivemap_fragment>
vec3 worldN=normal*mat3(viewMatrix);
vec3 worldP=cameraPosition-vViewPosition*mat3(viewMatrix);
float power=uNight.x*uNight.w;
if (vPane.x > .5 && (vPane.x < 2.5 || vPane.x > 3.5)) {
  bool isHome = vPane.x < 1.5;
  bool broad = vPane.x > 3.5;
  vec2 panel = vAtlasUv;
  if (broad) {
    // Divide long shopfront ribbons at the glazing bars. Reuse local UVs
    // for side walls to avoid swimming as the camera moves.
    panel.x*=5.;
  }
  float seed=fract(vPane.y+floor(panel.x)*.38197);
  float open=isHome ? .51*uNight.z : .91*uNight.y;
  float lit=1.-smoothstep(open-.035,open+.035,seed);
  float warmth=fract(seed*27.47+vFinish.y*4.31);
  vec3 lamp=isHome
    ? (warmth<.42?vec3(1.,.55,.22):warmth<.74?vec3(1.,.78,.48):warmth<.90?vec3(.74,.88,1.):vec3(.44,.64,.94))
    : (warmth<.55?vec3(1.,.49,.17):warmth<.86?vec3(1.,.75,.44):vec3(.66,.83,1.));
  float viewDist=length(vViewPosition);
  float nearPane=1.-smoothstep(30.,84.,viewDist);
  vec2 pane=fract(panel);
  vec2 edge=min(pane,1.-pane);
  float rim=smoothstep(.01,.08,min(edge.x,edge.y));
  float curtain=.82+.08*sin(pane.x*26.+seed*17.)+.1*pane.y;
  vec3 ray=normalize(worldP-cameraPosition);
  float ndotv=clamp(-dot(ray,worldN),0.,1.);
  float fresnel=.04+.96*pow(1.-ndotv,4.);
  vec3 reflected = reflect(ray,worldN);
  float horizon=smoothstep(-.16,.34,reflected.y+(fract(seed*9.3)-.5)*.057);
  float bar = broad ? 1.-smoothstep(.004,.02,edge.x) : 0.;
  float shape=mix(.76,rim*curtain,nearPane);
  vec3 tint=mix(vec3(.032,.061,.087),vec3(.10,.196,.259),horizon);
  diffuseColor.rgb = mix(tint,vec3(.016,.03,.049),uNight.x);
  // Glancing reflections still come from the shared sky PMREM. The extra
  // transmitted light is strongest under a clear sky, absent after dusk.
  vec3 skyThrough=vec3(.069,.141,.22)*(.06+.94*horizon)*(1.-uNight.x);
  float brightH=fract(seed*13.73+vFinish.y*8.41);
  vec3 homeOut=skyThrough*(.32+.95*fresnel)+power*(lamp*lit*(.22+.30*brightH)*(warmth>=.90?.45:1.)+vec3(.024,.042,.072)*(.30+1.25*fresnel)*(1.-lit));
  // Look through the glass to a recessed display or residential room.
  if (nearPane > 0. && abs(worldN.y)<.5) {
    vec3 horiz=cross(vec3(0.,1.,0.),worldN);
    float hLen2=dot(horiz,horiz);
    if (hLen2 > 1e-4) {
      vec3 right = horiz * inversesqrt(hLen2);
      if (vPane.x < 1.5) {
        // N05 Refined: Analytic 5-plane ray-box residential interior using the
        // unperturbed geometric normal (razor-crisp room corners), UV-flip &
        // ceiling coherence, aspect-aware multi-bay/multi-floor subdivision for
        // wide bands & tall stairwells, backlit bounded Jaipur curtains, AA
        // mullions, wall-thickness reveal AO, realistic daylight Fresnel glass,
        // and non-clipping room-driven night lighting.
        vec3 roomN = normalize(nonPerturbedNormal * mat3(viewMatrix));
        vec3 rHoriz = cross(vec3(0., 1., 0.), roomN);
        vec3 rRight = dot(rHoriz, rHoriz) > 1e-4 ? normalize(rHoriz) : right;
        vec3 up = cross(roomN, rRight);
        vec3 dPx = dFdx(worldP);
        vec3 dPy = dFdy(worldP);
        vec2 dU = vec2(dFdx(vAtlasUv.x), dFdy(vAtlasUv.x));
        vec2 dV = vec2(dFdx(vAtlasUv.y), dFdy(vAtlasUv.y));
        vec2 dPr = vec2(dot(dPx, rRight), dot(dPy, rRight));
        vec2 dPu = vec2(dot(dPx, up), dot(dPy, up));
        float sx = dot(dU, dPr) < 0. ? -1. : 1.;
        float sy = dot(dV, dPu) < 0. ? -1. : 1.;
        vec2 lp = vec2(sx < 0. ? 1. - pane.x : pane.x, sy < 0. ? 1. - pane.y : pane.y);

        // Estimate physical UV tile span (meters) to subdivide wide apartment bands
        // (>4.8 m) and tall stairwell strips (>4.2 m) into coherent individual rooms.
        float duLen = length(dU);
        float dvLen = length(dV);
        float tileW = duLen > 1e-4 ? clamp(length(dPr) / duLen, .5, 18.) : 2.0;
        float tileH = dvLen > 1e-4 ? clamp(length(dPu) / dvLen, .5, 14.) : 1.8;
        float subX = tileW > 4.8 ? clamp(floor(tileW / 3.1 + .5), 2., 5.) : 1.;
        float subY = tileH > 4.2 ? clamp(floor(tileH / 3.0 + .5), 2., 4.) : 1.;
        vec2 subCoord = lp * vec2(subX, subY);
        vec2 cellId = floor(subCoord);
        vec2 clp = fract(subCoord);

        // Per-room deterministic seed (stable by building, bay, and subdivided cell)
        float rSeed = fract(seed + cellId.x * .31831 + cellId.y * .19373);
        float rLit = 1. - smoothstep(open - .035, open + .035, rSeed);
        float rWarm = fract(rSeed * 27.47 + vFinish.y * 4.31);
        vec3 rLamp = rWarm < .42 ? vec3(1., .55, .22) :
                     rWarm < .74 ? vec3(1., .78, .48) :
                     rWarm < .90 ? vec3(.74, .88, 1.) : vec3(.44, .64, .94);
        float rBright = fract(rSeed * 13.73 + vFinish.y * 8.41);

        // Analytic 5-plane ray-box intersection in bounded local room space [0,1]^2 x [0,1]
        float roomNdotV = max(.20, -dot(ray, roomN));
        float roomDepth = .58 + .24 * fract(rSeed * 19.7 + vFinish.y * 7.13);
        vec2 rSlope = vec2(dot(ray, rRight), dot(ray, up)) / roomNdotV;
        rSlope *= vec2(roomDepth, roomDepth * 1.12);
        vec2 invSlope = 1. / (rSlope + mix(vec2(-1e-4), vec2(1e-4), step(vec2(0.), rSlope)));
        vec2 tHit = (step(vec2(0.), rSlope) - clp) * invSlope;
        float tPlane = min(tHit.x, tHit.y);
        float depth = clamp(tPlane, 0., 1.);
        vec2 hitUv = clamp(clp + depth * rSlope, 0., 1.);
        float isBack = smoothstep(.96, 1., depth);
        float isVert = step(tHit.y, tHit.x) * (1. - isBack);
        float isCeil = isVert * step(0., rSlope.y);
        float isFloor = isVert * (1. - step(0., rSlope.y));
        float isSide = (1. - isBack) * (1. - isVert);

        // Jaipur residential plaster palettes (sandstone cream, sage limewash, terracotta, cool chalk)
        float palH = fract(rSeed * 11.37 + vFinish.y * 5.91);
        float curtH = fract(rSeed * 23.19 + vFinish.y * 3.17);
        vec3 plaster = palH < .28 ? vec3(.78, .66, .52) :
                       palH < .54 ? vec3(.56, .68, .60) :
                       palH < .78 ? vec3(.74, .52, .38) : vec3(.74, .75, .73);

        // Back wall: dado band, soft corner AO, distance-faded framed art/alcove cue
        float cornerAO = smoothstep(0., .24, min(hitUv.x, 1. - hitUv.x)) * smoothstep(0., .20, hitUv.y);
        float dado = mix(.66, 1., smoothstep(.30, .37, hitUv.y));
        float detailFade = 1. - smoothstep(18., 52., viewDist);
        vec2 artP = abs(hitUv - vec2(.5 + (palH - .5) * .22, .60));
        float artMask = (1. - smoothstep(.11, .14, artP.x)) * (1. - smoothstep(.12, .15, artP.y)) * detailFade * step(.35, palH);
        vec3 backCol = plaster * dado * (.42 + .58 * cornerAO);
        backCol = mix(backCol, backCol * vec3(.54, .46, .40), artMask * .55);

        // Ceiling (limewash + fixture glow), floor (dark Kota stone), side walls (jamb-shaded)
        vec3 ceilCol = vec3(.88, .85, .80) * (.56 + .44 * depth);
        float fixture = isCeil * exp(-((hitUv.x - .5) * (hitUv.x - .5) * 18. + (depth - .52) * (depth - .52) * 12.));
        vec3 floorCol = vec3(.22, .18, .15) * (.55 + .45 * (1. - depth));
        vec3 sideCol = plaster * (.54 + .28 * hitUv.y) * (.46 + .54 * smoothstep(0., .40, depth));

        vec3 room = backCol * isBack + ceilCol * isCeil + floorCol * isFloor + sideCol * isSide;
        room *= .46 + .54 * smoothstep(.04, .92, hitUv.y);

        // Bounded interior curtains at z = 0.10 (occluded by side jambs at grazing angles)
        // with backlit translucent inner hem when the room is lit at night.
        vec2 fab = clp + rSlope * .10;
        float inFab = step(0., fab.x) * step(fab.x, 1.) * step(0., fab.y) * step(fab.y, 1.) * step(.10, depth);
        float cOpen = .15 + .25 * fract(curtH * 17.3);
        float cMode = fract(curtH * 7.13);
        float edgeDist = cMode < .22 ? 1.0 :
                         cMode < .62 ? min(fab.x, 1. - fab.x) :
                         cMode < .82 ? (curtH < .5 ? fab.x : 1. - fab.x) : 0.0;
        float sheer = step(.82, cMode);
        float drapeMask = inFab * (sheer > .5 ? .54 : (1. - smoothstep(cOpen - .025, cOpen + .025, edgeDist)));
        float foldFw = fwidth(fab.x * 8.0);
        float foldAA = 1. - smoothstep(.18, .68, foldFw);
        float folds = .80 + .20 * foldAA * cos(fab.x * 46. + rSeed * 19.);
        vec3 curtCol = curtH < .25 ? vec3(.58, .25, .18) :
                       curtH < .50 ? vec3(.22, .30, .44) :
                       curtH < .75 ? vec3(.66, .52, .26) : vec3(.78, .73, .64);
        float hemGlow = .62 + .48 * smoothstep(cOpen - .10, cOpen + .02, edgeDist);
        float rodShadow = .72 + .28 * smoothstep(.98, .88, clp.y);
        vec3 curtShaded = curtCol * folds * rodShadow * mix(.76 + .24 * clp.y, hemGlow, power * rLit);
        room = mix(room, curtShaded, drapeMask);

        // Outer wall-thickness reveal shadow around each cell perimeter
        vec2 jambEdge = min(clp, 1. - clp);
        float jambAO = smoothstep(0., .09, jambEdge.x) * smoothstep(0., .08, jambEdge.y);

        // Anti-aliased residential mullions + cell dividers
        vec2 uvFw = max(fwidth(subCoord), vec2(.0015));
        float barW = max(.014, max(uvFw.x, uvFw.y) * .95);
        float mullFade = 1. - smoothstep(.04, .14, max(uvFw.x, uvFw.y));
        float joinery = min(abs(clp.x - .5), abs(clp.y - .74));
        float frameEdge = min(jambEdge.x, jambEdge.y);
        // Stronger slab/divider mullion on subdivided bands & stairwells
        float slabBar = (subY > 1.5 ? (1. - smoothstep(.025, .048, jambEdge.y)) : 0.);
        float bayBar = (subX > 1.5 ? (1. - smoothstep(.018, .036, jambEdge.x)) : 0.);
        bar = max(max(slabBar, bayBar), (1. - smoothstep(barW * .55, barW * 1.45, min(joinery, frameEdge))) * (.35 + .65 * mullFade));

        // Realistic daylight Fresnel glass + non-clipping room-driven night lighting
        float tvDim = rWarm >= .90 ? .42 : 1.0;
        float roomLevel = (.44 + .44 * rBright) * tvDim;
        vec3 dayRoom = room * jambAO * .115 * (1. - uNight.x);
        vec3 litRoom = (room * (.86 + .22 * sheer) + vec3(1., .94, .82) * fixture * .65) * jambAO * rLamp * roomLevel * rLit;
        vec3 unlitRoom = room * jambAO * vec3(.032, .048, .078) * (1. - rLit);
        vec3 nightRoom = power * (litRoom + unlitRoom);
        vec3 dayReflect = (skyThrough * (.36 + 1.45 * fresnel) + vec3(.13, .16, .19) * fresnel * (1. - horizon) * (1. - uNight.x));
        vec3 nightReflect = power * vec3(.026, .046, .080) * (.28 + 1.35 * fresnel) * (.55 + .45 * horizon);
        float reflMix = clamp(.16 + .76 * fresnel * (1. - .72 * power * rLit), 0., .88);
        vec3 nearHome = mix(dayRoom + nightRoom, dayReflect + nightReflect, reflMix);
        diffuseColor.rgb = mix(diffuseColor.rgb, room * jambAO * .05 * (1. - uNight.x * .6), nearPane);
        homeOut = mix(homeOut, nearHome, nearPane);
      } else {
        vec2 slope = vec2(dot(ray,right),ray.y)/max(.14,-dot(ray,worldN));
        slope *= vec2(broad ? 1.1 : .42,.72);
        vec2 hit = (step(vec2(0.),slope)-pane)/(slope+mix(vec2(-.0001),vec2(.0001),step(vec2(0.),slope)));
        float depth = clamp(min(hit.x,hit.y),0.,1.);
        vec2 wall = pane+depth*slope;
        float rear = smoothstep(.98,1.,depth);
        vec2 bay = wall*vec2(4.,3.);
        vec2 cell = fract(bay);
        float grain = fract(dot(floor(bay),vec2(.618,.382))+seed*13.);
        float shelves = smoothstep(.03,.065,cell.y)*smoothstep(.012,.035,cell.x);
        // Recessed stacks of folded cloth. Vary the length, colour and
        // selvedge on each fold and fade small details before they alias.
        float row = cell.y*8. + .07*sin(cell.x*7.+grain*25.);
        float roll = fract(grain*17.31+floor(row)*.75488);
        vec2 fold = abs(vec2((cell.x-.46-.075*roll)*2.2,fract(row)-.5));
        float stock = (1.-smoothstep(.81,.86,fold.x+fold.y*fold.y*.38))*
                      (1.-smoothstep(3.+floor(4.*grain),3.2+floor(4.*grain),row));
        vec3 dye = roll<.25 ? vec3(.67,.056,.041) : roll<.48 ? vec3(.036,.22,.29) :
                   roll<.69 ? vec3(.84,.45,.09) : roll<.84 ? vec3(.29,.038,.12) : vec3(.83,.72,.49);
        float thread = smoothstep(.52,.55,fold.x)*(1.-smoothstep(.6,.64,fold.x));
        vec3 cloth = mix(dye,vec3(.94,.63,.24),thread*.74);
        cloth *= (.37+.72*smoothstep(.04,.6,fract(row)))*(1.-.65*smoothstep(.63,.84,fold.x));
        vec3 wood = vec3(.095,.045,.018) * (.36+.64*cell.y);
        vec3 display = mix(vec3(.19,.094,.043),mix(wood,cloth,stock),shelves);
        display *= .48+.52*smoothstep(.0,.35,min(cell.x,1.-cell.x));
        vec3 room = mix(vec3(.14,.09,.055)*(.25+wall.y),display,rear);
        room *= .61+.39*smoothstep(.0,.35,min(wall.x,1.-wall.x));
        room = mix(vec3(.17,.095,.053),room,1.-smoothstep(12.,32.,viewDist));
        vec2 lightUV = abs(vec2(wall.x-.5,depth-.55));
        float tube = step(.99,wall.y)*step(lightUV.x,.29)*step(lightUV.y,.035);
        vec3 incoming = room*(.23*(1.-uNight.x)+power*lit*lamp*1.08)+tube*lamp*power*lit*2.;
        float mullion = min(edge.y,edge.x);
        if (!broad) mullion=min(mullion,abs(pane.x-.5));
        float frame = 1.-smoothstep(.006,.011,min(mullion,abs(pane.y-.8)));
        bar = max(bar,frame);
        diffuseColor.rgb = mix(diffuseColor.rgb,room*.09,nearPane);
        skyThrough = mix(skyThrough,incoming+.44*skyThrough,nearPane);
        shape *= 1.-.90*nearPane;
      }
    }
  }
  float reveal=1.-.93*bar*nearPane;
  diffuseColor.rgb*=reveal;
  if (isHome) {
    totalEmissiveRadiance+=reveal*homeOut;
  } else {
    totalEmissiveRadiance+=reveal*(skyThrough*(.63+.28*pane.y)+power*lamp*shape*(.018+lit*(.26+.93*fract(seed*13.3))));
  }
} else {
  totalEmissiveRadiance+=power*vEmissive/(1.+.48*max(vEmissive.r,max(vEmissive.g,vEmissive.b)));
}
if(vPane.z>.5) {
  // Small lighting coves on actual palace piers. Evaluate in recipe space
  // so the warm response and dark opening reflect in the same water pass.
  float h=max(0.,vFacade.y);
  float pier=abs(fract(vFacade.x/1.85)-.5)*1.85;
  float widen=.16+min(h,8.)*.055;
  float mask=exp(-pier*pier/(widen*widen));
  float wash=(.24+1.73*mask)/(1.+.15*max(h-1.6,0.));
  float fade=smoothstep(.52,1.85,h)*(1.-.57*smoothstep(8.,13.,h));
  if(vPane.z>1.5) {
    vec2 panel=fract(vAtlasUv);
    vec2 p=vec2(panel.x-.5,max(0.,panel.y-.68)*1.77);
    float arch=1.-smoothstep(.4,.49,length(p));
    float grille=1.-smoothstep(.06,.17,abs(fract(panel.x*3.)-.5));
    float light=.12+.28*smoothstep(.25,.68,vPane.y);
    totalEmissiveRadiance+=power*vec3(1.,.52,.16)*arch*light*(1.-.72*grille);
  } else {
    diffuseColor.rgb=mix(diffuseColor.rgb,sqrt(max(diffuseColor.rgb,vec3(0.))),.6);
    totalEmissiveRadiance+=power*diffuseColor.rgb*vec3(1.45,.86,.29)*wash*fade;
  }
}
totalEmissiveRadiance+=diffuseColor.rgb*poolAt(worldP,worldN);`,
        );
    };

    return mat;
  }

  private createCutoutDepthMaterial(): THREE.MeshDepthMaterial {
    const mat = new THREE.MeshDepthMaterial({
      depthPacking: THREE.RGBADepthPacking,
      side: THREE.DoubleSide,
    });
    const texArray = this.texture;
    mat.customProgramCacheKey = () => "part2-cutout-depth-v4";
    mat.onBeforeCompile = (shader) => {
      shader.uniforms.uTexArray = { value: texArray };
      shader.uniforms.uLarge = { value: this.packed?.arrays?.large ?? texArray };
      shader.uniforms.uStyle = { value: this.styles.texture };
      shader.vertexShader = shader.vertexShader
        .replace(
          "#include <common>",
          `#include <common>
${styleVertex}
varying float vTexLayer;
varying vec2 vAtlasUv;`,
        )
        .replace(
          "#include <begin_vertex>",
          `#include <begin_vertex>
${cornice}
vTexLayer = surface(1).z;
vAtlasUv = uv;`,
        );
      shader.fragmentShader = shader.fragmentShader
        .replace(
          "#include <common>",
          `#include <common>
${sampleArray}
varying float vTexLayer;
varying vec2 vAtlasUv;`,
        )
        .replace(
          "#include <alphatest_fragment>",
          `if (abs(vTexLayer) > 0.5) {
  float p2Alpha = sampleLayer(vTexLayer, vAtlasUv).a;
  if (p2Alpha < 0.45) discard;
}
#include <alphatest_fragment>`,
        );
    };
    return mat;
  }

  /**
   * Acquire (or touch) a layer slot for `texId`. Increments refCount when
   * `retain` is true; caller must pair with `releaseLayer(texId)` on chunk dispose.
   * Returns 0 if the atlas is completely full of pinned active textures.
   */
  acquireLayer(texId: string, retain = false): number {
    if (this.packed?.arrays) return this.packed.arrays.slots.get(texId) ?? 0;
    const existing = this.slots.get(texId);
    if (existing) {
      this.slots.delete(texId);
      this.slots.set(texId, existing);
      if (retain) existing.refCount++;
      if (existing.loaded) this.styles.setLayer(texId, existing.layer);
      return existing.layer;
    }

    let layer = this.freeLayers.pop();
    if (layer === undefined) {
      for (const [k, entry] of this.slots) {
        if (entry.refCount <= 0) {
          layer = entry.layer;
          if (entry.loaded) this.loadedCount = Math.max(0, this.loadedCount - 1);
          this.slots.delete(k);
          this.styles.setLayer(k, 0);
          this.evictions++;
          break;
        }
      }
    }

    if (layer === undefined) {
      return 0;
    }

    const offset = layer * this.layerStride;
    this.data.fill(255, offset, offset + this.layerStride);

    const entry: SlotEntry = {
      texId,
      layer,
      refCount: retain ? 1 : 0,
      loaded: false,
    };
    this.slots.set(texId, entry);
    this.pending.push(entry);
    this.pump();
    return layer;
  }

  /** Decrement refCount for a texture layer when a chunk is disposed. */
  releaseLayer(texId: string): void {
    const entry = this.slots.get(texId);
    if (entry && entry.refCount > 0) entry.refCount--;
  }

  private getCanvasCtx(): CanvasRenderingContext2D | null {
    if (this.ctx2d) return this.ctx2d;
    if (typeof document === "undefined") return null;
    const c = document.createElement("canvas");
    c.width = this.tileSize;
    c.height = this.tileSize;
    this.canvas = c;
    this.ctx2d = c.getContext("2d", { willReadFrequently: true });
    return this.ctx2d;
  }

  private pump() {
    while (!this.disposed && this.requests < 10 && this.pending.length) {
      const entry = this.pending.shift()!;
      if (entry !== this.slots.get(entry.texId)) continue;
      this.requests++;
      this.loadTextureIntoLayer(entry.texId, entry);
    }
  }

  private loadTextureIntoLayer(texId: string, entry: SlotEntry): void {
    if (this.disposed || typeof Image === "undefined") return;
    const img = new Image();
    img.crossOrigin = "anonymous";
    img.onload = () => {
      this.requests--;
      this.pump();
      if (this.disposed) return;
      if (this.slots.get(texId) !== entry) return;
      const ctx = this.getCanvasCtx();
      if (!ctx) return;
      ctx.clearRect(0, 0, this.tileSize, this.tileSize);
      // Flip Y so canvas top-left matches Three.js UV origin (bottom-left)
      ctx.save();
      ctx.translate(0, this.tileSize);
      ctx.scale(1, -1);
      ctx.drawImage(img, 0, 0, this.tileSize, this.tileSize);
      ctx.restore();
      const pixels = ctx.getImageData(0, 0, this.tileSize, this.tileSize).data;
      this.data.set(pixels, entry.layer * this.layerStride);
      if (!entry.loaded) {
        entry.loaded = true;
        this.loadedCount++;
      }
      this.styles.setLayer(texId, entry.layer);
      this.markLayerDirty(entry.layer);
    };
    img.onerror = () => {
      this.requests--;
      this.pump();
      // Missing texture silently retains white fallback in its layer
    };
    img.src = `${TEX_BASE}/${texId}.png`;
  }

  private markLayerDirty(layer: number): void {
    this.dirtyLayers.add(layer);
    if (this.flushTimer !== null) return;
    this.flushTimer = setTimeout(() => {
      this.flushTimer = null;
      this.flushNow();
    }, 120);
  }

  /**
   * Flush only the newly decoded layers to GPU via WebGL2 texSubImage3D
   * (`DataArrayTexture.addLayerUpdate`), avoiding full-array re-uploads.
   */
  flushNow(): void {
    this.styles.flush();
    if (this.disposed || this.dirtyLayers.size === 0) return;
    const tex = this.texture as THREE.DataArrayTexture & {
      addLayerUpdate?: (layerIndex: number) => void;
    };
    if (typeof tex.addLayerUpdate === "function") {
      for (const layer of this.dirtyLayers) {
        tex.addLayerUpdate(layer);
      }
    }
    this.dirtyLayers.clear();
    this.texture.needsUpdate = true;
  }

  stats(): Part2AtlasStats {
    // RGBA8 + 1.33x mipmap pyramid overhead
    const bytes = this.packed?.arrays?.bytes ?? this.layerStride * this.maxLayers * 1.333;
    return {
      tileSize: this.tileSize,
      maxLayers: this.maxLayers,
      usedLayers: this.packed?.arrays?.slots.size ?? this.slots.size,
      loadedLayers: this.loadedCount,
      evictions: this.evictions,
      vramMb: Math.round((bytes / (1024 * 1024)) * 10) / 10,
      anisotropy: this.texture.anisotropy,
    };
  }

  dispose(): void {
    this.disposed = true;
    if (this.flushTimer !== null) {
      clearTimeout(this.flushTimer);
      this.flushTimer = null;
    }
    this.dirtyLayers.clear();
    this.slots.clear();
    this.freeLayers.length = 0;
    this.pending.length = 0;
    if (!this.packed?.arrays) this.texture.dispose();

    this.styles.texture.dispose();
    for (const road of this.streets.values()) road.dispose();
    this.streets.clear();
    this.materials.opaque.dispose();
    this.materials.cutout.dispose();
    this.materials.transparent.dispose();
    this.cutoutDepthMaterial.dispose();
    this.canvas = null;
    this.ctx2d = null;
  }
}
