from pathlib import Path
import bpy,hashlib,json
from collections import Counter
import numpy as np
p=Path(bpy.data.filepath);scene=bpy.context.scene;k=p.name[:2]
ms=[o for o in scene.objects if o.type=='MESH']
data0=Counter(len(f.vertices) for o in ms for f in o.data.polygons)
im=[x for x in bpy.data.images if x.source=='FILE' and x.type=='IMAGE']
assert set(data0)=={4} and all(x.packed_file for x in im)
s=dict(name=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),meshes=len(ms),points=sum(len(o.data.vertices) for o in ms),quads=data0[4],images=len(im),UV_mapped=sum(len(o.data.uv_layers)>0 for o in ms))
if k=='01':
    assert len(ms)==136 and data0[4]==223763
else:
    assert k=='02' and data0[4]==89227
    assert len(im)==2
    a=dict(np.load(p.parent/'缓存'/'newbase_stage.npz'))
    s['ids']={}
    for key,expected in [('j',26006),('k',25616)]:
        ids=[];faces=0
        for o in ms:
            if o.name[0]!=key:continue
            temp=np.empty(len(o.data.vertices),'i')
            o.data.attributes['TripoID'].data.foreach_get('value',temp)
            ids.append(temp)
            checkuv=np.empty(len(o.data.loops)*2,'f')
            o.data.uv_layers[0].data.foreach_get('uv',checkuv)
            assert np.all(checkuv==a[o.name+'uv'].astype('f').ravel())
            faces+=len(o.data.polygons)
        v=np.concatenate(ids);orig=v[v>0]
        print('Trace',key,len(orig),np.unique(orig).size,orig.min(),orig.max(),flush=True)
        assert np.array_equal(np.unique(orig),np.arange(1,expected+1))
        s['ids'][key]=dict(faces=faces,source_points=expected,occurrences=len(orig),uv_equal=True)
print(s,flush=True)
(p.parent/'检查'/('checkpoint_'+k+'.json')).write_text(json.dumps(s,ensure_ascii=False,indent=1),'utf8')
