import { diningKitchen, doorFinish } from "./kitchen";
import { portal, roomVisibility, type KitchenState } from "./kitchenPlan";
import { blockPrint, limePlaster } from "./roomFinish";
import { archedPane, bakeRoom, bedCover, curtain, pillow, type Furnishing } from "./roomMesh";
import { houseStyle, roomFinish, type Plan } from "./roomPlan";
import * as T from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

// One reusable scene in local metres. The shell and fixed furnishings
// share one draw. Moving fabric, textile dyes and lighting use uniforms.
export function sittingRoom() {
  const scene = new T.Scene();
  const material = new T.MeshLambertMaterial({ vertexColors: true });
  const roomDyes = { value: [new T.Color(), new T.Color(), new T.Color()] };
  const drawn = { value: 0 };
  const pass = { value: 0 };
  const visibleRooms = roomVisibility();
  let annex: ReturnType<typeof diningKitchen> | undefined;
  let kitchenDrawn = false;
  let primaryDrawn = true;
  const art = { value: 0 };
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
    shader.uniforms.roomDyes = roomDyes;
    shader.uniforms.draped = drawn;
    shader.uniforms.roomArt = art;
    shader.uniforms.pocketOpen = pass;
    shader.vertexShader =
      `attribute vec4 roomPattern;
      varying vec3 roomPos;
      flat varying float decor;
      varying vec2 motif;
      uniform vec3 roomDyes[3];
      uniform float draped, pocketOpen;
      ` + shader.vertexShader.replace(
        "#include <beginnormal_vertex>",
        `#include <beginnormal_vertex>
        if (roomPattern.z==18.) objectNormal.x*=mix(1.,.28,draped);`,
      ).replace(
        "#include <begin_vertex>",
        `#include <begin_vertex>
        decor=roomPattern.z;
        motif=roomPattern.xy;
        if (roomPattern.w>=0.) vColor.xyz=roomDyes[int(roomPattern.w)];
        if (decor==18.) {
          // Preserve the two fixed rod ends. The leading hems overlap
          // slightly in depth when meeting at the middle of the window.
          float wing=sign(position.x);
          transformed.x=mix(position.x,wing*1.493+motif.x*3.018,draped);
          transformed.z+=.008*wing*draped;
        }
        if (decor==21.) transformed.z-=pocketOpen*${portal.slide};
        roomPos=transformed;`,
      );
    shader.fragmentShader =
      `
      varying vec3 roomPos; flat varying float decor; varying vec2 motif;
      uniform vec3 rugBlue;
      uniform float roomSun,layoutId,readingLamp,draped,roomArt,pocketOpen;
      ${doorFinish}
      ${blockPrint}
      // Project the view point back toward the physical window. The
      // interval between slab intersections estimates soft penumbra.
      float sunBlock(vec3 p,vec3 invRay,vec3 centre,vec3 halfBox){
        vec3 span=(centre-p)*invRay;
        vec3 width=halfBox*abs(invRay);
        vec3 a=span-width,b=span+width;
        float nearT=max(max(a.x,a.y),max(.012,a.z));
        float farT=min(min(b.x,b.y),b.z);
        return 1.-smoothstep(-.038,.012,farT-nearT);
      }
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
      ${limePlaster}
      if(decor==21.)diffuseColor.rgb=pocketFront(vec2(p.z-${portal.z}+pocketOpen*${portal.slide}+.676,p.y-1.18),diffuseColor.rgb);
      if(decor==1.) diffuseColor.rgb=wovenRug(p.xz,rugBlue,diffuseColor.rgb,roomArt);
      if(decor==20.){
        vec2 edge=vec2(1.765,2.29)-abs(p.xz);
        float outset=min(edge.x,edge.y);
        float seam=borderLine(outset-.028,.006,min(.009,length(fwidth(p.xz))));
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.73,.38,.13),seam);
      }
      if(decor==18.){
        diffuseColor.rgb=palaceCloth(motif,diffuseColor.rgb,draped);
        diffuseColor.rgb*=.56+.44*smoothstep(.01,.42,p.y);
      }
      if(decor==19.){
        float seed=fract(roomArt+.62*floor((p.z+.96)/.73+.5));
        vec2 edge=abs(motif);
        vec3 parchment=mix(vec3(.74,.541,.321),vec3(.89,.732,.566),seed);
        float line=borderLine(max(edge.x,edge.y)-.442,.008,.007);
        float arc=length(vec2(motif.x,max(motif.y-.136,0.)*1.53));
        vec3 printInk=sprig(motif,parchment,seed);
        printInk=mix(printInk,vec3(.047,.153,.113),line*.91);
        printInk=mix(printInk,vec3(.46,.186,.053),borderLine(arc-.388,.006,.008)*.8);
        diffuseColor.rgb=printInk;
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
      if(decor==3. && p.x>0.){
        diffuseColor.rgb=lakeMiniature(motif,roomArt);
      } else if(decor==3.){
        // Miniature landscape with two ridges and domed pavilions.
        vec2 uv=motif*vec2(sign(p.x),1.);
        float aa=clamp(length(fwidth(uv)),.002,.028);
        float sunDisk=length(uv-vec2(.077+.25*roomArt,.105+.088*roomArt));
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
        float hem=abs(motif.y-.025*cos(5.*motif.x));
        float piping=borderLine(hem,.025,min(.045,fwidth(hem)));
        diffuseColor.rgb=mix(diffuseColor.rgb,rugBlue,piping*.78);
        diffuseColor.rgb*=.65+.35*smoothstep(-.5,.05,motif.y);
      }
      if(decor==8.){
        // Diamond quilting, block-printed flowers and a woven edge.
        vec2 sheet=motif*vec2(1.87,2.69);
        float plaid=abs(motif.x+.154);

        vec2 stitch=vec2(sheet.x+sheet.y,sheet.x-sheet.y)*4.;
        vec2 seam=abs(fract(stitch)-.5);
        float aa=clamp(length(fwidth(stitch))*.42,.01,.22);
        float channel=max(seam.x,seam.y);
        vec2 flower=abs(fract(sheet*4.)-.5);
        float petal=length(vec2(max(flower.x,flower.y)-.215,min(flower.x,flower.y)*1.65));
        float ink=1.-smoothstep(.082,.105+aa,petal);
        float hem=min(.935-abs(sheet.x),1.345-abs(sheet.y));
        float trim=1.-smoothstep(.007,.009+aa*.19,abs(hem-.065));
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.83,.55,.24),max(trim,ink*.67));
        diffuseColor.rgb*=1.08-.38*smoothstep(.433-aa,.5+aa,channel);
        float band=borderLine(plaid,.063,aa*.15);
        float piping=borderLine(plaid-.049,.009,aa*.16);
        vec3 thread=mix(vec3(.46,.079,.037),vec3(.76,.414,.129),piping);
        thread*=.75+.25*marigold(vec2(motif.x+.154,fract(motif.y*31.)-.5),aa);
        diffuseColor.rgb=mix(diffuseColor.rgb,thread,band);
        diffuseColor.rgb*=.66+.34*smoothstep(.0,.11,hem);
        diffuseColor.rgb*=.74+.26*smoothstep(.44,.81,p.y);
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
      float footprint=length(fwidth(st));
      float grain=fibre(floor(st*176.))-.5;
      float fleck=fibre(floor(st*49.))-.5;
      float weave=sin(st.y*234.)*sin(st.x*181.);
      diffuseColor.rgb*=.992+.089*fleck*(1.-smoothstep(.013,.06,footprint))+
        (.121*grain+.035*weave)*(1.-smoothstep(.004,.024,footprint));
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
        diffuseColor.rgb*=shade;
      }
      // Reverse-project from the rug, seat and table to the grille using
      // the same pitch as the glazing. A raised surface catches a higher
      // portion of the beam. Shutters and both cloth edges cut off the sun.
      if(p.z>-3.32 && p.y<2.85 && roomSun>0. && decor!=18.){
        float span=p.z+3.435;
        vec2 ray=vec2(p.x-(.42+.17*roomArt)*span,p.y+.49*span);
        float aperture=(1.-draped)*(1.-smoothstep(2.02*(1.-draped),2.33*(1.-draped)+.04,abs(ray.x)));
        vec2 face=ray-vec2(1.7*clamp(floor(ray.x/1.7+.5),-1.,1.),1.64);
        float head=length(vec2(face.x,max(face.y-.59,0.)*1.05));
        float arch=(1.-smoothstep(.504,.62,head))*smoothstep(-.91,-.77,face.y);
        vec2 grid=abs(fract(face/vec2(.158,.185)+.5)-.5);
        float soft=.036+.019*span;
        float bars=smoothstep(.071-soft,.084+soft,min(grid.x,grid.y));
        vec3 toward=vec3(-.42-.17*roomArt,.49,-1.);
        vec3 invRay=1./toward;
        // Room space normals are shared with the opaque Lambert shading.
        vec3 facing=normalize(vNormal*mat3(viewMatrix));
        float sunlit=smoothstep(-.02,.63,dot(facing,normalize(toward)));
        if(layoutId<.5 && p.y<.525){
          sunlit*=sunBlock(p,invRay,vec3(0.,.476,0.),vec3(.67,.05,.962));
        } else if(layoutId>.5 && layoutId<1.5 && p.y<.83){
          sunlit*=sunBlock(p,invRay,vec3(0.,.707,-.67),vec3(.979,.124,.444));
        } else if(layoutId>1.5 && p.y<.82){
          sunlit*=sunBlock(p,invRay,vec3(1.89,.41,-.96),vec3(1.15,.39,1.08));
        }
        diffuseColor.rgb*=1.+roomSun*aperture*arch*(.19+.81*bars)*sunlit*vec3(1.74,1.57,1.03);
      }
      if(layoutId==2. && p.y<.747 && p.y>.45 && p.x>1.95 && p.z<.13){
        vec2 pad=vec2(p.x-2.53,abs(p.z+.96)-.51);
        diffuseColor.rgb*=.39+.61*smoothstep(.14,.34,length(pad*vec2(1.,.65)));
      }
      if(layoutId==2. && p.x>.6 && p.z>.49 && p.z<1.41 && p.y>.76 && p.y<.83){
        diffuseColor.rgb*=.38+.62*smoothstep(.07,.23,length(p.xz-vec2(2.7,.96)));
      }
      if(p.x>3.176 && layoutId==2.){
        float frame=shadeBox(vec2(p.y-2.321,p.z+.938),vec2(.45,1.064),.11);
        float head=shadeBox(vec2(p.y-.87,p.z+.96),vec2(.84,1.19),.22);
        diffuseColor.rgb*=1.-.46*max(frame,head);
      }
      // Ground each cup and the glazed pot on the brass tray. Their
      // contact fades out before the tray lip, including in shade.
      if(layoutId<.5 && p.y>.583 && p.y<.586){
        vec2 cups=vec2(abs(p.x)-.213,p.z-.01);
        float pot=length(p.xz-vec2(0.,-.23));
        float shade=min(smoothstep(.045,.114,length(cups)),smoothstep(.031,.187,pot));
        diffuseColor.rgb*=.26+.74*shade;
      }
      if(layoutId<.5&&p.y>.53&&p.y<.57)
        diffuseColor.rgb*=.35+.65*smoothstep(.36,.48,length(p.xz-vec2(0.,-.16)));
    `,
        )
        .replace(
          "#include <emissivemap_fragment>",
          `#include <emissivemap_fragment>
        // Trace a single reflected ray to the three window arches on
        // polished surfaces. Keep the cloth, frame and light in room
        // coordinates so reflections move with the seat and disappear
        // behind a shutter. No reflection camera or second room pass.
        if((decor==12. || decor==2.) && roomSun>0. && draped<.999){
          vec3 incident=normalize(roomPos-cameraPosition);
          vec3 bounce=vec3(incident.x,-incident.y,incident.z);
          float run=(roomPos.z+3.435)/max(.05,-bounce.z);
          vec2 hit=roomPos.xy+run*bounce.xy;
          float blur=decor==12. ? .054 : .18;
          float clear=2.27*(1.-draped);
          float lit=(1.-smoothstep(clear-blur,clear+blur,abs(hit.x)))*
            smoothstep(.08,.29,-bounce.z)*smoothstep(.0,.11,bounce.y);
          hit-=vec2(1.7*clamp(floor(hit.x/1.7+.5),-1.,1.),1.64);
          float rim=max(-hit.y-.88,length(vec2(hit.x,max(0.,hit.y-.59)*1.06))-.585);
          vec2 lattice=abs(fract(hit/vec2(.158,.185)+.5)-.5);
          float rails=decor==12. ? smoothstep(.03,.21,min(lattice.x,lattice.y)) : .51;
          float reflection=lit*(1.-smoothstep(-blur,blur,rim))*(.57+.43*rails);
          float gloss=decor==12. ? .104 : .034;
          float fresnel=pow(1.-clamp(bounce.y,0.,1.),4.);
          float occlusion=1.;
          if(decor==12.){
            vec2 tray=roomPos.xz+vec2(0.,.16);
            occlusion=smoothstep(.36,.49,length(tray));
            vec2 cups=vec2(abs(roomPos.x)-.213,roomPos.z-.01);
            float vase=length((tray+vec2(0.,.07))*vec2(1.,.68));
            occlusion*=smoothstep(.12,.185,vase)*smoothstep(.05,.094,length(cups));
          }
          totalEmissiveRadiance+=vec3(1.,.83,.62)*roomSun*gloss*(.41+fresnel)*reflection*occlusion;
        }
        if(decor==18.){
          float transmit=1.-smoothstep(2.03,2.7,abs(roomPos.x));
          totalEmissiveRadiance+=diffuseColor.rgb*vec3(.81,.66,.49)*transmit*roomSun;
        }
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
    arch: archedPane(),
    left: curtain(-1),
    right: curtain(1),
    pillow: pillow(),
    cover: bedCover(),
    soft: new RoundedBoxGeometry(1, 1, 1, 1, 0.13),
    round: new T.CylinderGeometry(0.5, 0.5, 1, 14),
    pot: new T.SphereGeometry(0.5, 14, 9),
    // The upper half lies entirely inside the pendant shell.
    shadeDiffuser: new T.SphereGeometry(.5,16,5,0,Math.PI*2,Math.PI*.49,Math.PI*.51),
    cone: new T.CylinderGeometry(0.27, 0.5, 1, 20),
  };
  let only: Plan | undefined;
  const fittings: Furnishing[] = [];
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
    o.position.set(x, y, z);
    o.scale.set(w, h, d);
    o.rotation.set(0, ry, rz);
    o.updateMatrix();
    const item: Furnishing = { shape, color, only, matrix: o.matrix.clone(), pattern: "plain" };
    fittings.push(item);
    return item;
  }
  const walnut = 0x50281e,
    teak = 0x884627,
    cream = 0xffe4b8,
    brass = 0xd19a44,
    rose = 0xc6654c,
    blue = 0x124954;
  // Sandstone floor, lime plaster and hand-painted dados.
  part(0xd6b48b, 0, -0.05, 0, 6.4, 0.1, 7.2).pattern = "floor";
  part(0xffe8c5, 0, 3.46, 0, 6.6, 0.12, 7.4).pattern="ceiling";
  for (const side of [-1, 1]) {
    for (const [y, h, depth, color] of [
      [1.7, 3.4, 0, 0xe6bf98],
      [0.43, 0.86, 0.02, rose],
      [0.1, 0.2, 0.06, walnut],
      [0.84, 0.06, 0.05, cream],
      [0.92, 0.035, 0.04, teak],
      [3.23, 0.19, 0.11, walnut],
      [3.08, 0.065, 0.06, cream],
      [3.01, 0.03, 0.04, rose],
    ]) {
      const pattern=y===1.7?"plaster":"plain";
      part(color, 0, y, side * (3.65 - depth), 6.55, h, 0.1).pattern=pattern;
      if (side===1 && y-h/2 < portal.head) {
        const lo=portal.z-portal.half, hi=portal.z+portal.half;
        part(color,3.25-depth,y,(lo-3.61)/2,.10,h,lo+3.61).pattern=pattern;
        part(color,3.25-depth,y,(hi+3.61)/2,.10,h,3.61-hi).pattern=pattern;
        if(y+h/2>portal.head)
          part(color,3.25-depth,(portal.head+y+h/2)/2,portal.z,.10,y+h/2-portal.head,hi-lo).pattern=pattern;
      } else part(color, side * (3.25 - depth), y, 0, 0.1, h, 7.22).pattern=pattern;
    }
    for (let j = -5; j <= 5; j++) {
      if(side===1 && j>=3)continue;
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
      leafUV=vec2((position.x+.5)*2.,(position.y+.5)*.873);
    `,
      );
    shader.fragmentShader =
      "varying vec2 leafUV; uniform float shutterLight;\n" +
      shader.fragmentShader
        .replace(
          "#include <color_fragment>",
          `
      #include <color_fragment>
      vec2 a=abs(vec2(fract(leafUV.x),leafUV.y)-.5);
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

  const shutters = new T.InstancedMesh(shapes.arch, timber, 3);
  const panes = new T.InstancedMesh(shapes.arch, windowMat, 3);
  scene.add(panes);
  let arch = 0;
  scene.add(shutters);
  for (const x of [-1.7, 0, 1.7]) {
    part(walnut, x, 1.486, -3.51, 1.32, 1.56, 0.13);
    const pane = new T.Object3D();
    pane.scale.set(1.18, 1.72, 0.025);
    pane.position.set(x, 1.65, -3.435);
    pane.updateMatrix();
    panes.setMatrixAt(arch, pane.matrix);
    pane.position.z = -3.32;
    pane.updateMatrix();
    shutters.setMatrixAt(arch++, pane.matrix);
    for (const sign of [-1, 1]) {
      part(cream, x + sign * 0.67, 1.47, -3.39, 0.145, 1.6, .285);
      part(brass, x + sign * 0.67, 2.21, -3.399, 0.23, 0.095, 0.344);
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
    part(teak, x, .72, -3.399, 1.53, .117, .365);
  }
  // A continuous rod above the bays, with two independently pleated leaves.
  part(brass, 0, 2.956, -3.151, 5.96, .043, .056);
  for (const side of [-1,1]) {
    part(brass, side*2.935, 2.956, -3.151, .105, .102, .106, "round");
    part(blue,side*2.464,1.545,-3.144,.83,2.837,.112,side<0 ? "left" : "right").pattern = "cloth";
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
    ).pattern = i === 4 ? "rug" : i === 2 ? "border" : "plain";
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
      ).pattern = "bolster";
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
        ).pattern = "cushion";
    }
    for (const end of [-1, 1]) {
      part(teak, x, 0.55, -0.46 + end * 1.82, 1.15, 0.63, 0.12).pattern = "arm";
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
      ).pattern = i === 3 ? "painting" : "plain";
  }
  only = "salon";
  for (const sign of [-1, 1])
    for (const end of [-1, 1])
      part(walnut, 0.53 * sign, 0.24, end * 0.73, 0.095, 0.41, 0.095);
  part(teak, 0, 0.46, 0, 1.36, 0.13, 1.95, "soft");
  part(walnut, 0, 0.518, 0, 1.27, 0.035, 1.86).pattern = "teaTable";
  part(brass, 0, 0.56, -0.16, 0.78, 0.049, 0.78, "round");
  part(0x217683, 0, 0.728, -0.23, 0.32, 0.31, 0.32, "pot").pattern = "vase";
  part(brass, 0, 0.89, -0.23, 0.155, 0.07, 0.155, "round");
  for (const s of [-1, 1]) {
    part(cream, 0.213 * s, 0.64, 0.01, 0.118, 0.12, 0.118, "round").pattern = "tea";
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
        ).pattern = "spine";
      }
    }
  }
  part(teak, 0, 0.78, -0.67, 2, 0.11, 0.94, "soft");
  part(walnut, 0, 0.655, -0.67, 1.86, 0.18, 0.79);
  for (const sign of [-1, 1]) {
    for (const end of [-1, 1])
      part(teak, 0.86 * sign, 0.3, -0.67 + end * 0.32, 0.095, 0.6, 0.095);
    part(brass, 0.46 * sign, 0.655, -0.24, 0.12, 0.04, 0.06);
    part(cream, 0.143 * sign, 0.859, -0.52, 0.28, 0.05, 0.38).pattern = "page";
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
  part(blue, -0.72, 1.36, -0.84, 0.47, 0.27, 0.47, "cone").pattern = "reading";
  only = "bedroom";
  // A three-panel botanical print above the headboard.
  for (let j=-1; j<=1; j++) {
    const z=-.96+j*.73;
    part(walnut,3.154,2.357,z,.084,.91,.645);
    part(brass,3.105,2.357,z,.022,.843,.574);
    part(cream,3.088,2.357,z,.021,.806,.535).pattern = "print";
  }
  // Carved headboard, stitched quilt, bolsters and bedside cabinet.
  part(walnut, 1.91, 0.24, -0.96, 2.35, 0.4, 2.18);
  part(teak, 2.98, 0.87, -0.96, 0.17, 1.63, 2.26, "soft").pattern = "headboard";
  part(teak, 2.976, 1.68, -0.96, 0.21, 0.078, 2.31);
  part(cream, 1.87, 0.58, -0.96, 2.26, 0.32, 2.12, "soft");
  part(blue, 1.47, .754, -.96, 1, 1, 1, "cover").pattern = "quilt";
  for (const end of [-1, 1])
    part(cream, 2.53, 0.842, -0.96 + end * 0.51, .565, .312, .94, "pillow", .087).pattern = "pillow";
  part(teak, 2.72, 0.39, 0.96, 0.66, 0.78, 0.68);
  for (const y of [0.24, 0.56]) {
    part(walnut, 2.378, y, 0.96, 0.04, 0.27, 0.6);
    // Shallow escutcheon and handle instead of a full sphere per knob.
    part(walnut, 2.35, y, 0.96, 0.025, 0.09, 0.21);
    part(brass, 2.323, y, 0.96, 0.052, 0.042, 0.16);
  }
  part(blue, 2.7, 0.986, 0.96, 0.29, 0.42, 0.29, "pot");
  part(brass, 2.7, 1.19, 0.96, 0.12, 0.15, 0.12, "round");
  part(cream, 2.7, 1.4, 0.96, 0.48, 0.34, 0.48, "cone").pattern = "bedside";
  only = undefined;
  // Right wall pocket door. The leaf slides in the thickness of the
  // plaster and has a matching reverse face in the second room.
  for(const z of [portal.z-portal.half-.05,portal.z+portal.half+.05])
    part(teak,3.176,1.19,z,.142,2.38,.114);
  part(walnut,3.172,portal.head+.064,portal.z,.172,.134,1.62);
  part(teak,3.233,1.18,portal.z,.037,2.36,1.352).pattern="pocket";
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
  const bulb = new T.Mesh(shapes.shadeDiffuser, new T.MeshBasicMaterial());
  bulb.scale.set(0.36, 0.32, 0.36);
  bulb.position.y = 2.625;
  scene.add(bulb);
  const lamp = new T.PointLight(0xffcf97, 21, 6);
  lamp.position.set(0, 2.41, 0);
  const daylight = new T.PointLight(0xddedff, 19, 11);
  daylight.position.set(.72, 2.34, -5.42);
  const fill = new T.HemisphereLight(0xfff7ee, 0xc4a597, 1.25);
  scene.add(lamp, daylight, fill);
  const layouts = new Map<Plan, T.BufferGeometry>();
  const fixed = new T.Mesh(new T.BufferGeometry(), material);
  fixed.name = "Shared furnished interior";
  scene.add(fixed);

  const textiles = [
    [blue, rose, 0x9a3027],
    [0x493660, 0xc99455, 0x144350],
    [0x4b5937, 0xb84928, 0x703044],
    [0x304463, 0xb38756, 0x49606a],
    [0x735036, 0x396455, 0xad5129],
    [0x722f35, 0xc69452, 0x285766],
    [0x325347, 0xca8270, 0x993630],
    [0x653255, 0x528076, 0x893e41],
    [0x134e68, 0xbfa270, 0x356154],
    [0x623140, 0x9a653c, 0x20455d],
    [0x6b381e, 0x497178, 0x893d32],
    [0x3a394f, 0xb04b32, 0x5d693c],
  ];
  let current = "";
  return {
    scene,
    furnish(key: string) {
      const style = houseStyle(key);
      const finish=roomFinish(key);
      art.value=finish.art;
      district.value=finish.street;
      const dyes=style.palette+3*finish.range;
      const variant=style.plan+dyes;
      if(current===variant)return style.plan;
      current=variant;
      layout.value =
        style.plan === "salon" ? 0 : style.plan === "study" ? 1 : 2;
      const palette = textiles[dyes];
      rugBlue.value.set(palette[0]);
      for (const [i, color] of palette.entries()) roomDyes.value[i].set(color);
      let geo = layouts.get(style.plan);
      if (!geo) {
        // Rays from the annex see the first room through the opening.
        // Include the door plane in the conservative eye bounds.
        const sight=new T.Box3(new T.Vector3(-2.24,1.18,-3.1),new T.Vector3(3.205,1.73,3.10));
        geo = bakeRoom(fittings, style.plan, textiles[0], sight);
        layouts.set(style.plan, geo);
      }
      fixed.geometry = geo;
      return style.plan;
    },
    rooms(camera:T.PerspectiveCamera, slide:number, cabinet:number, state:KitchenState, night:number,time:number) {
      // Floor continuity is modelled, never a full second city render.
      // Allocate CPU/GPU data only on the first actual view through the door.
      const show=visibleRooms(camera,slide);
      pass.value=slide;
      primaryDrawn=show.primary;
      fixed.visible=bulb.visible=show.primary;
      panes.visible &&=show.primary;
      shutters.visible &&=show.primary;
      if(show.kitchen && !annex){
        annex=diningKitchen();
        scene.add(annex.mesh);
      }
      kitchenDrawn=show.kitchen;
      if(annex){
        annex.mesh.visible=show.kitchen;
        if(show.kitchen)annex.light(state,night,slide,cabinet,art.value,time);
      }
    },
    views() {
      return { primaryDrawn, kitchenDrawn, kitchenBuilt: !!annex };
    },
    light(on: boolean, closed: boolean, night: number, desk: boolean, curtains = 0) {
      drawn.value = curtains;
      reading.value = layout.value !== 0 && desk ? 1 : 0;
      sun.value = closed ? 0 : 1 - night;
      panes.visible = !closed;
      shutters.visible = closed;
      bulb.material.color.set(on ? 0xffeed2 : 0x6e5548);
      lamp.intensity = on ? 9.5 + 2.5 * night : 0;
      daylight.intensity = (closed ? .65 : 28 - 24*curtains) * (1 - night);
      fill.intensity =
        .56 + (closed ? .27 : .75-.37*curtains) * (1 - night) + (on ? .47 : 0);
      skyNight.value = night;
      shutterLight.value = 1 - night;
    },
    dispose() {
      annex?.dispose();
      for (const geo of layouts.values()) geo.dispose();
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
