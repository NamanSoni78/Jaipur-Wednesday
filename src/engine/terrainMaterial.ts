import { asphaltGLSL } from "../game/objects/roadWear";
import { contactGLSL, type Contact } from "./contact";
import { lightFieldGLSL, type NightField } from "./nightField";
import * as THREE from "three";

// Four-by-four 512px tiles in the V2 ground atlas. Compute gradients before
// wrapping. Near the horizon blend toward the tile centre to avoid bleeding
// into the empty atlas rows in coarse mip levels.
const terrainCommon = `
${asphaltGLSL}
varying vec4 vTerrain;
varying vec3 vLandUse;
uniform highp sampler2D uRoadDistance;
uniform bool uAvenues;
uniform int uStonePath;
uniform vec2 uTerrainOrigin;
uniform float uRoadsEnabled;
uniform float uRain;

float jwHash(vec2 p) {
  vec3 p3 = fract(vec3(p.xyx) * vec3(.1031,.11369,.13787));
  p3 += dot(p3, p3.yzx + 19.19);
  return fract((p3.x + p3.y) * p3.z);
}
float jwNoise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f*f*(3.0-2.0*f);
  return mix(mix(jwHash(i),jwHash(i+vec2(1.,0.)),f.x),
             mix(jwHash(i+vec2(0.,1.)),jwHash(i+vec2(1.)),f.x),f.y);
}
#ifdef JW_GROUND_TILES
uniform highp sampler2DArray uGroundLayers;
vec3 terrainTile(vec2 tile, vec2 q) {
  return texture(uGroundLayers, vec3(q, tile.x+4.*tile.y)).rgb;
}
#elif defined(USE_MAP)
vec3 terrainTile(vec2 tile, vec2 q) {
  vec2 dx=dFdx(q), dy=dFdy(q);
  float size=max(length(dx),length(dy));
  float inset=clamp(0.004 + size * 0.6, 0.004, 0.46);
  vec2 p=(tile + mix(vec2(inset),vec2(1.-inset),fract(q)))*0.25;
  float rate=min(1.0,0.25/max(1.e-5,size));
  return textureGrad(map, p, dx*(.25*rate), dy*(.25*rate)).rgb;
}
#else
vec3 terrainTile(vec2 tile, vec2 q) { return vec3(.39,.34,.27); }
#endif

// Dressed Jaipur sandstone paving with staggered joints and occasional
// replacement slabs. Fade the joint lines once smaller than a pixel.
vec3 paving(vec2 p, vec3 aggregate, float detail) {
  vec2 tile=mat2(.959,.283,-.283,.959)*p/vec2(.76,.42);
  // Derivatives across a staggered seam include a half-tile jump.
  // Sample the continuous grid first so joints survive oblique views.
  vec2 footprint=max(fwidth(tile),vec2(.001));
  tile.x+=mod(floor(tile.y),2.)*.5;
  float grain=jwHash(floor(tile));
  vec2 dist=abs(fract(tile)-.5);
  vec2 rim=smoothstep(vec2(.481)-footprint*.42,vec2(.495)+footprint*.42,dist);
  float joint=max(rim.x,rim.y)*(1.-smoothstep(.08,.65,max(footprint.x,footprint.y)));
  vec3 stone=mix(vec3(.26,.258,.241),vec3(.395,.306,.239),grain*detail);
  float relief=1.-smoothstep(.05,.29,max(footprint.x,footprint.y));
  float edge=smoothstep(.42,.49,dist.y)*sign(fract(tile.y)-.5);
  return stone*(.78+aggregate*.62)*(1.-joint*.51+.12*edge*relief);
}
`;

