import * as THREE from "three";

// The early area-3 exporter used the following six independent quads for
// each box. Its X faces wind inward. Restrict the fix to the exact index
// pattern and corner layout, so a future replacement model passes through.
const corners = [0, 2, 6, 4, 5, 7, 3, 1, 0, 2, 3, 1, 5, 7, 6, 4, 2, 6, 7, 3, 0, 1, 5, 4];
const quad = [0, 1, 2, 0, 2, 3];
export function prepareSandstone(g: THREE.BufferGeometry, palace: boolean) {
  const p = g.getAttribute("position");
  const ix = g.index?.array;
  if (!ix || !p || g.hasAttribute("normal") || !g.hasAttribute("color")) return 0;
  const screen = palace ? new THREE.BufferAttribute(new Float32Array(p.count * 3), 3) : null;
  let fixed = 0;
  for (let i = 0; i + 36 <= ix.length;) {
    const start = ix[i];
    let box = start + 24 <= p.count;
    for (let j = 0; j < 36 && box; j++) box = ix[i + j] === start + Math.floor(j / 6) * 4 + quad[j % 6];
    if (!box) {
      i += 3;
      continue;
    }
    const x = p.getX(start),
      y = p.getY(start),
      z = p.getZ(start);
    const ex = p.getX(start + 5),
      ey = p.getY(start + 5),
      ez = p.getZ(start + 5);
    for (let j = 0; j < 24 && box; j++) {
      const c = corners[j];
      box =
        p.getX(start + j) === (c & 1 ? ex : x) &&
        p.getY(start + j) === (c & 2 ? ey : y) &&
        p.getZ(start + j) === (c & 4 ? ez : z);
    }
    if (!box || x >= ex || y >= ey || z >= ez) {
      i += 3;
      continue;
    }
    for (let j = i; j < i + 12; j += 3) {
      const b = ix[j + 1];
      ix[j + 1] = ix[j + 2];
      ix[j + 2] = b;
    }
    fixed++;
    // Derive jharokha UVs from the projection of the actual carved panel.
    // There are no UVs or normals in this version of the GLB.
    if (screen && ey - y > 1 && ey - y < 2.1 && g.attributes.color.getX(start) < 0.68) {
      const alongZ = ez - z > ex - x;
      const face = alongZ ? (x > 0 ? 4 : 0) : z > 0 ? 12 : 8;
      for (let j = 0; j < 4; j++) {
        const v = start + face + j;
        const u = alongZ ? (p.getZ(v) - z) / (ez - z) : (p.getX(v) - x) / (ex - x);
        screen.setXYZ(v, u, (p.getY(v) - y) / (ey - y), (x > 0 ? 3 : 2) + ((fixed * 73) % 251) / 256);
      }
    }
    i += 36;
  }
  if (fixed) {
    g.index!.needsUpdate = true;
    // Other shapes in the same export have separate face vertices too.
    g.computeVertexNormals();
    if (screen) g.setAttribute("aScreen", screen);
  }
  return fixed;
}

