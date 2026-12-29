/** Regression checks for the bundled character library. Node 22+. */
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {Scene, Vector3, Box3} from "three";
import {CAST,FORMS} from "./cast.js";
import {actionKey} from "./expressions.js";
import {StudioScene,loadModel,disposeModel} from "./scene.js";
import {snapshot,morphForms} from "./transition.js";

for(const [id,cast] of Object.entries(CAST)){
  const view=Object.create(StudioScene.prototype);
  Object.assign(view,{
    scene:new Scene(),controls:{target:new Vector3(0,1.5,0)},style:"original",defaultDistance:11,
    light:1,centroid:new Vector3(),signalSpeed:2,signalState:"rainbow",signalStyle:"pulse",
    signalOffset:0,signalPatterns:new Map()
  });
  view.reframe=()=>{};
  const models=[];
  for(const [i,form] of FORMS.entries()){
    const directory=id==="KaoJai"?form:"Cast/"+id;
    const b=readFileSync(new URL("../../"+directory+"/"+form+".glb",import.meta.url));
    const m=await loadModel(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),form);
    models.push(m);
    assert.equal(m.clips.length,[19,28,29][i]);
    assert(m.signal&&m.speech);
    assert.equal(m.meshes.some(o=>o.name==="Tongue"),id==="KaoPan");
    const expected={KaoJai:[],KaoPan:["PropellerL","PropellerR"],KaoOk:["DaisyPetals","DaisyCenter"],KaoPro:["Glasses","Tie"]}[id];
    for(const part of expected)assert(m.meshes.some(x=>x.name===part),id+" is missing "+part);
    for(const key of ["speak","introthai","taglinethai","helpthai",cast.start[i]])
      assert(m.clips.some(x=>actionKey(x)===key),id+" "+form+" is missing "+key);
  }
  function pose(i){
    const model=models[i];
    view.setModel(model);
    view.select(model.clips.find(x=>actionKey(x)===cast.start[i]));
    view.setPose(0);
  }
  pose(2);
  function change(i){
    const from=snapshot(view);
    view.morph?.dispose();
    pose(i);
    const motion=view.morph=morphForms(view,from);
    assert(motion,"No morph to "+FORMS[i]);
    assert.equal(motion.parts.length,new Set(motion.parts.map(p=>p.name)).size);
    return motion;
  }
  for(const i of [1,0,2,0,1,2]){
    const motion=change(i);
    for(const t of [0,.25,.5,.75,1]){
      view.setPose(t*.68);
      motion.update(t);
      for(const p of motion.parts){
        const attribute=p.surface.attributes.position;
        const box=new Box3().setFromBufferAttribute(attribute);
        assert(Number.isFinite(box.min.x+box.max.y+box.min.z));
        if(t===.5&&p.blend){
          // A rotating mitten or propeller must never collapse into a plane.
          const size=box.getSize(new Vector3());
          assert(Math.min(size.x,size.y,size.z)>.025,p.name+" flattened");
        }
        if(t===1&&p.target){
          for(let j=0;j<p.end.length;j++)assert(Math.abs(attribute.array[j]-p.end[j])<1e-5);
        }
      }
    }
    motion.dispose();view.morph=null;
    assert(view.model.root.visible);
    assert.equal(view.model.signal.halo.parent,view.model.signal.ball);
  }
  // A second press before the landing must start from the in-flight mesh.
  for(const i of [0,1,2,1,0])change(i).update(.43);
  view.morph.dispose();
  for(const model of models)disposeModel(model);
  console.log(cast.name,"three forms, six transitions, interrupted changes and signal attachment passed");
}
