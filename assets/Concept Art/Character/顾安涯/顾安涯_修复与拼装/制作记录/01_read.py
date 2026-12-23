import bpy,sys,numpy as np,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from paths import *
def arr(seq,key,n=1,dtype=np.int32):
 a=np.empty(len(seq)*n,dtype); seq.foreach_get(key,a)
 return a.reshape(-1,n) if n!=1 else a
def inspect(path,tag):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
 data=dict(file=path.name,objects=[],materials=[],groups=[],images=[i.name for i in bpy.data.images])
 for o in obs:
  data['objects'].append([o.name,len(o.data.vertices),len(o.data.polygons),[l.name for l in o.data.uv_layers],[m.name for m in o.data.materials if m], [m.name for m in o.modifiers]])
 for t in list(bpy.data.materials)+list(bpy.data.node_groups):
  nt=t.node_tree if hasattr(t,'node_tree') else t
  if not nt:continue
  ns=[(n.type,n.name,getattr(n,'uv_map',''),getattr(n,'attribute_name',''),getattr(getattr(n,'image',None),'name',''),getattr(getattr(n,'node_tree',None),'name','')) for n in nt.nodes if n.type in ('TEX_IMAGE','UVMAP','ATTRIBUTE','GROUP','NORMAL_MAP','TANGENT','VALTORGB','SHADERTORGB')]
  data['materials' if hasattr(t,'node_tree') else 'groups'].append([t.name,ns])
 writej(TMP/(tag+'.json'),data)
 print(tag,len(obs),len(data['materials']),len(data['groups']))
for tag in sys.argv[sys.argv.index('--')+1:]:
 if tag=='ref':
  inspect(next((XIA/'参考工程').rglob('*.blend')),tag);continue
 if tag=='xsy':
  inspect(next((XREP/'I_服装物理').glob('*A-Pose.blend')),tag);continue
 bpy.ops.wm.read_factory_settings(use_empty=True)
 print('import',tag,flush=True)
 bpy.ops.import_scene.fbx(filepath=str(TMP/(tag+'.fbx')),use_image_search=False)
 bpy.context.view_layer.update()
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
 print(tag,'meshes',len(obs),flush=True)
 rows=[]
 for i,o in enumerate(obs):
  m=o.data
  v=arr(m.vertices,'co',3,np.float32)
  M=np.array(o.matrix_world)
  v=(v@M[:3,:3].T+M[:3,3]).astype('f')
  ix=arr(m.loops,'vertex_index')
  n=arr(m.polygons,'loop_total')
  uv=arr(m.uv_layers.active.data,'uv',2,np.float32) if m.uv_layers else np.empty((0,2),'f')
  t=arr(m.loop_triangles,'vertices',3)
  tl=arr(m.loop_triangles,'loops',3)
  print(o.name,len(v),collections.Counter(n.tolist()),v.min(0),v.max(0),len(uv),flush=True)
  rows.append(dict(name=o.name,world=M.tolist(),verts=len(v),faces=len(n),arity=dict(collections.Counter(n.tolist())),uv=[l.name for l in m.uv_layers],bounds=[v.min(0).tolist(),v.max(0).tolist()]))
  np.savez(TMP/f'{tag}_{i}.npz',v=v,ix=ix,n=n,uv=uv,t=t,tl=tl)
 writej(TMP/f'{tag}.json',rows)

