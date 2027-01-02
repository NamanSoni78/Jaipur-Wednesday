// House-local coordinates in metres. A single measured street face gets
// the main entry, with an inset pair of leaves, sandstone dressings and
// brass hardware. Side and rear walls keep their own window pattern.
export const houseEntryGLSL = `
if(home){
  // Mortar joints, a lime border and a rain-washed frieze follow the
  // course datum around corners instead of restarting per texture tile.
  float gap=min(wallLocal.x,1.-wallLocal.x)*wallSize.x;
  float pixel=clamp(fwidth(gap),.002,.16);
  float edge=.176+.043*step(.5,fract(bay.y*5.));
  float tooth=1.-smoothstep(edge-pixel,edge+pixel,gap);
  float seam=1.-smoothstep(.012,.035+aa,abs(fract(bay.y*10.)-.5));
  float line=1.-smoothstep(.009,.016+pixel,abs(gap-.265));
  vec3 stone=mix(vec3(.46,.197,.103),vec3(.82,.61,.387),step(.51,lime));
  stone*=.84+.28*grain-.37*seam;
  float fascia=1.-smoothstep(.014,.024+aa,abs(fract(bay.y)-.891));
  float distFade=1.-smoothstep(.014,.09,aa);
  diffuseColor.rgb=mix(diffuseColor.rgb,stone,(1.-opening)*max(.72*tooth,distFade*max(.72*line,.77*fascia)));
  float wash=smoothstep(.5,.94,streaks)*smoothstep(.38,.95,fract(bay.y));
  diffuseColor.rgb*=1.-.24*wash;
}
if(home && streetSide>.5){
  vec2 m=vec2(terrace.x,floors.x*floors.y-(1.-wallLocal.y)*wallSize.y);
  vec2 edge=abs(m-vec2(0.,1.16));
  float pixel=clamp(.52*length(fwidth(m)),.002,.23);
  float lintel=max(edge.x-.644,edge.y-1.134);
  float frame=1.-smoothstep(.138-pixel,.14+pixel,lintel);
  float seam=1.-smoothstep(.017,.029+pixel,abs(lintel-.088));
  float door=1.-smoothstep(-pixel,pixel,lintel);
  float border=1.-smoothstep(.059,.104+pixel,-lintel);
  float knob=length(vec2(edge.x-.092,m.y-1.06));
  vec2 inset=abs(fract(m*vec2(1./.644,1.32))-.5);
  float panel=1.-smoothstep(.029,.047+pixel,abs(max(inset.x,inset.y)-.343));
  float join=1.-smoothstep(.007,.011+pixel,edge.x);
  float ray=.07*dot(normalize(cameraPosition-wallPos),facing);
  vec3 oak=mix(vec3(.13,.044,.017),vec3(.035,.095,.086),step(.52,terrace.z));
  oak*=.91+.32*grain-.46*panel-.71*join;
  oak*=1.-.55*border;
  oak=mix(oak,vec3(.76,.41,.103),1.-smoothstep(.032,.047+pixel,knob));
  vec3 sandstone=vec3(.58,.338,.203)*(.8+.29*grain-.44*seam);
  sandstone*=.74+.28*smoothstep(-.06,.05,lintel+ray-.087);
  // Keep authored panels and locks visible without a larger, second
  // handle or shutter behind them. A partial grille needs a dark reveal.
  if(hasLeaf) oak=mix(vec3(.034,.017,.012),sandstone,.35*border);
  diffuseColor.rgb=mix(diffuseColor.rgb,mix(sandstone,oak,door),frame);
  opening*=1.-frame;
  // Painted dado and twin bands which meet at the corner piers.
  float paint=1.-smoothstep(.45,.48+pixel,m.y);
  float key=1.-smoothstep(.016,.021+pixel,abs(m.y-.564));
  diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.225,.075,.047)*(.64+.54*grain),paint*(1.-frame)*.77);
  diffuseColor.rgb*=1.-.24*key*(1.-frame);
}
`;
