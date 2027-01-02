import housePlans from "../game/objects/housePlans.json";
import { fitShells, type ShellPlans } from "../game/objects/houseShell";
import { houseEntryGLSL } from "./houseFinish";
import { seatRoadside } from "../game/objects/roadsideGrade";
import streetContours from "./streetContours.json";
import roadBenches from "./roadBenches.json";
import { gradeAccess, type BenchPlan, gradeSteps, stepAprons, retainingEdges, stepFloor, type Apron } from "./gradeSteps";
import avenuePlan from "./avenuePlan.json";
import { roadInfill, completePavement, type PavedStreets } from "./pavement";
import {stonePath,type Walkway} from "./stonePath";
import walkways from "./walkways.json";
import streetInfill from "./streetInfill.json";
import deckPlans from "./deckPlans.json";
import { dividedLanes } from "./divided";
import type { DeckPlan } from "../game/objects/sharedDeck";
import { appendMedian } from "./median";
import { laneFinish } from "./laneFinish";
import { paintLanes } from "./lanePaint";
import { approachBins, entryBins, nearbyDoors, nearbyObstacles } from "../game/objects/streetDoors";
import { markedRoads, type AvenuePlan, type LanePaint } from "./markedRoads";
import { tonkMetro } from "./metro";
import { approach, blocksEntry, entranceHeading, type Entrance } from "../game/objects/thresholds";
import { refineCityBatch } from "../game/objects/cityBatch";
import { RoadInterior } from "./roadInterior";
import { Contact, contactGLSL, footprint, type Foot } from "./contact";
import { pedestrianSurfaces, type Street } from "../game/life/routes";
import type { NightField } from "./nightField";
import * as THREE from "three";
import { roadWear } from "../game/objects/roadWear";
import { carriagewayLinks, coverRoadJoints, junctionAprons } from "./roadJoints";
import { upperStoreys } from "./upperStoreys";
import { SolidWalls, type WallGroup } from "./solidWalls";
import { masonry } from "./masonry";
import { GradeOverlay } from "./gradeOverlay";
import type { Heightfield } from "./heightfield";
import { terrainMaterial } from "./terrainMaterial";
import type { BakedChunkResult } from "@/game/objects/part2Worker";
import type { RenderRecipe } from "@/game/objects/packedCity";

const SIDE = 400;
const key = (i: number, j: number) => i * 32 + j;
const EMPTY = new Float64Array(0);

interface Tile extends WallGroup {
  i: number;
  j: number;
  origin: THREE.Vector2;
  mask: THREE.DataTexture;
  surface: THREE.Material;
  ground: THREE.Mesh;
  roadFloor?: (x:number,z:number)=>number|undefined;
  aprons?: Apron[];
  groundSwap?: { visible:boolean; stored: THREE.BufferGeometry };
  edge: number;
  entries?: Entrance[];
  doors?: ReturnType<typeof entryBins>;
  coreCount?: number;
  walls?: ReturnType<typeof approachBins>;
  feet: Foot[];
  blockers: Foot[];
  streets: Street[];
  lanes?: LanePaint[];
  divided?: LanePaint[];
  avenues: THREE.IUniform<boolean>;
  spans: Float64Array;
  pavement: Float64Array;
  recovered: Float64Array;
  walk?: number[];
  fringe: Float64Array;
  initialized: boolean;
}

function slabDimensions(r: RenderRecipe) {
  if ("slab" in r) return r.slab;
  if (!r.id.startsWith("roads.seg.")) return null;
  const p = r.parts[0];
  const size = p?.size;
  if (!size || p.op !== "box") return null;
  return [size[0], (p.pos?.[1] ?? 0) + size[1] * 0.5, size[2]];
}

// Use the same root whitelist as jw-bake. Balconies, signs, windows and
// other intentionally raised props would otherwise dominate the report.
function isRoot(r: RenderRecipe) {
  return (
    r.category === "vegetation" ||
    r.category === "vehicles" ||
    r.id.startsWith("lights.post.") ||
    /^handmade_z\w+\.bldg\./.test(r.id)
  );
}

function maskTexture() {
  const m = new THREE.DataTexture(new Uint8Array(1), 1, 1, THREE.RedFormat);
  m.minFilter = m.magFilter = THREE.LinearFilter;
  m.needsUpdate = true;
  return m;
}

/** One world-height texture and one road-distance tile per resident chunk.
 * The silhouette uses a decimation of the real DEM outside the streaming
 * radius. Tiles only own their distance map and a view of shared materials. */
export class TerrainSystem {
  private readonly stoneBox = new THREE.BoxGeometry();
  private readonly concrete = new THREE.MeshStandardMaterial({ roughness: .86 });
  private readonly plaster = new THREE.MeshStandardMaterial({ roughness: 0.91 });
  readonly hidden = new SolidWalls();
  readonly heights: THREE.DataTexture;
  readonly aggregate = roadWear();
  readonly rain = { value: 0 };
  readonly roads = { value: 1 };
  readonly overlay: GradeOverlay;
  private readonly byGroup = new Map<THREE.Object3D, Tile>();
  private readonly tiles = new Map<number, Tile>();
  private readonly dirty = new Set<Tile>();
  private readonly ranges: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshBasicMaterial>;
  private readonly distance = { value: 800 };

