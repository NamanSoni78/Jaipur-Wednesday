import * as T from "three";
import { evaluateGeometry, evalPartToGeometry } from "../objects/interpreter";
import { objectLibrary } from "../objects/library";
import { outfitSeed, recipes, type Kind } from "./routes";

const cloth = [0xe14c25, 0x136064, 0xe49b16, 0xb52259, 0x344884, 0xffe5af, 0x882d25, 0x389379];
const skin = [0x81462b, 0xab6742, 0x63321f, 0xc48353];

type Model = { id: number; color: T.Color; wheel?: number[]; lamp?: T.Color }[];
// One batch for clothing, articulated limbs and recipe parts. Reuse instance
// slots across camera moves and only upload transforms for the visible cast.
export class Figures {
  readonly night = { value: 0 };
  readonly material = new T.MeshStandardMaterial({ roughness: 0.78 });
  readonly batch = new T.BatchedMesh(2048, 48000, 160000, this.material);
  private readonly ball = this.add(new T.SphereGeometry(1, 6, 4));
  private readonly body = this.add(new T.CylinderGeometry(0.78, 1, 1, 6));
  private readonly garments = [1, 2, 3].map((style) =>
    this.add(new T.CylinderGeometry(0.8, 1, 1, 10), undefined, style),
  );
  private readonly box = this.add(new T.BoxGeometry());
  private readonly models = new Map<string, Model>();
  private readonly local = new T.Matrix4();
  private readonly color = new T.Color();
  private readonly pivot = new T.Matrix4();
  private allocated = 0;
  private used = 0;
  private started = false;
  private disposed = false;

  constructor() {
    this.batch.frustumCulled = false;
    this.batch.sortObjects = false;
    this.batch.receiveShadow = true;
    this.batch.name = "Jaipur street life";
    this.material.onBeforeCompile = (shader) => {
      shader.uniforms.uLifeNight = this.night;
      shader.uniforms.uTruckArt = { value: objectLibrary.getTexture("vehicles/truck_art_a") };
      shader.uniforms.uSpokes = { value: objectLibrary.getTexture("vehicles/spoke_wheel_cutout") };
      shader.uniforms.uCanopy = { value: objectLibrary.getTexture("vehicles/auto_canopy_a") };
      shader.vertexShader =
        "attribute vec3 lamp; attribute float finish; varying vec3 vLamp; varying vec3 vCloth;\n" +
        shader.vertexShader.replace(
          "#include <begin_vertex>",
          "#include <begin_vertex>\nvLamp=lamp; vCloth=vec3(uv,finish);",
        );
      shader.fragmentShader =
        "uniform float uLifeNight; uniform sampler2D uTruckArt, uSpokes, uCanopy; varying vec3 vLamp; varying vec3 vCloth;\n" +
        shader.fragmentShader
          .replace(
            "#include <color_fragment>",
            `#include <color_fragment>
          if(vCloth.z>5.5){
            diffuseColor.rgb*=texture2D(uCanopy,vCloth.xy).rgb;
          }else if(vCloth.z>4.5){
            vec4 wheel=texture2D(uSpokes,vCloth.xy);
            if(wheel.a<.45) discard;
            diffuseColor.rgb*=wheel.rgb;
          }else if(vCloth.z>3.5){
            diffuseColor.rgb*=texture2D(uTruckArt,vCloth.xy).rgb;
          }else if(vCloth.z>.5){
            vec2 p=vCloth.xy;
            float detail=1.-smoothstep(6.,23.,length(vViewPosition));
            float folds=sin(p.x*62.83+.93*sin(p.y*4.6))*.12+.085*sin(p.x*113.1+p.y*2.);
            float hem=1.-smoothstep(.007,.014,abs(p.y-.066));
            vec2 motif=fract(p*vec2(14.,9.))-.5;
            float printDot=vCloth.z<1.5 ? 0. : vCloth.z<2.5 ?
              1.-smoothstep(.06,.14,length(motif)) : 1.-smoothstep(.015,.047,abs(motif.y+.4*abs(motif.x)));
            diffuseColor.rgb*=.91+detail*folds;
            diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.9,.51,.16),detail*(.72*hem+.33*printDot));
          }`,
          )
          .replace(
            "#include <emissivemap_fragment>",
            "#include <emissivemap_fragment>\ntotalEmissiveRadiance+=vLamp*uLifeNight;",
          );
    };
  }

