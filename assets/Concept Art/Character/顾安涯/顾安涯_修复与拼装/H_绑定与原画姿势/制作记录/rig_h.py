"""Install a non-destructive rig on the original Blender meshes. Never applies the modifiers."""
import sys,bpy,os,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shoot_h import *
from mathutils import Matrix,Vector,Quaternion
ob=bpy.data.objects
COAT='05 西装与衬衫领'
RIG='GuAnya_Rig'
BAKE='衣发 · 曲线偏移'
LIVE='衣发 · 实时偏移'
archive=TMP/'rig.json'
labels={'root':'01  重心和整体','spine':'02  躯干与头颈','arms':'03  双臂与手掌','legs':'04  双腿与脚尖','digits':'05  手指','locks':'06  长发 · 后面','cascade':'07  两侧前发','pleat':'08  百褶裙 · 18 道','jacket':'09  西装下摆'}
shape_cn={'gather':'袖下让位','depth':'肘弯厚度','fold':'袖肘收褶','inner':'腋下展平'}
def shape_name(k):return shape_cn[k.split('.')[0]]+k[-2:]
def set_prop(id,name,value,label,minval=0.,maxval=1.):
 id[name]=value
 ui=id.id_properties_ui(name)
 if isinstance(value,float):ui.update(min=minval,max=maxval,soft_min=minval,soft_max=maxval,description=label,default=value)
 else:ui.update(description=label,default=value)
def collection(name,parent=None):
 part=bpy.data.collections.new(name)
 (parent or s.collection).children.link(part)
 return part
def empty(name,C,size=0.004,render=False):
 o=ob.new(name,None);C.objects.link(o);o.empty_display_size=size;o.hide_render=not render;o.hide_select=True
 return o
def select(o):
 bpy.ops.object.select_all(action='DESELECT')
 o.select_set(True)
 bpy.context.view_layer.objects.active=o
def driver(block,name,exp,vars,index=-1):
 f=block.driver_add(name,index)
 d=f.driver;d.type='SCRIPTED'
 for v,data in vars.items():
  t=d.variables.new();t.name=v
  if data[0]=='PROP':
   _,what,path=data;t.type='SINGLE_PROP';a=t.targets[0]
   a.id_type='SCENE' if isinstance(what,bpy.types.Scene) else 'OBJECT';a.id=what;a.data_path=path
  else:
   _,target,k,chan,space,mode=data
   t.type='TRANSFORMS';a=t.targets[0];a.id=target
   if k:a.bone_target=k
   a.transform_type=chan;a.transform_space=space;a.rotation_mode=mode
 d.expression=exp
 return f
def prop_var(r,key):return ('PROP',r,'["'+key+'"]')
def rigbones(z,C):
 ar=bpy.data.armatures.new('顾安涯 · 人形与衣发')
 ar.display_type='STICK';ar.show_names=False
 rig=ob.new(RIG,ar);C.objects.link(rig);rig.show_in_front=True
 pack={k:ar.collections.new(v)for k,v in labels.items()}
 select(rig)
 bpy.ops.object.mode_set(mode='EDIT')
 for k in z['names']:
  p=z['bones'][k];e=ar.edit_bones.new(k)
  e.head=Vector(p['head']);e.tail=Vector(p['tip']);e.align_roll(Vector(p['z']))
  if p['parent']:
   e.parent=ar.edit_bones[p['parent']]
   e.use_connect=(e.head-e.parent.tail).length<2.e-6 and p['group'] in ('spine','digits','arms','legs')
  e.use_deform=p['deform'];e.envelope_distance=.0
  e.head_radius=min(.011,e.length*.12);e.tail_radius=.7*e.head_radius
  pack[p['group']].assign(e)
 bpy.ops.object.mode_set(mode='OBJECT')
 for k in ['locks','cascade','jacket','pleat']:pack[k].is_visible=False
 for k,b in ar.bones.items():
  group=z['bones'][k]['group']
  pal='THEME04' if k.endswith('.L') else 'THEME03' if k.endswith('.R') else {'root':'THEME09','spine':'THEME06','locks':'THEME02','cascade':'THEME02','jacket':'THEME07','pleat':'THEME07'}.get(group,'THEME08')
  b.color.palette=pal
  pb=rig.pose.bones[k];pb.rotation_mode='QUATERNION'
  pb.lock_scale=(True,True,True)
  if group in ['spine','digits','arms','legs']:pb.lock_location=(True,True,True)
  if k in z['controls']:
   pb.lock_rotation=(True,True,True);pb.lock_rotation_w=True
  assert np.max(abs(np.asarray(b.matrix_local)[:3,:3]-np.asarray(z['bones'][k]['basis'])))<.00008,k
 return rig
