// Textile and miniature painting pigments are linear-light reflectances.
// Filter strokes in the motif's own units so a seated view and the distant
// entry see the same warp, hems and woodblock borders.
export const blockPrint = `
float borderLine(float r, float w, float aa) {
  return 1.-smoothstep(max(0.,w-aa),w+aa,abs(r));
}
float petals(vec2 p, float aa) {
  // Eight petals, alternating long and short, cut in one printing block.
  vec2 a=abs(p);
  vec2 b=vec2(max(a.x,a.y),min(a.x,a.y));
  vec2 c=vec2(b.x+b.y,b.x-b.y)*.7071;
  float l=length((b-vec2(.196,0.))*vec2(.67,1.6));
  float s=length((c-vec2(.156,0.))*vec2(.94,1.7));
  return 1.-smoothstep(.089-aa,.095+aa,min(l,s));
}
float marigold(vec2 pos, float aa) {
  return max(petals(pos,aa),1.-smoothstep(.066-aa,.066+aa,length(pos)));
}
vec3 sprig(vec2 p, vec3 paper, float variant) {
  float aa=clamp(length(fwidth(p))*.68,.004,.055);
  vec3 green=vec3(.043,.132,.092);
  float stem=p.x-.039*sin((p.y+.33)*9.);
  float ink=borderLine(stem,.009,aa)*step(-.36,p.y)*step(p.y,.135);
  float leaves=0.;
  for(int i=0; i<4; i++) {
    float j=float(i), signX=mod(j,2.)*2.-1.;
    vec2 q=vec2(signX*stem-.105,p.y+.205-.078*j);
    float d=length(vec2(q.x+q.y*.36,(q.y-q.x*.43)*2.65));
    leaves=max(leaves,1.-smoothstep(.105-aa,.105+aa,d));
  }
  vec2 q=vec2(p.x+.024,(p.y-.19)*1.39);
  vec3 petalsInk=mix(vec3(.59,.068,.024),vec3(.83,.34,.049),variant);
  vec3 paint=mix(paper,green,max(leaves,ink));
  paint=mix(paint,petalsInk,petals(q*1.31,aa));
  paint=mix(paint,vec3(.99,.58,.101),1.-smoothstep(.072-aa,.072+aa,length(q)));
  return mix(paint,green,1.-smoothstep(.032-aa,.032+aa,length(q)));
}
vec3 wovenRug(vec2 metre, vec3 dye, vec3 field, float seed) {
  // Broken diamond field and corner medallions, centre aisle left quiet.
  vec2 lattice=metre*vec2(1.52,1.42);
  vec2 index=floor(lattice+.5), uv=abs(lattice-index);
  float d=uv.x+uv.y;
  float aa=clamp(length(fwidth(lattice))*.52,.002,.079);
  vec3 ochre=vec3(.56,.27,.088), flax=vec3(.67,.43,.219);
  vec3 warp=mix(field,vec3(.17,.064,.048),.39);
  vec3 weft=mix(dye,vec3(.063,.077,.073),.35);
  float alt=mod(index.x+index.y+floor(seed*4.),2.);
  vec3 ground=mix(warp,weft,(1.-smoothstep(.36-aa,.36+aa,d))*.56);
  float leaf=marigold(uv*1.52,aa);
  vec3 ink=mix(ochre,flax,alt);
  ground=mix(ground,ink,.59*leaf);
  float outline=borderLine(d-.36,.013,aa)+.4*borderLine(d-.304,.01,aa);
  ground=mix(ground,ochre,clamp(.49*outline,0.,1.));
  float dotInk=1.-smoothstep(.025-aa,.032+aa,length(uv-.25));
  return mix(ground,flax,.67*dotInk);
}
vec3 palaceCloth(vec2 uv, vec3 dye, float close) {
  vec2 thread=uv+vec2(.5);
  vec2 q=thread*vec2(5.,12.);
  q.x+=.5*floor(q.y);
  vec2 block=fract(q)-.5;
  float aa=clamp(length(fwidth(uv*vec2(5.,12.)))*.6,.008,.21);
  float ink=marigold(block,aa)*(.27-.18*smoothstep(.04,.16,aa));
  float trim=min(abs(abs(uv.x)-.456),abs(abs(uv.y)-.456)*2.3);
  float selvedge=borderLine(trim,.006,aa*.13);
  vec3 pigment=mix(dye,vec3(.095,.164,.148),.41);
  pigment=mix(pigment,vec3(.75,.56,.27),ink+.72*selvedge);
  float folds=sin(thread.x*25.1327+.36*sin(thread.y*5.+thread.x*3.));
  float tie=borderLine(uv.y+.142,.019,.004)*(1.-smoothstep(.0,.47,close));
  float stud=borderLine(fract(thread.x*26.)-.5,.114,aa);
  pigment*=.83+.21*folds+.085*sin(thread.x*50.2655);
  return mix(pigment,vec3(.52,.236,.054)*(.78+.34*stud),tie);
}
vec3 lakeMiniature(vec2 uv, float seed) {
  float aa=clamp(length(fwidth(uv))*.53,.001,.03);
  float water=1.-smoothstep(-.17-aa,-.17+aa,uv.y);
  float ripple=sin(uv.y*254.+sin(uv.x*48.)*1.4);
  vec2 q=vec2(uv.x+.009*ripple*water,abs(uv.y+.17)-.17);
  vec3 sky=mix(vec3(.83,.4,.17),vec3(.027,.143,.189),smoothstep(-.13,.5,q.y));
  float sunDisk=length(q-vec2(-.23+.13*seed,.125));
  sky=mix(sky,vec3(1.,.75,.35),1.-smoothstep(.111-aa,.111+aa,sunDisk));
  float ridge=.073*sin(q.x*9.+seed*4.)+.033*cos(q.x*17.)+.012*sin(q.x*40.);
  sky=mix(sky,vec3(.117,.211,.202),smoothstep(-aa,aa,ridge-q.y));
  float domeX=abs(q.x-.132);
  float frieze=max(domeX-.23,q.y+.075);
  float dome=length(vec2(domeX,max(q.y-.078,0.)))-.096;
  float spire=max(domeX-.007,q.y-.238);
  float tower=min(max(abs(domeX-.186)-.039,q.y-.022),length(vec2(domeX-.186,q.y-.018))-.04);
  float edge=min(min(dome,spire),min(tower,frieze));
  float opening=length(vec2(abs(fract((q.x-.132)*17.+.5)-.5)*.059,max(q.y+.119,0.)));
  vec3 stone=mix(vec3(.31,.089,.034),vec3(.065,.031,.041),1.-smoothstep(.015-aa,.015+aa,opening));
  float trim=borderLine(q.y+.073,.007,aa)+borderLine(q.y-.066,.004,aa);
  stone=mix(stone,vec3(.91,.436,.126),trim*.89);
  sky=mix(sky,stone,1.-smoothstep(-aa,aa,edge));
  return mix(sky,sky*.57+vec3(.009,.065,.086)*(.81+.38*ripple),water);
}
`;