  private add(g: T.BufferGeometry, lamp?: T.Color, finish = 0) {
    const data = new Float32Array(3 * g.attributes.position.count);
    g.setAttribute(
      "finish",
      new T.BufferAttribute(new Float32Array(g.attributes.position.count).fill(finish), 1),
    );
    if (lamp) for (let i = 0; i < data.length; i += 3) lamp.toArray(data, i);
    g.setAttribute("lamp", new T.BufferAttribute(data, 3));
    const id = this.batch.addGeometry(g);
    g.dispose();
    return id;
  }

  load() {
    if (this.started) return;
    this.started = true;
    for (const [kind, id] of Object.entries(recipes)) {
      void objectLibrary
        .loadRecipe(id)
        .then((r) => {
          if (this.disposed) return;
          // The cow's LOD1 is six boxes, conspicuous at a kerb.
          for (const lod of kind === "cow" ? [0, 1, 2] : [1, 2]) {
            const parts = lod === 0 ? r.parts : lod === 2 ? r.lod2 : r.lod1;
            const model: Model = [];
            // Retain the authored lamps, which are generally stripped from LOD1.
            const selected = [...(parts ?? r.parts)];
            if (lod === 1)
              for (const p of r.parts) {
                if (r.materials[p.mat ?? 0].emissive && !selected.some((q) => q.mat === p.mat))
                  selected.push(p);
              }
            const wheels =
              kind === "cow"
                ? []
                : selected.filter(
                    (p) =>
                      p.pos &&
                      p.pos[1] < 0.5 &&
                      ((p.op === "cyl" && Math.abs(p.rot?.[2] ?? 0) === 90) ||
                        r.materials[p.mat ?? 0].tex?.includes("spoke")),
                  );
            const groups = [selected.filter((p) => !wheels.includes(p)), ...wheels.map((p) => [p])];
            for (const group of groups) {
              for (const part of evaluateGeometry({ ...r, parts: group }).parts) {
                const m = r.materials[part.mat];
                const lamp = m.emissive
                  ? new T.Color(m.emissive).multiplyScalar(m.emissiveIntensity ?? 1)
                  : undefined;
                const geometry = evalPartToGeometry(part);
                const wheel = group.length === 1 && wheels.includes(group[0]) ? group[0].pos : undefined;
                // Mirrored wheels share a transverse axle.
                if (wheel) geometry.translate(0, -wheel[1], -wheel[2]);
                const style =
                  m.tex === "vehicles/truck_art_a"
                    ? 4
                    : m.tex === "vehicles/spoke_wheel_cutout"
                      ? 5
                      : m.tex === "vehicles/auto_canopy_a"
                        ? 6
                        : 0;
                model.push({
                  id: this.add(geometry, lamp, style),
                  color: new T.Color(m.color ?? 0xffffff),
                  wheel,
                });
              }
            }
            this.models.set(kind + lod, model);
          }
        })
        .catch((err) => console.warn("Street recipe unavailable", id, err));
    }
  }

  private put(id: number, tint: number | T.Color) {
    const slot = this.used++;
    if (slot === this.allocated) {
      this.batch.addInstance(id);
      this.allocated++;
    } else {
      this.batch.setGeometryIdAt(slot, id);
      this.batch.setVisibleAt(slot, true);
    }
    this.batch.setMatrixAt(slot, this.local.premultiply(this.pivot));
    this.batch.setColorAt(slot, typeof tint === "number" ? this.color.setHex(tint) : tint);
  }

