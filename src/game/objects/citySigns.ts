import * as T from "three";

export const gantry = "handmade_z26.infra.highway_gantry_4l.a";
export const fascia =
  /^handmade_z26\.bldg\.(showroom_compact_2f|highway_(plaza_4f|showroom_3f)|bazaar_shophouse_[23]f|kiosk_shop_1f)\./;

// The source uses two raised strokes in place of each destination.
// Reuse the upper strokes as full rear panels on the opposite girder.
// This works before aPane, BatchedMesh bounds and shadow geometry are built.
export function faceGantry(g: T.BufferGeometry, base: number) {
  const { position: p, aStyle: style } = g.attributes;
  const idx = g.index;
  if (!idx || !p || !style) return false;
  const back: number[] = [];
  const drop = new Set<number>();
  for (let i = 0; i < p.count; i++) {
    if (style.getX(i) !== base + 3) continue;
    if (Math.abs(p.getY(i) - 7.25) < 0.12) back.push(i);
    else if (Math.abs(p.getY(i) - 6.72) < 0.1) drop.add(i);
  }
  if (back.length !== 48 || drop.size !== 48) return false;
  const keep: number[] = [];
  for (let i = 0; i < idx.count; i++) if (!drop.has(idx.getX(i))) keep.push(idx.getX(i));
  if (keep.length !== idx.count - 72) return false;
  for (const i of back) {
    const x = Math.sign(p.getX(i)) * 3.3;
    p.setXYZ(
      i,
      x + (p.getX(i) - x) * (5.2 / 4.2),
      6.95 + (p.getY(i) - 7.25) * (1.55 / 0.22),
      -0.24 + (p.getZ(i) - 0.34) * (0.14 / 0.06),
    );
    style.setX(i, base + 2);
  }
  g.setIndex(new T.BufferAttribute(new Uint32Array(keep), 1));
  return true;
}

// Four pairs face the four broad directions. These are district names,
// never turn-by-turn instructions or made-up distance estimates.
const roads = [
  ["पानीपेच", "Pani Pech"],
  ["सीकर रोड", "Sikar Road"],
  ["अजमेर रोड", "Ajmer Road"],
  ["सिविल लाइन्स", "Civil Lines"],
  ["रेलवे जंक्शन", "Railway Jn"],
  ["चाँदपोल", "Chandpole"],
  ["झोटवाड़ा", "Jhotwara"],
  ["बनी पार्क", "Bani Park"],
];
const shops = [
  ["अनारकली", "ANARKALI TEXTILES"],
  ["नीलम", "NEELAM ELECTRICALS"],
  ["आरावली", "ARAVALI MOTORS"],
  ["किरण", "KIRAN JEWELLERS"],
  ["नवीन", "NAVEEN FURNITURE"],
  ["केसर", "KESAR MITHAI"],
  ["मयूर", "MAYUR CERAMICS"],
  ["गुलाब", "GULAB TRADERS"],
];

// One mipmapped coverage channel, allocated on first use. The same
// texture serves opposing traffic and all storefronts, including night.
export function printSigns(paintGallery: (ctx: CanvasRenderingContext2D) => void) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 1024;
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;
  ctx.fillStyle = ctx.strokeStyle = "white";
  ctx.lineJoin = "round";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  const hindi = 'bold 50px "Noto Sans Devanagari", Mangal, sans-serif';
  ctx.font = hindi;
  // Some mobile devices only ship a Latin font. A missing-glyph box
  // has the same advance for both of these different Hindi letters.
  const devanagari =
    ctx.measureText("क").width !== ctx.measureText("छ").width ||
    ctx.measureText("क").width !== ctx.measureText("र").width;
  for (const [i, [hi, en]] of [...roads, ...shops].entries()) {
    ctx.save();
    const shop = i >= 8;
    const y = shop ? 640 + Math.floor((i - 8) / 2) * 96 : Math.floor(i / 2) * 160;
    ctx.translate((i % 2) * 512, y);
    if (!shop) {
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.roundRect(10, 9, 492, 142, 12);
      ctx.stroke();
      ctx.lineWidth = 12;
      ctx.beginPath();
      ctx.moveTo(64, 125);
      ctx.lineTo(64, 37);
      ctx.moveTo(31, 75);
      ctx.lineTo(64, 37);
      ctx.lineTo(97, 75);
      ctx.stroke();
      if (devanagari) {
        ctx.font = hindi;
        ctx.fillText(hi, 302, 54, 354);
      }
      ctx.font = "bold 55px Arial, sans-serif";
      ctx.fillText(en, 302, devanagari ? 112 : 82, 359);
    } else {
      ctx.lineWidth = 3;
      ctx.strokeRect(8, 7, 496, 82);
      if (devanagari) {
        ctx.font = hindi;
        ctx.fillText(hi, 94, 50, 134);
        ctx.fillRect(172, 20, 2, 56);
      }
      ctx.font = "bold 53px Arial, sans-serif";
      ctx.fillText(en, devanagari ? 336 : 256, 50, devanagari ? 298 : 448);
    }
    ctx.restore();
  }
  const pixels = ctx.getImageData(0, 0, 1024, 1024).data;
  paintGallery(ctx);
  const gallery = ctx.getImageData(0, 0, 1024, 1024).data;
  for (let i = 3; i < gallery.length; i += 4) gallery[i] = pixels[i];
  const atlas = new T.DataTexture(new Uint8Array(gallery.buffer), 1024, 1024, T.RGBAFormat);
  atlas.name = "Jaipur street lettering & rooms";
  atlas.minFilter = T.LinearMipmapLinearFilter;
  atlas.magFilter = T.LinearFilter;
  atlas.generateMipmaps = true;
  atlas.needsUpdate = true;
  return atlas;
}

// Encode the sheet address with the existing varyings. The opposing
// face is read from its own right, in the direction of approaching cars.
export const signVertex = `
if(vFamily<-.5){
  vPbr.z=0.;
  vEmissive=vec3(0.);
  if(vFamily==-1. && normal.z*position.z>.29){
    vec2 drive=-normal.z*batchingMatrix[2].xz;
    float row=abs(drive.x)>abs(drive.y)?(drive.x>0.?2.:3.):(drive.y>0.?1.:0.);
    float right=position.x*normal.z;
    vec2 board=vec2((right-sign(right)*3.3)/5.2,(position.y-6.95)/1.55)+.5;
    vAtlasUv=(vec2(step(0.,right)*512.,row*160.)+vec2(board.x,1.-board.y)*vec2(512.,160.))/1024.;
  } else if(vFamily==-2. && normal.z>.99){
    float choice=floor(vFinish.y*8.);
    vAtlasUv=(vec2(mod(choice,2.)*512.,640.+floor(choice*.5)*96.)+vec2(uv.x,1.-uv.y)*vec2(512.,96.))/1024.;
  } else vFamily=0.;
}`;

export const signFragment = `
if(vFamily<-.5){
  float lettering=texture2D(uSignInk,vAtlasUv).a;
  bool shop=vFamily==-2.;
  vec3 ground=shop ? (vFinish.y<.31?vec3(.34,.035,.012):
    vFinish.y<.72?vec3(.014,.057,.154):vec3(.02,.115,.086)) : vec3(.009,.119,.057);
  vec3 white=shop?vec3(.99,.86,.63):vec3(.91,.98,1.);
  diffuseColor.rgb=mix(ground,white,lettering);
  float front=pow(max(dot(worldN,normalize(cameraPosition-worldP)),0.),3.);
  totalEmissiveRadiance+=diffuseColor.rgb*(.115+power*(shop?.49:.17+.43*front));
}
`;