  constructor(
    readonly field: Heightfield,
    private readonly scene: THREE.Scene,
    private readonly prototype: THREE.MeshStandardMaterial,
    host: HTMLElement,
    readonly night: NightField,
    private readonly groundLayers?: THREE.CompressedArrayTexture,
    private readonly multiDraw = false,
  ) {
    this.overlay = new GradeOverlay(field, host);
    // Local metre coordinates keep form joints stable across the whole
    // alignment, including columns of unequal height on rolling ground.
    this.concrete.onBeforeCompile = (shader) => {
      shader.uniforms.uAggregate = { value: this.aggregate };
      const varyings = "varying vec3 form; varying vec2 faceSize;\n";
      shader.vertexShader = varyings + shader.vertexShader.replace(
        "#include <begin_vertex>",
        `#include <begin_vertex>
        vec3 extent=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));
        vec3 metres=position*extent;
        bool endFace=abs(normal.z)>.9;
        faceSize=vec2(endFace?extent.x:extent.z,extent.y);
        form=vec3(endFace?metres.x:metres.z,metres.y+.5*extent.y,abs(normal.y));
        if(form.z>.5) form.xy=metres.xz;`,
      );
      shader.fragmentShader = varyings+"uniform sampler2D uAggregate;\n"+shader.fragmentShader.replace(
        "#include <color_fragment>",
        `#include <color_fragment>
        vec2 grit=texture2D(uAggregate,form.xy*vec2(.49,.17)).rg;
        diffuseColor.rgb*=.70+.28*grit.r+.31*grit.g;
        if(form.z<.5){
          bool shaft=faceSize.y>4.;
          float axis=shaft?form.y:form.x;
          float pitch=shaft?1.5:3.;
          float gap=abs(fract(axis/pitch+.5)-.5)*pitch;
          float blur=clamp(fwidth(axis),.002,.24);
          float joint=(1.-smoothstep(.006,.016+blur,gap))*.016/(.016+blur);
          diffuseColor.rgb*=1.-.51*joint;
          float edge=faceSize.x*.5-abs(form.x);
          float base=min(form.y,faceSize.y-form.y);
          diffuseColor.rgb*=.62+.38*smoothstep(0.,shaft?.69:.15,base);
          if(shaft){
            float groove=abs(edge-.145);
            diffuseColor.rgb*=1.-.42*(1.-smoothstep(.018,.033+blur,groove));
            float bolt=length(vec2(edge-.29,gap-.24));
            diffuseColor.rgb*=1.-.58*(1.-smoothstep(.019,.028+blur,bolt));
          }
        }`,
      );
    };
    this.plaster.onBeforeCompile = (shader) => {
      shader.uniforms.uPlasterGrain = { value: this.aggregate };
      shader.uniforms.uNight = { value: this.night.phase };
      this.contact.bind(shader.uniforms);
      shader.vertexShader =
        "varying vec3 wallPos; varying float streetSide; varying vec3 wallLocal; varying vec2 wallSize; varying vec3 terrace; varying vec2 terraceSpan;\n" +
        shader.vertexShader.replace(
          "#include <begin_vertex>",
          `#include <begin_vertex>
        #ifdef USE_BATCHING
          mat4 wallTransform = batchingMatrix;
        #else
          mat4 wallTransform = instanceMatrix;
        #endif
        wallPos=(wallTransform*vec4(position,1.)).xyz;
        streetSide=normal.z;
        wallSize=vec2(length(wallTransform[0].xyz),length(wallTransform[1].xyz));
        bool side=abs(normal.x)>.9;
        wallLocal=vec3((side?position.z:position.x)+.5,position.y+.5,1.-abs(normal.y));
        vec2 span=vec2(wallSize.x,length(wallTransform[2].xyz));
        terraceSpan=span;
        if(side)wallSize.x=span.y;
        vec2 offset=position.xz*span;
        terrace=vec3(offset,
          fract(dot(wallTransform[3].xz,vec2(.1231,.3237))));`,
        );
      shader.fragmentShader =
        contactGLSL + "\n" + "uniform sampler2D uPlasterGrain; uniform vec4 uNight; varying vec3 wallPos; varying float streetSide; varying vec3 wallLocal; varying vec2 wallSize; varying vec3 terrace; varying vec2 terraceSpan;\n" +
        shader.fragmentShader
          .replace(
            "#include <color_fragment>",
            `#include <color_fragment>
        // Blue is reserved for solid entrance panels. Swap channels
        // back to warm limewash before applying the ordinary lighting.
        // Float instance colours carry the measured storey count and
        // rise for fitted cores. Restore the plaster tint before lighting.
        bool retaining=diffuseColor.b>4.;
        if(retaining)diffuseColor.rgb=vec3(.39,.19,.10);
        bool jamb=diffuseColor.b>2.;
        if(jamb) diffuseColor.rgb=vec3(.74,.423,.20);
        bool insetLamp=diffuseColor.r>5.;
        float glow=0.;
        if(insetLamp) diffuseColor.rgb=vec3(.534,.212,.114);
        bool fitted=diffuseColor.g>2.;
        vec2 floors=diffuseColor.rg;
        bool home=fitted && diffuseColor.b>.04;
        bool hasLeaf=home && diffuseColor.b>1.;
        float lime=fract(diffuseColor.b);
        if(fitted) diffuseColor.rgb=vec3(.4564,.15,.0802);
        if(home){
          vec3 base=mix(vec3(.424,.137,.088),vec3(.717,.425,.285),lime);
          if(lime>.71)base=mix(vec3(.59,.326,.185),vec3(.692,.56,.421),terrace.z);
          diffuseColor.rgb=base;
        }
        bool solidPanel=diffuseColor.b>diffuseColor.r;
        if(solidPanel) diffuseColor.rgb=diffuseColor.bgr;
        bool chuna=solidPanel && diffuseColor.g>.49;
        vec3 facing=normalize(vNormal*mat3(viewMatrix));
        float opening=0., grille=0., occupied=0.;
        // Keep roof, step and ledge faces out of the window lighting
        // path. Top surfaces use both horizontal axes for grain.
        vec2 renderUv=wallLocal.z<.5 ? wallPos.xz : vec2(wallPos.x+wallPos.z,wallPos.y);
        vec2 mineral=texture2D(uPlasterGrain,renderUv*.21).rg;
        float grain=clamp(.54*mineral.r+.78*mineral.g-.16,0.,1.);
        diffuseColor.rgb*=.68+.21*grain+.15*wallLocal.y;
        if(wallSize.y<.24 && wallLocal.y>.999 && wallLocal.z<.5){
          vec2 uv=terrace.xy*vec2(1.66,2.5);
          vec2 filterWidth=clamp(fwidth(uv),.002,.3);
          uv.x+=.5*mod(floor(uv.y),2.);
          vec2 joints=abs(fract(uv)-.5);
          vec2 line=smoothstep(.483-filterWidth,.495+filterWidth,joints);
          float tile=fract(dot(floor(uv),vec2(.473,.723)));
          vec2 rim=terraceSpan*.5-abs(terrace.xy);
          float border=min(rim.x,rim.y);
          vec3 fired=mix(vec3(.22,.092,.051),vec3(.51,.39,.29),terrace.z);
          fired*=.80+.21*tile+.13*grain;
          fired*=1.-.39*max(line.x,line.y);
          // Terracotta diamonds and paired lime borders on full roof
          // slabs. Keep narrow treads, sills and cornices plain.
          if(min(terraceSpan.x,terraceSpan.y)>1.8 && abs(wallSize.y-.2)<.002){
            // Anchor the repeat at both corners to prevent half diamonds.
            float span=rim.x<rim.y ? terraceSpan.y : terraceSpan.x;
            float along=rim.x<rim.y ? rim.y : rim.x;
            float count=max(1.,floor((span-.67)/.31+.5));
            float pixel=clamp(max(filterWidth.x,filterWidth.y)*.46,.002,.075);
            float band=1.-smoothstep(.094,.1+pixel,abs(border-.335));
            float diamond=abs(fract((along-.335)*count/(span-.67))-.5)*.25+abs(border-.335);
            float ink=1.-smoothstep(.063-pixel,.068+pixel,diamond);
            float stripe=1.-smoothstep(.009,.015+pixel,abs(abs(border-.335)-.136));
            vec3 clay=mix(vec3(.24,.068,.033),vec3(.79,.6,.39),ink);
            fired=mix(fired,clay*(.81+.25*grain),band*.87);
            fired=mix(fired,vec3(.81,.62,.39),stripe*.88);
            // Eight-point glazed tile medallion centred on each roof.
            vec2 q=abs(terrace.xy);
            float r=max(max(q.x,q.y),(q.x+q.y)*.7071);
            float star=min(max(q.x,q.y),(q.x+q.y)*.7071);
            float radius=min(terraceSpan.x,terraceSpan.y)*.12;
            float field=1.-smoothstep(radius-pixel,radius+pixel,star);
            float trim=abs(star-radius*.84);
            float centre=1.-smoothstep(radius*.33-pixel,radius*.33+pixel,r);
            vec3 glaze=mix(vec3(.038,.133,.13),vec3(.65,.282,.098),centre);
            glaze=mix(glaze,vec3(.85,.67,.41),1.-smoothstep(.015,.024+pixel,trim));
            fired=mix(fired,glaze*(.8+.3*grain),field*smoothstep(.46,.6,border));
            fired*=.84+.22*mineral.g;
          }
          fired*=.6+.4*smoothstep(.12,.55,border);
          diffuseColor.rgb=mix(diffuseColor.rgb*.82,fired,smoothstep(.13,.18,border));
        } else if(!retaining && wallLocal.z>.5 && wallSize.y>=1.4 && wallSize.x>=.7){
          vec2 bay=wallLocal.xy*max(vec2(1.),floor(wallSize/vec2(2.3,3.1)+.5));
          if(home && streetSide>.5){
            // Leave a single central bay for the entrance at street level.
            bay.x=wallLocal.x*(2.*floor(wallSize.x/4.3)+1.);
          }
          if(fitted) {
            float level=floors.x-(1.-wallLocal.y)*wallSize.y/floors.y;
            // Clamp below the ground floor so the plinth never repeats
            // the window of a fictitious basement on a steep bank.
            bay.y=max(0.,level);
            diffuseColor.rgb*=.59+.41*smoothstep(-.02,.18,level);
          }
          vec2 q=abs(fract(bay)-.5);
          float aa=clamp(length(fwidth(bay)),.003,.14);
          // Stable house-wide lintel profile. Adjacent windows share joinery,
          // while each opening has its own shutters and occupancy.
          float spring=mix(.07,.165,smoothstep(.58,.76,terrace.z));
          float rise=fract(bay.y)-.5;
          float arch=max(-rise-.26,length(vec2(q.x,max(rise-spring,0.)))-.21);
          bool squareHead=home && lime>.55 && terrace.z<.65;
          if(squareHead) arch=max(q.x-.211,abs(rise-.014)-.267);
          bool entryBay=home && streetSide>.5 && bay.y<1. && abs(terrace.x)<wallSize.x*.5/(2.*floor(wallSize.x/4.3)+1.);
          if(entryBay) arch=1.;
          float room=fract(dot(floor(bay),vec2(.371,.613))+terrace.z+wallSize.x*.719);
          opening=solidPanel ? 0. : (1.-smoothstep(-aa,aa,arch))*wallLocal.z*step(.25,diffuseColor.r);
          float trim=1.-smoothstep(.023,.023+aa,abs(arch-.035));
          float band=smoothstep(.455-aa,.49,q.y);
          float streaks=texture2D(uPlasterGrain,renderUv*vec2(.83,.066)).g;
          diffuseColor.rgb*=1.-.23*max(0.,streaks-.42)*smoothstep(.13,.5,q.y);
          if(!solidPanel) diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62,.47,.34),.55*max(trim*wallLocal.z,band));
          {
            // Limewash, a sill and a short shadow below the projecting string course.
            float course=fract(bay.y);
            float shade=1.-smoothstep(.0,.09+aa,.96-min(course,.96));
            float sill=(1.-smoothstep(.014,.018+aa,abs(course-.202)))*
                       (1.-smoothstep(.24,.26+aa,q.x));
            if(entryBay) sill=0.;
            vec3 wash=mix(vec3(.87,.69,.57),vec3(1.12,1.09,1.04),terrace.z);
            diffuseColor.rgb*=wash*(1.-.33*shade);
            if(solidPanel) {
              vec2 p=wallLocal.xy*wallSize;
              vec2 edge=min(p,wallSize-p);
              float filterSize=clamp(aa*.95,.002,.12);
              float border=min(edge.x-.13,min(p.y-.49,edge.y-.24));
              float keyline=abs(abs(border)-.028);
              float ink=1.-smoothstep(.006,.011+filterSize,keyline);
              float fade=1.-smoothstep(.015,.082,filterSize);
              diffuseColor.rgb*=.66+.34*smoothstep(.22,.65,p.y);
              diffuseColor.rgb*=1.-.24*(1.-smoothstep(.0,.13,edge.x));
              diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.92,.69,.41),ink*.86*fade);
              // A narrow painted rosette band below the string course.
              // Limewash compound panels used to depict a false entrance.
              if(chuna){
                vec2 centre=vec2(fract(wallLocal.x*6.)-.5,(edge.y-.39)*2.);
                float radius=abs(centre.x)+abs(centre.y);
                float lozenge=1.-smoothstep(.021,.04+filterSize,abs(radius-.19));
                diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.29,.104,.05),lozenge*fade*step(.5,wallLocal.y));
              }
              float dado=1.-smoothstep(.047,.061+filterSize,abs(p.y-.29));
              diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.66,.41,.23)*(.85+.18*grain),dado);
              diffuseColor.rgb*=1.-.26*(1.-smoothstep(.005,.024+filterSize,abs(p.y-.226)));
              // Scalloped frieze along the head of the panel.
              float petals=floor(wallSize.x/.26+.5);
              vec2 bud=vec2(fract(wallLocal.x*petals)-.5,(edge.y-.08)*4.);
              float arc=abs(length(vec2(bud.x,max(bud.y,0.)))-.36);
              float motif=1.-smoothstep(.023,.045+filterSize*3.,arc);
              if(wallLocal.y>.5) diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.99,.78,.53),motif*.78*fade);
            } else diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.69,.51,.33),sill*.85);
          }
          // A recessed arch reveals a different part of its jamb at a
          // glancing angle. Divide the glazed area with a transom and grille.

          if(opening>.001){
          vec3 eye=normalize(cameraPosition-wallPos);
          vec3 tangent=cross(vec3(0.,1.,0.),facing);
          vec2 ray=vec2(dot(eye,tangent),eye.y)/max(.3,dot(eye,facing));
          vec2 glass=fract(bay)-.5-ray*.046;
          float reveal=max(abs(glass.x)-.21,max(-glass.y-.26,length(vec2(glass.x,max(glass.y-spring,0.)))-.21));
          if(squareHead) reveal=max(abs(glass.x)-.211,abs(glass.y-.014)-.267);
          float inside=1.-smoothstep(-aa,aa,reveal);
          float bars=min(abs(glass.x),abs(glass.y-.075));
          if(room>.38) bars=min(bars,min(abs(abs(glass.x)-.11),abs(glass.y+.095)));
          float lattice=smoothstep(.006,.011+aa,bars);
          vec3 pane=mix(vec3(.023,.035,.048),vec3(.10,.17,.22),smoothstep(-.2,.28,-eye.y));
          float floorGlow=smoothstep(-.12,.24,glass.y);
          pane*=mix(.28,1.18,floorGlow)*(.82+.28*room)*(1.-.7*uNight.x);
          pane+=vec3(.09,.115,.14)*pow(1.-clamp(dot(eye,facing),0.,1.),3.)*(1.-uNight.x);
          // Project the window onto a recessed wall behind the sash.
          // Keep all three planes on the facade. No interior meshes are
          // submitted to the outdoor renderer, even at street distance.
          if(home && aa<.075){
            vec2 back=glass-ray*(.28+.16*room);
            float bevel=max(abs(back.x)-.29,abs(back.y)-.32);
            float recess=1.-smoothstep(-.025,.025,bevel);
            float jambShade=.4+.6*smoothstep(-.04,.19,.34-abs(back.x));
            float hem=.13+.046*room+.021*back.y;
            float curtain=smoothstep(hem-aa,hem+aa,abs(back.x));
            float folds=.68+.29*cos(83.*back.x+room*11.)*(1.-smoothstep(.009,.039,aa));
            vec3 fabric=mix(vec3(.181,.101,.07),vec3(.175,.211,.185),lime);
            vec3 wall=mix(vec3(.084,.049,.034),vec3(.025,.029,.038),recess);
            wall=mix(wall,fabric*folds,curtain*recess)*jambShade;
            float clear=smoothstep(.12,.94,dot(eye,facing))*(1.-smoothstep(.034,.075,aa));
            pane=mix(pane,wall*(1.-.8*uNight.x)+pane*.22,clear*.83);
            grille=1.-.67*curtain*recess;
          }else grille=1.;
          diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.06,.026,.013),pane,inside*lattice),opening);
          // Patterned lower shutters and projecting lintel shadows.
          // Leave the crown open to reflect the sky above each screen.
          float shutterTop=mix(-.22,.117,step(.49,room));
          float closed=1.-smoothstep(shutterTop-aa,shutterTop+aa,glass.y);
          if(room<.18) closed=1.;
          float slats=1.-smoothstep(.045,.13+aa*8.,abs(fract(glass.y*12.)-.5));
          vec3 wood=mix(vec3(.037,.105,.092),vec3(.18,.064,.029),terrace.z);
          float join=min(abs(glass.x),abs(abs(glass.x)-.19));
          float rail=min(abs(glass.y+.233),abs(glass.y-shutterTop+.016));
          float trimEdge=1.-smoothstep(.008,.012+aa,min(join,rail));
          wood*=1.-.51*slats*(1.-smoothstep(.018,.06,aa));
          wood=mix(wood,vec3(.20,.112,.05),trimEdge*.85);
          float knob=length(vec2(abs(glass.x)-.029,glass.y+.128));
          wood=mix(wood,vec3(.98,.61,.19),1.-smoothstep(.005,.009+aa,knob));
          diffuseColor.rgb=mix(diffuseColor.rgb,wood,opening*inside*closed);
          grille*=inside*lattice*(1.-closed);
          }
          if(!solidPanel && !entryBay){
            float lip=fract(bay.y)-.202;
            float below=(1.-smoothstep(.0,.069,-lip))*step(lip,0.);
            float span=1.-smoothstep(.229,.274,q.x);
            float cornice=1.-smoothstep(.0,.102,abs(fract(bay.y)-.913));
            diffuseColor.rgb*=1.-.32*below*span-.29*cornice;
          }
          ${houseEntryGLSL}
          occupied=room;
        }
        if(jamb && wallLocal.z>.5){
          vec2 rim=min(wallLocal.xy,1.-wallLocal.xy)*wallSize;
          float edge=min(rim.x,rim.y);
          float aa=clamp(fwidth(edge),.001,.025);
          float bead=1.-smoothstep(.002,.004+aa,abs(edge-.012));
          diffuseColor.rgb*=.56+.44*smoothstep(.0,.012,edge);
          diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.219,.061,.021),bead*.75);
        }
        if(insetLamp && wallLocal.z>.5){
          vec2 local=abs(vec2((wallLocal.x-.5)*wallSize.x,(wallLocal.y-1.)*wallSize.y+.26));
          float box=max(local.x-.128,local.y-.154);
          float blur=clamp(fwidth(box),.002,.034);
          // Project the surround and a short sill shadow into the pier.
          float rim=1.-smoothstep(.02,.033+blur,box);
          float recess=1.-smoothstep(.033,.066+blur,box);
          diffuseColor.rgb*=1.-.42*recess;
          float brass=1.-smoothstep(.003,.006+blur,abs(box-.019));
          glow=(1.-smoothstep(-blur,blur,box))*smoothstep(.006,.016+blur,min(local.x,local.y));
          diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.106,.049,.019),rim);
          diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.68,.345,.087),brass);
          diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.81,.52,.21),glow);
        }
        if((fitted || retaining) && wallLocal.z>.5) {
          // Continue the real foundation down to the bank. A fitted core
          // may extend several metres below its floor without another room.
          float below=(1.-wallLocal.y)*wallSize.y-(retaining?0.:floors.x*floors.y);
          float pitch=.302;
          vec2 stone=vec2(wallLocal.x*wallSize.x,below);
          vec2 pixel=clamp(fwidth(stone),vec2(.001),vec2(.37));
          if(below>-.06) {
            float course=floor(below/pitch);
            float width=.62+.21*fract(terrace.z*9.53+course*.173);
            float u=stone.x/width+.49*mod(course,2.)+.31*terrace.z;
            float salt=fract(sin(dot(vec2(floor(u),course),vec2(15.87,47.12))+terrace.z*27.)*283.7);
            vec2 dist=(.5-abs(fract(vec2(u,below/pitch))-.5))*vec2(width,pitch);
            vec2 joint=1.-smoothstep(vec2(.006)-pixel*.46,vec2(.011)+pixel*.47,dist);
            joint*=min(vec2(1.),.023/pixel);
            float mortar=max(joint.x,joint.y);
            vec3 rock=mix(vec3(.206,.094,.051),vec3(.419,.228,.13),.31*salt+.56*grain+.13*terrace.z);
            rock*=.83+.17*smoothstep(0.,.034,dist.y);
            rock=mix(rock,vec3(.104,.057,.035),mortar*.82);
            float cap=1.-smoothstep(.082,.098+pixel.y,below);
            rock=mix(rock,vec3(.45,.272,.175)*(.76+.36*grain),cap);
            rock*=.70+.30*smoothstep(.09,.20+pixel.y,below);
            rock*=.81+.19*smoothstep(0.,.32,wallLocal.y*wallSize.y);
            diffuseColor.rgb=mix(diffuseColor.rgb,rock,smoothstep(-.035,.012+pixel.y,below));
          }
        }
        diffuseColor.rgb*=laneShade(wallPos.xz,facing,wallLocal.y*wallSize.y);`,
          )
          .replace(
            "#include <emissivemap_fragment>",
            `#include <emissivemap_fragment>
        totalEmissiveRadiance+=glow*uNight.x*vec3(2.2,.94,.23);
        totalEmissiveRadiance+=vec3(.65,.37,.16)*opening*grille*uNight.x*uNight.w*smoothstep(.52,.7,occupied);`,
          );
    };
    const grid = field.lattice();
    this.heights = new THREE.DataTexture(grid, 1001, 1001, THREE.RedFormat, THREE.FloatType);
    this.heights.name = "Jaipur · ground vertices";
    this.heights.needsUpdate = true;

    const n = 125;
    const terrain = new THREE.PlaneGeometry(8000, 8000, n, n);
    terrain.rotateX(-Math.PI * 0.5);
    const vertex = terrain.getAttribute("position");
    const colors = new Float32Array(vertex.count * 3);
    const base = new THREE.Color(),
      ridge = new THREE.Color(0x727b68),
      city = new THREE.Color(0xb3a394);
    for (let j = 0; j <= n; j++)
      for (let i = 0; i <= n; i++) {
        const idx = j * (n + 1) + i;
        const value = grid[j * 8 * 1001 + i * 8];
        vertex.setY(idx, value - 2);
        const mountain = THREE.MathUtils.smoothstep(value, 78, 172);
        base
          .copy(city)
          .lerp(ridge, mountain)
          .toArray(colors, idx * 3);
      }
    terrain.computeVertexNormals();
    terrain.setAttribute("color", new THREE.BufferAttribute(colors, 3));
    const distant = new THREE.MeshBasicMaterial({ vertexColors: true, fog: true });
    distant.onBeforeCompile = (shader) => {
      shader.uniforms.uFarStart = this.distance;
      shader.uniforms.uHillSky = { value: scene.fog?.color ?? new THREE.Color(0xadc3cf) };
      shader.vertexShader = shader.vertexShader
        .replace(
          "#include <common>",
          "#include <common>\nuniform float uFarStart; varying float vHill; varying float vSlope;",
        )
        .replace(
          "#include <begin_vertex>",
          `#include <begin_vertex>
float dist=distance(position.xz,cameraPosition.xz);
vHill=smoothstep(max(130.,uFarStart-470.),uFarStart+1150.,dist);
vSlope=clamp(dot(normal,normalize(vec3(-.45,1.,-.3))),0.,1.);
transformed.y-=28.*(1.-smoothstep(max(35.,uFarStart-680.),max(85.,uFarStart-430.),dist));`,
        );
      // Keep the 64 metre backdrop behind the actual 8/16 metre DEM.
      // A coarse chord can otherwise pass straight through a depression
      // on the near hill. Change depth only, preserving perspective, haze
      // and the occlusion order of the background ranges themselves.
      shader.vertexShader=shader.vertexShader.replace("#include <project_vertex>",
        "#include <project_vertex>\ngl_Position.z = mix(gl_Position.z,gl_Position.w,.71);");
      shader.fragmentShader = shader.fragmentShader
        .replace(
          "#include <common>",
          "#include <common>\nuniform vec3 uHillSky; varying float vHill; varying float vSlope;",
        )
        .replace(
          "#include <opaque_fragment>",
          `outgoingLight = mix(outgoingLight * (.55+.52*vSlope) *
          (0.09+.98*min(1.,dot(uHillSky,vec3(.41,1.18,.41)))),uHillSky,.16+.63*vHill);
#include <opaque_fragment>`,
        );
    };
    this.ranges = new THREE.Mesh(terrain, distant);
    this.ranges.name = "Jaipur · outer Aravalli relief";
    this.ranges.renderOrder = 2;
    scene.add(this.ranges);
  }

