import {
  Scene, Vector3, Matrix3, Matrix4, Mesh, BufferGeometry, BufferAttribute
} from "three";
import { GLTFExporter } from "three/addons/exporters/GLTFExporter.js";

// Bake the displayed expression and bone matrices, including nonuniform squash.
// Remove only the viewer's normalization transform. The source basis stays Y-up.
function bake(mesh, inversePreview){
  const src=mesh.geometry;
  const geom=new BufferGeometry();
  const matrix=new Matrix4().multiplyMatrices(inversePreview,mesh.matrixWorld);
  const normMatrix=new Matrix3().getNormalMatrix(matrix);
  const count=src.attributes.position.count;
  const coords=new Float32Array(count*3);
  const normals=new Float32Array(count*3);
  const v=new Vector3(),origin=new Vector3(),n=new Vector3(),base=new Vector3(),delta=new Vector3();
  const shapes=src.morphAttributes.normal||[];
  for(let i=0;i<count;i++){
    mesh.getVertexPosition(i,v).applyMatrix4(matrix).toArray(coords,3*i);
    if(!src.attributes.normal)continue;
    base.fromBufferAttribute(src.attributes.normal,i);
    n.copy(base);
    for(let j=0;j<shapes.length;j++){
      const influence=mesh.morphTargetInfluences[j];
      if(!influence)continue;
      delta.fromBufferAttribute(shapes[j],i);
      if(!src.morphTargetsRelative)delta.sub(base);
      n.addScaledVector(delta,influence);
    }
    // Transform a direction with the exact same weighted skin matrix as the vertex shader.
    if(mesh.isSkinnedMesh)mesh.applyBoneTransform(i,n).sub(mesh.applyBoneTransform(i,origin.set(0,0,0)));
    n.applyNormalMatrix(normMatrix).toArray(normals,3*i);
  }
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
  stage.name="NKaoJai "+model.label+" pose";
  for(const mesh of model.meshes)if(mesh.visible)stage.add(bake(mesh,inversePreview));
  const glb=await new GLTFExporter().parseAsync(stage,{binary:true,onlyVisible:true});
  return new Blob([glb],{type:"model/gltf-binary"});
}
