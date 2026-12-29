"""Set the opening pose and carry the rig's face curves into each GLB clip."""
import struct

def finish_glb(path):
    data=path.read_bytes()
    old=struct.unpack_from('<I',data,12)[0]
    obj=json.loads(data[20:20+old])
    payload=bytearray(data[28+old:])
    if LIMBED:
        clip=next(a for a in obj['animations'] if a['name']==START_ACTION)
        obj['animations'].remove(clip)
        obj['animations'].insert(0,clip)
        for ch in clip['channels']:
            t=ch['target']
            if t['path']=='weights':continue
            sampler=clip['samplers'][ch['sampler']]
            ac=obj['accessors'][sampler['output']]
            view=obj['bufferViews'][ac['bufferView']]
            n=4 if t['path']=='rotation' else 3
            assert ac['componentType']==5126
            at=view.get('byteOffset',0)+ac.get('byteOffset',0)
            obj['nodes'][t['node']][t['path']]=list(struct.unpack_from('<'+n*'f',payload,at))

    cache={}
    def scalars(values):
        token=tuple(values)
        if token in cache:return cache[token]
        block=struct.pack('<%df'%len(values),*values)
        payload.extend(b'\0'*(-len(payload)%4))
        view={'buffer':0,'byteOffset':len(payload),'byteLength':len(block)}
        payload.extend(block)
        obj['bufferViews'].append(view)
        accessor={'bufferView':len(obj['bufferViews'])-1,'count':len(values),
                  'type':'SCALAR','componentType':5126,'min':[min(values)],'max':[max(values)]}
        obj['accessors'].append(accessor)
        cache[token]=len(obj['accessors'])-1
        return cache[token]
    # Bake the same weights as the Blender controllers. Also store a reset
    # at the ends of calm clips for players which keep the last morph value.
    face_nodes={}
    for i,node in enumerate(obj['nodes']):
        if 'mesh' not in node:continue
        keys=obj['meshes'][node['mesh']].get('extras',{}).get('targetNames',[])
        if keys:face_nodes[i]=keys
    assert len(face_nodes)==(5 if CAST=='KaoPan' else 4)
    assert {key for names in face_nodes.values() for key in names}==set(face_controls)
    for clip in obj['animations']:
        name=clip['name']
        n=clips[name]
        assert not any(c['target']['path']=='weights' for c in clip['channels'])
        poses=[face_values(name,(i%n)/n) for i in range(n+1)]
        for node,keys in face_nodes.items():
            active=any(p.get(k,0)>0 for p in poses for k in keys)
            frames=range(n+1) if active else (0,n)
            values=[poses[i].get(k,0.) for i in frames for k in keys]
            target={'node':node,'path':'weights'}
            clip['channels'].append({'sampler':len(clip['samplers']),'target':target})
            clip['samplers'].append({'input':scalars([i/24 for i in frames]),
                                     'output':scalars(values),'interpolation':'LINEAR'})
    obj['buffers'][0]['byteLength']=len(payload)
    raw=json.dumps(obj,separators=(',',':')).encode()
    raw+=b' '*((-len(raw))%4)
    header=struct.pack('<4sIII4s',b'glTF',2,28+len(raw)+len(payload),len(raw),b'JSON')
    path.write_bytes(header+raw+struct.pack('<I4s',len(payload),b'BIN\0')+payload)
