/** Regression checks for the bundled character library. Node 22+. */
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {Scene, Vector3, Box3} from "three";
import {CAST,FORMS} from "./cast.js";
import {actionKey} from "./expressions.js";
import {StudioScene,loadModel,disposeModel} from "./scene.js";
import {snapshot,morphForms,loftGrid} from "./transition.js";

// Bind pose in Studio coordinates, with Y up and the toes pointing along +Z.
function checkProfile(model,id){
  const near=(a,b)=>Math.abs(a-b)<1e-5;
  function points(pattern){
    const mesh=model.meshes.find(m=>pattern.test(m.name));
    assert(mesh,id+" missing "+pattern);
    const p=mesh.geometry.attributes.position;
    return Array.from({length:p.count},(_,i)=>new Vector3().fromBufferAttribute(p,i));
  }
  for(const side of [/^LegL$/,/^LegR$/]){
    const leg=points(side);
    for(const p of leg)p.z+=.06; // Measure relative to the inset leg axis.
    const box=new Box3().setFromPoints(leg);
    assert(near(box.min.y,0)&&near(box.min.z,-.32)&&near(box.max.z,.64),id+" foot bounds");
    const rings=new Map();
    for(const point of leg){
      const y=point.y.toFixed(5);
      if(!rings.has(y))rings.set(y,new Box3());
      rings.get(y).expandByPoint(point);
    }
    const levels=[...rings.keys()].map(Number).sort((a,b)=>a-b);
    const ring=y=>rings.get(y.toFixed(5));
    const width=y=>ring(y).max.x-ring(y).min.x;
    assert(near(width(.06),.76),id+" foot width");
    for(const y of [.45,.556,.96]){
      assert(near(width(y),.56)&&near(ring(y).min.z,-.29)&&near(ring(y).max.z,.29),
        id+" straight shank at "+y);
    }
    // A single smooth heel from the sole radius to the ankle, with no lip.
    for(const y of levels.filter(y=>y>=.06&&y<=.45)){
      const t=(y-.06)/(.45-.06);
      const ease=t*t*(3-2*t);
      assert(near(ring(y).min.z,-.32+.03*ease),id+" heel at "+y);
      assert(near(width(y),.76-.20*ease),id+" ankle width at "+y);
    }
    for(const p of leg){
      const bounds=ring(p.y);
      if(near(p.x,bounds.min.x)||near(p.x,bounds.max.x))
        assert(near(p.z,0),id+" widest point drifted away from the ankle axis");
    }
    const sole=new Box3().setFromPoints(leg.filter(p=>near(p.y,0)));
    assert(sole.max.z-sole.min.z>.75,id+" flat sole");
    assert(leg.some(p=>near(p.z,.352)&&near(p.y,.39)),id+" instep crest");
  }
  if(id==="KaoPan")return; // Propeller cap
  const stem=points(/^Antenna.*Stem$/);
  for(const [y,r] of [[2.58,.16],[2.74,.12]]){
    const ring=stem.filter(p=>near(p.y,y));
    assert(ring.length&&ring.every(p=>near(Math.hypot(p.x,p.z),r)),id+" taper at "+y);
  }
  const tip=new Box3().setFromPoints(points(/^Antenna.*Tip$/));
  assert(near(tip.max.x-tip.min.x,.5),id+" antenna ball");
}

// The Studio silhouette keeps its original height and tip position.
function checkTail(model,id,form){
  const center=form==="Full"?1.73:1.307;
  for(const [name,rows,tip] of [["Shell",[12,13],90.81],["Face",[12],86.12]]){
    const mesh=model.meshes.find(m=>m.name.replace(/_\d+$/,"")===name);
    const p=mesh.geometry.attributes.position;
    const vertices=loftGrid(mesh.geometry).vertices;
    if(name==="Shell"){
      // The two lower corner tangencies must be level behind the front tail.
      for(const row of [16,17]){
        const left=vertices[row*126+12],right=vertices[row*126+50];
        assert(Math.abs(p.getY(left)-p.getY(right))<1e-5,
          [id,form,"uneven shell underside behind tail",row].join(" "));
      }
    }
    for(const row of rows){
      const ids=vertices.slice(row*126,(row+1)*126);
      const check=(value,target)=>assert(Math.abs(value-target)<.01,
        [id,form,name,row,value,"expected",target].join(" "));
      if(row===12)check(42.5+50*(center-Math.min(...ids.map(i=>p.getY(i)))),tip);
      for(const [from,to,angle] of [[16,21,90],[36,28,135]]){
        const step=Math.sign(to-from);
        for(let i=from;i!==to;i+=step){
          const a=ids[i],b=ids[i+step];
          check(Math.atan2(p.getY(a)-p.getY(b),p.getX(b)-p.getX(a))*180/Math.PI,angle);
        }
      }
    }
  }
}

