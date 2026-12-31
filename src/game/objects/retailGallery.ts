// Rooms seen through the glazing, not full scenes. The sign atlas alpha
// belongs to the lettering. RGB holds a set of 16 independent 512x128
// elevations. A ray can hit a cabinet in front of a different back wall.
// The detail is generated once, never once per shop, window or frame.
export function paintGallery(c: CanvasRenderingContext2D) {
  const rect = (x: number, y: number, w: number, h: number, fill: string | CanvasGradient) => {
    c.fillStyle = fill;
    c.fillRect(x, y, w, h);
  };
  const line = (a: number, b: number, x: number, y: number, ink: string, width = 1) => {
    c.beginPath();
    c.moveTo(a, b);
    c.lineTo(x, y);
    c.strokeStyle = ink;
    c.lineWidth = width;
    c.stroke();
  };
  const oval = (x: number, y: number, w: number, h: number, ink: string) => {
    c.fillStyle = ink;
    c.beginPath();
    c.ellipse(x, y, w, h, 0, 0, Math.PI * 2);
    c.fill();
  };
  const wood = "#603320",
    oak = "#b67a49",
    gold = "#f7bc5b",
    black = "#1e2124",
    milk = "#f1e6c9";
  const inks = ["#bc3834", "#318d92", "#eca93c", "#517975", "#e27351", "#456eb0", milk, "#902b4c"];
  function plant(x: number, y: number, size: number) {
    c.save();
    c.translate(x, y);
    c.scale(size, size);
    for (let i = 0; i < 19; i++) {
      const tilt = Math.sin(13.33 * i + x) * 1.6;
      const height = 15 + (i % 6) * 4 + Math.cos(i * 1.72) * 3;
      const u = Math.sin(tilt) * 12;
      line(0, -6, u, -height, "#5e702e", 1.2);
      c.save();
      c.translate(u, -height);
      c.rotate(tilt * 0.87);
      oval(0, 0, 1.62, 8, ["#172f25", "#4a622b", "#849534", "#19543b"][i % 4]);
      line(0, -7, 0.2, 6, "#dbe58388", 0.32);
      c.restore();
    }
    rect(-7, -10, 14, 10, "#b96138");
    rect(-8, -11, 16, 3, "#f6be78");
    c.restore();
  }
  function sofa(x: number, y: number, w: number, hue: string) {
    rect(x + 3, y - 14, w - 6, 13, wood);
    rect(x, y - 32, w, 24, hue);
    for (let j = 0; j < 3; j++) {
      const a = x + 8 + (j * (w - 16)) / 3;
      rect(a, y - 34, (w - 19) / 3, 20, hue);
      rect(a, y - 34, (w - 19) / 3, 2, "#ffffff66");
      rect(a, y - 30, 1, 16, "#00000077");
      rect(a, y - 14, (w - 19) / 3, 7, "#00000044");
      rect(a, y - 14, (w - 19) / 3, 1, milk);
    }
    rect(x, y - 22, 7, 16, hue);
    rect(x + w - 7, y - 22, 7, 16, hue);
    rect(x + 14, y - 23, 12, 12, "#deb262");
  }
  function desk(x: number, y: number, w: number) {
    rect(x + 5, y - 23, 6, 23, black);
    rect(x + w - 27, y - 23, 21, 23, wood);
    rect(x, y - 26, w, 4, oak);
    rect(x + w / 2 - 2, y - 37, 4, 12, black);
    rect(x + w / 2 - 19, y - 51, 38, 21, black);
    rect(x + w / 2 - 17, y - 49, 34, 17, "#80aabe");
    rect(x + w / 2 - 14, y - 46, 13, 2, milk);
    rect(x + w / 2 + 3, y - 46, 11, 8, "#457191");
    rect(x + 9, y - 36, 7, 10, milk);
  }
  function sparkle(x: number, y: number, w: number) {
    oval(x, y, w, 1.1, "#fff5c4");
    oval(x, y, 1, w, "#fffdf2");
  }
  c.save();
  c.globalAlpha = 1;
  rect(0, 0, 1024, 1024, "#000");
  for (let id = 0; id < 16; id++) {
    c.save();
    c.translate((id % 2) * 512, Math.floor(id / 2) * 128);
    c.beginPath();
    c.rect(0, 0, 512, 128);
    c.clip();
    const display = id < 8,
      foreground = id >= 8 && id < 12;
    if (!foreground) {
      const light = c.createLinearGradient(0, 0, 0, 128);
      light.addColorStop(0, "#8b6d56");
      light.addColorStop(0.23, id === 3 ? "#b99a67" : id === 13 ? "#8aa8aa" : "#e7caaa");
      light.addColorStop(0.85, id === 14 ? "#487e75" : "#a38466");
      light.addColorStop(1, "#493227");
      rect(0, 0, 512, 128, light);
      rect(0, 4, 512, 4, wood);
      rect(8, 9, 496, 2, "#ffe7ae");
      rect(0, 115, 512, 13, wood);
      if (display) {
        rect(221, 20, 70, 101, "#57362e");
        rect(226, 23, 60, 94, "#291f1c");
        rect(228, 25, 56, 7, oak);
        rect(240, 49, 32, 51, "#3d3124");
        rect(255, 32, 2, 85, "#886542");
        rect(250, 66, 2, 12, gold);
        rect(260, 66, 2, 12, gold);
      }
    }
    for (let j = 0; j < 2; j++) {
      const x = j ? 304 : 16;
      if (id === 0 || id === 7) {
        rect(x, 24, 192, 88, wood);
        for (let k = 0; k < 5; k++) {
          const u = x + 5 + k * 37;
          for (let s = 0; s < 3; s++) {
            const y = 51 + s * 27;
            rect(u, y - 23, 34, 23, "#221922");
            for (let f = 0; f < 5; f++) {
              const w = 24 + ((k + f * s + j) % 8);
              const h = y - 5 - f * 4;
              rect(u + 2, h, w, 3.8, inks[(f * 3 + k + j + s * 5) % 8]);
              rect(u + 7, h, 1.7, 4, gold);
              rect(u + 4, h, w - 4, 1, "#ffffff77");
            }
            rect(u - 1, y, 38, 2, oak);
          }
        }
      } else if (id === 1) {
        rect(x, 23, 192, 88, "#404e55");
        for (let k = 0; k < 4; k++) {
          const u = x + 26 + 45 * k;
          line(u, 23, u, 30 + 8 * k, black);
          oval(u, 35 + 8 * k, 13, 7, k % 2 ? oak : "#e8dabe");
          oval(u, 40 + 8 * k, 10, 3, "#fff7c2");
          rect(u - 20, 77, 40, 27, black);
          rect(u - 18, 79, 36, 22, k % 2 ? "#5295b5" : "#3d5763");
          rect(u - 17, 80, 19, 1, "#fff7e9");
        }
      } else if (id === 2) {
        rect(x, 31, 192, 70, "#243441");
        for (let k = 0; k < 4; k++) {
          const a = x + 28 + 45 * k;
          oval(a, 68, 20, 21, "#101820");
          oval(a, 68, 14, 14, "#cad3da");
          oval(a, 68, 12, 12, "#465762");
          for (let n = 0; n < 7; n++)
            line(a, 68, a + Math.sin(n * 0.898) * 11, 68 + Math.cos(n * 0.898) * 11, "#cdd1cd", 2);
        }
        rect(x, 94, 192, 4, "#ce4430");
      } else if (id === 3) {
        for (let k = 0; k < 3; k++) {
          const u = x + 31 + 64 * k;
          rect(u - 29, 19, 58, 78, wood);
          rect(u - 26, 21, 52, 74, gold);
          rect(u - 24, 23, 48, 70, "#683d2d");
          const back = c.createLinearGradient(0, 24, 0, 90);
          back.addColorStop(0, "#d29439");
          back.addColorStop(0.14, "#fff2bc");
          back.addColorStop(0.66, "#be7935");
          back.addColorStop(1, "#6a3a18");
          c.fillStyle = back;
          c.beginPath();
          c.ellipse(u, 51, 24, 28, 0, 0, Math.PI * 2);
          c.fill();
          rect(u - 24, 50, 48, 39, back);
          rect(u - 18, 79, 36, 8, wood);
          rect(u - 12, 46, 24, 36, "#321f25");
          oval(u, 64, 18, 12, "#321f25");
          for (let n = 0; n < 17; n++)
            oval(u - 13 + n * 1.62, 51 + Math.sin((n * Math.PI) / 16) * (13 + k * 2), 1.4, 1.75, gold);
          sparkle(u, 65 + k * 2, 4);
          sparkle(u + 9, 59, 2.3);
          oval(u, 31, 5, 2, "#fff6da");
        }
        rect(x, 99, 192, 14, wood);
        rect(x, 97, 192, 2, gold);
      } else if (id === 4 || id === 14) {
        rect(x + 53, 24, 89, 39, wood);
        rect(x + 55, 26, 85, 35, milk);
        for (let k = 0; k < 7; k++) oval(x + 73 + k * 8, 44 + Math.cos(k * 2) * 4, 6, 9, inks[(k + 3) % 8]);
        sofa(x + 24, 112, 142, j ? "#3b6866" : "#b85e40");
        plant(x + 181, 117, 1.28);
      } else if (id === 5) {
        rect(x, 23, 192, 83, wood);
        for (let k = 0; k < 3; k++) {
          rect(x + 5, 27 + k * 25, 182, 21, "#563220");
          for (let m = 0; m < 11; m++) {
            const u = x + 8 + m * 16;
            rect(u, 32 + k * 25, 14, 15, inks[(k + j + m) % 5]);
            rect(u + 1, 36 + k * 25, 12, 5, milk);
            rect(u + 3, 38 + k * 25, 8, 1, wood);
          }
          rect(x + 5, 28 + k * 25, 182, 2, gold);
        }
      } else if (id === 6) {
        rect(x, 20, 192, 90, black);
        for (let u = 0; u < 6; u++)
          for (let v = 0; v < 3; v++) {
            const a = x + 3 + u * 31.5,
              b = 23 + 29 * v;
            rect(a, b, 30, 27, milk);
            const hue = inks[(j + v + u) % 5];
            for (let k = 0; k < 8; k++) {
              const t = k * 0.7854;
              oval(a + 15 + 8 * Math.sin(t), b + 13.5 + 8 * Math.cos(t), 3.7, 3.7, hue);
            }
            oval(a + 15, b + 13.5, 4, 4, gold);
          }
      } else if (id === 8) {
        // Cases stand well in front of the displays. Keep a clear aisle.
        rect(x + 5, 93, 181, 32, wood);
        rect(x + 5, 94, 181, 4, gold);
        rect(x + 5, 73, 181, 19, "#638081");
        const led = c.createLinearGradient(x, 73, x, 92);
        led.addColorStop(0, "#facb8a");
        led.addColorStop(0.35, "#775839");
        led.addColorStop(0.94, "#221e27");
        rect(x + 7, 75, 177, 15, led);
        for (let k = 0; k < 12; k++) {
          const a = x + 18 + 14 * k,
            b = 78 + Math.abs(Math.sin(k * 4)) * 3;
          oval(a, 88, 6, 2, "#603721");
          rect(a - 5, b, 10, 87 - b, k % 3 === 0 ? "#efdcbc" : "#311e1c");
          oval(a, b, 4.9, 1.2, k % 3 === 0 ? milk : wood);
          oval(a, 84, 3.1, 1.6, gold);
          if (k % 3 === 0) sparkle(x + 19 + 14 * k, 82, 3);
        }
        rect(x + 4, 71, 183, 3, "#fff9e3");
        for (let k = 0; k < 4; k++) rect(x + 10 + 44 * k, 103, 40, 17, "#824d2c");
      } else if (id === 9) {
        sofa(x + 12, 119, 144, j ? "#bc7952" : "#346e73");
        plant(x + 178, 122, 1.53);
      } else if (id === 10) {
        rect(x + 5, 94, 171, 28, wood);
        rect(x + 3, 91, 175, 5, oak);
        for (let k = 0; k < 6; k++) {
          rect(x + 14 + k * 24, 76 - (k % 3) * 5, 22, 15 + (k % 3) * 5, inks[(j + 2 * k) % 7]);
          rect(x + 17 + k * 24, 81 - (k % 3) * 5, 16, 5, milk);
        }
        plant(x + 197, 122, 1.26);
      } else if (id === 11) {
        if (!j) plant(49, 123, 1.31);
        desk(x + 58, 122, 85);
      } else if (id === 12 || id === 13) {
        const u = j ? 277 : 14;
        rect(u, 20, 218, 64, id === 12 ? "#39475c" : "#476457");
        for (let k = 0; k < 14; k++) rect(u + 4, 23 + k * 4.2, 210, 2.5, id === 12 ? "#9a856c" : "#8eb2ad");
        rect(u + 107, 20, 4, 64, wood);
        desk(u + 13, 118, 91);
        desk(u + 115, 118, 89);
        plant(u + 216, 117, 1.07);
      } else if (id === 15) {
        rect(x, 18, 192, 88, wood);
        for (let k = 0; k < 4; k++) {
          const v = 22 + k * 21;
          rect(x + 4, v, 184, 17, "#402c24");
          for (let m = 0; m < 27; m++) {
            rect(x + 6 + m * 6.6, v + 2 + ((m * k) % 4), 5.4, 15 - ((m * k) % 4), inks[(m + k * 3) % 8]);
            rect(x + 6 + m * 6.6, v + 12, 5.4, 1, gold);
          }
        }
      }
    }
    if (id === 14 || id === 15) {
      plant(265, 117, 1.21);
    }
    c.restore();
  }
  c.restore();
}

