/**
 * Morph the actual dressed, posed surfaces in 3D. Source and destination rigs
 * are never edited, so a cue can keep playing and exports stay clean.
 */
import {Group,Mesh,BufferGeometry,BufferAttribute,Vector3,Quaternion,Box3,MathUtils} from "three";
import {readSurface} from "./pose.js";

export const MORPH_SECONDS=.68;
const grids=new WeakMap();
const key=mesh=>mesh.name.replace(/_\d+$/,"").replace(/[^a-z0-9]/gi,"").toLowerCase();
const v=()=>new Vector3();

// Blender splits vertices along UV seams. Recover the original loft order so
// that, for example, the left edge of the speech tail maps to the same edge.
export function loftGrid(geometry){
  if(grids.has(geometry))return grids.get(geometry);
  const p=geometry.attributes.position;
  const index=new Map(),vertices=[],ids=[];
  for(let i=0;i<p.count;i++){
    const xyz=p.getX(i)+","+p.getY(i)+","+p.getZ(i);
    if(!index.has(xyz)){index.set(xyz,index.size);vertices.push(i)}
    ids.push(index.get(xyz));
  }
  const result={vertices,ids};
  grids.set(geometry,result);
  return result;
}

// Each limb is a series of smooth closed rings with two cap centers. The
// Mini and Full silhouettes have different angular and longitudinal sampling.
function columns(name,form){
  if(name==="face")return 126;
  if(name.startsWith("socketleg"))return 48;
  if(name.startsWith("socketarm"))return form==="Mini"?40:48;
  if(name.startsWith("arm"))return form==="Mini"?44:80;
  if(name.startsWith("leg"))return 48;
  if(name==="antennastem")return 36;
  return 0;
}

function transfer(source,next){
  const a=loftGrid(source.base),b=loftGrid(next.base);
  const n=a.vertices.length,m=b.vertices.length;
  const x=columns(next.name,source.form),y=columns(next.name,next.form);
  const from=source.surface.attributes;
  const pos=new Float32Array(b.ids.length*3),normal=new Float32Array(pos.length);
  const direct=n===m;
  if(!direct&&(!x||(n-2)%x||(m-2)%y))return null;
  const rows=(n-2)/x,otherRows=(m-2)/y;
  for(let i=0;i<b.ids.length;i++){
    const id=b.ids[i];
    const add=(j,w)=>{
      const at=3*a.vertices[j];
      for(let k=0;k<3;k++){
        pos[3*i+k]+=w*from.position.array[at+k];
        normal[3*i+k]+=w*from.normal.array[at+k];
      }
    };
    if(direct){add(id,1);continue}
    if(id>=m-2){add(n-m+id,1);continue}
    const u=id%y*x/y,row=Math.floor(id/y);
    // The visible panel rings agree. Only the hidden return changes depth.
    const r=next.name==="face"&&row<=13?row:
      next.name==="face"?13+(row-13)*(rows-14)/(otherRows-14):row*(rows-1)/(otherRows-1);
    const c=Math.floor(u),s=u-c,h=Math.floor(r),t=r-h;
    for(const [j,w] of [[h,1-t],[Math.min(h+1,rows-1),t]]){
      add(j*x+c,(1-s)*w);
      add(j*x+(c+1)%x,s*w);
    }
  }
  return {pos,normal};
}

function held(mesh,form){
  const base=mesh.geometry;
  const surface=new BufferGeometry();
  for(const field of ["position","normal"])
    surface.setAttribute(field,new BufferAttribute(new Float32Array(base.attributes.position.count*3),3));
  readSurface(mesh,surface.attributes.position.array,surface.attributes.normal.array);
  const name=key(mesh);
  const joint=name.startsWith("propeller")?"rotor":/^arm[lr]$/.test(name)?name:null;
  const bone=joint&&mesh.skeleton.bones.find(b=>key(b)===joint);
  const frame=bone?readFrame(bone):null;
  return {name,form,mesh,base,surface,frame,bone};
}

// A waving arm and a relaxed arm can differ by nearly 180°. Blend the
// shapes in joint space so the mitten swings through instead of going flat.
// A spinning propeller also keeps its length throughout a form change.
function readFrame(bone){
  const position=v(),rotation=new Quaternion();
  bone.matrixWorld.decompose(position,rotation,v());
  return {position,rotation:rotation.normalize()};
}
function jointBlend(previous,part,ratio,offset){
  const a=previous.frame,b=part.frame;
  const start=a.position.clone().multiplyScalar(ratio).add(offset);
  const correction=b.rotation.clone().invert().multiply(a.rotation);
  const identity=new Quaternion(),u=v(),w=v();
  const frame={position:v(),rotation:new Quaternion()};
  part.frame=frame;
  return (t,{position,normal})=>{
    const current=readFrame(part.bone);
    frame.position.lerpVectors(start,current.position,t);
    const to=correction.clone().slerp(identity,t);
    frame.rotation.copy(current.rotation).multiply(to);
    const localToWorld=frame.rotation.clone().multiply(a.rotation.clone().invert());
    const rotatedEnd=frame.rotation.clone().multiply(current.rotation.invert());
    for(let i=0;i<part.end.length;i+=3){
      u.fromArray(part.start,i).sub(start).applyQuaternion(localToWorld);
      w.fromArray(part.end,i).sub(current.position).applyQuaternion(rotatedEnd);
      u.lerp(w,t).add(frame.position).toArray(position.array,i);
      u.fromArray(part.normal,i).applyQuaternion(localToWorld);
      w.fromArray(part.endNormal,i).applyQuaternion(rotatedEnd);
      u.lerp(w,t).normalize().toArray(normal.array,i);
    }
  };
}