  setDistance(value: number) {
    this.distance.value = value;
  }

  register(group: THREE.Group, mesh: THREE.Mesh, i: number, j: number, ring: number) {
    const origin = new THREE.Vector2(i * SIDE - 4000, j * SIDE - 4000);
    const mask = maskTexture();
    const rows = (streetInfill as PavedStreets)["c"+i+"_"+j];
    const avenues={value:false};
    const pathPlan=(walkways as Record<string,Walkway>)["c"+i+"_"+j];
    const walk=pathPlan?.path;
    const surface = terrainMaterial(
      this.prototype,
      origin,
      mask,
      avenues,
      this.rain,
      this.roads,
      this.night,
      this.contact,
      this.aggregate,
      this.groundLayers,
      walk && ring<=2 ? (pathPlan.oxide ? 2 : 1) : 0,
    );
    const key = "c"+i+"_"+j;
    const bench = (roadBenches as Record<string,BenchPlan>)[key] ??
      (streetContours as Record<string,BenchPlan>)[key];
    const cut=bench && ring===1 ? gradeAccess(mesh.geometry,bench.rows,{x:origin.x,z:origin.y,size:SIDE},
      (x,z)=>this.field.groundMeshHeightAt(x,z),bench.guards,bench.levels) : undefined;
    if(cut) {
      mesh.geometry.dispose();
      mesh.geometry=cut.geometry;
    }
    mesh.material = surface;
    this.byGroup.set(group, {
      i,
      j,
      origin,
      mask,
      avenues,
      surface,
      ground:mesh,
      roadFloor:cut?.floor,
      edge: ring === 1 ? 768 : ring === 2 ? 256 : 128,
      feet: [],
      blockers: [],
      streets: [],
      spans: EMPTY,
      pavement: EMPTY,
      walk,
      recovered: rows ? roadInfill(origin.x,origin.y,rows) : EMPTY,
      fringe: EMPTY,
      initialized: false,
    });
  }

