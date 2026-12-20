import * as T from "three";
import { evaluateGeometry, evalPartToGeometry } from "../objects/interpreter";
import { objectLibrary } from "../objects/library";
import { recipes, type Kind } from "./routes";

const cloth = [0xe14c25,0x136064,0xe49b16,0xb52259,0x344884,0xffe5af,0x882d25,0x389379];
const skin = [0x81462b,0xab6742,0x63321f,0xc48353];

type Model = {id:number;color:T.Color;wheel?:number[];lamp?:T.Color}[];
// One batch for clothing, articulated limbs and recipe parts. Reuse instance
// slots across camera moves and only upload transforms for the visible cast.
export class Figures {
  readonly night = {value:0};
  readonly material = new T.MeshStandardMaterial({roughness:.78});
  readonly batch = new T.BatchedMesh(2048,48000,160000,this.material);
  private readonly ball = this.add(new T.SphereGeometry(1,7,5));
  private readonly body = this.add(new T.CylinderGeometry(.78,1,1,8));
  private readonly box = this.add(new T.BoxGeometry());
  private readonly models = new Map<string,Model>();
  private readonly local = new T.Matrix4();
  private readonly color = new T.Color();
  private readonly pivot = new T.Matrix4();
  private allocated=0;
  private used=0;
  private started=false;
  private disposed=false;

  constructor(){
    this.batch.frustumCulled=false;
    this.batch.sortObjects=false;
    this.batch.receiveShadow=true;
    this.batch.name="Jaipur street life";
    this.material.onBeforeCompile=shader=>{
      shader.uniforms.uLifeNight=this.night;
      shader.vertexShader="attribute vec3 lamp; varying vec3 vLamp;\n"+shader.vertexShader.replace(
        "#include <begin_vertex>","#include <begin_vertex>\nvLamp=lamp;");
      shader.fragmentShader="uniform float uLifeNight; varying vec3 vLamp;\n"+shader.fragmentShader.replace(
        "#include <emissivemap_fragment>","#include <emissivemap_fragment>\ntotalEmissiveRadiance+=vLamp*uLifeNight;");
    };
  }

  private add(g:T.BufferGeometry,lamp?:T.Color){
    const data=new Float32Array(3*g.attributes.position.count);
    if(lamp)for(let i=0;i<data.length;i+=3)lamp.toArray(data,i);
    g.setAttribute("lamp",new T.BufferAttribute(data,3));
    const id=this.batch.addGeometry(g);
    g.dispose();
    return id;
  }

  load(){
    if(this.started)return;
    this.started=true;
    for(const [kind,id] of Object.entries(recipes)){
      void objectLibrary.loadRecipe(id).then(r=>{
        if(this.disposed)return;
        for(const lod of [1,2] as const){
          const parts=lod===2?r.lod2:r.lod1;
          const model:Model=[];
          // Retain the authored lamps, which are generally stripped from LOD1.
          const selected=[...(parts??r.parts)];
          if(lod===1)for(const p of r.parts){
            if(r.materials[p.mat??0].emissive && !selected.some(q=>q.mat===p.mat)) selected.push(p);
          }
          const wheels=kind==="cow"?[]:selected.filter(p=>p.op==="cyl"&&p.pos&&p.pos[1]<.5&&Math.abs(p.rot?.[2]??0)===90);
          const groups=[selected.filter(p=>!wheels.includes(p)),...wheels.map(p=>[p])];
          for(const group of groups){
            for(const part of evaluateGeometry({...r,parts:group}).parts){
              const m=r.materials[part.mat];
              const lamp=m.emissive?new T.Color(m.emissive).multiplyScalar(m.emissiveIntensity??1):undefined;
              const geometry=evalPartToGeometry(part);
              const wheel=group.length===1&&wheels.includes(group[0])?group[0].pos:undefined;
              // Mirrored wheels share a transverse axle.
              if(wheel)geometry.translate(0,-wheel[1],-wheel[2]);
              model.push({id:this.add(geometry,lamp),color:new T.Color(m.color??0xffffff),wheel});
            }
          }
          this.models.set(kind+lod,model);
        }
      }).catch(err=>console.warn("Street recipe unavailable",id,err));
    }
  }

