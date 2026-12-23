import sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from basis_h import *
store={}
for i,o in enumerate(sorted([o for o in bpy.context.scene.objects if o.type=='MESH'],key=lambda o:o.name)):
 if len(o.vertex_groups):
  values=np.zeros((len(o.vertex_groups),len(o.data.vertices)),np.float32)
  for v in o.data.vertices:
   for g in v.groups:values[g.group,v.index]=g.weight
  for g in o.vertex_groups:store[o.name+'|'+g.name]=values[g.index]
 if i==0:
  mats=np.empty(len(o.data.polygons),'i');o.data.polygons.foreach_get('material_index',mats);store['headmat']=mats
np.savez_compressed(TMP/'masks.npz',**store)