  // The inspection UI can hide buildings independently of the ground.
  // Only the six affected tiles need an alternative index and surface.
  setBuildings(enabled:boolean) {
    for(const tile of this.byGroup.values()){
      const swap=tile.groundSwap;
      if(!swap || swap.visible===enabled)continue;
      const active=tile.ground.geometry;
      tile.ground.geometry=swap.stored;
      active.dispose();
      swap.stored=active;
      swap.visible=enabled;
    }
  }

  // Use the stone surface at the stair edge as well as its centre.
  cameraFloor(x:number,z:number) {
    const tile=this.tiles.get(key(Math.floor((x+4000)/SIDE),Math.floor((z+4000)/SIDE)));
    if(tile?.aprons && tile.groundSwap?.visible) for(const a of tile.aprons){
      if(x<a.minX||x>a.maxX||z<a.minZ||z>a.maxZ)continue;
      const h=stepFloor(a,x,z);
      if(h!==undefined)return h;
    }
    return tile?.roadFloor?.(x,z) ?? this.field.heightAt(x,z);
  }

  private obstructed(p: THREE.Vector3, e: Entrance) {
    for (let i = Math.floor((p.x+3984)/SIDE); i <= Math.floor((p.x+4016)/SIDE); i++)
      for (let j = Math.floor((p.z+3984)/SIDE); j <= Math.floor((p.z+4016)/SIDE); j++) {
        const tile = this.tiles.get(key(i,j));
        if (!tile) continue;
        if (!tile.initialized) continue;
        tile.walls ??= approachBins(tile.feet, tile.coreCount ?? 0, tile.blockers);
        const walls = nearbyObstacles(tile.walls, p.x, p.z);
        if (walls) for (const f of walls) if (blocksEntry(f,p.x,p.z,e)) return true;
      }
    return false;
  }

