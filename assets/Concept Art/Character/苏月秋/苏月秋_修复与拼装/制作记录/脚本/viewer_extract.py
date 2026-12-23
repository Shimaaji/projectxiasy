"""Read current mesh loop normals, polygon splits and canonical coordinates from saved .blend."""
import sys,bpy,numpy as np,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from toon import D
from qcheck import get
arr={};seen=set()
for sc in (bpy.data.scenes[0],bpy.data.scenes[3],bpy.data.scenes[2],bpy.data.scenes[4]):
    bpy.context.window.scene=sc
    bpy.context.view_layer.update()
    for o in sc.objects:
        if o.type!='MESH' or not o.get('索引'):continue
        k=o['索引']
        if k in seen:continue
        seen.add(k)
        m=o.data
        arr[k+'n']=get(m.corner_normals,'vector',3,'f')
        arr[k+'split']=get(m.loop_triangles,'loops',3,'i')
        arr[k+'uv']=get(m.uv_layers['UVMap'].uv,'vector',2,'f')
        arr[k+'vidx']=get(m.loops,'vertex_index',1,'i').ravel()
        v=get(m.vertices,'co',3,'f')
        ctr=np.array(o.location)
        if o.get('随盖'):ctr+=np.array(o.parent.location)
        arr[k+'p']=(v+ctr).astype('f')
assert len(seen)==208
np.savez(D/'livegeom.npz',**arr)
print('Read normals and loop triangles from',len(seen),'meshes.')

