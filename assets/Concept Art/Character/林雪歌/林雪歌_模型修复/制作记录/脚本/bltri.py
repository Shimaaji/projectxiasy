import bpy,sys,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'缓存'
dat=np.load(D/'uvready_qc.npz')
out={}
bpy.ops.wm.read_factory_settings(use_empty=True)
for n in dat['names']:
    k=str(n)
    m=bpy.data.meshes.new(k)
    m.from_pydata((dat[k+'v']*.00135).tolist(),[],dat[k+'q'].tolist());m.update()
    m.calc_loop_triangles()
    a=np.empty(len(m.loop_triangles)*3,'i')
    m.loop_triangles.foreach_get('loops',a)
    out[k]=a.reshape(-1,3)
np.savez(D/'split.npz',**out)