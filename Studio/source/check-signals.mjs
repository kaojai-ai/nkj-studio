/** Run with Node 22+ in the Studio source folder after npm ci. */
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { SIGNAL_STATES, SIGNAL_SECONDS, patternFor, signalLevel, createAntennaSignal } from "./antenna.js";
import { CAST, FORMS } from "./cast.js";
import { StudioScene } from "./scene.js";

const near = (a,b) => assert(Math.abs(a-b)<1e-6, `${a} differs from ${b}`);
for(const {id,pattern} of SIGNAL_STATES){
  for(const style of ["flat","pulse"]){
    for(const code of pattern?[pattern,".","-","..-","-..",".-.-."]:[null]){
      const settings={style,pattern:code};
      const sample=t=>signalLevel(id,t,settings);
      let count=0,prev=false;
      for(let frame=0;frame<96;frame++){
        const t=frame/24;
        const current=sample(t);
        assert(current>=0&&current<=1);
        near(current,sample(t+SIGNAL_SECONDS));
        if(style==="flat")assert(current===1||current===0);
        if(current>.5&&!prev)count++;
        prev=current>.5;
      }
      if(code)assert.equal(count,code.length,id+" "+style+" "+code);
    }
  }
}
assert.throws(()=>signalLevel("detected",0,{pattern:"......"}),RangeError);

assert.equal(patternFor("detected"),"..");
for(const style of ["pulse","flat"]){
  const sample=seconds=>signalLevel("detected",seconds*2,{style});
  // At the default speed, one tap on each second of a two-second loop.
  for(let frame=0;frame<24;frame++)near(sample(frame/24),sample(1+frame/24));
  for(const start of [0,1]){
    near(sample(start+.1),1);
    near(sample(start+.5),0);
  }
  near(signalLevel("detected",2.2,{style,pattern:"."}),0);
}

for(const id of Object.keys(CAST))for(const form of FORMS){
  const path=id==="KaoJai"?form:"Cast/"+id;
  const bytes=readFileSync(new URL("../../"+path+"/"+form+".glb",import.meta.url));
  const gltf=await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.length),"");
  const root=gltf.scene;
  const signal=createAntennaSignal(root);
  const original=signal.ball.material;
  const untouched=new Map();
  root.traverse(o=>{if(o.isMesh&&o!==signal.ball)untouched.set(o,o.material.color.getHex())});
  const hues=new Set();
  for(let i=0;i<7;i++){
    signal.update("rainbow",i*SIGNAL_SECONDS/6);
    hues.add(signal.ball.material.color.getHex());
    assert.equal(signal.halo.material.color.getHex(),signal.light.color.getHex());
    for(const [o,rgb] of untouched)assert.equal(o.material.color.getHex(),rgb);
  }
  assert.equal(hues.size,6);
  signal.update("steady",0);
  assert.equal(signal.halo.material.color.getHex(),0xffcb32);
  signal.update("off",0);
  assert.equal(signal.ball.material,original);
  const view=Object.create(StudioScene.prototype);
  view.model={signal};view.signalState="processing";
  for(const speed of [.5,1,1.5,2]){
    view.signalSpeed=speed;
    for(const clip of gltf.animations){
      view.model.current={clip,label:clip.name};
      const ticks=Math.round(clip.duration*24);
      near(view.duration*24%ticks,0);
      near(view.duration/view.signalPeriod,Math.round(view.duration/view.signalPeriod));
    }
  }
  signal.dispose();
  console.log(id,form, gltf.animations.length, "clips, four speeds, signal isolation and loop boundaries passed");
}