  // QA enumerates the loaded, post-layout placements. Never use the
  // source coordinates as camera targets after lot adjustments.
  houseProbes(p: THREE.Vector3, radius=35) {
    const probes=[];
    for(const tile of this.tiles.values())for(const e of tile.entries ?? []){
      if (Math.hypot(p.x-e.x,p.z-e.z)>radius)continue;
      const eye=new THREE.Vector3(e.x+2.45*e.nx,0,e.z+2.45*e.nz);
      eye.y=this.field.heightAt(eye.x,eye.z)+1.55;
      const selected=this.doorway(eye,new THREE.Vector3(-e.nx,0,-e.nz));
      if(selected===e) probes.push({key:e.key,x:eye.x,y:eye.y,z:eye.z,heading:entranceHeading(e)});
    }
    return probes;
  }

  doorway(p: THREE.Vector3, direction: THREE.Vector3, range=4) {
    let best = Infinity, door: Entrance | undefined;
    const check = (e: Entrance) => {
      const distance = approach(e,p.x,p.y,p.z,direction.x,direction.z,range);
      if (distance < best && (distance > 16 || !this.obstructed(p,e))) {
        best = distance;
        door = e;
      }
    };
    // A fitted source can move six metres, and the entry can be up to
    // another half building depth from its tile-local pivot.
    for (let i = Math.floor((p.x+3976-range)/SIDE); i <= Math.floor((p.x+4024+range)/SIDE); i++)
      for (let j = Math.floor((p.z+3976-range)/SIDE); j <= Math.floor((p.z+4024+range)/SIDE); j++) {
        const bins = this.tiles.get(key(i,j))?.doors;
        if (bins) nearbyDoors(bins, p.x, p.z, range, check);
      }
    return door;
  }

