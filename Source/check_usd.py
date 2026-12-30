from pxr import UsdUtils,Usd,UsdSkel,UsdGeom
import numpy as np
import json,os
from shots import DIALOGUE, REACTIONS
from pathlib import Path
base=Path(__file__).resolve().parents[1]
forms=os.getenv('FORMS','Basic Mini Full').split()
for file in (base/form/(form+suffix) for form in forms for suffix in ('.usdc','.usdz')):
 path=str(file)
 ck=UsdUtils.ComplianceChecker(arkit=path.endswith('z'))
 ck.CheckCompliance(path)
 print(path,len(ck.GetErrors()),len(ck.GetFailedChecks()),len(ck.GetWarnings()))
 print(str(ck.GetErrors()+ck.GetFailedChecks()+ck.GetWarnings())[:700])
 assert not ck.GetErrors() and not ck.GetFailedChecks()
 s=Usd.Stage.Open(path);r=UsdSkel.Root(s.GetDefaultPrim());v=r.GetPrim().GetVariantSet('action')
 default={'Basic':'Dance','Mini':'Wave','Full':'Wave'}[file.stem]
 clips=json.loads((file.parent/'actions.json').read_text())['loopFrames']
 assert s.GetEndTimeCode()==clips[default] and s.GetTimeCodesPerSecond()==24
 variants=v.GetVariantNames()
 if file.suffix=='.usdc':
    assert set(variants)==set(clips)|{'Rest'} and v.GetVariantSelection()==default
 else:
    assert not variants
 for action in variants or [default]:
    if variants:v.SetVariantSelection(action)
    k=UsdSkel.Cache();k.Populate(r,Usd.PrimDefaultPredicate)
    q=k.GetSkelQuery(UsdSkel.Skeleton.Get(s,'/NKaoJai/Rig'))
    if action=='Rest':
        assert np.max(np.abs(np.array(q.ComputeSkinningTransforms(0))-np.eye(4)))<.0001
        continue
    assert q.GetAnimQuery().GetPrim().GetName()==action
    end=q.GetAnimQuery().GetPrim().GetCustomDataByKey('loopFrames')
    assert end==clips[action]
    if file.suffix=='.usdc':
        a=q.GetAnimQuery()
        keys=list(a.GetBlendShapeOrder())
        curves=np.array([np.asarray(a.ComputeBlendShapeWeights(t)) for t in range(end+1)])
        assert 'SpeakSoft' in keys and len(keys)==17 and curves.shape==(end+1,17)
        assert not curves[0].any() and not curves[-1].any()
        assert (curves.max()>.65)==(action in REACTIONS or action in DIALOGUE or action in ('Speak','Explain'))
        if action in DIALOGUE:
            timing=json.loads((file.parents[1]/'Voice'/('Intro-'+DIALOGUE[action]+'.json')).read_text())
            idx=[keys.index(k) for k in timing['controls']]
            assert np.allclose(curves[:,idx],timing['weights'],atol=1e-5)
            assert not np.delete(curves,idx,axis=1).any()
        if action=='Sorry':assert curves[:,keys.index('TearDrop')].max()==1
    posed=np.stack([np.array(q.ComputeSkinningTransforms(t)) for t in [0,end//3,end]])
    assert np.isfinite(posed).all()
    assert np.max(abs(posed[0]-posed[-1]))<.0005,(path,action)
    assert np.max(abs(posed[0]-posed[1]))>.00001,(path,action)
 print('validated actions',variants or [default])

 if file.suffix=='.usdc':
    states=r.GetPrim().GetVariantSet('signal')
    light=s.GetPrimAtPath('/NKaoJai/Looks/Signal/Surface').GetAttribute('inputs:emissiveColor')
    assert len(states.GetVariantNames())==7
    for mode in states.GetVariantNames():
        states.SetVariantSelection(mode)
        strength=[light.Get(t)[0] for t in range(97)]
        assert (max(strength)>.76)==(mode!='Off')
        assert abs(strength[0]-strength[-1])<.0001
    print('validated signals',states.GetVariantNames())
