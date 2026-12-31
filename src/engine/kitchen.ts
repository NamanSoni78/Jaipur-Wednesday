import * as T from "three";
import { kitchenMesh } from "./kitchenMesh";
import { portal, type KitchenState } from "./kitchenPlan";
import { stamp } from "./roomMesh";

// Teak pocket door. Both rooms use the same carving and hardware.
// The recess runs into the open side of the wall, inside its thickness.
export const doorFinish = `
vec3 pocketFront(vec2 p, vec3 tint){
  vec2 q=vec2(p.x*.742,p.y/2.36);
  vec2 grid=abs(fract(q*vec2(2.,3.))-.5);
  float edge=max(grid.x,grid.y);
  float trim=abs(edge-.392);
  float aa=min(.038,max(.002,fwidth(edge)));
  float shine=1.-smoothstep(.004,.006+aa,trim);
  float reveal=1.-smoothstep(.006,.016+aa,abs(edge-.32));
  vec3 wood=tint*(.78+.08*sin(p.x*132.+sin(p.y*9.))+.23*smoothstep(.34,.38,edge)-.38*reveal);
  float plate=1.-smoothstep(.0,.005+aa,max(abs(p.x-.121)-.028,abs(p.y-.01)-.144));
  float pull=1.-smoothstep(.0,.005+aa,max(abs(p.x-.119)-.011,abs(p.y-.01)-.106));
  return mix(wood,vec3(.81,.42,.093)*(1.-.87*pull),max(shine*.63,plate));
}
`;

const vertexShader = `
  attribute vec4 roomPattern;
  uniform float uSlide, uRack;
  varying vec3 roomPoint, surfaceN, base;
  flat varying float kind;
  void main(){
    vec3 p=position;
    kind=roomPattern.z;
    if(kind==${stamp.pocket}.) p.z-=uSlide*${portal.slide};
    if(kind==${stamp.rack}.) p.y=mix(p.y,2.779-(2.776-p.y)*.063,uRack);
    roomPoint=p;
    surfaceN=normal;
    base=color;
    gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
  }
`;