  private limb(
    id: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    color: number,
    angle = 0,
  ) {
    this.local
      .makeRotationX(angle)
      .scale(this.scale.set(w, h, d))
      .setPosition(x, y, z);
    this.put(id, color);
  }
  private readonly scale = new T.Vector3();

  draw(kind: Kind, x: number, y: number, z: number, yaw: number, seed: number, travel: number, dist: number) {
    const size = kind === "walker" ? 0.9 + 0.025 * (seed % 8) : 1;
    this.pivot.makeRotationY(yaw).scale(this.scale.setScalar(size)).setPosition(x, y, z);
    const outfit = outfitSeed(seed);
    const garment = this.garments[(outfit >>> 6) % 3];
    const dye = cloth[outfit % cloth.length],
      face = skin[(outfit >>> 8) % skin.length];
    if (kind !== "walker") {
      const lod = kind === "cow" && dist < 14 ? 0 : dist > 40 ? 2 : 1;
      const model = this.models.get(kind + lod);
      if (!model) return false;
      for (const { id, color, wheel } of model) {
        if (wheel) this.local.makeRotationX(travel / wheel[1]).setPosition(0, wheel[1], wheel[2]);
        else this.local.identity();
        this.put(id, color);
      }
      if (kind === "cow" || dist > 60) return true;
      this.limb(this.body, 0, 1.01, 0.44, 0.2, 0.53, 0.13, dye, -0.12);
      this.limb(this.ball, 0, 1.42, 0.5, 0.12, 0.15, 0.12, face);
      for (const side of [-1, 1]) this.limb(this.box, 0.17 * side, 1.16, 0.67, 0.085, 0.43, 0.085, dye, -1.2);
      return true;
    }
    if (dist > 43) {
      this.limb(this.box, 0, 1.07, 0, 0.39, 0.87, 0.26, dye);
      this.limb(this.box, 0, 0.34, 0, 0.26, 0.68, 0.2, 0x392b2d);
      this.limb(this.box, 0, 1.61, 0, 0.21, 0.26, 0.21, face);
      return true;
    }
    const close = dist < 18,
      sari = seed % 3 === 0,
      swing = Math.sin(travel * 4.3) * 0.4;
    const bob = 0.028 * (1 - (swing / 0.4) ** 2);
    const build = 0.92 + ((seed >> 3) % 5) * 0.04;
    const hair = seed % 5 ? 0x241917 : 0x56453c;
    const trousers = [0x443940, 0x30394d, 0xe7d4b0, 0x40372c][(seed >> 3) % 4];
    this.limb(garment, 0, 1.06 + bob, 0, 0.225 * build, 0.82, 0.145, dye);
    this.limb(this.ball, 0, 1.59 + bob, 0.015, 0.125, 0.16, 0.135, face);
    this.limb(this.ball, 0, 1.69 + bob, -0.01, 0.131, 0.091, 0.139, hair);
    if (close) {
      if (sari) this.limb(this.ball, 0, 1.58 + bob, -0.13, 0.084, 0.093, 0.07, hair);
      if (!sari && seed % 4 === 1) this.limb(this.ball, 0, 1.714 + bob, -0.008, 0.156, 0.1, 0.156, 0xce4928);
      for (const side of [-1, 1])
        this.limb(this.ball, side * 0.049, 1.61 + bob, 0.132, 0.015, 0.008, 0.01, hair);
      // A neck and ears break up the spherical silhouette at walking distance.
      this.limb(this.body, 0, 1.49 + bob, 0, 0.072, 0.16, 0.07, face);
      for (const side of [-1, 1])
        this.limb(this.ball, side * 0.119, 1.58 + bob, 0.01, 0.024, 0.041, 0.025, face);
      this.limb(this.ball, 0, 1.58 + bob, 0.14, 0.028, 0.033, 0.027, face);
    }
    const trim = cloth[(outfit + 2) % cloth.length];
    this.limb(this.ball, 0, 1.38 + bob, 0, 0.236 * build, 0.102, 0.134, dye);
    this.limb(this.body, 0, 1.47 + bob, 0, 0.105, 0.047, 0.093, trim);
    if (close && (sari || seed % 4 === 2)) {
      this.local
        .makeRotationZ(-0.41)
        .scale(this.scale.set(0.105, 0.8, 0.032))
        .setPosition(0, 1.07 + bob, 0.13);
      this.put(this.box, trim);
    }
    if (sari) {
      this.limb(garment, 0, 0.45, 0, 0.25, 0.77, 0.21, dye);
      this.limb(this.box, -0.15, 1.09, -0.14, 0.14, 0.84, 0.06, trim, 0.12);
    }
    for (const sign of [-1, 1]) {
      const a = sign * swing;
      if (close) {
        // Pivot the forearm at the moving elbow. Bend the knee during
        // recovery and solve the lower leg from knee to ankle.
        const x = sign * 0.208 * build;
        const elbowY = 1.395 + bob - 0.3 * Math.cos(a);
        const elbowZ = 0.3 * Math.sin(a);
        const reach = a + 0.28;
        this.limb(this.body, x, elbowY + 0.15 * Math.cos(a), elbowZ * 0.5, 0.065, 0.32, 0.067, dye, -a);
        this.limb(
          this.body,
          x,
          elbowY - 0.115 * Math.cos(reach),
          elbowZ + 0.115 * Math.sin(reach),
          0.048,
          0.26,
          0.049,
          seed % 2 ? dye : face,
          -reach,
        );
        this.limb(
          this.ball,
          x,
          elbowY - 0.25 * Math.cos(reach),
          elbowZ + 0.25 * Math.sin(reach),
          0.044,
          0.068,
          0.05,
          face,
        );
        const lift = 0.105 * Math.max(0, -sign * Math.cos(travel * 4.3));
        const ankle = -0.68 * Math.sin(a);
        if (!sari) {
          const knee = ankle * 0.5 + 0.035 + lift * 0.95;
          const kneeY = 0.435 + lift * 0.5;
          const dz = ankle - knee,
            dy = kneeY - 0.09 - lift;
          this.limb(
            this.body,
            sign * 0.096,
            0.6 + lift * 0.25,
            knee * 0.5,
            0.087,
            0.37,
            0.09,
            trousers,
            -Math.atan2(knee, 0.77 - kneeY),
          );
          this.limb(
            this.body,
            sign * 0.096,
            kneeY - dy * 0.5,
            knee + dz * 0.5,
            0.071,
            Math.hypot(dz, dy) + 0.045,
            0.078,
            trousers,
            -Math.atan2(dz, dy),
          );
        }
        this.limb(this.ball, sign * 0.096, 0.06 + lift, 0.04 + ankle, 0.078, 0.061, 0.145, 0x281f19);
        continue;
      }
      this.limb(this.body, sign * 0.215, 1.16 + bob, 0.28 * Math.sin(a), 0.069, 0.54, 0.069, dye, -a);
      this.limb(this.ball, sign * 0.215, 0.89 + bob, 0.54 * Math.sin(a), 0.056, 0.085, 0.056, face);
      if (!sari) this.limb(this.body, sign * 0.1, 0.41, -0.37 * Math.sin(a), 0.084, 0.69, 0.084, trousers, a);
      this.limb(
        this.box,
        0.1 * sign,
        0.055 + Math.max(0, a) * 0.13,
        0.035 - 0.68 * Math.sin(a),
        0.145,
        0.1,
        0.25,
        0x281f19,
      );
    }
    return true;
  }
  finish(night: number) {
    for (let i = this.used; i < this.allocated; i++) this.batch.setVisibleAt(i, false);
    this.batch.visible = this.used > 0;
    this.night.value = night;
    this.used = 0;
  }
  dispose() {
    this.disposed = true;
    this.batch.dispose();
    this.material.dispose();
  }
}
