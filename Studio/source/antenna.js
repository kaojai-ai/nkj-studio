/**
 * N’KaoJai’s ball light. Standard ES module, Three.js is the only dependency.
 * Create once per character. After mixer.update(), call update(state, seconds).
 * The local material copy keeps the stem, face, eyes and body independent.
 */
import * as THREE from "three";

export const SIGNAL_SECONDS = 4;
export const SIGNAL_STATES = [
  {id:"off", name:"Off"},
  {id:"steady", name:"On"},
  {id:"detected", name:"Detected", pattern:".."},
  {id:"thinking", name:"Thinking", pattern:"-"},
  {id:"processing", name:"Processing", pattern:".-.-"},
  {id:"complete", name:"Complete", pattern:"..-"},
  {id:"attention", name:"Attention", pattern:"-.."},
  {id:"rainbow", name:"Rainbow"}
];

export const MAX_BEATS = 5;
const defaults = new Map(SIGNAL_STATES.map(s=>[s.id,s.pattern]));
const rhythms = new Map();
export function patternFor(state){
  return defaults.get(state)||"";
}

// Each dash lasts three dot units. Leave an extra pause at the loop seam.
// Sparse codes keep their short taps. The thinking cue gets a whole breath.
function codedLevel(state,t,style,pattern){
  // The two detection beats start half a loop apart, even if one is long.
  if(state==="detected"&&pattern.length===2){
    const half=SIGNAL_SECONDS/2;
    pattern=pattern[t<half?0:1];
    t%=half;
  }
  if(state==="thinking"&&pattern==="-"){
    return style==="flat" ? Number(t<3) : .18+.82*Math.sin(Math.PI*t/SIGNAL_SECONDS)**2;
  }
  if(!rhythms.has(pattern)){
    let cursor=0;
    const beats=Array.from(pattern,mark=>{
      const start=cursor, end=start+(mark==="-"?3:1);
      cursor=end+1;
      return [start,end];
    });
    const unit=SIGNAL_SECONDS/Math.max(9,cursor+1);
    rhythms.set(pattern,beats.map(([a,b])=>[a*unit,b*unit]));
  }
  for(const [start,end] of rhythms.get(pattern)){
    if(t<start||t>=end)continue;
    if(style==="flat")return 1;
    const span=end-start;
    return pulse(t,start,start+.32*span,end-.43*span,end);
  }
  return 0;
}

const wrap=(t,period)=>((t%period)+period)%period;
const smooth=(a,b,t)=>{
  const s=Math.max(0,Math.min(1,(t-a)/(b-a)));
  return s*s*(3-2*s);
};
const pulse=(t,a,b,c,d)=>smooth(a,b,t)*(1-smooth(c,d,t));

/** The two-argument API follows the original Blender light curves. Pass
 * {style:"pulse"|"flat", pattern:".-"} to use the editable Studio rhythm. */
export function signalLevel(state,seconds=0,settings) {
  const t=wrap(seconds,SIGNAL_SECONDS);
  if(state==="rainbow")return 1;
  if(settings&&patternFor(state)){
    const pattern=settings.pattern||patternFor(state);
    if(pattern.length>MAX_BEATS||/[^.-]/.test(pattern))throw new RangeError("Use one to five dots or dashes.");
    return codedLevel(state,t,settings.style,pattern);
  }
  switch(state){
    case "detected": return pulse(t,0,.12,.32,.84);
    case "thinking": return .25+.75*Math.sin(Math.PI*t/4)**2;
    case "processing": return .13+.87*(pulse(t%2,0,.28,.38,.84)+.78*pulse(t%2,.88,1.16,1.25,1.78));
    case "complete": return pulse(t,0,.22,2.25,3.38);
    case "attention": return pulse(t,0,.12,.37,.6)+pulse(t,.82,.94,1.19,1.42);
    case "steady": return 1;
    default: return 0;
  }
}

function haloMap(){
  const size=160;
  const pixels=new Uint8Array(size*size*4);
  for(let y=0;y<size;y++)for(let x=0;x<size;x++){
    const r=Math.hypot((x+.5)*2/size-1,(y+.5)*2/size-1);
    const dx=Math.max(0,r-.295);
    const value=(.58*Math.exp(-dx*6.4)+.24*Math.exp(-dx*2.8))*(1-smooth(.7,1,r));
    pixels.set([255,255,255,Math.round(255*value)],(x+y*size)*4);
  }
  const map=new THREE.DataTexture(pixels,size,size);
  map.minFilter=map.magFilter=THREE.LinearFilter;
  map.needsUpdate=true;
  return map;
}