const stone = `
uniform vec4 uHeritageTime;
varying vec3 vCarving;
varying vec3 vStone;
float stoneHash(vec2 p) {
  vec3 a=fract(p.xyx*vec3(.11,.13,.12));
  a+=dot(a,a.yzx+19.21);
  return fract((a.x+a.y)*a.z);
}
float stroke(float distanceToLine,float width, float aa){
  return 1.-smoothstep(width-aa,width+aa,abs(distanceToLine));
}
vec3 courtyard(vec2 p) {
  vec2 q=p/vec2(.72,1.24);
  vec2 fw=clamp(fwidth(q),vec2(.001),vec2(.25));
  q.y+=.5*mod(floor(q.x),2.);
  vec2 edge=.5-abs(fract(q)-.5);
  float seam=max(stroke(edge.x,.012,fw.x*.57),stroke(edge.y,.009,fw.y*.57));
  float detail=1.-smoothstep(.09,.25,max(fw.x,fw.y));
  float grain=stoneHash(floor(q));
  float flecks=stoneHash(floor(p*53.));
  vec3 base=mix(vec3(.34,.195,.136),vec3(.51,.334,.255),grain);
  // Pale marble inlay along the two long perimeter bands.
  vec2 line=abs(fract((p+vec2(.54,0.))/vec2(6.48,7.44))-.5);
  float band=min(line.x,line.y);
  base=mix(base,vec3(.69,.61,.48),.64*stroke(band,.015,.003+.06*max(fw.x,fw.y)));
  base*=1.-detail*(.42*seam+.1*(flecks-.5));
  return base;
}
`;
const masonry = `
float response=uHeritageTime.x*uHeritageTime.w;
float h=vStone.y;
float localNight=0.;
float isFloor=float(h<.38 && normalWorld.y>.9);
float lightZ=abs(fract(vStone.z/6.66+.5)-.5)*6.66;
float wash=exp(-pow(lightZ/(.67+h*.125),2.))/(1.+.085*h);
float trim=step(.91,diffuseColor.r);
if (isFloor>.5) {
  // Local east face of the screen is x=7.5, including the setback
  // of the courtyard underneath its projecting bays.
  float foot = max(vStone.x-7.5,abs(vStone.z)-22.6);
  diffuseColor.rgb=courtyard(vStone.xz)*mix(.32,1.,smoothstep(.06,1.04,foot));
  localNight=.12*wash*(1.-smoothstep(7.,13.,vStone.x));
} else {
  // A calcite lime border with two thin bands around each setback.
  vec2 stoneUV=vec2(abs(normalWorld.x)>.5?vStone.z:vStone.x,h);
  float band=abs(fract(h/3.2)-.5);
  float aa=clamp(fwidth(h)*.18,.002,.07);
  float lime=stroke(band-.42,.011,aa)+stroke(band-.355,.006,aa);
  float grit=stoneHash(floor(stoneUV*17.))-.5;
  vec3 pink=pow(max(diffuseColor.rgb,vec3(.01)),vec3(1.56,1.87,1.84));
  diffuseColor.rgb=mix(pink,vec3(.89,.765,.56),clamp(trim+.72*lime,0.,1.));
  vec2 block = stoneUV / vec2(1.26,.48);
  block.x += .5*mod(floor(block.y),2.);
  float mineral = stoneHash(floor(block));
  float underEave = smoothstep(2.66,3.18,mod(h,3.2));
  diffuseColor.rgb *= mix(vec3(.80,.74,.71),vec3(1.17,1.12,1.09),mineral);
  diffuseColor.rgb *= (1.+grit*.105-.26*underEave)*mix(.38,1.,smoothstep(.02,.72,h));
  localNight=(.15+.86*wash)*(.91+.09*max(-normalWorld.y,0.));
  if (vCarving.z>1.) {
    // An arched, pierced red sandstone screen over each opening. The
    // perforations converge to their coverage when smaller than a pixel.
    vec2 s = vCarving.xy;
    float bay = fract(vCarving.z);
    float u = s.x*floor(vCarving.z);
    float arch = stoneHash(vec2(floor(u),floor(bay*256.+.5)));
    // Recess each screen under its own projecting cap. Keep the shadow
    // in panel space so grazing views retain the side reveals.
    float reveal = min(s.x,1.-s.x);
    diffuseColor.rgb *= (.71+.48*bay)*(.64+.36*smoothstep(0.,.12,reveal))
      *(1.-.47*smoothstep(.68,1.,s.y));
    float w = clamp(fwidth(u)*.42,.006,.20);
    vec2 p = vec2(fract(u)-.5,max(s.y-.64,0.)*1.46);
    float r = min(.33-length(p), (s.y-.113)*1.5);
    float opening = smoothstep(-w,w,r);
    float frame=stroke(r+.062,.027,w);
    float sill=stroke(s.y-.054,.027,w*.4);
    vec2 lattice = vec2(u*4.,s.y*9.);
    vec2 diamond = fract(vec2(lattice.x+lattice.y,lattice.y-lattice.x))-.5;
    float hole = 1.-smoothstep(.17,.28,length(diamond));
    float density=mix(hole,.41,smoothstep(.02,.10,w));
    vec3 lining=mix(vec3(.012,.009,.016),vec3(.13,.045,.018),arch*arch);
    vec3 carving=mix(vec3(.26,.064,.037)*(.68+.58*bay),lining,density);
    diffuseColor.rgb=mix(diffuseColor.rgb,carving,opening);
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.94,.77,.55),min(1.,frame+sill));
    // Use one seed per actual arch, independent of viewing direction.
    float lit=smoothstep(.37,.78,arch);
    stoneGlow=opening*density*(.014+lit*1.46)*mix(vec3(1.,.36,.09),vec3(1.,.72,.36),bay);
  }
}
`;

export function finishPalace(material: THREE.MeshStandardMaterial, phase: THREE.Vector4) {
  material.customProgramCacheKey = () => "jw-palace-screen-v2";
  material.onBeforeCompile = (shader) => {
    shader.uniforms.uHeritageTime = { value: phase };
    shader.vertexShader = shader.vertexShader
      .replace(
        "#include <common>",
        `#include <common>
attribute vec3 aScreen;
varying vec3 vCarving;
varying vec3 vStone;`,
      )
      .replace(
        "#include <begin_vertex>",
        `#include <begin_vertex>
vStone=position; vCarving=aScreen;`,
      );
    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        `#include <common>
${stone}`,
      )
      .replace(
        "#include <normal_fragment_maps>",
        `#include <normal_fragment_maps>
vec3 normalWorld=normal*mat3(viewMatrix);
vec3 stoneGlow=vec3(0.);
${masonry}`,
      )
      .replace(
        "#include <emissivemap_fragment>",
        `#include <emissivemap_fragment>
totalEmissiveRadiance+=response*(diffuseColor.rgb*vec3(1.12,.59,.27)*localNight+stoneGlow);`,
      );
  };
}
