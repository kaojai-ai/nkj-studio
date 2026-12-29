"""Translate our self-contained Blender GLBs into native UsdSkel files.
Run with Python 3.12, numpy and usd-core 25.11. This is scoped to our exports.
"""
import json,struct,os,re,tempfile
from pathlib import Path
import numpy as np
from beacon import light_level
from pxr import Usd, UsdGeom, UsdSkel, UsdShade, UsdUtils, Sdf, Gf, Vt
base=Path(__file__).resolve().parents[1]
# Opening action and nominal unscaled height for the 30 cm AR preview.
DEFAULTS={'Basic':('Dance',2.388),'Mini':('Wave',2.913),'Full':('Wave',3.336)}
def token(s):
    return re.sub(r'[^a-zA-Z_0-9]+','_',s)
def make(form,ar=False):
    path=base/form
    default,height=DEFAULTS[form]
    buf=(path/(form+'.glb')).read_bytes()
    size=struct.unpack_from('<I',buf,12)[0];gl=json.loads(buf[20:20+size])
    def acc(i):
        a=gl['accessors'][i];b=gl['bufferViews'][a['bufferView']]
        assert not b.get('byteStride') and 'sparse' not in a
        return np.frombuffer(buf,dtype={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']],offset=28+size+b.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]).reshape(a['count'],-1)
    assert len(gl['skins'])==1
    skin=gl['skins'][0]
    nodes=gl['nodes']
    js=skin['joints']
    parent={c:i for i in js for c in nodes[i].get('children',[])}
    fullnames={}
    for i in js:
        fullnames[i]=(fullnames[parent[i]]+'/' if i in parent else '')+token(nodes[i]['name'])
    joints=Vt.TokenArray(list(fullnames.values()))
    bind=Vt.Matrix4dArray.FromNumpy(np.linalg.inv(acc(skin['inverseBindMatrices']).astype('float64').reshape(-1,4,4)))
    topo=UsdSkel.Topology(joints)
    assert topo.Validate()[0]
    rest=UsdSkel.ComputeJointLocalTransforms(topo,bind)
    tmp=tempfile.TemporaryDirectory()
    filename=(Path(tmp.name) if ar else path)/(form+'.usdc')
    stage=Usd.Stage.CreateNew(str(filename))
    UsdGeom.SetStageUpAxis(stage,'Y')
    UsdGeom.SetStageMetersPerUnit(stage,1)
    stage.SetFramesPerSecond(24);stage.SetTimeCodesPerSecond(24)
    stage.SetStartTimeCode(0)
    P='/NKaoJai'
    root=UsdSkel.Root.Define(stage,P)
    stage.SetDefaultPrim(root.GetPrim())
    root.GetPrim().SetDisplayName("N’KaoJai  /  "+form)
    if ar:
        scale=.30/height
        root.AddScaleOp().Set(Gf.Vec3f(scale))
    skeleton=UsdSkel.Skeleton.Define(stage,P+'/Rig')
    skeleton.CreateJointsAttr(joints)
    skeleton.CreateJointNamesAttr(Vt.TokenArray([token(nodes[j]['name']) for j in js]))
    skeleton.CreateBindTransformsAttr(bind);skeleton.CreateRestTransformsAttr(rest)
    UsdGeom.Scope.Define(stage,P+'/Looks')
    UsdGeom.Scope.Define(stage,P+'/Geometry')
    UsdGeom.Scope.Define(stage,P+'/Actions')
    materials=[]
    for i,data in enumerate(gl['materials']):
        pbr=data['pbrMetallicRoughness'];color=Gf.Vec3f(*pbr['baseColorFactor'][:3])
        m=UsdShade.Material.Define(stage,P+'/Looks/'+('Socket' if 'Socket' in data['name'] else 'Signal' if 'Signal' in data['name'] else 'Ivory' if 'Ivory' in data['name'] else 'Ink' if 'Graphic' in data['name'] else 'Teal'))
        surf=UsdShade.Shader.Define(stage,m.GetPath().AppendChild('Surface'))
        surf.CreateIdAttr('UsdPreviewSurface')
        baseColor=surf.CreateInput('diffuseColor',Sdf.ValueTypeNames.Color3f)
        if ar or 'Signal' not in data['name']:
            baseColor.Set(color)
        else:
            emit=surf.CreateInput('emissiveColor',Sdf.ValueTypeNames.Color3f)
            states=root.GetPrim().GetVariantSets().AddVariantSet('signal')
            for mode in ('Off','Steady','Detected','Thinking','Processing','Complete','Attention'):
                states.AddVariant(mode)
                states.SetVariantSelection(mode)
                with states.GetVariantEditContext():
                    for f in range(193):
                        v=light_level(mode,f/24)
                        lerp=min(v*8.0,1)
                        rgb=color*(1-lerp)+Gf.Vec3f(.89,.45,.035)*lerp
                        glow=Gf.Vec3f(.78,.415,.026)*v
                        if not f:
                            baseColor.Set(rgb)
                            emit.Set(glow)
                        if mode not in ('Off','Steady'):
                            baseColor.Set(rgb,f)
                            emit.Set(glow,f)
            states.SetVariantSelection('Off')
        surf.CreateInput('roughness',Sdf.ValueTypeNames.Float).Set(pbr.get('roughnessFactor',1.0))
        surf.CreateInput('metallic',Sdf.ValueTypeNames.Float).Set(0)
        m.CreateSurfaceOutput().ConnectToSource(surf.ConnectableAPI(),'surface')
        materials.append((m,color))
    blendnames=[]
    blendranges={}
    meshNodes={node['mesh']:index for index,node in enumerate(nodes) if 'mesh' in node}
    for meshIndex,d in enumerate(gl['meshes']):
        pr=d['primitives'][0];attrs=pr['attributes']
        pt=acc(attrs['POSITION']);faces=acc(pr['indices']).reshape(-1)
        mesh=UsdGeom.Mesh.Define(stage,P+'/Geometry/'+token(d['name']))
        mesh.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(pt))
        mesh.CreateFaceVertexIndicesAttr(Vt.IntArray.FromNumpy(faces.astype('int32')))
        mesh.CreateFaceVertexCountsAttr(Vt.IntArray(len(faces)//3,3))
        mesh.CreateSubdivisionSchemeAttr('none')
        mesh.CreateNormalsAttr(Vt.Vec3fArray.FromNumpy(acc(attrs['NORMAL'])))
        mesh.SetNormalsInterpolation('vertex')
        mesh.CreateExtentAttr(Vt.Vec3fArray.FromNumpy(np.stack([pt.min(0),pt.max(0)])))
        uv=acc(attrs['TEXCOORD_0']).copy();uv[:,1]=1-uv[:,1]
        UsdGeom.PrimvarsAPI(mesh).CreatePrimvar('st',Sdf.ValueTypeNames.TexCoord2fArray,'vertex').Set(Vt.Vec2fArray.FromNumpy(uv))
        mat,col=materials[pr['material']]
        mesh.CreateDisplayColorAttr([col])
        UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(mat)
        bm=UsdSkel.BindingAPI.Apply(mesh.GetPrim())
        bm.CreateSkeletonRel().SetTargets([skeleton.GetPath()])
        bm.CreateGeomBindTransformAttr(Gf.Matrix4d(1))
        indexes=acc(attrs['JOINTS_0']).astype('int32').ravel()
        weights=acc(attrs['WEIGHTS_0']).ravel()
        assert np.allclose(weights.reshape(-1,4).sum(1),1)
        bm.CreateJointIndicesPrimvar(False,4).Set(Vt.IntArray.FromNumpy(indexes))
        bm.CreateJointWeightsPrimvar(False,4).Set(Vt.FloatArray.FromNumpy(weights))
        if pr.get('targets') and not ar:
            names=list(map(token,d['extras']['targetNames']));paths=[]
            for n,t in zip(names,pr['targets']):
                bs=UsdSkel.BlendShape.Define(stage,mesh.GetPath().AppendChild(n))
                bs.CreateOffsetsAttr(Vt.Vec3fArray.FromNumpy(acc(t['POSITION'])))
                if 'NORMAL' in t:bs.CreateNormalOffsetsAttr(Vt.Vec3fArray.FromNumpy(acc(t['NORMAL'])))
                paths.append(bs.GetPath())
            bm.CreateBlendShapesAttr(Vt.TokenArray(names))
            bm.CreateBlendShapeTargetsRel().SetTargets(paths)
            blendranges[meshNodes[meshIndex]]=slice(len(blendnames),len(blendnames)+len(names))
            blendnames.extend(names)
    skbind=UsdSkel.BindingAPI.Apply(skeleton.GetPrim())
    if not ar:variants=root.GetPrim().GetVariantSets().AddVariantSet('action')
    def sample(t,v,f):
        pos=min(len(t)-1,np.searchsorted(t,f))
        if t[pos]!=f and pos:
            mix=(f-t[pos-1])/(t[pos]-t[pos-1])
            return v[pos-1]*(1-mix)+v[pos]*mix
        return v[pos]
    for a in gl['animations']:
        name=a['name']
        if ar and name!=default:continue
        anim=UsdSkel.Animation.Define(stage,P+'/Actions/'+name)
        anim.CreateJointsAttr(joints)
        if blendnames:
            anim.CreateBlendShapesAttr(Vt.TokenArray(blendnames))
            anim.CreateBlendShapeWeightsAttr(Vt.FloatArray(len(blendnames),0))
        attrs={'translation':anim.CreateTranslationsAttr(),'rotation':anim.CreateRotationsAttr(),'scale':anim.CreateScalesAttr()}
        channels={}
        for c in a['channels']:
            sampler=a['samplers'][c['sampler']]
            assert sampler.get('interpolation','LINEAR')=='LINEAR' or (sampler['interpolation']=='STEP' and np.allclose(acc(sampler['output'])[0],acc(sampler['output'])[-1]))
            times=np.rint(acc(sampler['input']).ravel()*24).astype(int)
            values=acc(sampler['output']).reshape(len(times),-1)
            channels[(c['target']['node'],c['target']['path'])]=(times,values)
        end=max(t[-1] for t,v in channels.values())
        if name==default:stage.SetEndTimeCode(int(end))
        anim.GetPrim().SetCustomDataByKey('loopFrames',int(end))
        for f in range(end+1):
            if blendranges:
                morphs=np.zeros(len(blendnames),dtype=np.float32)
                for node,columns in blendranges.items():
                    morphs[columns]=sample(*channels[node,'weights'],f)
                anim.GetBlendShapeWeightsAttr().Set(Vt.FloatArray.FromNumpy(morphs),float(f))
            for k,at in attrs.items():
                rows=[]
                for i in js:
                    val=sample(*channels[i,k],f)
                    if k=='rotation':
                        x,y,z,w=val/np.linalg.norm(val)
                        rows.append(Gf.Quatf(float(w),float(x),float(y),float(z)))
                    else:rows.append([float(q) for q in val])
                if k=='rotation':at.Set(Vt.QuatfArray(rows),float(f))
                elif k=='translation':at.Set(Vt.Vec3fArray(rows),float(f))
                else:at.Set(Vt.Vec3hArray(rows),float(f))
        if ar:skbind.CreateAnimationSourceRel().SetTargets([anim.GetPath()])
        else:
            variants.AddVariant(name);variants.SetVariantSelection(name)
            with variants.GetVariantEditContext():skbind.CreateAnimationSourceRel().SetTargets([anim.GetPath()])
    if not ar:
        variants.AddVariant('Rest');variants.SetVariantSelection('Rest')
        with variants.GetVariantEditContext():skbind.CreateAnimationSourceRel().SetTargets([])
        variants.SetVariantSelection(default)
    stage.GetRootLayer().Save()
    if ar:
        dst=path/(form+'.usdz')
        if dst.exists():dst.unlink()
        assert UsdUtils.CreateNewUsdzPackage(Sdf.AssetPath(str(filename)),str(dst))
    else:dst=filename
    s=Usd.Stage.Open(str(dst));root=UsdSkel.Root(s.GetDefaultPrim())
    cache=UsdSkel.Cache();cache.Populate(root,Usd.PrimDefaultPredicate)
    query=cache.GetSkelQuery(UsdSkel.Skeleton.Get(s,P+'/Rig'))
    assert len(query.ComputeSkinningTransforms(12))==len(js)
    assert query.GetAnimQuery().GetPrim().GetName()==default
    assert len(cache.ComputeSkelBindings(root,Usd.PrimDefaultPredicate)[0].GetSkinningTargets())==len(gl['meshes'])
    print(dst.name,'verified',len(js),'joints')
if __name__=='__main__':
    for form in os.getenv('FORMS','Basic Mini Full').split():
        make(form)
        make(form,True)