export const galleryUV = `
vec3 galleryLayer(float tile, vec2 q) {
  vec2 origin=vec2(mod(tile,2.)*512.,floor(tile*.5)*128.);
  vec2 local=vec2(q.x,1.-q.y);
  vec2 uv=(origin+clamp(local,vec2(.01,.03),vec2(.99,.97))*vec2(512.,128.))/1024.;
  vec3 rgb=texture2D(uSignInk,uv).rgb;
  return rgb*rgb;
}
`;

// The frame and the reflection sit on the glass. One ray runs through
// the whole bay, independent of the number and spacing of the mullions.
export const galleryGlass = `
if (vPane.x>4.5) {
  bool retail=vPane.x<5.5;
  float span=-vPane.z;
  vec2 pane=clamp(vAtlasUv,0.,1.);
  // One showroom has a continuous sheet behind the lower ribbon and
  // real steel spandrels. Its upper half looks into a single office.
  if (abs(span-11.625)<.01 && abs(vFacade.z-5.)<.02) pane.y=fract(2.*pane.y);
  float store=floor(8.*vFinish.y);
  float level=floor((vFacade.y-.45)*.30);
  float salt=fract(vFinish.y*17.21+level*.38197+span*.137);
  float lampOn=1.-smoothstep(-.06,.07,salt-(retail?.96*uNight.y:.56*uNight.z));
  float day=1.-uNight.x;
  vec3 lamp=retail?mix(vec3(1.,.57,.24),vec3(1.,.87,.62),fract(4.71*vFinish.y)):
      mix(vec3(1.,.69,.40),vec3(.62,.79,1.),salt);
  vec3 ray=normalize(worldP-cameraPosition);
  vec3 reflected=reflect(ray,worldN);
  float fresnel=pow(1.-saturate(-dot(ray,worldN)),3.);
  float sky=smoothstep(.07,.33,reflected.y);
  float facing=dot(reflected,vec3(worldN.z,0.,-worldN.x));
  float building=facing*5.2+vFinish.y*17.;
  float roof=.095+.16*fract(floor(building)*.734+vFinish.y);
  float block=1.-smoothstep(roof-.015,roof+.045,reflected.y);
  float street=smoothstep(-.09,.03,reflected.y);
  float reflectedRim=smoothstep(.46,.5,abs(fract(building)-.5));
  float dist=length(vViewPosition);
  float nearGlass=1.-smoothstep(34.,89.,dist);
  vec3 glint=mix(vec3(.017,.029,.046),vec3(.135,.252,.36),sky)*(.07+.93*day);
  glint=mix(glint,vec3(.032,.043,.063)*(.61+.93*reflectedRim)*day,street*block);
  diffuseColor.rgb=mix(vec3(.007,.017,.023),glint,.18);
  vec3 lighting=vec3(.027,.020,.014)*day+lamp*power*lampOn*(retail?.265:.141);
  vec3 room=lighting;
  vec2 edge=min(pane,1.-pane);
  float pieces=retail?(span>8.?6.:span>4.?4.:2.):max(1.,floor(span*.60+.5));
  float seam=abs(fract(pane.x*pieces+.5)-.5)*span/pieces;
  vec2 pixel=fwidth(pane)*vec2(span,retail?2.73:1.73);
  float aa=clamp(max(pixel.x,pixel.y)*.48,.001,.12);
  float frame=min(edge.x*span,edge.y*(retail?2.73:1.73));
  float border=min(frame,min(seam,abs(pane.y-(retail?.824:.86))*2.18));
  float bar=(1.-smoothstep(.018-aa,.03+aa,border))*min(1.,.043/aa);
  if (nearGlass>0. && span>.1) {
    vec3 right=normalize(cross(vec3(0.,1.,0.),worldN));
    vec2 slope=vec2(dot(ray,right),ray.y)/max(.08,-dot(ray,worldN));
    float depth=retail?min(3.24,.59*span):min(2.88,.54*span);
    slope*=depth/vec2(span,retail?2.73:1.73);
    vec2 side=step(vec2(0.),slope);
    vec2 hit=(side-pane)/(slope+.00005*(side*2.-1.));
    float z=clamp(min(hit.x,hit.y),0.,1.);
    vec2 uv=pane+z*slope;
    float rear=smoothstep(.985,1.,z);
    float ceiling=step(.999,uv.y);
    float floorHit=1.-step(.001,uv.y);
    float across=uv.x*span;
    float tile=retail?store:12.+mod(floor(vFinish.y*21.)+level+floor(.5*span),4.);
    vec3 wall=galleryLayer(tile,uv);
    wall*=.49+.51*smoothstep(.0,.27,min(uv.x,1.-uv.x));
    vec3 sideColor=mix(vec3(.053,.027,.018),vec3(.34,.233,.17),smoothstep(.06,.92,uv.y));
    sideColor*=.56+.44*smoothstep(0.,.29,min(z,1.-z));
    float stone=min(abs(fract(across*1.16)-.5),abs(fract(z*depth*1.16)-.5));
    vec3 shell=mix(sideColor,vec3(.32,.265,.199)*(.66+.34*smoothstep(.005,.022,stone)),ceiling);
    shell=mix(shell,vec3(.167,.127,.098)*(.73+.27*smoothstep(.005,.022,stone)),floorHit);
    vec2 lampUV=abs(fract(vec2(uv.x*max(2.,pieces*.68),z*2.))-.5);
    float tube=ceiling*(1.-smoothstep(.18,.21,lampUV.x))*(1.-smoothstep(.013,.047,lampUV.y));
    vec3 surface=mix(shell,wall,rear);
    // The counter stands in front of the shelves. Empty space between
    // the cabinets looks through to the door at the back.
    vec2 counter=pane+slope*.30;
    float item=retail?(store==3. || store==5.?8.:store==4.?9.:store==0. || store==7.?10.:11.):11.;
    // The jewellery and sweet counters occupy two real volumes in
    // room space. Intersect their returns as well as their front planes
    // so there is no paper-thin cutout from a diagonal approach.
    bool cases=item==8.;
    vec3 stock=galleryLayer(item,counter);
    float cover=smoothstep(.001,.011,max(stock.r,max(stock.g,stock.b)))*
        step(.30,z)*step(.015,counter.y);
    if(cases) {
      float sx=counter.x<.5 ? 1.:-1.;
      vec2 origin=vec2(sx>0.?pane.x:1.-pane.x,pane.y);
      vec2 travel=slope*vec2(sx,1.);
      vec2 invRay=1./(travel+mix(vec2(-.00001),vec2(.00001),step(vec2(0.),travel)));
      vec2 hit1=(vec2(.041,0.)-origin)*invRay;
      vec2 hit2=(vec2(.395,.443)-origin)*invRay;
      vec2 low=min(hit1,hit2),high=max(hit1,hit2);
      float entry=max(.30,max(low.x,low.y));
      float exitRay=min(.53,min(high.x,high.y));
      cover=step(entry,exitRay)*step(entry,z);
      vec2 face=origin+travel*entry;
      if(entry>.3001){
        float woodGrain=.83+.12*sin(345.*face.y+sin(entry*84.)*.71);
        stock=vec3(.113,.039,.013)*woodGrain;
        if(face.y>.26)stock=vec3(.049,.041,.03)*(.71+1.48*face.y);
        if(face.y>.42 || abs(face.y-.263)<.01)stock=vec3(.84,.57,.28);
        if(low.y>low.x)stock=mix(vec3(.221,.157,.11),vec3(.69,.54,.30),.6*glint.b+smoothstep(.09,.112,face.x));
      }
      float rim=abs(min(uv.x,1.-uv.x)-.218)-.177;
      float shadow=1.-smoothstep(.0,.086,max(rim,abs(z-.415)-.116));
      surface*=1.-floorHit*shadow*.83;
      stock*=.41+.59*smoothstep(0.,.072,face.y);
    } else if (!retail) {
      cover*=smoothstep(.22,.43,salt);
    }
    surface=mix(surface,stock,cover);
    if (!retail && salt<.62) {
      float slat=fract(pane.y*28.);
      float blinds=(1.-smoothstep(.37,.89,slat))*
        smoothstep(.07+.45*fract(salt*12.),.12+.45*fract(salt*12.),pane.y);
      surface=mix(surface,vec3(.51,.42,.34),.78*blinds);
    }
    float occlusion=.19+.81*smoothstep(-.03,.29,frame);
    occlusion*=.58+.42*smoothstep(.0,.19,border*2.);
    if(!retail)occlusion*=.51+.74*salt;
    vec3 incoming=surface*(vec3(retail?.187:.081)*day+(.024+power*lampOn*(retail?.90:.61))*lamp);
    incoming+=tube*lamp*(.31*day+1.88*power*lampOn);
    room=mix(room,incoming*occlusion,nearGlass);
  }
  if(span<.1) { room=vec3(0.); bar=1.; }
  float show=(1.-.92*bar)*(1.-.87*fresnel);
  diffuseColor.rgb*=1.-.86*bar;
  totalEmissiveRadiance+=show*room+(1.-bar)*glint*(.27+.64*fresnel);
} else `;
