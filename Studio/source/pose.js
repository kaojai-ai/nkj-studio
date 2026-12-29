import {
  Scene, Vector3, Matrix3, Matrix4, Mesh, BufferGeometry, BufferAttribute
} from "three";
import { GLTFExporter } from "three/addons/exporters/GLTFExporter.js";

// Sample posed vertices and normals with the same weights as the skin shader.
// The viewport morph uses world space. GLB export removes preview normalization.
export function readSurface(mesh,coords,normals,inversePreview){
  const src=mesh.geometry;
  const matrix=inversePreview?new Matrix4().multiplyMatrices(inversePreview,mesh.matrixWorld):mesh.matrixWorld;
  const normMatrix=new Matrix3().getNormalMatrix(matrix);
  const count=src.attributes.position.count;
  const v=new Vector3(),n=new Vector3(),delta=new Vector3();
  const skinned=mesh.isSkinnedMesh;
  const shapes=(src.morphAttributes.position||[]).map((pos,i)=>({
    pos,normal:src.morphAttributes.normal?.[i],weight:mesh.morphTargetInfluences[i]
  })).filter(shape=>shape.weight);
  const {position,normal,skinIndex,skinWeight}=src.attributes;
  const {skeleton}=mesh;
  // Calculate each bone transform once per surface rather than several
  // times per vertex. Keep the bind/unbind order of Three.js's skin shader.
  const transforms=skinned&&skeleton.bones.map((bone,i)=>
    new Matrix4().multiplyMatrices(bone.matrixWorld,skeleton.boneInverses[i]));
  const unbind=skinned&&new Matrix3().setFromMatrix4(mesh.bindMatrixInverse);
  const bind=skinned&&new Matrix3().setFromMatrix4(mesh.bindMatrix);
  const point=new Vector3(),direction=new Vector3(),rotation=new Matrix3();
  for(let i=0;i<count;i++){
    v.fromBufferAttribute(position,i);
    if(normal)n.fromBufferAttribute(normal,i);
    for(const shape of shapes){
      delta.fromBufferAttribute(shape.pos,i);
      if(!src.morphTargetsRelative)delta.sub(point.fromBufferAttribute(position,i));
      v.addScaledVector(delta,shape.weight);
      if(normal&&shape.normal){
        delta.fromBufferAttribute(shape.normal,i);
        if(!src.morphTargetsRelative)delta.sub(direction.fromBufferAttribute(normal,i));
        n.addScaledVector(delta,shape.weight);
      }
    }
    if(skinned){
      point.copy(v).applyMatrix4(mesh.bindMatrix);
      direction.copy(n).applyMatrix3(bind);
      v.setScalar(0);n.setScalar(0);
      for(let j=0;j<4;j++){
        const w=skinWeight.getComponent(i,j);
        if(!w)continue;
        const transform=transforms[skinIndex.getComponent(i,j)];
        v.addScaledVector(delta.copy(point).applyMatrix4(transform),w);
        if(normal)n.addScaledVector(delta.copy(direction).applyMatrix3(rotation.setFromMatrix4(transform)),w);
      }
      v.applyMatrix4(mesh.bindMatrixInverse);
      if(normal)n.applyMatrix3(unbind);
    }
    v.applyMatrix4(matrix).toArray(coords,3*i);
    if(normal)n.applyNormalMatrix(normMatrix).toArray(normals,3*i);
  }
}

function bake(mesh,inversePreview){
  const src=mesh.geometry;
  const geom=new BufferGeometry();
  const coords=new Float32Array(src.attributes.position.count*3);
  const normals=new Float32Array(coords.length);
  readSurface(mesh,coords,normals,inversePreview);
  geom.setAttribute("position",new BufferAttribute(coords,3));
  if(src.index)geom.setIndex(src.index);
  if(src.attributes.normal)geom.setAttribute("normal",new BufferAttribute(normals,3));
  else geom.computeVertexNormals();
  for(const key of ["uv","uv1","color"]){
    if(src.attributes[key])geom.setAttribute(key,src.attributes[key]);
  }
  for(const g of src.groups)geom.addGroup(g.start,g.count,g.materialIndex);
  const result=new Mesh(geom,mesh.material);
  result.name=mesh.name;
  return result;
}

export async function freezePose(model){
  model.root.updateMatrixWorld(true);
  const inversePreview=model.root.matrixWorld.clone().invert();
  const stage=new Scene();
  stage.name="N"+model.character+" "+model.label+" pose";
  for(const mesh of model.meshes)if(mesh.visible)stage.add(bake(mesh,inversePreview));
  const glb=await new GLTFExporter().parseAsync(stage,{binary:true,onlyVisible:true});
  return new Blob([glb],{type:"model/gltf-binary"});
}
