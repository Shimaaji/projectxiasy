from pathlib import Path
import bpy,json,numpy as np,sys
sys.path.insert(0,str(Path(__file__).parent))
from qcheck import *
tag=sys.argv[-1]
rows=json.loads((D/f'package_{tag}.json').read_text('utf8'))
qc0=json.loads((C/f'reopen_{tag}_qc.json').read_text('utf8'))
mesh=np.load(D/f'reopened_{tag}.npz')
trees=[];bb=[]
vertices=[];triangles=[]
for i,row in enumerate(rows):
    k=row['name'];o=bpy.context.scene.objects[k]
    m=o.data
    v=get(m.vertices,'co',3,'f').astype(float);M=np.array(o.matrix_world,dtype=float)
    wa=(v@M[:3,:3].T+M[:3,3])
    assert np.array_equal(wa.astype('f'),mesh[f'{i}_V'])
    v=(wa*(1./.00135)).astype('f')
    f=get(m.loop_triangles,'vertices',3,'i')
    assert np.array_equal(f,mesh[f'{i}_Q'].ravel()[mesh[f'{i}_loops']])
    trees.append(BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True))
    bb.append((v.min(0),v.max(0)));vertices.append(wa);triangles.append(f)
out={}
for i,t in enumerate(trees):
    for j in range(i+1,len(trees)):
        if (bb[i][0]>bb[j][1]).any() or (bb[j][0]>bb[i][1]).any():continue
        cuts=t.overlap(trees[j])
        if not cuts:continue
        key=rows[i]['name']+' / '+rows[j]['name']
        assert len(cuts)==qc0['cross'][key],key
        out[f'{i}_{j}']=np.array(sorted(cuts),dtype='i')
assert len(out)==len(qc0['cross'])
np.savez_compressed(D/f'contact_pairs_{tag}.npz',**out)
print('Contacts verified',tag,len(out),sum(map(len,out.values())))