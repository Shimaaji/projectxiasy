"""Read an actual saved file and record independent material and rig checks without saving any edits."""
import bpy,os,sys,json,hashlib
from pathlib import Path
import numpy as np
s=bpy.context.scene;D=bpy.data
label,frame,path=sys.argv[sys.argv.index('--')+1:]
frame=int(frame)
dest=Path(path);dest.mkdir(parents=True,exist_ok=True)
def enc(h,*values):
 h.update(json.dumps(values,ensure_ascii=False).encode('utf-8'))
def read(h,col,field,width=3,kind='f'):
 v=np.empty(len(col)*width,dtype=kind)
 if v.size:col.foreach_get(field,v);h.update(v.tobytes())
def fields(tree,visited):
 if tree in visited:return
 visited.add(tree)
 for n in tree.nodes:
  if n.type=='ATTRIBUTE':yield n.attribute_name
  if n.type=='UVMAP':yield 'UV:'+n.uv_map
  if n.type=='GROUP':yield from fields(n.node_tree,visited)
def curves():
 h=hashlib.sha256()
 names={}
 for act in sorted(D.actions,key=lambda a:a.name):
  n=0
  enc(h,act.name,list(act.frame_range),act.use_cyclic,act.use_fake_user)
  for layer in act.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for f in bag.fcurves:
      enc(h,f.data_path,f.array_index,len(f.keyframe_points));n+=1
      for prop in ['co','handle_left','handle_right']:read(h,f.keyframe_points,prop,2)
      read(h,f.keyframe_points,'interpolation',1,'i')
  names[act.name]=[list(act.frame_range),n]
 return [h.hexdigest(),names]
rig=s.objects['GuAnya_Rig']
body=sorted([o for o in s.objects if o.type=='MESH' and any(m.type=='ARMATURE'and m.object==rig for m in o.modifiers)],key=lambda o:o.name)
def geo():
 a=hashlib.sha256();wt=hashlib.sha256();uv=hashlib.sha256()
 for o in body:
  b=o.data
  enc(a,o.name,[v.name for v in b.materials],[(n.name,n.type,n.show_viewport,n.show_render)for n in o.modifiers])
  read(a,b.vertices,'co');read(a,b.loops,'vertex_index',1,'i')
  read(a,b.polygons,'material_index',1,'i')
  for u in b.uv_layers:
   enc(uv,o.name,u.name);read(uv,u.uv,'vector',2)
  enc(wt,[g.name for g in o.vertex_groups])
  weights=[(v.index,w.group,w.weight)for v in b.vertices for w in v.groups]
  wt.update(np.asarray(weights,'f').tobytes())
 for bone in rig.data.bones:
  enc(a,bone.name,bone.parent.name if bone.parent else '',bone.use_deform);a.update(np.asarray(bone.matrix_local,'f').tobytes())
 return [a.hexdigest(),uv.hexdigest(),wt.hexdigest()]
def bodies(fr):
 s.frame_set(fr)
 dg=bpy.context.evaluated_depsgraph_get()
 h=hashlib.sha256()
 for ob in body:
  q=ob.evaluated_get(dg)
  h.update(np.asarray(q.matrix_world,dtype='f').tobytes())
  read(h,q.data.vertices,'co')
 return h.hexdigest()
def render(engine,label):
 r=s.render
 if r.engine!=engine:r.engine=engine
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
 r.filepath=str(dest/(label+'.png'))
 bpy.ops.render.render(write_still=True)
def verify():
 data={}
 data['label']=label;data['file']=Path(D.filepath).name
 data['frame']=[s.frame_current,s.frame_start,s.frame_end,s.render.fps,frame]
 data['camera']=s.camera.name
 data['active']=rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None
 data['viewport']=[a.spaces.active.shading.type for a in bpy.context.screen.areas if a.type=='VIEW_3D']
 data['engine']=s.render.engine;data['images']={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in D.images if i.source in ('FILE','TILED')}
 data['libs']=len(D.libraries)
 data['counts']=[len(body),sum(len(o.data.vertices)for o in body),len(rig.data.bones)]
 data['rig']=geo()
 data['animation']=curves()
 data['attribute_sets']={m.name:sorted(set(fields(m.node_tree,set()))) for m in D.materials if m.name[:2] in ('06','07','08')}
 data['geom']={str(f):bodies(f)for f in sorted(set([s.frame_current,s.frame_end if data['active']else 1,frame]))}
 s.frame_set(frame)
 data['controls']=[]
 for item in [*D.objects,*D.node_groups,*D.shape_keys,*[m.node_tree for m in D.materials if m.node_tree]]:
  if item.animation_data:
   for d in item.animation_data.drivers:
    assert d.driver.is_valid and d.is_valid,(item.name,d.data_path)
    data['controls'].append([item.name,d.data_path,d.array_index,d.driver.expression])
 data['controls'].sort()
 data['texts']={b.name:hashlib.sha256(b.as_string().encode()).hexdigest() for b in D.texts}
 (dest/(label+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf-8')
 print('ok',label,data['counts'],len(data['images']),len(data['controls']),len(data['animation'][1]),flush=True)
 assert s.render.engine=='CYCLES'
 s.render.resolution_percentage=100
 s.render.resolution_x=576;s.render.resolution_y=1024
 if label[1]!='0' or (label[2]!='0' and label[:3]!='H03'):s.render.resolution_x=672;s.render.resolution_y=808
 s.cycles.samples=4;s.cycles.use_denoising=False;s.cycles.device='CPU';s.cycles.seed=0
 render('CYCLES',label+'-cycles')
 s.eevee.taa_render_samples=4
 render('BLENDER_EEVEE',label+'-eevee')
if __name__=='__main__':verify()
