"""Read-only. Extract visible extents and joint positions from the reference, no transferred model data."""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from basis_h import *
name=sys.argv[-1]
s=bpy.context.scene
print(s.name,s.unit_settings.scale_length)
info=dict(source=Path(bpy.data.filepath).name,sha=sha(bpy.data.filepath),extents={},bones={},rigs={})
def mm(v):return np.array(v).round(6)
for o in s.objects:
 M=o.matrix_world
 if o.type=='MESH' and len(o.data.vertices):
  V=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',V);v=V.reshape(-1,3)@np.array(M)[:3,:3].T+np.array(M)[:3,3]
  info['extents'][o.name]=[o.visible_get(),len(v),mm(v.min(0)),mm(v.max(0)),mm(v[v[:,2].argmin()]),mm(v[v[:,2].argmax()])]
 if o.type=='ARMATURE':
  info['rigs'][o.name]=len(o.data.bones)
  for b in o.data.bones:info['bones'][b.name]=[mm(M@b.head_local),mm(M@b.tail_local),b.parent.name if b.parent else '',b.use_deform]
writej(TMP/('probe_'+name+'.json'),info)
print(name,info['rigs'],len(info['extents']))
if name=='X':
 for n in bpy.data.texts:
  print(n.name,len(n.as_string()))
 for g in bpy.data.node_groups:
  if g.type=='GEOMETRY':print(g.name,len(g.nodes))
