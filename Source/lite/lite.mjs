import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, resample, weld, simplifyPrimitive } from '@gltf-transform/functions';
import { MeshoptSimplifier as simplifier } from 'meshoptimizer';
import { resolve } from 'node:path';

const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
await simplifier.ready;
for (const form of (process.env.FORMS || 'Basic Mini Full').trim().split(/\s+/)) {
    const base = resolve(process.argv[2] || '../..', form, form);
    const doc = await io.read(base+'.glb');
    const root = doc.getRoot();
    for (const mesh of root.listMeshes()) {
        for (const p of mesh.listPrimitives()) p.setAttribute('TEXCOORD_0', null);
    }
    await doc.transform(weld(), dedup({ keepUniqueNames: true }));
    for (const mesh of root.listMeshes()) {
        for (const p of mesh.listPrimitives()) {
            const detail = /Face|Eye|Smile/.test(mesh.getName());
            simplifyPrimitive(p, { simplifier, ratio: detail ? .57 : .36, error: detail ? .00045 : .0022 });
        }
    }
    await doc.transform(resample({ tolerance: .00005 }), dedup({ keepUniqueNames: true }), prune({ keepLeaves: true }));
    await io.write(base+'-Lite.glb', doc);
}