function shell(model){
  return model.meshes[0].skeleton.bones.find(b=>key(b)==="shell").matrixWorld;
}

// Basic has no limbs. Each pair retracts inside its own shoulder or hip.
function socket(name,matrix){
  const left=name.endsWith("l")?1:-1;
  const arm=name.includes("arm");
  return v().set(left*(arm?.82:.35),arm?-.09:0,arm?-.16:-.69).applyMatrix4(matrix);
}

export function snapshot(view){
  const {model}=view;
  const parts=view.morph?view.morph.parts:model.meshes.map(mesh=>held(mesh,model.label));
  const result=new Map();
  for(const part of parts){
    if(view.morph){
      const surface=part.surface.clone();
      surface.translate(0,view.morph.lift,0);
      result.set(part.name,{...part,surface});
    }else result.set(part.name,part);
  }
  return {parts:result,shell:shell(model).clone(),center:view.controls.target.clone(),distance:view.defaultDistance};
}

export function morphForms(view,from){
  const {model,scene}=view;
  const layer=new Group();
  const parts=[];
  const active=new Map(model.meshes.map(mesh=>[key(mesh),mesh]));
  if(active.size!==model.meshes.length)return null;
  const ratio=view.defaultDistance/from.distance;
  const offset=view.controls.target.clone().addScaledVector(from.center,-ratio);
  for(const name of new Set([...active.keys(),...from.parts.keys()])){
    const previous=from.parts.get(name),target=active.get(name);
    const ref=target||previous.mesh;
    const part=target?held(target,model.label):previous;
    const origin=previous?transfer(previous,part):null;
    if(previous&&!origin)return null;
    const start=origin?.pos,normal=origin?.normal;
    const anchor=!previous?socket(name,from.shell).multiplyScalar(ratio).add(offset):null;
    if(start)for(let j=0;j<start.length;j+=3){
      start[j]=start[j]*ratio+offset.x;
      start[j+1]=start[j+1]*ratio+offset.y;
      start[j+2]=start[j+2]*ratio+offset.z;
    }
    const surface=part.surface;
    if(part.base.index)surface.setIndex(part.base.index.clone());
    const mesh=new Mesh(surface,ref.material);
    mesh.name=ref.name;mesh.castShadow=ref.castShadow;mesh.receiveShadow=ref.receiveShadow;
    mesh.frustumCulled=false;
    layer.add(mesh);
    const positions=surface.attributes.position,normals=surface.attributes.normal;
    const end=positions.array.slice(),endNormal=normals.array.slice();
    const moving={...part,mesh,target,start,normal,anchor,end,endNormal};
    if(previous?.frame&&target&&part.frame)moving.blend=jointBlend(previous,moving,ratio,offset);
    parts.push(moving);
  }
  const tip=parts.find(part=>part.target===model.signal.ball);
  const {ball,halo,light}=model.signal;
  const pivot=new Group(),box=new Box3();
  pivot.add(halo,light);layer.add(pivot);
  scene.add(layer);
  model.root.visible=false;
  return {
    parts,elapsed:0,get lift(){return layer.position.y},
    update(t){
      const factor=MathUtils.smootherstep(t,0,1);
      const left=1-factor;
      // A small lift and landing. The antenna stays locked to its mount.
      layer.position.y=t<.8?.13*Math.sin(Math.PI*t/.8)**2:.015*Math.sin(Math.PI*(t-.8)/.2)**2;
      for(const part of parts){
        const {target,mesh,surface,start,normal,anchor,end,endNormal}=part;
        const {position:p,normal:n}=surface.attributes;
        if(target){
          readSurface(target,end,endNormal);
          mesh.material=target.material;
          mesh.visible=target.visible;
        }
        const retreat=target?null:socket(part.name,shell(model));
        if(part.blend)part.blend(factor,surface.attributes);
        else if(start&&target){
          for(let i=0;i<end.length;i++){
            p.array[i]=start[i]*left+end[i]*factor;
            n.array[i]=normal[i]*left+endNormal[i]*factor;
          }
        }else{
          const center=anchor||retreat,points=start||end,k=start?left:factor;
          for(let i=0;i<points.length;i+=3){
            p.array[i]=center.x+(points[i]-center.x)*k;
            p.array[i+1]=center.y+(points[i+1]-center.y)*k;
            p.array[i+2]=center.z+(points[i+2]-center.z)*k;
          }
          n.array.set(normal||endNormal);
        }
        p.needsUpdate=n.needsUpdate=true;
      }
      box.setFromBufferAttribute(tip.surface.attributes.position);
      box.getCenter(pivot.position);
      pivot.scale.setScalar((box.max.x-box.min.x)/(ball.geometry.boundingBox.max.x-ball.geometry.boundingBox.min.x));
      halo.position.set(0,0,0);light.position.set(0,0,0);
      view.dirty=view.shadowDirty=true;
    },
    dispose(){
      ball.add(halo,light);
      scene.remove(layer);
      model.root.visible=true;
      for(const part of parts)part.surface.dispose();
      view.updateSignal();
      view.shadowDirty=true;
    }
  };
}