const terrainColor = `
vec2 world=vTerrain.xz;
float viewM=length(vViewPosition);
float nearField=1.-smoothstep(26.,85.,viewM);
float slope=1.-clamp(vTerrain.w,0.,1.);
float broad=jwNoise(world*.022);
float medium=jwNoise(world*.174+vec2(9.77,-23.2));
float grit=jwNoise(world*2.18);
float cover=clamp(.59*broad+.32*medium+.09*grit,0.,1.);
mat2 turn=mat2(.8137,.5812,-.5812,.8137);
vec3 gritColor=terrainTile(vec2(0.,1.),turn*world*.16);
vec3 hardpack=terrainTile(vec2(2.,0.),world*.23);
vec3 loam=terrainTile(vec2(1.,0.),turn*world*.087);
vec3 grass=terrainTile(vec2(3.,0.),world*.132);
vec3 leaves=terrainTile(vec2(1.,1.),turn*world*.24);

vec4 laneTex=texture2D(uRoadDistance,(world-uTerrainOrigin)/400.);
float roadMetres=(laneTex.r*255.-128.)*.03125;
float asphalt=smoothstep(-.60+.42*grit,.08,roadMetres)*uRoadsEnabled;
float shoulder=smoothstep(-3.5+.85*medium,-.52,roadMetres)*uRoadsEnabled;
float outcrop=smoothstep(83.,164.,vTerrain.y);
float scree=smoothstep(.027,.16,slope + .048*(medium-.5)+outcrop*(.025+.14*(broad-.5)));
float grove=vLandUse.y*(1.-scree);
float urban=clamp(vLandUse.x*.87+shoulder,0.,1.)*(1.-scree);
float meadow=smoothstep(.29,.63,cover + grove*.18 - urban*.23 - vLandUse.z*.22 - outcrop*.075);
vec3 dry=loam*vec3(.82,.93,1.04);
vec3 scrub=grass*mix(vec3(.49,.71,.51),vec3(.86,1.14,.72),medium);
vec3 field=mix(dry,scrub,meadow);
field=mix(field,leaves*vec3(.66,.95,.76),grove*(.22+.46*medium));
float strata=sin(vTerrain.y*1.8 + broad*7. + medium*2.6);
vec3 quartzite=mix(gritColor*.76,hardpack*.74,.48+.39*strata)*vec3(1.,.982,.967);
// Break long, bare slopes into dry grass and darker weathered stone.
float erosion=smoothstep(.36,.67,medium*.58+broad*.29+grit*.13);
vec3 bank=mix(scrub*vec3(.74,.79,.57),quartzite,erosion);
vec3 terrain=mix(field,mix(bank,quartzite,smoothstep(.12,.31,slope)),scree);
vec3 worn=mix(hardpack,gritColor,.44)*vec3(.86,.80,.73);
vec3 paved=paving(world,gritColor,nearField);
vec3 urbanGround=mix(worn,paved,smoothstep(.30,.60,cover+.22*shoulder));
float vacant=smoothstep(.36,.83,cover+.09*(grit-.5))*(1.-shoulder);
urbanGround=mix(urbanGround,worn*vec3(.76,.69,.58),.56*vacant);
terrain=mix(terrain,urbanGround,urban);
terrain*=.82+.32*medium+.14*(broad-.5);
// Expose the cut rock where a walk meets a steep bank. Restrict
// plan-view paving to the flat shoulder, preserving the asphalt mask.
float cutRock=smoothstep(.088,.234,slope);
terrain=mix(terrain,mix(gritColor*vec3(.74,.70,.65),paved,urban*.85),shoulder*(1.-cutRock));
// The distance field follows the approach through bends. Dress the
// footway with a sandstone border and a darker run-off band at its lip.
float margin = -roadMetres + .06*(grit-.5);
float border = (1.-smoothstep(.08,.18,abs(margin-1.76)))*urban;
float edging=1.-smoothstep(.02,.066,abs(abs(margin-1.76)-.17));
terrain=mix(terrain,paved*vec3(.87,.51,.39),border*.83);
terrain*=1.-.27*edging*urban*nearField;
terrain*=1.-.29*shoulder*(1.-smoothstep(.13,.42,margin))*(1.-asphalt);
terrain*=.70 + .32*broad + .19*grit*nearField;
terrain*=1.-.38*shoulder*smoothstep(-.75,-.05,roadMetres);
// Continue the street aggregate in world space through joints and bends.
if(uStonePath!=0 && roadMetres<-.66 && laneTex.b<.001){
  float edge=laneTex.g-.5;
  float mask=smoothstep(-.044,.044,edge)*uRoadsEnabled;
  vec3 tint=uStonePath==2 ? vec3(1.02,.39,.28) : vec3(.42,.67,.69);
  vec3 stone=paved*tint*(.79+.34*medium);
  float rim=1.-smoothstep(.037,.067,abs(edge-.081));
  stone=mix(stone,vec3(.34,.224,.145)*(.8+.35*grit),rim*.71);
  terrain=mix(terrain,stone,mask);
}
vec4 roadSample=texture2D(uRoadWear,world/12.);
float stoneGrain=texture2D(uRoadWear,mat2(.8,.6,-.6,.8)*world/3.7).r;
float fleck=.6*(roadSample.r-.5)+.4*(stoneGrain-.5);
// Reliable lanes store offsets in the unused distance channels. Tiles
// without a marked road use R8 or RG8 (blue always zero).
// RGBA8 hardware can quantise a filtered value to the next whole
// byte. Interpolate the two-part offset explicitly for close paint.
float polish=0., markings=0., drain=0.;
vec3 ink=vec3(0.);
float trackFade=1.-smoothstep(65.,123.,viewM);
if (laneTex.b<.001 && laneTex.g>.001 && asphalt>.001) {
  float transverse=max(0.,laneTex.g*2.55-.01);
  polish=lanePolish(transverse,roadSample)*trackFade;
}
if (uAvenues) {
if(laneTex.b>.01 && viewM<126.) {
  ivec2 size=textureSize(uRoadDistance,0);
  // Extend the local linear paint coordinate by half a sample at
  // tile edges. Clamping the offset itself kinks an oblique stripe.
  vec2 coord=(world-uTerrainOrigin)*vec2(size)/400.-.5;
  ivec2 a=clamp(ivec2(floor(coord)),ivec2(0),size-2), b=a+1;
  vec2 f=coord-vec2(a);
  laneTex=mix(mix(texelFetch(uRoadDistance,a,0),texelFetch(uRoadDistance,ivec2(b.x,a.y),0),f.x),
    mix(texelFetch(uRoadDistance,ivec2(a.x,b.y),0),texelFetch(uRoadDistance,b,0),f.x),f.y);
}
float median=(laneTex.g*255.-128.+(laneTex.b*255.-223.)/56.)*.1;
float signedLane=3.75-abs(median);
float alongDash=laneTex.a*(255./48.);
float certainty=smoothstep(.706,.765,laneTex.b)*uRoadsEnabled;
float markAA=clamp(.53*fwidth(median),.01,.41);
float dashAA=clamp(.57*fwidth(alongDash),.03,.69);
float lateral=abs(signedLane);
if(certainty>.001){
  // Two wheel paths per traffic lane. The binder is more reflective
  // towards the middle of a worn track, even in dry weather.
  polish=lanePolish(abs(lateral-1.875),roadSample)*certainty*trackFade;
  float dash=1.-smoothstep(1.25-dashAA,1.25+dashAA,alongDash);
  float line=min(abs(lateral-3.43),lateral+1.-dash);
  float outside=smoothstep(3.,3.25,lateral);
  float coverage=(1.-smoothstep(.067-markAA,.067+markAA,line))*min(1.,.113/markAA);
  // Do not paint the outside gutter through a through-lane.
  float gate=1.-outside*smoothstep(.63,1.31,roadMetres)*step(signedLane,0.);
  float scuff=clamp(.83+(fleck-.31*roadSample.b)*.57,.32,.94);
  gate*=1.-step(3.,signedLane)*smoothstep(3.65,4.82,alongDash);
  markings=coverage*certainty*scuff*gate*(1.-smoothstep(86.,158.,viewM));
  ink=mix(vec3(.65,.638,.54),vec3(.79,.454,.059),step(3.,signedLane));
  float edge=1.-smoothstep(.01,.094+markAA,abs(roadMetres-.136));
  float kerb=(1.-smoothstep(.061,.19+markAA,abs(roadMetres+.208)))*certainty;
  terrain=mix(terrain,paved*(1.12-.39*edge),kerb);
  float walk=(1.-smoothstep(3.7,6.48,-roadMetres))*certainty;
  terrain=mix(terrain,paved*(.905+.18*grit),walk*.72);
  float red=(1.-smoothstep(.06,.134+markAA,abs(roadMetres+1.67)))*walk;
  terrain=mix(terrain,paved*vec3(1.06,.476,.324),red*.75);
  drain=certainty*.58*(1.-smoothstep(.04,.26+markAA,abs(roadMetres-.14)));
  drain+=certainty*.53*(1.-smoothstep(.27,.66,abs(median)))*(1.-smoothstep(3.65,4.82,alongDash));
}
}
vec3 tar=asphaltAt(uRain,polish,1.-smoothstep(14.,65.,viewM),roadSample,fleck);
// Carry the dusty gutter around a turn. Use lateral distance from
// the union instead of outlining each square end of an inset road.
float shoulderWear=(1.-smoothstep(.01,.69,roadMetres+.46*(roadSample.g-.5)+.11*fleck))*trackFade;
if(laneTex.b<.001)tar=mix(tar,vec3(.28,.195,.123)*(.91+fleck),.52*shoulderWear);
tar*=1.-drain;
tar=mix(tar,ink*(1.-.22*uRain),markings);
float damp=clamp(uRain*(.48+medium*.72),0.,1.);
diffuseColor.rgb*=mix(terrain*(1.-.28*damp),tar,asphalt);
if(vLandUse.x<-.5) {
  if(uRoadsEnabled<.5) discard;
  // Worn traffic-yellow and charcoal on opposing bevels of a stone
  // island. Coordinates follow the shared longitudinal station through
  // corners, so the pattern never restarts at a tile or panel end.
  float station=vLandUse.z;
  float edge=abs(vLandUse.y);
  float stepM=clamp(fwidth(station),.003,1.);
  float bay=fract(station*.4);
  float mark=smoothstep(-stepM*.21,stepM*.21,.25-abs(bay-.25));
  mark=mix(mark,.5,smoothstep(.36,1.,stepM));
  float joint=1.-smoothstep(.0,.012+stepM*.23,abs(fract(station*.8+.5)-.5));
  vec3 pigment=mix(vec3(.024,.026,.028),vec3(.72,.414,.039),mark);
  vec3 centre=vec3(.302,.218,.144)*(.74+.42*roadSample.g);
  vec3 finish=mix(centre,pigment,smoothstep(.15,.18,edge));
  float chips=smoothstep(.57,.87,roadSample.r*.58+roadSample.g*.42);
  diffuseColor.rgb=mix(finish,vec3(.29,.252,.198),.65*chips)*(.97+.45*fleck-.34*joint)*(1.-.3*damp);
  markings=1.; asphalt=1.; polish=0.;
}
`;

