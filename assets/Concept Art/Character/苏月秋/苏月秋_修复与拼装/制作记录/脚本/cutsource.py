"""Recompute overlap triangle pairs directly from the exact meshes in the packaged scenes."""
import bpy,sys,numpy as np,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from qcheck import BVHTree,get
from toon import D,C
manifest=json.loads((D/'package.json').read_text('utf8'))['entries']
ids={r['key']:i+1 for i,r in enumerate(manifest)}
for option in json.loads((D/'package.json').read_text('utf8'))['portrait']:ids[option['key']]=ids[option['equivalent']]
for i,tag in [(1,'人物'),(3,'试背'),(4,'道具'),(5,'独立头部')]:
    win=bpy.context.window;win.scene=bpy.data.scenes[i-1]
    bpy.context.view_layer.update()
    data={};trees={};valid={};lookup={}
    for o in win.scene.objects:
        if o.type!='MESH':continue
        idx=ids[o['索引']];lookup[o.name]=idx
        m=o.data
        V=get(m.vertices,'co',3,'f').astype(float)
        M=np.array(o.matrix_world,dtype=float)
        v=((V@M[:3,:3].T+M[:3,3])*1000.).astype('f')
        f=get(m.loop_triangles,'vertices',3,'i')
        data[str(idx)+'v']=v
        data[str(idx)+'f']=f
        trees[idx]=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    obj=json.loads((C/('成品_'+tag+'_几何与接触.json')).read_text('utf8'))
    records=[]
    for label,n in obj['cross'].items():
        a,b=[lookup[k] for k in label.split(' / ')]
        cross=np.asarray(trees[a].overlap(trees[b]),dtype=int)
        assert len(cross)==n,(tag,label,n,len(cross))
        records.append((a,b,n))
        data[f'{a}_{b}']=cross.astype('i')
    data['pairs']=np.asarray(records)
    np.savez(D/f'contacts{i}.npz',**data)
    print(tag,len(records),'pairs',sum(c for a,b,c in records),flush=True)

