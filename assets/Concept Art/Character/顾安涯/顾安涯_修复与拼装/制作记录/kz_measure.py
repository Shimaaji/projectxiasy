import bpy,numpy as np,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from paths import *
from scale_gu import *
from collision import arr
h=next(o for o in bpy.data.objects if o.type=='MESH' and 'lw_strand' in o.data.attributes)
me=h.data
a=me.attributes['lw_strand']
print(a.domain,len(a.data),h['lw_wires'])
f=arr(me.loop_triangles,'vertices',3);v=arr(me.vertices,'co',3,np.float32)
data=arr(a.data,'value');indices=arr(me.loop_triangles,'polygon_index')
lab=data[indices] if a.domain=='FACE' else data[f[:,0]]
np.savez(TMP/'kz.npz',v=(v/K-[0.,10.,695.])/.49,t=f,lab=lab)