/**
 * Pass the GLTFLoader scene or a group containing a single Basic or Full model.
 * The tip mesh is rigidly weighted to Tip. Its rendered center follows the same
 * bone transform, including during shell squash and independent antenna motion.
 */
export function createAntennaSignal(root,{haloOpacity=.93,haloScale=3.12,spillStrength=2.15}={}){
  let ball;
  root.traverse(node=>{
    if(!node.isMesh)return;
    const names=[node.name,node.geometry?.name].filter(Boolean);
    if(names.some(s=>s.toLowerCase().replace(/[^a-z]/g,"")==="antennatip"))ball=node;
  });
  if(!ball)return null;
  if(!ball.geometry.boundingBox)ball.geometry.computeBoundingBox();
  const box=ball.geometry.boundingBox;
  const center=box.getCenter(new THREE.Vector3());
  const diameter=box.getSize(new THREE.Vector3()).x;
  const worldScale=new THREE.Vector3();
  const yellow=new THREE.Color(0xffd343);
  const warm=new THREE.Color(0xffca35);
  const hue=new THREE.Color();
  const halo=new THREE.Sprite(new THREE.SpriteMaterial({
    color:0xffcb32,map:haloMap(),transparent:true,depthTest:true,depthWrite:false,
    toneMapped:false,opacity:0
  }));
  halo.name="Antenna halo";
  halo.scale.setScalar(diameter*haloScale);
  halo.renderOrder=2;
  const light=new THREE.PointLight(0xffc34c,0,diameter*1.5,2);
  light.name="Antenna spill";
  halo.visible=light.visible=false;
  ball.add(halo,light);
  let source=ball.material,lit;
  function refresh(){
    if(ball.material!==lit&&ball.material!==source){
      lit?.dispose();
      lit=null;
      source=ball.material;
    }
    if(!lit){
      lit=source.clone();
      lit.name="Antenna signal";
      if(lit.emissive){
        lit.emissive.copy(warm);
        lit.emissiveIntensity=0;
      }
    }
  }
  function setLevel(level,enabled=level>0,rainbow=null){
    refresh();
    const v=Math.max(0,Math.min(1,level));
    light.visible=enabled;
    halo.visible=v>0;
    if(!v){
      ball.material=source;
      light.intensity=0;
      halo.material.opacity=0;
      return 0;
    }
    // The dim part of a processing pulse stays gold. Only the brightness cycles.
    const mix=Math.min(1,8*v);
    lit.color.copy(source.color).lerp(rainbow||yellow,mix);
    if(rainbow){
      halo.material.color.copy(rainbow);
      light.color.copy(rainbow);
    }else{
      halo.material.color.setHex(0xffcb32);
      light.color.setHex(0xffc34c);
    }
    if(lit.emissive){
      lit.emissive.copy(rainbow||warm);
      lit.color.multiplyScalar(1-.26*v);
      lit.emissiveIntensity=.56*v;
    }
    ball.material=lit;
    ball.getWorldScale(worldScale);
    const radius=.5*diameter*worldScale.x;
    halo.position.copy(center);
    if(ball.isSkinnedMesh)ball.applyBoneTransform(0,halo.position);
    light.position.copy(halo.position);
    light.intensity=spillStrength*radius*radius*v;
    light.distance=radius*3.3;
    halo.material.opacity=haloOpacity*v;
    return v;
  }
  function update(state="off",seconds=0,settings){
    if(state!=="off"){
      root.updateWorldMatrix(true,false);
      root.updateMatrixWorld(true);
    }
    const rainbow=state==="rainbow"
      ? hue.setHSL(wrap(seconds,SIGNAL_SECONDS)/SIGNAL_SECONDS,.92,.61,THREE.SRGBColorSpace)
      : null;
    return setLevel(signalLevel(state,seconds,settings),state!=="off",rainbow);
  }
  function dispose(){
    if(ball.material===lit)ball.material=source;
    ball.remove(halo,light);
    lit?.dispose();
    halo.material.map.dispose();
    halo.material.dispose();
    light.dispose();
  }
  function setHalo(opacity=haloOpacity,scale=haloScale){
    haloOpacity=Math.max(0,Math.min(1,opacity));
    haloScale=Math.max(1,scale);
    halo.scale.setScalar(diameter*haloScale);
  }
  return {ball,halo,light,update,setLevel,setHalo,dispose};
}