def weights(z,r,u):
 start=time.perf_counter()
 for k,(i,j) in z['weights'].items():
  a=ob[k];a.parent=r
  x=u['idx'][i:j];w=u['weight'][i:j]
  nz=w>0.;tot=0
  for bone in np.unique(x[nz]):
   n=z['names'][bone];assert n not in a.vertex_groups,n
   vg=a.vertex_groups.new(name=n)
   ix,m=np.nonzero((x==bone)&nz);wt=w[ix,m]
   fixed=wt==1.
   if any(fixed):vg.add(ix[fixed].tolist(),1.,'REPLACE')
   add=vg.add
   for q,f in zip(ix[~fixed].tolist(),wt[~fixed].tolist()):add([q],f,'REPLACE')
   tot+=len(ix)
  assert tot==nz.sum()
  mod=a.modifiers.new('顾安涯 · 保持体积','ARMATURE');mod.object=r
  mod.use_deform_preserve_volume=True;mod.use_vertex_groups=True;mod.use_bone_envelopes=False
  mod.show_in_editmode=False
 print('installed skin groups',round(time.perf_counter()-start,2),flush=True)
def correct(z,r,d):
 a=ob[COAT];base=a.shape_key_add(name='A-Pose · 原形',from_mix=False)
 i,j=z['weights'][COAT]
 for k,p in z['keys'].items():
  block=a.shape_key_add(name=shape_name(k),from_mix=False)
  block.data.foreach_set('co',np.asarray(d['base'][i:j]+d[k],dtype='f').reshape(-1));block.relative_key=base
  vs={t:('ROT',r,p['bone'],'ROT_'+t.upper(),'LOCAL_SPACE','QUATERNION') for t in 'wxyz' if t in p['formula']}
  vs['m']=prop_var(r,'西装随动')
  driver(block,'value','m*('+p['formula']+')',vs)
 a.data.update()
def pose(r,packet=None):
 for pb in r.pose.bones:
  pb.rotation_quaternion=Quaternion(packet['q'].get(pb.name,(1.,0.,0.,0.))) if packet else Quaternion()
  pb.location=Vector(packet['t'].get(pb.name,(0.,0.,0.))) if packet else Vector((0.,0.,0.))
 r.update_tag()
 frame(1);bpy.context.view_layer.update()
def evaluated(r,z,tag=None):
 dg=bpy.context.evaluated_depsgraph_get()
 D=[];U=[];p=0
 for k,(i,j)in z['weights'].items():
  o=ob[k].evaluated_get(dg);m=o.data
  v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel());D.append(v)
  f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel());U.append(f+p);p+=len(v)
 output=(np.vstack(D),np.vstack(U))
 if tag:np.savez(TMP/(tag+'.npz'),v=output[0],f=output[1])
 return output
def check(r,z,u,target,tag):
 a=ob[COAT].data.shape_keys
 print(tag,'coat',[(b.name,round(b.value,5))for b in a.key_blocks])
 print('shape drivers',[(f.driver.is_valid,f.driver.is_simple_expression)for f in a.animation_data.drivers])
 v,tri=evaluated(r,z,tag)
 err=length(v-u[target])*1000
 print(tag,'max mm',err.max(),'over tolerance',[(k,round(err[i:j].max(),4))for k,(i,j)in z['weights'].items()if err[i:j].max()>.002][:21],flush=True)
def save(path):
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
def main(args):
 z=readj(archive);u=dict(np.load(TMP/'weights.npz'))
 C=collection('07 骨骼与衣发')
 rig=rigbones(z,C)
 set_prop(rig,'西装随动',1.,'按上臂和肘部角度同步调整袖下、弯肘厚度和布褶。')
 weights(z,rig,u);correct(z,rig,u)
 pose(rig)
 check(rig,z,u,'base','baseB')
 pose(rig,z['pose'])
 check(rig,z,u,'target','poseB')
 pose(rig)
 save(TMP/'bound.blend')
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