const fragmentShader = `
  varying vec3 roomPoint, surfaceN, base;
  flat varying float kind;
  uniform float uSlide, uRack, uNight, uLamp, uWork, uFlow, uTime, uSeed;
  ${doorFinish}
  float hash21(vec2 p){
    vec3 a=fract(p.xyx*vec3(.1031,.11369,.13787));
    a+=dot(a,a.yzx+19.19);
    return fract((a.x+a.y)*a.z);
  }
  float noise21(vec2 p){
    vec2 u=floor(p), f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash21(u),hash21(u+vec2(1,0)),f.x),
               mix(hash21(u+vec2(0,1)),hash21(u+vec2(1)),f.x),f.y);
  }
  float band(float v,float radius,float aa){
    return 1.-smoothstep(max(0.,radius-aa),radius+aa,abs(v));
  }
  float shadow(vec2 p,vec2 halfSize,float blur){
    return 1.-smoothstep(0.,blur,length(max(abs(p)-halfSize,0.)));
  }
  float boxDistance(vec2 p,vec2 extent){
    vec2 d=abs(p)-extent;
    return max(d.x,d.y);
  }
  // Backdrop through the kitchen window. The two rows see distinct
  // parallax with the actual view direction and take their light from
  // the active sky. All calculations stay in the room draw.
  vec3 courtyard(vec3 p, vec3 view){
    vec2 ray=-view.xy/max(.1,view.z);
    vec3 day=mix(vec3(.95,.697,.42),vec3(.21,.49,.861),smoothstep(-.3,.69,ray.y));
    vec3 sky=mix(day,vec3(.021,.030,.086),uNight);
    for(int i=0; i<2;i++){
      vec2 wall=p.xy+ray*(i==0?16.:6.5);
      float x=wall.x/(i==0?4.:3.)+uSeed*19.;
      float seed=hash21(vec2(floor(x),i));
      float y=wall.y-((i==0?1.25:.65)+seed*(i==0?3.6:1.53));
      vec2 bay=fract(vec2(x*4.,y*.51));
      float pane=(1.-smoothstep(.172,.198,abs(bay.x-.5)))*band(bay.y-.49,.193,.023);
      vec3 render=mix(vec3(.65,.22,.094),vec3(.94,.69,.362),seed);
      float edge=band(y,.074,.019);
      render*=.93+.37*edge-.4*band(y+.17,.082,.026);
      vec3 lit=mix(vec3(.082,.043,.028),vec3(.87,.393,.136),uNight*step(.38,seed));
      render=mix(render*(1.-.959*uNight),lit,pane);
      sky=mix(sky,render,1.-smoothstep(-.012,.032,y));
    }
    return sky;
  }
  void main(){
    vec3 p=roomPoint, n=normalize(surfaceN), view=normalize(cameraPosition-p);
    vec3 col=base;
    float day=1.-uNight;
    vec2 uv=abs(n.y)>.61?p.xz:vec2(abs(n.z)>.66?p.x:p.z,p.y);
    float aa=clamp(length(fwidth(uv))*.47,.0001,.11);
    vec3 emission=vec3(0.);
    float grain=hash21(floor(uv*237.))-.5;
    float fleck=hash21(floor(uv*69.))-.5;
    float spec=.03;
    vec3 woodDye=mix(vec3(.94,.96,.83),vec3(.68,1.11,1.18),uSeed);
    if(kind==${stamp.pocket}.) {
      col=pocketFront(vec2(p.z-${portal.z}+uSlide*${portal.slide}+.676,p.y-1.18),base);
    }else if(kind==${stamp.oak}. || kind==${stamp.rack}. || kind==${stamp.dinner}.) {
      vec2 board=abs(n.y)>.6 ? uv.yx:uv;
      float wave=board.x*167.+3.1*sin(board.x*16.+sin(board.y*3.));
      float stripe=sin(wave)+.49*sin(wave*1.46);
      col*=1.+.081*stripe*(1.-smoothstep(.005,.023,aa))+.07*grain+.12*fleck;
      spec=.17;
      if(col.b>col.r)col*=woodDye;
      if(kind==${stamp.rack}.){
        float groove=abs(fract(p.y*24.)-.5)/24.;
        col*=.96-.54*band(groove,.0018,aa);
        float pull=max(abs(p.z-.04)-.17,abs(p.y-mix(1.82,2.724,uRack))-.018);
        col=mix(col,vec3(.868,.47,.093),1.-smoothstep(-aa,aa,pull));
      }
      if(kind==${stamp.dinner}. && n.y>.9 && p.y<.849){
        vec2 q=abs(p.xz-vec2(6.39,1.959));
        float plate=length(q-vec2(.465,.068));
        col*=(.53+.47*smoothstep(.144,.223,plate))*(.64+.36*smoothstep(.219,.26,q.x));
      }
    }else if(kind==${stamp.kFloor}.) {
      vec2 tile=p.xz*vec2(1.46,1.42);
      tile.x+=mod(floor(tile.y),2.)*.5;
      vec2 joint=.5-abs(fract(tile)-.5);
      float seam=min(joint.x,joint.y);
      col*=.84+.126*hash21(floor(tile))+.082*fleck+.088*grain;
      col*=1.-.67*band(seam,.0055,aa);
      vec2 local=abs(p.xz-vec2(6.39,1.959));
      float table=shadow(local,vec2(.69,.46),.53);
      float feet=shadow(local-vec2(.66,.346),vec2(.034),.18);
      float seat=shadow(p.xz-vec2(6.39,2.754),vec2(.79,.19),.29);
      col*=(1.-.56*table)*(1.-.76*feet)*(1.-.66*seat);
      col*=.19+.81*smoothstep(-1.35,-.859,p.z);
      col*=1.-.83*shadow(p.xz-vec2(8.18,.019),vec2(.362,1.325),.38);
      col*=1.-.82*shadow(p.xz-vec2(3.55,-.16),vec2(.34,1.30),.34);
      spec=.095;
    }else if(kind==${stamp.ceramic}.) {
      spec=.3;
      if(p.y>1.12 && (p.z< -1.928 || p.x>8.423)){
        vec2 tile=fract(uv*5.45)-.5;
        vec2 leaf=abs(tile);
        float pitch=clamp(aa*5.45,.002,.24);
        float mortar=1.-smoothstep(.011,.024+pitch,.5-max(leaf.x,leaf.y));
        float edge=band(leaf.x+leaf.y-.44,.021,pitch);
        float bud=length(vec2(min(leaf.x,leaf.y)*1.7,max(leaf.x,leaf.y)-.24));
        float paint=1.-smoothstep(.119-pitch,.143+pitch,bud);
        vec3 oxide=mix(vec3(.016,.109,.204),vec3(.021,.274,.219),uSeed);
        col=mix(col,oxide,max(edge*.81,paint));
        col=mix(col,vec3(.861,.433,.119),1.-smoothstep(.045,.115+pitch,length(tile)));
        col*=1.-.49*mortar;
      }else if(p.y<.905 && n.y>.9 && p.z>1.87){
        float r=length(vec2(abs(p.x-6.39)-.465,p.z-2.027));
        col=mix(col,vec3(.107,.312,.347),band(r-.125,.006,aa));
      }
    }else if(kind==${stamp.granite}.){
      float vein=noise21(uv*6.);
      col*=.63+.35*grain+.37*fleck+.51*vein;
      col+=vec3(.058)*band(vein-.54,.024,.012);
      col*=1.-.69*shadow(p.xz-vec2(6.85,-1.63),vec2(.642,.248),.097);
      spec=.36;
    }else if(kind==${stamp.copper}. || kind==${stamp.bowl}. || kind==${stamp.iron}.){
      vec3 r=reflect(-view,n);
      float glint=band(r.y-.18,.115,.17)+.54*band(r.y+.31,.023,.08);
      float fine=.5+.5*sin((p.y+fleck*.001)*1080.);
      col*=.51+.089*fine+.55*glint+.28*r.y;
      emission+=vec3(.195,.164,.137)*glint*(day+.53*uLamp);
      spec=kind==${stamp.iron}.?.23:1.14;
      if(kind==${stamp.bowl}. && uFlow>.5){
        float d=length(p.xz-vec2(4.87,-1.661));
        emission+=vec3(.069,.131,.179)*(.6+.38*sin(123.*d-13.*uTime));
      }
    }else if(kind==${stamp.stream}.) {
      if(uFlow<.5)discard;
      emission=vec3(.23,.36,.421)*(.75+.28*sin(86.*p.y+33.*uTime));
      spec=.83;
    }else if(kind==${stamp.clothRunner}.) {
      vec2 q=abs(p.xz-vec2(6.39,1.959));
      float diamond=abs(fract(q.x*8.)-.5)+abs(fract(q.y*8.)-.5);
      float line=max(band(diamond-.371,.039,aa*8.),band(q.x-.195,.007,aa));
      col=mix(col,vec3(.963,.706,.325),line);
      col*=.77+.29*grain+.156*fleck;
      col*=.31+.69*smoothstep(.092,.227,length(q));
    }else if(kind==${stamp.glass}.){
      float paper=band(p.y-1.903,.054,.004);
      col=mix(col,vec3(.84,.669,.411),paper);
      spec=.58;
    }else if(kind==${stamp.light}.) {
      emission=uLamp*vec3(2.41,1.628,.809);
    }else if(kind==${stamp.work}.) {
      emission=uWork*vec3(1.83,1.46,1.09);
    }
    float walls=min(abs(p.z+2.),min(3.6-p.z,min(p.x-3.30,8.5-p.x)));
    float ceiling=3.4-p.y;
    float ambient=.63+.37*smoothstep(.0,.38,min(abs(walls),ceiling));
    // Under the cabinets and across the stone return, keep a contact
    // line where the upper units meet the printed backsplash.
    if(kind==${stamp.ceramic}. && p.y>1.12){
      float shade=smoothstep(1.38,1.83,p.y)*step(4.1,abs(p.x-4.87)*5.);
      ambient*=.88-.44*shade;
    }
    if(kind==${stamp.oak}. && p.y<.88) {
      ambient*=.67+.33*smoothstep(.09,.44,p.y);
      col*=1.-.38*smoothstep(.75,.89,p.y);
    }
    if(n.y<.5)ambient*=.49+.51*smoothstep(.015,.33,p.y);
    vec3 fill=vec3(.14,.095,.079)*uNight + vec3(.463,.437,.409)*day;
    fill+=vec3(1.,.733,.471)*(.19*uLamp+.06*uWork);
    vec3 direct=vec3(0.);
    vec3 warm=vec3(1.,.689,.362);
    vec3 lamp=vec3(6.39,2.289,1.959)-p;
    vec3 light=normalize(lamp);
    float energy=uLamp*(.26+1.87*max(0.,light.y))/(1.+.51*dot(lamp,lamp));
    direct+=warm*max(.0,dot(n,light))*energy;
    vec3 gloss=warm*energy*pow(max(.0,dot(normalize(light+view),n)),32.);
    vec3 sky=vec3(4.87,2.14,-2.295)-p;
    float blue=day*2.69/(1.+.35*dot(sky,sky));
    direct+=vec3(.761,.88,1.)*blue*max(0.,dot(n,normalize(sky)));
    vec3 workLight=vec3(clamp(p.x,3.81,7.97),1.67,-1.456)-p;
    float workGlow=uWork*1.04*(1.-smoothstep(.28,1.315,length(workLight)));
    direct+=vec3(1.,.836,.565)*workGlow*(.19+.81*max(0.,dot(n,normalize(workLight))));
    gloss+=workGlow*pow(max(.0,dot(n,normalize(normalize(workLight)+view))),32.);
    // Project the window and bars. The sill, side walls and tabletop
    // block direct sun. Give the grille a wider penumbra across the floor.
    vec2 back=p.xy-(p.z+1.93)*vec2(.317,-.624)-vec2(4.87,1.947);
    float mask=1.-smoothstep(-.057,.027,boxDistance(back,vec2(.851,.79)));
    float d=abs(fract(back.x/.2175+.5)-.5)*.2175;
    float width=.007+.005*max(.0,p.z+1.89);
    float bars=1.-.83*band(min(d,abs(back.y+.26)),.011,width);
    float incoming=day*max(.0,dot(n,normalize(vec3(-.317,.624,-1.))));
    direct+=vec3(1.82,1.438,.945)*incoming*mask*bars;
    float shaded=1.;
    if(p.y<.028){
      vec2 ray=p.xz+(vec2(6.39,1.959)-p.xz)*.34;
      shaded*=1.-.75*shadow(ray-vec2(6.39,1.959),vec2(.799,.442),.135);
    }
    vec3 rgb=col*(fill*ambient+direct*shaded)+spec*gloss+emission;
    if(kind==${stamp.window}.)rgb=courtyard(p,view);
    gl_FragColor=vec4(max(rgb,vec3(0.)),1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

export function diningKitchen() {
  const uniforms = {
    uSlide: { value: 0 },
    uRack: { value: 0 },
    uNight: { value: 0 },
    uLamp: { value: 1 },
    uWork: { value: 0 },
    uFlow: { value: 0 },
    uTime: { value: 0 },
    uSeed: { value: 0 },
  };
  const material = new T.ShaderMaterial({ vertexShader, fragmentShader, uniforms, vertexColors: true });
  const mesh = new T.Mesh(kitchenMesh(), material);
  mesh.name = "Dining kitchen";
  return {
    mesh,
    light(state: KitchenState, night: number, slide: number, cabinet: number, seed: number, time: number) {
      uniforms.uSlide.value = slide;
      uniforms.uRack.value = cabinet;
      uniforms.uNight.value = night;
      uniforms.uLamp.value = Number(state.lamp);
      uniforms.uWork.value = Number(state.work);
      uniforms.uFlow.value = Number(state.tap);
      uniforms.uTime.value = time;
      uniforms.uSeed.value = seed;
    },
    dispose() {
      mesh.removeFromParent();
      mesh.geometry.dispose();
      material.dispose();
    },
  };
}