  populate(
    group: THREE.Object3D,
    baked: BakedChunkResult,
    recipes: ReadonlyMap<string, RenderRecipe>,
    buildings = true,
  ) {
    const tile = this.byGroup.get(group);
    if (!tile || tile.initialized) return;
    const shell = tile.edge>=256 ? fitShells(baked, recipes, (housePlans as ShellPlans)[baked.key],tile.origin.x,tile.origin.y,tile.edge===768) : undefined;
    if(shell)baked=shell.visual;
    tile.entries = shell?.entries.length ? [...(baked.entries??[]),...shell.entries] : baked.entries;
    tile.doors = tile.entries?.length ? entryBins(tile.entries) : undefined;
    const plan = (avenuePlan as unknown as Record<string,AvenuePlan>)[baked.key];
    const marked = markedRoads(baked,(x,z)=>this.field.groundMeshHeightAt(x,z),tile.edge >= 256,plan);
    let visual = marked?.visual ?? baked;
    if (tile.edge >= 256) {
      const walls = masonry(baked, recipes, (x, z) => this.field.heightAt(x, z));
      visual = upperStoreys(visual, recipes, walls);
      if(shell)walls.push(...shell.walls);
      if (tile.edge===768 && baked.terraces?.size) {
        const grade=(x:number,z:number)=>this.field.groundMeshHeightAt(x,z);
        const aprons=stepAprons(baked.terraces.values());
        if(aprons.length) {
          const mesh=tile.ground;
          const result=gradeSteps(mesh.geometry,aprons,{x:tile.origin.x,z:tile.origin.y,size:SIDE});
          if(result) {
            tile.groundSwap={visible:buildings,stored:buildings?mesh.geometry:result};
            if(buildings){
              mesh.geometry.dispose();
              mesh.geometry=result;
            }
          }
          retainingEdges(aprons,grade,walls);
          tile.aprons=aprons;
        }
      }
      if (walls.length) {
        // The fallback still submits one draw on drivers without multi-draw.
        const batch = this.multiDraw && walls.length >= 64
          ? new THREE.BatchedMesh(walls.length, 24, 36, this.plaster)
          : new THREE.InstancedMesh(this.stoneBox, this.plaster, walls.length);
        if (batch instanceof THREE.BatchedMesh) {
          const box = batch.addGeometry(this.stoneBox);
          for (let i = 0; i < walls.length; i++) batch.addInstance(box);
          batch.sortObjects = false;
          refineCityBatch(batch, 0, this.hidden);
        }
        const matrix = new THREE.Matrix4(),
          tint = new THREE.Color();
        const limewash = [0xd59972, 0xcb8368, 0xe4b386, 0xc87e59, 0xe3c7a0, 0xeacba4];
        walls.forEach(({ x, y, z, c, s, w, h, d, stone, finish, palette, levels, rise, insetLamp, shell }, i) => {
          matrix.set(c * w, 0, s * d, x, 0, h, 0, y, -s * w, 0, c * d, z, 0, 0, 0, 1);
          batch.setMatrixAt(i, matrix);
          if ((finish==="step" && h>.24) || (finish==="pier" && palette===2)) {
            batch.setColorAt(i,tint.setRGB(0,0,5));
            return;
          }
          if (finish === "jamb") {
            batch.setColorAt(i,tint.setRGB(0,0,3));
            return;
          }
          if (insetLamp) {
            batch.setColorAt(i,tint.setRGB(6,0,0));
            return;
          }
          if (finish === "core" && levels && rise) {
            batch.setColorAt(i, tint.setRGB(levels, rise, shell ? shell/7 : 0));
            return;
          }
          if (finish === "dado") {
            tint.set(limewash[palette ?? 0]);
            batch.setColorAt(i, tint.setRGB(tint.b, tint.g, tint.r));
            return;
          }
          batch.setColorAt(i, tint.set(finish === "pier" ? 0xc17f5f : finish === "step" ? (palette ? 0xd9b28e : 0x926650) : finish === "bay" ? limewash[palette ?? 0] : finish === "ledge" ? 0xe2b783 : finish === "core" ? 0xb46c50 : stone ? 0x85533d : 0xc58269));
        });
        for (const b of walls) if (b.finish === "core") {
          tile.feet.push({x:b.x,z:b.z,c:b.c,s:b.s,w:b.w/2,d:b.d/2,sides:0});
        }
        tile.coreCount = tile.feet.length;
        if(tile.coreCount && tile.edge===768) {
          tile.solids={mesh:batch,boxes:walls.filter(w=>w.finish==="core")};
        }
        batch.name = "Recessed masonry";
        batch.visible = buildings;
        batch.userData.layer = "buildings";
        batch.castShadow = tile.edge === 768;
        batch.receiveShadow = true;
        group.add(batch);
      }
    }
    const spans: number[] = [],
      fringe: number[] = [],
      roads: number[] = [],
      roots: number[] = [];
    for (const layer of (marked?.visual ?? baked).layers)
      for (const entry of layer.groups) {
        const recipe = recipes.get(entry.recipeId);
        if (!recipe) continue;
        const slab = slabDimensions(recipe);
        if (tile.edge >= 256 && /statue_circle_plaza|kota_promenade|plaza_kota|water\.apron|water\.ghat\.steps/.test(recipe.id)) {
          for (let k=0; k<entry.matrices.length; k+=16)
            pedestrianSurfaces(tile.streets, recipe.id, entry.matrices, k);
        }
        if (!slab && layer.layer !== "roads") {
          for (let k = 0; k < entry.matrices.length; k += 16) {
            const f = footprint(recipe, entry.matrices, k);
            if (!f) continue;
            if (tile.edge >= 256) tile.feet.push(f);
            // Metro piers are intentionally planted in highway medians.
            if (f.w >= 1 && f.d >= 1 && !recipe.id.includes("viaduct_pier")) tile.blockers.push(f);
          }
        }
        if (!slab && !isRoot(recipe)) continue;
        const m = entry.matrices;
        for (let a = 0; a < m.length; a += 16) {
          const x = m[a + 12],
            y = m[a + 13],
            z = m[a + 14];
          if (!slab) {
            roots.push(x, y, z, 0, 0, 0, 0);
            continue;
          }
          const sx = Math.hypot(m[a], m[a + 2]),
            sz = Math.hypot(m[a + 8], m[a + 10]);
          if (!sx || !sz) continue;
          const width = slab[0] * sx,
            depth = slab[2] * sz;
          const c = m[a] / sx,
            s = -m[a + 2] / sx;
          roads.push(x, y, z, (Math.atan2(s, c) * 180) / Math.PI, width, slab[1] * m[a + 5], depth);
          // A genuine raised deck must neither paint asphalt on the valley
          // floor nor be pulled down by the road vertex shader.
          if (Math.abs(y - this.field.heightAt(x, z)) > 1.25) continue;
          spans.push(x, z, c, s, width, depth);
          tile.streets.push({
            x, z, c, s, width, length: depth,
            lift: Math.min(.048, slab[1]) * m[a+5] + .003,
            shoulder: width >= 6 && width <= 8 && recipe.id.startsWith("roads.seg.2l_"),
          });
          const dx = x - tile.origin.x,
            dz = z - tile.origin.y;
          if (Math.min(dx, dz, SIDE - dx, SIDE - dz) < 0.5 * (width + depth) + 65)
            fringe.push(x, z, c, s, width, depth);
        }
      }
    if (marked) {
      tile.lanes = marked.spans;
      for (const {axis:{x,z,c,s},length,width} of marked.spans) {
        const breadth=width?width[0]+width[1]:7.5;
        spans.push(x,z,c,s,breadth,length);
        const dx=x-tile.origin.x, dz=z-tile.origin.y;
        if (Math.min(dx,dz,SIDE-dx,SIDE-dz)<75) fringe.push(x,z,c,s,breadth,length);
      }
    }
    const deck = baked.divided && (deckPlans as Record<string,DeckPlan>)[baked.key];
    if (deck) {
      const {paint,pavement}=dividedLanes(deck.sections);
      tile.divided=paint;
      // The survey includes neighbour fringes already. Do not let the
      // terminal strips seed another round of guessed junctions.
      tile.recovered=completePavement(pavement,[],tile.recovered);
      if(tile.edge===768){
        const grade=(x:number,z:number)=>this.field.groundMeshHeightAt(x,z);
        appendMedian(tile.ground.geometry,deck.sections,grade);
        if(tile.groundSwap)appendMedian(tile.groundSwap.stored,deck.sections,grade);
      }
      if(tile.edge>=256) for(const {axis,length,width,owner} of paint)if(owner&&width)
        tile.streets.push({...axis,width:width[0]+width[1],length,lift:0,shoulder:true});
    }
    this.overlay.add(group, { roads: Float64Array.from(roads), roots: Float64Array.from(roots) });
    tile.spans = Float64Array.from(spans);
    tile.fringe = Float64Array.from(fringe);
    tile.initialized = true;
    this.streetRevision++;
    this.tiles.set(key(tile.i, tile.j), tile);
    this.invalidate(tile);
    if(tile.roadFloor)visual=seatRoadside(visual,tile.roadFloor,(x,z)=>this.field.groundMeshHeightAt(x,z));
    const metro = tonkMetro(visual, (x,z)=>this.field.groundMeshHeightAt(x,z));
    if (metro) {
      const mesh = new THREE.InstancedMesh(this.stoneBox, this.concrete, metro.blocks.length);
      const matrix = new THREE.Matrix4(), tint = new THREE.Color();
      metro.blocks.forEach(({x,y,z,w,h,d,s,c,color},i)=>{
        matrix.set(c*w,0,s*d,x, 0,h,0,y, -s*w,0,c*d,z, 0,0,0,1);
        mesh.setMatrixAt(i,matrix);
        mesh.setColorAt(i,tint.set(color));
      });
      mesh.name = "Tonk Road metro";
      mesh.userData.layer = "buildings";
      mesh.visible = buildings;
      mesh.receiveShadow = true;
      mesh.castShadow = tile.edge === 768;
      group.add(mesh);
      return metro.visual;
    }
    return visual;
  }