// Compare actual vertex coordinates. A GLB may duplicate UV seams differently,
// so recover the same loft indices used by Studio's form transition.
function checkHeads(mini,full,id){
  const origin=model=>{
    const rig=model.meshes[0].skeleton;
    const i=rig.bones.findIndex(b=>b.name==="Shell");
    return new Vector3().setFromMatrixPosition(rig.boneInverses[i].clone().invert());
  };
  const offset=origin(full).sub(origin(mini));
  let max=0,points=0;
  for(const mesh of full.meshes){
    if(/^(Arm|Leg|Socket|Tie)/.test(mesh.name))continue;
    const small=mini.meshes.find(m=>m.name===mesh.name);
    assert(small,id+" Mini is missing "+mesh.name);
    const a=small.geometry,b=mesh.geometry;
    const ai=loftGrid(a).vertices,bi=loftGrid(b).vertices;
    assert.equal(ai.length,bi.length,mesh.name+" topology");
    assert.deepEqual(small.morphTargetDictionary,mesh.morphTargetDictionary);
    const shapes=g=>[g.attributes.position,...(g.morphAttributes.position||[])];
    const sa=shapes(a),sb=shapes(b);
    for(const [key,attr] of sa.entries()){
      const delta=key&&a.morphTargetsRelative?new Vector3():offset;
      const v=new Vector3(),w=new Vector3();
      for(let i=0;i<ai.length;i++){
        v.fromBufferAttribute(attr,ai[i]).add(delta);
        w.fromBufferAttribute(sb[key],bi[i]);
        max=Math.max(max,v.distanceTo(w));
        assert(max<1e-5,id+" Mini and Full differ at "+mesh.name+" / "+key+" / "+i+" by "+max);
        points++;
      }
    }
  }
  console.log(id,"Mini and Full heads",points,"points including facial controls, peak error",max);
}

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
    if(form!=="Basic")checkTail(m,id,form);
    if(form==="Full")checkProfile(m,id);
    assert.equal(m.clips.length,[19,28,29][i]);
    assert(m.signal&&m.speech);
    assert.equal(m.meshes.some(o=>o.name==="Tongue"),id==="KaoPan");
    const controls=Object.keys(m.speech.mesh.morphTargetDictionary).filter(k=>k.startsWith("Speak")).sort();
    assert.deepEqual(controls,id==="KaoPan"?["SpeakDeep","SpeakSmall","SpeakWide"]:["SpeakSoft"],
      id+" "+form+" speech controls");
    const expected={KaoJai:[],KaoPan:["PropellerL","PropellerR"],KaoOk:["DaisyPetals","DaisyCenter"],KaoPro:["Glasses","Tie"]}[id];
    for(const part of expected)assert(m.meshes.some(x=>x.name===part),id+" is missing "+part);
    for(const key of ["speak","introthai","taglinethai","helpthai",cast.start[i]])
      assert(m.clips.some(x=>actionKey(x)===key),id+" "+form+" is missing "+key);
  }
  checkHeads(models[1],models[2],id);
  function pose(i){
    const model=models[i];
    view.setModel(model);
    view.select(model.clips.find(x=>actionKey(x)===cast.start[i]));
    assert(cast.cue[i]/24<view.duration);
    view.setPose(cast.cue[i]/24);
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
      view.setPose(cast.cue[i]/24+t*.68);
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
