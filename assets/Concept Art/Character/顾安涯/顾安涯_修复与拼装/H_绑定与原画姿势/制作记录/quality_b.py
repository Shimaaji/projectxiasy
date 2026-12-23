"""Reopen an untouched scene in an otherwise empty directory. Do not resave it."""
import sys,os,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lens_h import *
from assay_h import data_names
from collections import Counter
def arr(collection,field,n,dtype='f'):
 t=np.empty((len(collection),n),dtype);collection.foreach_get(field,t.ravel())
 return t
def compare(k):
 r=ob[RIG];p=Path(bpy.data.filepath)
 single=p.parent!=POSES[k].parent
 report={'file':p.name,'sha256':sha(p),'version':bpy.app.version_string,'standalone':single,'engine':s.render.engine,'camera':s.camera.name,'fps':s.render.fps/s.render.fps_base}
 if single:assert len(list(p.parent.iterdir()))==1 and sha(p)==sha(POSES[k])
 saved=r.animation_data.action if r.animation_data else None
 assert (saved is None and k in 'AP')or (saved and saved.name==CLIPS['GT'.index(k)])
 report.update(bones=len(r.data.bones),deforming=sum(b.use_deform for b in r.data.bones),action=saved.name if saved else None,channels={v:r[v]for v in FACE+SWITCH+list(dict.fromkeys(AREAS.values()))},actions={a.name:dict(curves=len(action_bag(a).fcurves),frame_range=list(a.frame_range))for a in bpy.data.actions},texts=[t.name for t in bpy.data.texts],libraries=len(bpy.data.libraries))
 assert len(bpy.data.actions)==4 and not bpy.data.libraries and len(bpy.data.texts)==4
 assert all(not t.use_module for t in bpy.data.texts)
 for a in bpy.data.actions:
  for f in action_bag(a).fcurves:r.path_resolve(f.data_path)
 images={}
 for a in bpy.data.images:
  if a.source!='FILE':continue
  assert a.packed_file and a.filepath.startswith('//')
  dest=POSES[k].parent/a.filepath[2:]
  packed=hashlib.sha256(a.packed_file.data).hexdigest()
  images[a.name]={'file':dest.name,'sha256':packed,'match':dest.is_file() and packed==sha(dest),'unpackedPathAvailable':Path(bpy.path.abspath(a.filepath)).is_file()}
 report['images']=images
 keys=data_names(r);H0=read('H',True);assert set(H0)==set(keys)
 hist=Counter();n=polys=uv=at=0;total=0.;shape={};changed=[];unsup=set()
 groups=Counter();bones={b.name for b in r.data.bones if b.use_deform}
 for key in keys:
  a=ob[key];m=a.data;ref=H0[key]
  assert np.array_equal(arr(m.loops,'vertex_index',1,'i').reshape(-1,4),ref['q'])
  assert np.all(arr(m.polygons,'loop_total',1,'i')==4)
  assert tuple(u.name for u in m.uv_layers)==tuple(ref['uvs'])
  for layer in m.uv_layers:
   uv+=1
   if not np.array_equal(arr(layer.data,'uv',2).reshape(-1,4,2),ref[layer.name]):changed.append([key,'uv',layer.name])
  for name,src in ref['attrs'].items():
   at+=1;attr=m.attributes.get(name)
   if attr and attr.data_type in ['FLOAT','FLOAT_VECTOR']:
    v=arr(attr.data,'value',1) if attr.data_type=='FLOAT' else arr(attr.data,'vector',3)
    if not np.array_equal(src.ravel(),v.ravel()):changed.append([key,'attr',name])
   else:unsup.add(name)
  v=arr(m.vertices,'co',3)
  if not np.array_equal(v.astype(float)*1000,ref['v']):changed.append([key,'base',float(length(v*1000-ref['v']).max())])
  if m.shape_keys:
   shape[key]=[t.name for t in m.shape_keys.key_blocks[1:]]
   for t in m.shape_keys.key_blocks:assert np.isfinite(arr(t.data,'co',3)).all()
  n+=len(m.vertices);polys+=len(m.polygons)
  mods=[mo for mo in a.modifiers if mo.type=='ARMATURE']
  assert len(mods)==1 and mods[0].object==r and mods[0].use_deform_preserve_volume and mods[0].show_viewport and mods[0].show_render
  gf={gr.index:gr.name for gr in a.vertex_groups if gr.name in bones}
  for v in m.vertices:
   weight=0.;count=0
   for gr in v.groups:
    if gr.group in gf and gr.weight>0.:
     groups[gf[gr.group]]+=1
     weight+=gr.weight;count+=1
   hist[count]+=1
   total=max(total,abs(weight-1.))
 report.update(objects=len(keys),vertices=n,quads=polys,triangles=2*polys,uv_layers=uv,point_attributes=at,changed_vs_unbound=changed,missing=list(unsup),keys=shape,weight_histogram=dict(hist),max_sum_error=total,bones_unused=sorted(bones-set(groups)))
 ids=[*bpy.data.objects,*bpy.data.shape_keys,*bpy.data.scenes,*bpy.data.node_groups,*[m.node_tree for m in bpy.data.materials if m.node_tree]]
 drv=[(i,f)for i in ids if i.animation_data for f in i.animation_data.drivers]
 report['drivers']=len(drv);report['bad_drivers']=[(i.name,f.data_path) for i,f in drv if not f.driver.is_valid or not f.is_valid]
 report['expressions_requiring_python']=[(i.name,f.data_path)for i,f in drv if f.driver.type=='SCRIPTED'and not f.driver.is_simple_expression]
 if k=='A':
  a=np.load(TMP/'weights.npz')['base']
  z=readj(archive)
  v,t=evaluated(r,z)
  report['zero_frame_mm']=float(length(v-a).max()*1000.)
  r.data.pose_position='REST';bpy.context.view_layer.update()
  u,t=evaluated(r,z)
  report['rest_vs_zero_mm']=float(length(v-u).max()*1000.)
  r.data.pose_position='POSE';bpy.context.view_layer.update()
 print('readback',k,{a:v for a,v in report.items() if a not in ['keys','images']},'bad images',[t for t in images.values() if not t['match']])
 writej(TMP/f'packed{k}.json',report)
 assert not changed and not unsup and len(images)==19 and all(q['match'] for q in images.values())
 assert all(0<i<=4 for i in hist) and total<1.e-5 and not report['bad_drivers'] and not report['expressions_requiring_python']
 if k=='A':assert report['rest_vs_zero_mm']<.002
def render_test(k,tag):
 s.cycles.device='CPU'
 ready(4);s.render.threads=6;s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=False
 frame(dict(A=1,P=1,G=98,T=73)[k])
 shoot(TMP/('verify_'+k+'_'+tag+'.png'),(486,864))
if __name__=='__main__':
 k=scene_entry();args=sys.argv[sys.argv.index('--')+1:];frame(1)
 if 'check' in args:compare(k)
 if 'render' in args:render_test(k,args[-1])
