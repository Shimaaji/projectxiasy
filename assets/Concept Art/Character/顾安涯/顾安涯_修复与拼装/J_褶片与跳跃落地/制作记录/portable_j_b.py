"""Read a single saved .blend without project imports or automatic scripts.
When explicitly requested, run the two built-in tools on an in-memory copy. No file is re-saved.
"""
import os,sys,time,json,hashlib
from pathlib import Path
import bpy,numpy as np
s=bpy.context.scene
r=s.objects['GuAnya_Rig']
a=r.animation_data.action if r.animation_data else None
def digest(data):return hashlib.sha256(data).hexdigest()
def packed():
 info={}
 for i in bpy.data.images:
  if i.source in ('FILE','TILED'):
   assert i.packed_file is not None and i.packed_file.size>0,i.name
   info[i.name]=digest(i.packed_file.data)
 return info
def curves(a):return a.layers[0].strips[0].channelbags[0].fcurves
def snapshot():
 d=bpy.context.evaluated_depsgraph_get()
 data=hashlib.sha256()
 for o in meshes:
  q=o.evaluated_get(d);v=np.empty((len(o.data.vertices),3),np.float32)
  q.data.vertices.foreach_get('co',v.ravel());data.update(v.tobytes());data.update(np.asarray(q.matrix_world,dtype='f').tobytes())
 return data.hexdigest()
def take(x):
 s.frame_set(int(x),subframe=float(x-int(x)));bpy.context.view_layer.update()
def verify_tools(items):
 bake=next(t for t in bpy.data.texts if t.name.startswith('02 '))
 sync=next(t for t in bpy.data.texts if t.name.startswith('04 '))
 env={'__name__':'inmemory'};syncenv={'__name__':'inmemory'}
 exec(compile(bake.as_string(),'bake','exec'),env);exec(compile(sync.as_string(),'sync','exec'),syncenv)
 def on(q):
  r.animation_data_create().action=q;r.animation_data.action_slot=q.slots[0]
  syncenv['sync']()
 def read(q):
  return {f.data_path:np.array([pt.co.y for pt in f.keyframe_points])for f in curves(q) if '衣发 · 曲线偏移' in f.data_path}
 out={}
 for k in items:
  q=next(x for x in bpy.data.actions if x.name.startswith('源 J '+k+' '))
  b=bpy.data.actions[q.name[2:]]
  ref=read(b)
  on(q);prev=q.name
  assert r['长发实时'] and r['服装实时']
  t=time.perf_counter();obj=env['bake']();elapsed=time.perf_counter()-t
  assert obj!=q and q.name==prev and r.animation_data.action==obj
  got=read(obj)
  assert len(got)==len(ref)==558
  delta=max(float(np.abs(ref[j]-got[j]).max())*1000. for j in ref)
  out[k]=dict(rebake_max_component_mm=delta,seconds=elapsed,channels=len(ref))
  print('re-bake',k,round(delta,6),flush=True)
  assert delta<.012
  assert not r['长发实时'] and not r['服装实时']
  on(b)
 return out
def scan(kind):
 data={'file':Path(bpy.data.filepath).name,'version':bpy.app.version_string,'action':a.name if a else None,'range':[s.frame_start,s.frame_end],'frame':s.frame_current,'camera':s.camera.name,'fps':s.render.fps,'images':packed(),'switches':[bool(r[k])for k in ['长发实时','服装实时']]}
 data['actions']={q.name:[*map(round,q.frame_range),len(curves(q)),q.use_fake_user]for q in bpy.data.actions}
 assert all(q.use_fake_user for q in bpy.data.actions)
 data['mesh_n']=len(meshes);data['bone_n']=len(r.data.bones);data['libraries']=len(bpy.data.libraries)
 assert data['libraries']==0 and len(data['images'])==19
 assert len(meshes)==115 and len(r.data.bones)==249
 assert s.frame_current==1 and s.render.fps==30 and not any(data['switches'])
 assert a is None if kind=='rest'else (a.name.startswith('J '+kind+' ') if kind!='run' else a.name.startswith('I 02 '))
 assert len(data['actions'])==26
 obj=s.objects['06 百褶裙 · 18 道'];md=obj.modifiers[1]
 assert md.name=='J · 百褶裙随动展开' and md.show_viewport and md.show_render
 data['fold']=[t.name for t in bpy.data.node_groups if t.name.startswith('J · ')]
 assert len(data['fold'])==4
 data['verts']=sum(len(q.data.vertices)for q in meshes)
 data['polys']=sum(len(q.data.polygons)for q in meshes)
 data['tris']=sum(len(q.data.loop_triangles)for q in meshes)
 data['hidden']=[o.name for o in meshes if o.hide_render or o.hide_viewport or o.hide_get() or not o.visible_camera]
 data['texts']=list(bpy.data.texts.keys())
 assert not data['hidden'] and data['verts']==309545 and data['polys']==307643
 for t in bpy.data.texts:
  if t.name.endswith('.py'):compile(t.as_string(),t.name,'exec')
 v3=[v.spaces.active for v in bpy.context.screen.areas if v.type=='VIEW_3D'][0]
 data['view']=v3.region_3d.view_perspective
 data['camera_view']=v3.camera.name if v3.camera else ''
 if kind!='rest':assert data['view']=='CAMERA' and v3.camera==s.camera
 data['landmarks']={m.name:m.frame for m in s.timeline_markers}
 counts=[0,0.,0]
 for o in meshes:
  g={v.index for v in o.vertex_groups if v.name in r.data.bones and r.data.bones[v.name].use_deform}
  for v in o.data.vertices:
   w=[e.weight for e in v.groups if e.group in g and e.weight>1.e-8]
   counts[0]+=int(len(w)==0);counts[1]=max(counts[1],abs(sum(w)-1));counts[2]=max(counts[2],len(w))
 data['weights']=counts
 if a:indices=sorted(set([1.,1.25,float(s.frame_end),round(s.frame_end*.53)+.5,float(a.frame_range[-1])]))
 else:indices=[1.]
 record={}
 for i in indices:
  take(i);record[str(i)]=snapshot()
 data['hash']=record
 ids=[*bpy.data.objects,*bpy.data.node_groups,*bpy.data.shape_keys,*[m.node_tree for m in bpy.data.materials if m.node_tree]]
 failures=[];n=0
 for obj in ids:
  if obj.animation_data:
   for d in obj.animation_data.drivers:
    n+=1
    if not d.driver.is_valid or not d.is_valid:failures.append([obj.name,d.data_path])
 assert not failures
 data['drivers']=n;data['invalid']=failures
 print('Content',kind,data['action'],data['view'],counts,'invalid',len(failures),flush=True)
 return data
meshes=sorted([o for o in s.objects if o.type=='MESH' and o.parent==r and any(m.type=='ARMATURE'and m.object==r for m in o.modifiers)],key=lambda o:o.name)
if __name__=='__main__':
 path,kind,*extra=sys.argv[sys.argv.index('--')+1:]
 data=scan(kind)
 if extra:data['tools']=verify_tools(extra)
 Path(path).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf-8')