export function terrainMaterial(
  prototype: THREE.MeshStandardMaterial,
  origin: THREE.Vector2,
  distance: THREE.DataTexture,
  avenues: THREE.IUniform<boolean>,
  rain: THREE.IUniform<number>,
  roads: THREE.IUniform<number>,
  night: NightField,
  contact: Contact,
  aggregate: THREE.DataTexture,
  groundLayers?: THREE.CompressedArrayTexture,
  stonePath=0,
) {
  const material = prototype.clone();
  if (groundLayers) material.defines = { ...material.defines, JW_GROUND_TILES: 1 };
  material.customProgramCacheKey = () => (groundLayers ? "jw-ground-array-v4" : "jw-ground-splat-v4");
  material.onBeforeCompile = (shader) => {
    shader.uniforms.uRoadWear = { value: aggregate };
    night.bind(shader.uniforms);
    contact.bind(shader.uniforms);
    if (groundLayers) shader.uniforms.uGroundLayers = { value: groundLayers };
    shader.uniforms.uTerrainOrigin = { value: origin };
    shader.uniforms.uRoadDistance = { value: distance };
    shader.uniforms.uAvenues=avenues;
    shader.uniforms.uStonePath={value:stonePath};
    shader.uniforms.uRain = rain;
    shader.uniforms.uRoadsEnabled = roads;
    shader.vertexShader = shader.vertexShader
      .replace(
        "#include <common>",
        `#include <common>
varying vec4 vTerrain;
varying vec3 vLandUse;`,
      )
      .replace(
        "#include <begin_vertex>",
        `#include <begin_vertex>
vTerrain = vec4(position, normal.y);
vec2 tile=floor(uv*4.);
float city=float(tile.x==2. && tile.y==0.);
float forest=float(tile.x==1. && tile.y==1.);
float shore=float(tile.x==1. && tile.y==0.);
#ifdef USE_COLOR
  // The terrain worker smooths land-use tints across zone borders.
  float blueRatio=color.b/max(.01,color.g);
  float redRatio=color.r/max(.01,color.g);
  city=mix(city,smoothstep(.745,.938,blueRatio)*smoothstep(.85,1.01,redRatio),.73);
  forest=mix(forest,1.-smoothstep(.66,.95,redRatio),.79);
#endif
vLandUse=uv.x < -30.?vec3(-1.,uv.x+32.,uv.y):vec3(city,forest,shore);`,
      );
    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <map_pars_fragment>",
        `#include <map_pars_fragment>
${terrainCommon}
${contactGLSL}
${lightFieldGLSL}`,
      )
      .replace("#include <map_fragment>", terrainColor + "\ndiffuseColor.rgb *= groundContact(vTerrain.xz);")
      .replace("#include <color_fragment>", "")
      .replace(
        "#include <emissivemap_fragment>",
        `#include <emissivemap_fragment>
totalEmissiveRadiance += diffuseColor.rgb * poolAt(vTerrain.xyz, normal * mat3(viewMatrix));`,
      )
      .replace(
        "#include <roughnessmap_fragment>",
        `#include <roughnessmap_fragment>
roughnessFactor = mix(mix(.93+.05*(broad-.5),.42,damp),mix(asphaltRoughness(uRain,polish,roadSample.g-.16*polish+.2*shoulderWear),.72,markings),asphalt);`,
      )
      .replace(
        "#include <normal_fragment_maps>",
        `
#ifdef USE_NORMALMAP_TANGENTSPACE
  // Surface detail follows the same world axes at all three stream rings.
  vec2 u = world * .235;
  vec2 uDx = dFdx(u), uDy = dFdy(u);
#ifdef JW_GROUND_TILES
  vec3 micro = textureGrad(normalMap,u,uDx,uDy).xyz*2.-1.;
#else
  vec2 packedUV = (vec2(2.,0.)+.015+.97*fract(u))*.25;
  vec3 micro = textureGrad(normalMap,packedUV,uDx*.25,uDy*.25).xyz*2.-1.;
#endif
  vec3 delta = mat3(viewMatrix)*vec3(micro.x,0.,-micro.y);
  normal = normalize(normal+delta*(.11+.18*scree+.08*grit)*nearField*(1.-.85*asphalt));
#endif
vec3 deck=cross(dFdx(vViewPosition),dFdy(vViewPosition));
if(asphalt>.0 && dot(deck,deck)>1e-14){
  vec2 slopeNoise=(vec2(roadSample.r,stoneGrain)-.5)*(.068-.04*uRain)*(1.-.45*polish)*(1.-smoothstep(14.,65.,viewM));
  vec3 gritNormal=mat3(viewMatrix)*vec3(slopeNoise.x,0.,slopeNoise.y);
  // The DEM already carries eight-metre centred normals. Reflecting
  // against flat triangle normals draws diagonal patches in the sun.
  // A narrow stone median keeps its actual bevel and vertical sides.
  vec3 surfaceN=vLandUse.x<-.5 ? normalize(deck) : normal;
  normal=normalize(mix(normal,surfaceN+gritNormal,asphalt));
}`,
      );
  };
  return material;
}