  private put(id:number,tint:number|T.Color){
    const slot=this.used++;
    if(slot===this.allocated){this.batch.addInstance(id);this.allocated++;}
    else {this.batch.setGeometryIdAt(slot,id);this.batch.setVisibleAt(slot,true);}
    this.batch.setMatrixAt(slot,this.local.premultiply(this.pivot));
    this.batch.setColorAt(slot,typeof tint==="number"?this.color.setHex(tint):tint);
  }

  private limb(id:number,x:number,y:number,z:number,w:number,h:number,d:number,color:number,angle=0){
    this.local.makeRotationX(angle).scale(this.scale.set(w,h,d)).setPosition(x,y,z);
    this.put(id,color);
  }
  private readonly scale=new T.Vector3();

  draw(kind:Kind,x:number,y:number,z:number,yaw:number,seed:number,travel:number,dist:number){
    const size=kind==="walker"?.9+.025*(seed%8):1;
    this.pivot.makeRotationY(yaw).scale(this.scale.setScalar(size)).setPosition(x,y,z);
    const dye=cloth[seed%cloth.length], face=skin[(seed>>2)%skin.length];
    if(kind!=="walker"){
      const model=this.models.get(kind+(dist>40?2:1));
      if(!model)return false;
      for(const {id,color,wheel} of model){
        if(wheel)this.local.makeRotationX(travel/wheel[1]).setPosition(0,wheel[1],wheel[2]);
        else this.local.identity();
        this.put(id,color);
      }
      if(kind==="cow"||dist>60)return true;
      this.limb(this.body,0,1.01,.44,.2,.53,.13,dye,-.12);
      this.limb(this.ball,0,1.42,.5,.12,.15,.12,face);
      for(const side of [-1,1])this.limb(this.box,.17*side,1.16,.67,.085,.43,.085,dye,-1.2);
      return true;
    }
    if(dist>60){
      this.limb(this.box,0,1.07,0,.39,.87,.26,dye);
      this.limb(this.box,0,.34,0,.26,.68,.2,0x392b2d);
      this.limb(this.box,0,1.61,0,.21,.26,.21,face);
      return true;
    }
    const sari=seed%3===0, swing=Math.sin(travel*4.3)*.4;
    const bob=.035*Math.abs(swing);
    this.limb(this.body,0,1.06+bob,0,.235,.82,.155,dye);
    this.limb(this.ball,0,1.59+bob,.015,.125,.16,.135,face);
    this.limb(this.ball,0,1.69+bob,-.01,.135,.091,.14,0x241917);
    const trim=cloth[(seed+2)%cloth.length];
    this.limb(this.body,0,1.43+bob,0,.20,.09,.17,trim);
    if(sari){
      this.limb(this.body,0,.45,0,.25,.77,.21,dye);
      this.limb(this.box,-.15,1.09,-.14,.14,.84,.06,trim,.12);
    }
    for(const sign of [-1,1]){
      const a=sign*swing;
      this.limb(this.body,sign*.215,1.16+bob,.28*Math.sin(a),.069,.54,.069,dye,-a);
      this.limb(this.ball,sign*.215,.89+bob,.54*Math.sin(a),.056,.085,.056,face);
      if(!sari)this.limb(this.body,sign*.1,.41,-.37*Math.sin(a),.084,.69,.084,0x443940,a);
      this.limb(this.box,.1*sign,.055+Math.max(0,a)*.13,.035-.68*Math.sin(a),.145,.1,.25,0x281f19);
    }
    return true;
  }
  finish(night:number){
    for(let i=this.used;i<this.allocated;i++)this.batch.setVisibleAt(i,false);
    this.batch.visible=this.used>0;
    this.night.value=night;
    this.used=0;
  }
  dispose(){this.disposed=true;this.batch.dispose();this.material.dispose();}
}