  private pavementRevision = 0;
  readonly interior = new RoadInterior();
  readonly contact=new Contact(512);
  prepareWalls(camera:THREE.PerspectiveCamera, enabled:boolean){
    this.hidden.update(camera,this.byGroup,enabled);
  }
  updateContact(x:number,z:number){
    this.interior.update(x,z,this.pavementRevision,this.tiles.values());
    this.contact.begin(x,z,this.streetRevision,this.tiles.values());
  }
  streetRevision = 0;

  streetsNear(x:number,z:number) {
    const out:Street[]=[];
    for(const tile of this.tiles.values()){
      if(Math.abs(tile.origin.x+200-x)>370 || Math.abs(tile.origin.y+200-z)>370)continue;
      for(const road of tile.streets)
        if((road.x-x)**2+(road.z-z)**2<170**2)out.push(road);
    }
    return out;
  }

  private invalidate(tile: Tile) {
    if (tile.fringe.length === 0) {
      if (this.tiles.get(key(tile.i, tile.j)) === tile) this.dirty.add(tile);
      return;
    }
    for (let i = tile.i - 1; i <= tile.i + 1; i++)
      for (let j = tile.j - 1; j <= tile.j + 1; j++) {
        const t = this.tiles.get(key(i, j));
        if (t) this.dirty.add(t);
      }
  }

