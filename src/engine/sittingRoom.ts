import { plans, houseStyle, type Plan } from "./roomPlan";
import * as T from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

// One reusable room in local metres. Static pieces share geometry and one
// instanced draw per shape, independent of the number of entrances streamed.
export function sittingRoom() {
  const scene = new T.Scene();
  const material = new T.MeshLambertMaterial();
  const rugBlue = { value: new T.Color() };
  const layout = { value: 0 };
  const reading = { value: 0 };
  const sun = { value: 1 };
  // Room-space grain and analytical occlusion for this fixed layout.
  // Reuse the Lambert pass, including on low tiers without screen-space AO.
  material.onBeforeCompile = (shader) => {
    shader.uniforms.rugBlue = rugBlue;
    shader.uniforms.layoutId = layout;
    shader.uniforms.readingLamp = reading;
    shader.uniforms.roomSun = sun;
    shader.vertexShader =
      "varying vec3 roomPos; flat varying float decor; varying vec2 motif;\n" +
      shader.vertexShader.replace(
        "#include <begin_vertex>",
        `
      #include <begin_vertex>
      // Instance dimensions are measured before rotation so the
      // embroidery follows the tilted cushion, including when seated.
      vec3 size=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));
      decor=0.;
      motif=position.zy;
      if(normal.y>.99 && abs(size.x-3.21)<.001 && abs(size.z-4.26)<.001) decor=1.;
      if(normal.y>.99 && abs(size.x-6.4)<.001 && abs(size.z-7.2)<.001) decor=2.;
      if(abs(normal.x)>.99 && abs(size.y-1.19)<.001 && abs(size.z-1.54)<.001) decor=3.;
      if(abs(size.x-.24)<.001 && abs(size.y-.54)<.001 && abs(size.z-.51)<.001) decor=4.;
      // Exposed binding faces only. Side covers keep the base dye.
      if(normal.x<-.99 && abs(size.x-.30)<.001 && abs(size.z-.118)<.001) decor=5.;
      if(abs(size.x-.47)<.001 && abs(size.y-.27)<.001 && abs(size.z-.47)<.001) decor=6.;
      if(normal.y>.99 && abs(size.x-.28)<.001 && abs(size.z-.38)<.001) decor=7.;
      if(abs(size.x-1.5)<.001 && abs(size.z-2.17)<.001) decor=8.;
      if(abs(size.x-.48)<.001 && abs(size.y-.34)<.001 && abs(size.z-.48)<.001) decor=9.;
      if(normal.x<-.96 && abs(size.x-.17)<.001 && abs(size.y-1.63)<.001) decor=10.;
      if(abs(size.x-.53)<.001 && abs(size.z-.94)<.001) decor=11.;
      if(normal.y>.99 && abs(size.x-1.27)<.001 && abs(size.z-1.86)<.001) decor=12.;
      if(abs(size.x-.32)<.001 && abs(size.y-.31)<.001) decor=13.;
      if(abs(size.x-.32)<.001 && abs(size.y-.76)<.001) decor=14.;
      if(abs(normal.z)>.99 && abs(size.x-1.15)<.001 && abs(size.y-.63)<.001){
        decor=15.; motif=position.xy;
      }
      if(abs(size.x-.118)<.001 && abs(size.y-.12)<.001){
        decor=normal.y>.99 ? 16. : 17.;
        motif=normal.y>.99 ? position.xz : position.xy;
      }
      roomPos=(instanceMatrix*vec4(position,1.)).xyz;
    `,
      );
    shader.fragmentShader =
      `
      varying vec3 roomPos; flat varying float decor; varying vec2 motif;
      uniform vec3 rugBlue;
      uniform float roomSun,layoutId,readingLamp;
      float fibre(vec2 p){
        vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
        q+=dot(q,q.yzx+33.33);
        return fract((q.x+q.y)*q.z);
      }
      float shadeBox(vec2 p,vec2 extent,float softness){
        return 1.-smoothstep(0.,softness,length(max(abs(p)-extent,0.)));
      }
    ` +
      shader.fragmentShader
        .replace(
          "#include <color_fragment>",
          `
      #include <color_fragment>
      vec3 p=roomPos;
      // Block print on the continuous inner rug. Marker is per instance,
      // so adjacent floor slabs and furniture never receive the pattern.
      if(decor==1.){
        vec2 cell=p.xz/vec2(.44,.45);
        vec2 index=floor(cell+.5);
        vec2 uv=abs(cell-index);
        float diamond=uv.x+uv.y;
        float aa=clamp(fwidth(diamond)*.52,.004,.09);
        vec3 dye=mix(vec3(.89,.47,.14),vec3(.78,.25,.069),mod(index.x+index.y,2.));
        vec3 thread=mix(dye,rugBlue,1.-smoothstep(.26-aa,.26+aa,diamond));
        float petal=length(uv-vec2(.076,.076));
        float stitch=min(diamond-.081,petal-.043);
        thread=mix(thread,vec3(1.,.76,.47),1.-smoothstep(-aa,aa,stitch));
        float outline=1.-smoothstep(.008,.008+aa,abs(diamond-.447));
        vec3 field=mix(diffuseColor.rgb,dye,.64*outline);
        diffuseColor.rgb=mix(field,thread,1.-smoothstep(.376-aa,.376+aa,diamond));
      }
      if(decor==2.){
        // One floor slab. Keep the original 80 cm grid, using filtered
        // joints instead of drawing the hidden sides of 72 tiles.
        vec2 uv=(p.xz+vec2(3.2,3.6))/.8;
        vec2 edge=abs(fract(uv)-.5);
        vec2 aa=clamp(fwidth(uv)*.5,.0005,.1);
        vec2 joint=smoothstep(.494-aa,.496+aa,edge);
        diffuseColor.rgb*=.84+.25*fibre(floor(uv));
        diffuseColor.rgb*=1.-.57*max(joint.x,joint.y);
      }
      if(decor==3.){
        // Miniature landscape with two ridges and domed pavilions.
        vec2 uv=motif*vec2(sign(p.x),1.);
        float aa=clamp(length(fwidth(uv)),.002,.028);
        float sunDisk=length(uv-vec2(.18,.14));
        vec3 sky=mix(vec3(.89,.34,.13),diffuseColor.rgb,smoothstep(-.17,.43,uv.y));
        sky=mix(sky,vec3(1.,.77,.29),1.-smoothstep(.118-aa,.118+aa,sunDisk));
        float farHill=.08*sin(uv.x*8.)-.05+.032*cos(uv.x*21.);
        sky=mix(sky,vec3(.37,.128,.084),smoothstep(-aa,aa,farHill-uv.y));
        float nearHill=.051*cos(uv.x*9.)-.174+.04*sin(uv.x*14.);
        sky=mix(sky,vec3(.096,.042,.034),smoothstep(-aa,aa,nearHill-uv.y));
        float tower=abs(fract(uv.x*5.+.5)-.5)*.2;
        float height=.04-.27*abs(uv.x);
        float dome=length(vec2(tower,max(uv.y-height,0.)))-.069;
        float hall=max(dome,max(abs(uv.x)-.47,-.37-uv.y));
        float arch=length(vec2(tower,max(uv.y-height+.083,0.)));
        float shadow=1.-smoothstep(.032-aa,.032+aa,arch);
        vec3 paint=mix(vec3(.84,.39,.16),vec3(.16,.045,.026),shadow);
        paint=mix(paint,vec3(1.,.78,.37),1.-smoothstep(.005,.009+aa,abs(uv.y-height+.014)));
        sky=mix(sky,paint,1.-smoothstep(-aa,aa,hall));
        diffuseColor.rgb=mix(sky,vec3(.055,.14,.17),1.-smoothstep(-.4,-.34,uv.y));
      }
      if(decor==16.){
        // Shade the tea on the cup cap, without a second closed cylinder.
        float r=length(motif);
        float aa=clamp(fwidth(r),.002,.09);
        vec3 tea=mix(vec3(.125,.036,.012),vec3(.044,.009,.003),smoothstep(.33,.43,r));
        diffuseColor.rgb=mix(tea,diffuseColor.rgb,smoothstep(.409-aa,.426+aa,r));
      }
      if(decor==17.){
        float band=1.-smoothstep(.025,.049+fwidth(motif.y),abs(abs(motif.y)-.32));
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.014,.17,.19),band);
      }
      if(decor==15.){
        vec2 uv=abs(motif);
        float edge=min((.5-uv.x)*1.15,(.5-uv.y)*.63);
        float aa=clamp(fwidth(edge),.001,.03);
        float groove=abs(abs(edge-.067)-.016);
        diffuseColor.rgb*=.66+.34*smoothstep(.005,.018+aa,groove);
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.76,.39,.094),1.-smoothstep(.003,.006+aa,abs(edge-.067)));
      }
      if(decor==14.){
        vec2 uv=abs(motif);
        float aa=clamp(length(fwidth(uv)),.002,.045);
        float edge=max(uv.x,uv.y);
        float welt=1.-smoothstep(.005,.008+aa,abs(edge-.399));
        float tuft=length(uv-vec2(.205,.19));
        diffuseColor.rgb*=.65+.35*smoothstep(.0,.10,min(.5-edge,tuft));
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.81,.47,.15),.64*welt);
      }
      if(decor==4.){
        vec2 uv=abs(motif);
        float aa=clamp(length(fwidth(uv)),.002,.04);
        float hem=abs(max(uv.x,uv.y)-.399);
        float petal=length(vec2(max(uv.x,uv.y)-.16,min(uv.x,uv.y)*1.55));
        float ink=min(hem,min(abs(petal-.103),abs(length(uv)-.312)));
        diffuseColor.rgb*=.68+.32*smoothstep(.0,.13,.5-max(uv.x,uv.y));
        diffuseColor.rgb=mix(diffuseColor.rgb,rugBlue,.78*(1.-smoothstep(.007,.011+aa,ink)));
      }
      if(decor==12.){
        // Rosewood grain, brass stringing and rosettes on the tea table.
        vec2 top=abs(p.xz);
        float grain=sin(p.x*136.+sin(p.z*12.+p.x*8.)*.85);
        float rim=min(.635-top.x,.93-top.y);
        float line=abs(abs(rim-.078)-.017);
        vec2 corner=top-vec2(.482,.777);
        float flower=abs(length(corner)-.058-.012*cos(8.*atan(corner.y,corner.x)));
        float edge=min(line,flower);
        float ink=1.-smoothstep(.003,.005+clamp(fwidth(edge),.001,.022),edge);
        diffuseColor.rgb=mix(diffuseColor.rgb*(.94+.09*grain),vec3(.77,.44,.12),ink);
      }
      if(decor==13.){
        float stripe=abs(abs(p.y-.728)-.069);
        float border=1.-smoothstep(.006,.009+fwidth(p.y),stripe);
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.91,.74,.36),border);
      }
      if(decor==10.){
        // Recessed rosewood panels and brass arch inlays, aligned to the
        // long axis of the bed. Keep the lower rail behind the pillows.
        vec2 wood=vec2(p.z+.96,p.y-1.14);
        vec2 inset=vec2(fract(wood.x/.37+.5)-.5,wood.y);
        float arch=max(-inset.y-.24,length(vec2(inset.x*.37,max(0.,inset.y-.135)))-.143);
        float aa=clamp(fwidth(arch),.001,.016);
        float bead=1.-smoothstep(.003,.006+aa,abs(arch-.011));
        float groove=1.-smoothstep(.002,.009+aa,abs(arch+.009));
        float edge=1.-smoothstep(.005,.01+aa,abs(abs(wood.y-.04)-.37));
        float cut=1.-smoothstep(.89,.93,abs(wood.x));
        float grain=sin(wood.x*208.+sin(wood.y*12.+wood.x*10.)*1.8);
        diffuseColor.rgb*=1.+.11*grain-.33*cut*(1.-smoothstep(-.02,.01,arch))-.28*cut*groove;
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.81,.4,.089),max(cut*bead,edge)*.91);
      }
      if(decor==11.){
        float hem=abs(abs(motif.x)-.398);
        float piping=1.-smoothstep(.006,.01+fwidth(hem),hem);
        diffuseColor.rgb=mix(diffuseColor.rgb,rugBlue,piping*.78);
        diffuseColor.rgb*=.65+.35*smoothstep(-.5,.05,motif.y);
      }
      if(decor==8.){
        // Diamond quilting, block-printed flowers and a woven edge.
        vec2 sheet=p.xz-vec2(1.47,-.96);
        vec2 stitch=vec2(sheet.x+sheet.y,sheet.x-sheet.y)*4.;
        vec2 seam=abs(fract(stitch)-.5);
        float aa=clamp(length(fwidth(stitch))*.42,.01,.22);
        float channel=max(seam.x,seam.y);
        vec2 flower=abs(fract(sheet*4.)-.5);
        float petal=length(vec2(max(flower.x,flower.y)-.215,min(flower.x,flower.y)*1.65));
        float ink=1.-smoothstep(.082,.105+aa,petal);
        float hem=min(.75-abs(sheet.x),1.085-abs(sheet.y));
        float trim=1.-smoothstep(.007,.009+aa*.19,abs(hem-.065));
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.83,.55,.24),max(trim,ink*.67));
        diffuseColor.rgb*=1.08-.38*smoothstep(.433-aa,.5+aa,channel);
        diffuseColor.rgb*=.70+.30*smoothstep(.0,.11,hem);
      }
      if(decor==7.){
        // Ruled ledger, red margin and broken ink strokes on each page.
        vec2 page=vec2(abs(p.x),p.z+.52);
        vec2 pen=page*vec2(80.,29.);
        vec2 aa=clamp(fwidth(pen),.01,1.);
        float margin=1.-smoothstep(.06,.1+aa.x,abs(pen.x-4.));
        float field=step(.068,page.x)*step(page.x,.25)*step(abs(page.y),.148);
        float stroke=abs(fract(pen.y)-.5);
        float ink=step(.27,fibre(floor(pen)))*(1.-smoothstep(.055,.11+aa.y,stroke));
        diffuseColor.rgb*=.52+.48*smoothstep(0.,.036,page.x);
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.44,.05,.018),margin*.74);
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.042,.026,.021),ink*field*(1.-aa.y));
      }
      if(decor==5.){
        vec2 uv=abs(motif);
        float aa=clamp(fwidth(motif.y),.002,.08);
        float ribs=min(abs(uv.y-.38),abs(uv.y-.32));
        float gild=1.-smoothstep(.009,.014+aa,ribs);
        float inset=1.-smoothstep(.21,.28,uv.x);
        float plate=inset*(1.-smoothstep(.08,.1+aa,abs(motif.y-.122)));
        vec3 leather=diffuseColor.rgb*(.52+.6*(1.-smoothstep(.14,.49,uv.x)));
        leather*=.67+.33*smoothstep(-.5,-.24,motif.y);
        diffuseColor.rgb=mix(leather,vec3(.89,.49,.135),.81*max(gild,plate));
      }
      if(layoutId==1. && p.x>2.62 && p.x<3.14 && p.z>-2.55 && p.z<1.66){
        float shelf=fract((p.y-.29)/.495);
        float shade=smoothstep(.63,1.,shelf);
        diffuseColor.rgb*=1.-.45*shade-.16*smoothstep(2.65,2.97,p.x);
      }
      if(layoutId==1. && p.y>.61 && p.y<.84 && abs(p.x)<1.01 && abs(p.z+.67)<.48){
        float grain=sin(p.z*164.+sin(p.x*9.)*.7+sin(p.z*31.)*1.9);
        float foot=smoothstep(.125,.188,length(p.xz-vec2(-.72,-.84)));
        diffuseColor.rgb*=(.94+.075*grain)*(.36+.64*foot);
      }
      vec2 st=vec2(p.x+p.z,p.y+p.z*.73);
      float grain=fibre(floor(st*285.));
      float fleck=fibre(floor(st*89.));
      float weave=sin(st.y*310.)*sin(st.x*230.);
      diffuseColor.rgb*=.81+.24*grain+.13*fleck+.055*weave;
      vec2 wall=vec2(3.2,3.6)-abs(p.xz);
      float corner=min(max(wall.x,wall.y),min(max(wall.x,min(p.y,3.4-p.y)),max(wall.y,min(p.y,3.4-p.y))));
      diffuseColor.rgb*=.58+.42*smoothstep(.02,.5,corner);
      if(p.y<.08){
        float table=shadeBox(p.xz,vec2(.61,.89),.48);
        float feet=shadeBox(abs(p.xz)-vec2(.53,.73),vec2(.05),.16);
        float seat=shadeBox(vec2(abs(p.x)-2.45,p.z+.46),vec2(.54,1.86),.32);
        if(layoutId>.5){
          seat=shadeBox(vec2(p.x+2.45,p.z+.46),vec2(.54,1.86),.32);
          if(layoutId<1.5){
            vec2 desk=p.xz+vec2(0.,.67);
            table=max(shadeBox(desk,vec2(.92,.38),.51),shadeBox(p.xz-vec2(2.87,-.44),vec2(.23,2.09),.24));
            feet=shadeBox(abs(desk)-vec2(.86,.32),vec2(.05),.16);
          }else{
            table=shadeBox(p.xz-vec2(1.91,-.96),vec2(1.17,1.09),.26);
            feet=shadeBox(p.xz-vec2(2.72,.96),vec2(.33,.34),.18);
          }
        }
        float shade=(1.-.66*table)*(1.-.84*feet)*(1.-.82*seat);
        vec2 light=vec2(p.x-.29*(p.z+3.43),(p.z+3.43)*.52);
        light.x-=1.7*clamp(floor(light.x/1.7+.5),-1.,1.);
        vec2 grid=abs(fract((light-vec2(0.,1.64))/vec2(.158,.185)+.5)-.5);
        float beam=shadeBox(light-vec2(0.,1.65),vec2(.54,.79),.09)*smoothstep(.03,.22,min(grid.x,grid.y));
        diffuseColor.rgb*=shade*(1.+roomSun*beam*vec3(1.5,1.26,.84));
      }
      if(layoutId<.5&&p.y>.53&&p.y<.57)
        diffuseColor.rgb*=.35+.65*smoothstep(.36,.48,length(p.xz-vec2(0.,-.16)));
    `,
        )
        .replace(
          "#include <emissivemap_fragment>",
          `#include <emissivemap_fragment>
        if(readingLamp>.5 && layoutId==2.){
          // Warm fabric shade and separate pools on the cabinet and
          // adjacent plaster. No extra light, shadow map or draw call.
          vec3 rel=roomPos-vec3(2.7,1.4,.96);
          if(decor==9.){
            float ribs=cos(24.*atan(rel.x,rel.z));
            totalEmissiveRadiance+=vec3(2.3,1.04,.29)*(.91+.09*ribs);
          }
          float pool=1.-smoothstep(.16,.64,length(rel.xz));
          float wall=1.-smoothstep(.15,1.05,length(rel.yz));
          float spill=roomPos.x>3.11 ? wall : pool*step(.76,roomPos.y)*step(roomPos.y,1.2);
          totalEmissiveRadiance+=diffuseColor.rgb*vec3(2.6,1.24,.39)*spill;
        }
        if(readingLamp>.5 && layoutId==1.){
          // The shade is translucent. The cone below it stops at the
          // desk surface, keeping light off the rug under the table.
          if(decor==6.){
            float seam=abs(fract(atan(roomPos.x+.72,roomPos.z+.84)*3.1831)-.5);
            totalEmissiveRadiance+=vec3(1.55,.61,.14)*(.74+.26*smoothstep(.0,.12,seam));
          }
          if(roomPos.y>.831 && roomPos.y<1.21){
            vec2 delta=roomPos.xz-vec2(-.72,-.84);
            float r=length(delta);
            float cone=1.-smoothstep(.23,.87,r+.47*(roomPos.y-.84));
            float base=smoothstep(.125,.17,r);
            totalEmissiveRadiance+=diffuseColor.rgb*vec3(2.4,1.15,.32)*base*cone;
          }
        }`,
        );
  };
  const shapes = {
    block: new T.BoxGeometry(),
    soft: new RoundedBoxGeometry(1, 1, 1, 1, 0.13),
    round: new T.CylinderGeometry(0.5, 0.5, 1, 14),
    pot: new T.SphereGeometry(0.5, 14, 9),
    cone: new T.CylinderGeometry(0.27, 0.5, 1, 20),
  };
  let only: Plan | undefined;
  const batches = new Map<
    T.BufferGeometry,
    { matrix: T.Matrix4; color: number; only?: Plan }[]
  >();
  const o = new T.Object3D();
  function part(
    color: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    type: keyof typeof shapes = "block",
    rz = 0,
    ry = 0,
  ) {
    const shape = shapes[type];
    if (!batches.has(shape)) batches.set(shape, []);
    o.position.set(x, y, z);
    o.scale.set(w, h, d);
    o.rotation.set(0, ry, rz);
    o.updateMatrix();
    batches.get(shape)!.push({ color, only, matrix: o.matrix.clone() });
  }
  const walnut = 0x50281e,
    teak = 0x884627,
    cream = 0xffe4b8,
    brass = 0xd19a44,
    rose = 0xc6654c,
    blue = 0x124954;
  // Sandstone floor, lime plaster and hand-painted dados.
  part(0xd6b48b, 0, -0.05, 0, 6.4, 0.1, 7.2);
  part(0xffe8c5, 0, 3.46, 0, 6.6, 0.12, 7.4);
  for (const side of [-1, 1]) {
    for (const [y, h, depth, color] of [
      [1.7, 3.4, 0, 0xe9af87],
      [0.43, 0.86, 0.02, rose],
      [0.1, 0.2, 0.06, walnut],
      [0.84, 0.06, 0.05, cream],
      [0.92, 0.035, 0.04, teak],
      [3.23, 0.19, 0.11, walnut],
      [3.08, 0.065, 0.06, cream],
      [3.01, 0.03, 0.04, rose],
    ]) {
      part(color, 0, y, side * (3.65 - depth), 6.55, h, 0.1);
      part(color, side * (3.25 - depth), y, 0, 0.1, h, 7.22);
    }
    for (let j = -5; j <= 5; j++) {
      part(cream, side * 3.165, 0.49, j * 0.6, 0.025, 0.43, 0.48);
      part(rose, side * 3.15, 0.49, j * 0.6, 0.025, 0.36, 0.41);
    }
    for (let j = -2; j <= 2; j++)
      part(teak, side * 1.6, 3.36, j * 1.35, 3.2, 0.09, 0.14);
  }
  // Three scalloped arch surrounds with individual stone voussoirs and lattice.
  const windowMat = new T.MeshBasicMaterial({ color: 0xffe6b6 });
  // Two virtual distances behind the glass give the hills and parapets
  // different parallax. No extra world view, render target or texture fetch.
  const skyNight = { value: 0 },
    district = { value: 0 };
  windowMat.onBeforeCompile = (shader) => {
    shader.uniforms.skyNight = skyNight;
    shader.uniforms.district = district;
    shader.vertexShader =
      "varying vec3 panePos;\n" +
      shader.vertexShader.replace(
        "#include <begin_vertex>",
        `
      #include <begin_vertex>
      panePos=(instanceMatrix*vec4(position,1.)).xyz;
    `,
      );
    shader.fragmentShader =
      `
      varying vec3 panePos;
      uniform float skyNight,district;
      float roofSeed(float i){return fract(sin(i*27.619+district)*4321.7);}
    ` +
      shader.fragmentShader.replace(
        "#include <color_fragment>",
        `
      #include <color_fragment>
      vec3 ray=panePos-cameraPosition;
      vec2 slope=ray.xy/max(.1,-ray.z);
      vec2 farView=slope+.002*panePos.xy;
      float ridge=.048+.013*sin(24.*farView.x+district)+.018*sin(9.*farView.x)+.004*sin(84.*farView.x);
      vec3 skyTint=mix(vec3(1.75,1.36,.96),vec3(.49,.87,1.27),smoothstep(.01,.22,farView.y));
      vec3 viewTint=mix(skyTint,vec3(.045,.082,.19),skyNight);
      vec3 hills=mix(vec3(.78,.64,.53),vec3(.016,.025,.065),skyNight);
      viewTint=mix(hills,viewTint,smoothstep(ridge-.003,ridge+.003,farView.y));
      vec2 street=(slope+.026*panePos.xy)*vec2(8.,11.);
      float cell=floor(street.x),u=fract(street.x),id=roofSeed(cell);
      float line=.12+.49*id+.15*step(.68,id)*step(abs(u-.43),.20);
      float below=line-street.y;
      float aa=max(fwidth(street.y),.006);
      vec3 plaster=mix(vec3(.68,.27,.16),vec3(1.16,.74,.49),id);
      plaster*=.68+.29*step(.17,u)+.22*(1.-smoothstep(.03,.05,below));
      vec2 opening=abs(fract(vec2(u*4.,(below-.085)*2.5))-.5);
      float glass=(1.-smoothstep(.13,.2,opening.x))*(1.-smoothstep(.19,.26,opening.y))*step(.1,below);
      vec3 facade=mix(plaster,vec3(.10,.054,.059),skyNight);
      facade=mix(facade,mix(vec3(.18,.135,.128),vec3(1.6,.65,.18),skyNight*step(.44,roofSeed(cell+floor(u*4.)*7.))),glass);
      viewTint=mix(viewTint,facade,smoothstep(-aa,aa,below));
      // Intersect the sightline with the two faces of the timber
      // grille. The nearest window stays readable at oblique angles.
      vec2 pitch=vec2(.158,.185);
      vec2 centre=vec2(1.7*floor(panePos.x/1.7+.5),1.64);
      vec2 grid=panePos.xy-centre-.017*slope;
      vec2 width=max(fwidth(grid)*.5,vec2(.0004));
      vec2 dist=abs(mod(grid+pitch*.5,pitch)-pitch*.5);
      vec2 edge=dist-.013-min(abs(slope)*.021,vec2(.045));
      vec2 bar=1.-smoothstep(-width,width,edge);
      float timber=max(bar.x,bar.y);
      vec3 wood=vec3(.24,.064,.024)*(.58+.42*max(bar.x,bar.y));
      wood+=vec3(.24,.13,.065)*(1.-smoothstep(.001,.004+width.y,abs(dist.y-.011)));
      diffuseColor.rgb=mix(viewTint+vec3(.075,.055,.04)*(1.-skyNight),wood,timber);
    `,
      );
  };
  const timber = new T.MeshLambertMaterial({ color: 0x995137 });
  // Raised rails and inset slatted fields on each of six leaves.
  // Keep one instanced draw, including hardware and light at the seams.
  const shutterLight = { value: 1 };
  timber.onBeforeCompile = (shader) => {
    shader.uniforms.shutterLight = shutterLight;
    shader.vertexShader =
      "varying vec2 leafUV;\n" +
      shader.vertexShader.replace(
        "#include <begin_vertex>",
        `
      #include <begin_vertex>
      leafUV=position.xy+.5;
    `,
      );
    shader.fragmentShader =
      "varying vec2 leafUV; uniform float shutterLight;\n" +
      shader.fragmentShader
        .replace(
          "#include <color_fragment>",
          `
      #include <color_fragment>
      vec2 a=abs(leafUV-.5);
      vec2 panel=vec2(a.x,abs(a.y-.25));
      float lip=min((.402-panel.x)*.586,(.205-panel.y)*1.73);
      float grain=sin(leafUV.x*173.+sin(leafUV.y*17.)*.61+sin(leafUV.x*71.));
      float inset=smoothstep(.002,.01,lip);
      float bevel=smoothstep(-.015,-.008,lip)*(1.-smoothstep(-.008,.002,lip));
      float row=fract(leafUV.y*26.);
      float board=.62+.33*row-.51*smoothstep(.90,.985,row);
      vec3 wood=diffuseColor.rgb*(1.+grain*.066+.36*bevel)*mix(1.,board,inset);
      float stud=1.-smoothstep(.009,.014,length(vec2((a.x-.44)*.586,(a.y-.21)*1.73)));
      diffuseColor.rgb=mix(wood,vec3(.92,.51,.16),stud);
    `,
        )
        .replace(
          "#include <emissivemap_fragment>",
          `
      #include <emissivemap_fragment>
      float seam=smoothstep(.955,.99,row)*inset;
      totalEmissiveRadiance+=shutterLight*(seam*vec3(.32,.155,.057)+wood*.19);
    `,
        );
  };

  const shutters = new T.InstancedMesh(shapes.block, timber, 6);
  const panes = new T.InstancedMesh(shapes.block, windowMat, 3);
  scene.add(panes);
  let arch = 0,
    leaf = 0;
  scene.add(shutters);
  for (const x of [-1.7, 0, 1.7]) {
    part(walnut, x, 1.59, -3.51, 1.32, 1.94, 0.13);
    const pane = new T.Object3D();
    pane.scale.set(1.18, 1.72, 0.025);
    pane.position.set(x, 1.65, -3.435);
    pane.updateMatrix();
    panes.setMatrixAt(arch++, pane.matrix);
    for (const sign of [-1, 1]) {
      part(cream, x + sign * 0.67, 1.47, -3.39, 0.145, 1.6, 0.3);
      part(brass, x + sign * 0.67, 2.21, -3.36, 0.23, 0.095, 0.34);
      const panel = new T.Object3D();
      panel.scale.set(0.586, 1.73, 0.05);
      panel.position.set(x + sign * 0.3, 1.65, -3.345);
      panel.updateMatrix();
      shutters.setMatrixAt(leaf++, panel.matrix);
    }
    for (let i = 0; i <= 20; i++) {
      const a = (i * Math.PI) / 20;
      part(
        i % 2 ? 0xffd9a4 : cream,
        x + 0.678 * Math.cos(a),
        2.23 + 0.625 * Math.sin(a),
        -3.37,
        0.163,
        0.107,
        0.33,
        "block",
        a,
      );
    }
    part(teak, x, 0.735, -3.37, 1.53, 0.095, 0.44);
  }
  // Framed block-print rug with diamond medallions.
  for (const [i, color] of [walnut, cream, blue, brass, 0x9a3027].entries())
    part(
      color,
      0,
      0.012 + i * 0.004,
      0,
      3.85 - i * 0.16,
      0.016,
      4.9 - i * 0.16,
    );
  // Carved divan, bolster cushions, reading bench and low tea table.
  for (const sign of [-1, 1]) {
    only = sign === 1 ? "salon" : undefined;
    const x = sign * 2.45;
    part(walnut, x, 0.21, -0.46, 1.12, 0.26, 3.72);
    part(teak, x, 0.33, -0.46, 1.16, 0.08, 3.75);
    part(
      sign === 1 ? 0x883e2e : blue,
      x,
      0.47,
      -0.46,
      1.07,
      0.26,
      3.66,
      "soft",
    );
    part(walnut, sign * 2.97, 0.8, -0.46, 0.17, 1.23, 3.68);
    for (let j = -2; j <= 2; j++) {
      part(
        j % 2 ? 0xeebb72 : 0x22636b,
        sign * 2.68,
        0.91,
        j * 0.7 - 0.46,
        0.32,
        0.76,
        0.69,
        "soft",
        -sign * 0.19,
      );
      if (j % 2 === 0)
        part(
          j ? rose : cream,
          sign * 2.44,
          0.81,
          j * 0.71 - 0.46,
          0.24,
          0.54,
          0.51,
          "soft",
          -sign * 0.31,
          0.13 * j,
        );
    }
    for (const end of [-1, 1]) {
      part(teak, x, 0.55, -0.46 + end * 1.82, 1.15, 0.63, 0.12);
    }
    // Side wall paintings with gilt borders and printed landscapes.
    for (const [i, col] of [walnut, brass, cream, blue].entries())
      part(
        col,
        sign * (3.13 - i * 0.015),
        2.02,
        -0.45,
        0.05,
        1.46 - i * 0.09,
        1.81 - i * 0.09,
      );
  }
  only = "salon";
  for (const sign of [-1, 1])
    for (const end of [-1, 1])
      part(walnut, 0.53 * sign, 0.24, end * 0.73, 0.095, 0.41, 0.095);
  part(teak, 0, 0.46, 0, 1.36, 0.13, 1.95, "soft");
  part(walnut, 0, 0.518, 0, 1.27, 0.035, 1.86);
  part(brass, 0, 0.56, -0.16, 0.78, 0.049, 0.78, "round");
  part(0x217683, 0, 0.728, -0.23, 0.32, 0.31, 0.32, "pot");
  part(brass, 0, 0.89, -0.23, 0.155, 0.07, 0.155, "round");
  for (const s of [-1, 1]) {
    part(cream, 0.213 * s, 0.64, 0.01, 0.118, 0.12, 0.118, "round");
  }
  only = "study";
  // Rosewood wall library, brass bookends, writing desk and open ledger.
  part(walnut, 3.06, 1.44, -0.43, 0.13, 2.86, 4.18);
  for (const z of [-2.48, -1.12, 0.24, 1.6])
    part(teak, 2.89, 1.45, z, 0.43, 2.9, 0.082);
  const spines = [blue, rose, 0xa06c28, 0x364230, 0x893a21, 0x543551, cream];
  for (let i = 0; i <= 5; i++) {
    const y = 0.29 + i * 0.495;
    part(teak, 2.87, y, -0.44, 0.47, 0.06, 4.19);
    if (i === 5) break;
    for (let j = 0; j < 3; j++) {
      const start = -2.37 + j * 1.36;
      for (let k = 0; k < 8; k++) {
        const n = i * 17 + j * 23 + k * 13,
          h = 0.23 + 0.018 * (n % 10);
        const z = start + 0.125 * k;
        part(
          spines[n % spines.length],
          2.84,
          y + 0.03 + h / 2,
          z,
          0.3,
          h,
          0.118,
        );
      }
    }
  }
  part(teak, 0, 0.78, -0.67, 2, 0.11, 0.94, "soft");
  part(walnut, 0, 0.655, -0.67, 1.86, 0.18, 0.79);
  for (const sign of [-1, 1]) {
    for (const end of [-1, 1])
      part(teak, 0.86 * sign, 0.3, -0.67 + end * 0.32, 0.095, 0.6, 0.095);
    part(brass, 0.46 * sign, 0.655, -0.24, 0.12, 0.04, 0.06);
    part(cream, 0.143 * sign, 0.859, -0.52, 0.28, 0.05, 0.38);
  }
  for (let i = 0; i < 4; i++)
    part(
      spines[i],
      0.66,
      0.87 + i * 0.074,
      -0.76,
      0.4,
      0.07,
      0.29,
      "block",
      0,
      0.07 * i,
    );
  part(brass, -0.72, 0.87, -0.84, 0.28, 0.075, 0.28, "round");
  part(brass, -0.72, 1.09, -0.84, 0.04, 0.4, 0.04, "round");
  part(blue, -0.72, 1.36, -0.84, 0.47, 0.27, 0.47, "cone");
  only = "bedroom";
  // Carved headboard, stitched quilt, bolsters and bedside cabinet.
  part(walnut, 1.91, 0.24, -0.96, 2.35, 0.4, 2.18);
  part(teak, 2.98, 0.87, -0.96, 0.17, 1.63, 2.26, "soft");
  part(teak, 2.976, 1.68, -0.96, 0.21, 0.078, 2.31);
  part(cream, 1.87, 0.58, -0.96, 2.26, 0.32, 2.12, "soft");
  part(blue, 1.47, 0.754, -0.96, 1.5, 0.145, 2.17, "soft");
  for (let k = 0; k < 3; k++)
    part(
      k === 1 ? rose : brass,
      1.06 + 0.13 * k,
      0.829,
      -0.96,
      0.094,
      0.018,
      2.09,
    );
  for (const end of [-1, 1])
    part(cream, 2.53, 0.87, -0.96 + end * 0.51, 0.53, 0.3, 0.94, "soft", 0.18);
  part(teak, 2.72, 0.39, 0.96, 0.66, 0.78, 0.68);
  for (const y of [0.24, 0.56]) {
    part(walnut, 2.378, y, 0.96, 0.04, 0.27, 0.6);
    // Shallow escutcheon and handle instead of a full sphere per knob.
    part(walnut, 2.35, y, 0.96, 0.025, 0.09, 0.21);
    part(brass, 2.323, y, 0.96, 0.052, 0.042, 0.16);
  }
  part(blue, 2.7, 0.986, 0.96, 0.29, 0.42, 0.29, "pot");
  part(brass, 2.7, 1.19, 0.96, 0.12, 0.15, 0.12, "round");
  part(cream, 2.7, 1.4, 0.96, 0.48, 0.34, 0.48, "cone");
  only = undefined;
  // Door surround and brass pendant.
  part(walnut, 0, 1.26, 3.5, 1.67, 2.52, 0.16);
  for (const s of [-1, 1]) {
    part(teak, 0.36 * s, 1.16, 3.4, 0.69, 2.32, 0.1);
    for (let j = 0; j < 3; j++)
      part(walnut, 0.36 * s, 0.46 + 0.71 * j, 3.325, 0.52, 0.55, 0.06);
    part(brass, 0.12 * s, 1.13, 3.25, 0.074, 0.228, 0.105);
  }
  part(brass, 0, 3.13, 0, 0.04, 0.55, 0.04, "round");
  part(brass, 0, 2.79, 0, 0.63, 0.32, 0.63, "cone");
  const bulb = new T.Mesh(shapes.pot, new T.MeshBasicMaterial());
  bulb.scale.set(0.36, 0.32, 0.36);
  bulb.position.y = 2.625;
  scene.add(bulb);
  const lamp = new T.PointLight(0xffbb70, 21, 6);
  lamp.position.set(0, 2.41, 0);
  const daylight = new T.PointLight(0xffecd1, 19, 8);
  daylight.position.set(0, 2, -2.7);
  const fill = new T.HemisphereLight(0xffefdf, 0xd1967a, 1.25);
  scene.add(lamp, daylight, fill);
  const meshes: T.InstancedMesh[] = [];
  for (const [shape, items] of batches) {
    const batch = new T.InstancedMesh(shape, material, items.length);
    batch.count = 0;
    // Allocate the instance color attribute before warming shader programs.
    batch.setColorAt(0, new T.Color());
    scene.add(batch);
    meshes.push(batch);
  }

  const textiles = [
    [blue, rose, 0x9a3027],
    [0x493660, 0xc99455, 0x144350],
    [0x4b5937, 0xb84928, 0x703044],
  ];
  let current = "";
  const tint = new T.Color();
  return {
    scene,
    furnish(key: string) {
      const style = houseStyle(key);
      const variant = style.plan + style.palette;
      if (current === variant) return style.plan;
      current = variant;
      district.value = style.palette * 4 + plans.indexOf(style.plan);
      layout.value =
        style.plan === "salon" ? 0 : style.plan === "study" ? 1 : 2;
      const palette = textiles[style.palette];
      rugBlue.value.set(palette[0]);
      let index = 0;
      for (const items of batches.values()) {
        const mesh = meshes[index++];
        mesh.count = 0;
        for (const { matrix, color, only } of items) {
          if (only && only !== style.plan) continue;
          const slot = textiles[0].indexOf(color);
          mesh.setMatrixAt(mesh.count, matrix);
          mesh.setColorAt(
            mesh.count++,
            tint.set(slot < 0 ? color : palette[slot]),
          );
        }
        mesh.instanceMatrix.needsUpdate = true;
        mesh.instanceColor!.needsUpdate = true;
        mesh.boundingSphere = null;
      }
      return style.plan;
    },
    light(on: boolean, closed: boolean, night: number, desk: boolean) {
      reading.value = layout.value !== 0 && desk ? 1 : 0;
      sun.value = closed ? 0 : 1 - night;
      panes.visible = !closed;
      shutters.visible = closed;
      bulb.material.color.set(on ? 0xffeed2 : 0x6e5548);
      lamp.intensity = on ? 12 : 0;
      daylight.intensity = (closed ? 1.7 : 10) * (1 - night);
      fill.intensity =
        0.68 + (closed ? 0.32 : 0.72) * (1 - night) + (on ? 0.48 : 0);
      skyNight.value = night;
      shutterLight.value = 1 - night;
    },
    dispose() {
      for (const mesh of meshes) mesh.dispose();
      for (const geo of Object.values(shapes)) geo.dispose();
      material.dispose();
      windowMat.dispose();
      bulb.material.dispose();
      shutters.dispose();
      panes.dispose();
      timber.dispose();
    },
  };
}