  get pending() {
    return this.dirty.size;
  }

  /** Stamp one tile per preparation slice. Neighbour fringe records avoid
   * cutting a long or rotated road at a chunk boundary. */
  prepare() {
    const tile = this.dirty.values().next().value as Tile | undefined;
    if (!tile) return;
    this.dirty.delete(tile);
    const lists = [tile.spans];
    const lanes = tile.lanes?.slice() ?? [];
    if(tile.divided)lanes.push(...tile.divided);
    let length = tile.spans.length;
    for (let i = tile.i - 1; i <= tile.i + 1; i++)
      for (let j = tile.j - 1; j <= tile.j + 1; j++) {
        const t = this.tiles.get(key(i, j));
        if (t && t !== tile && t.fringe.length) {
          if (t.lanes) lanes.push(...t.lanes);
          lists.push(t.fringe);
          length += t.fringe.length;
        }
      }
    const boxes = lists.length === 1 ? tile.spans : new Float64Array(length);
    if (lists.length > 1) {
      let k = 0;
      for (const list of lists) {
        boxes.set(list, k);
        k += list.length;
      }
    }
    const n = tile.edge;
    if (length === 0 && tile.recovered.length === 0 && !tile.walk && tile.mask.image.width === 1) return;
    const original = junctionAprons(coverRoadJoints(boxes));
    const links = carriagewayLinks(boxes, (x, z, r) => {
      const owner = this.tiles.get(key(Math.floor((x + 4000) / SIDE), Math.floor((z + 4000) / SIDE)));
      if (!owner) return false;
      for (const f of owner.blockers) {
        const dx = x - f.x, dz = z - f.z;
        if (Math.abs(dx * f.c - dz * f.s) < f.w + r && Math.abs(dx * f.s + dz * f.c) < f.d + r) return true;
      }
      return false;
    });
    const pavement = completePavement(original, links, tile.recovered);
    if (tile.edge === 768) {
      tile.pavement = pavement;
      this.pavementRevision++;
    }
    const distance = this.field.roadMask(tile.origin.x, tile.origin.y, n, pavement);
    const paint = n>=256 && lanes.length ? paintLanes(distance,tile.origin.x,tile.origin.y,n,lanes) : distance;
    const avenues = paint!==distance;
    const reuse = tile.mask.format === THREE.RGFormat ? tile.mask.image.data as Uint8Array : undefined;
    const roadData = n===768
      ? laneFinish(distance,tile.origin.x,tile.origin.y,n,pavement,avenues?paint:reuse)
      : paint;
    const data=tile.walk && n>=256 ? stonePath(roadData,tile.origin.x,tile.origin.y,n,tile.walk) : roadData;
    const format = avenues ? THREE.RGBAFormat : data === distance ? THREE.RedFormat : THREE.RGFormat;
    if (tile.mask.image.width !== n || tile.mask.format !== format) tile.mask.dispose();
    tile.avenues.value = avenues;
    tile.mask.format = format;
    tile.mask.image = { width: n, height: n, data };
    tile.mask.needsUpdate = true;
  }

  unregister(group: THREE.Group) {
    const tile = this.byGroup.get(group);
    if (!tile) return;
    const id = key(tile.i, tile.j);
    if (this.tiles.get(id) === tile) {
      this.streetRevision++;
      this.tiles.delete(id);
      this.pavementRevision++;
      this.invalidate(tile);
    }
    this.dirty.delete(tile);
    this.byGroup.delete(group);
    this.overlay.remove(group);
    this.night.version++;
    tile.mask.dispose();
    tile.surface.dispose();
  }

  dispose() {
    this.interior.texture.dispose();
    this.aggregate.dispose();
    this.contact.dispose();
    for (const tile of this.byGroup.values()) {
      tile.mask.dispose();
      tile.surface.dispose();
    }
    this.tiles.clear();
    this.dirty.clear();
    this.byGroup.clear();
    this.ranges.removeFromParent();
    this.ranges.geometry.dispose();
    this.ranges.material.dispose();
    this.stoneBox.dispose();
    this.concrete.dispose();
    this.plaster.dispose();
    this.heights.dispose();
    this.overlay.dispose();
  }
}
