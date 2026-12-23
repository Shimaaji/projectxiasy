"""Install the source actions, driven expression channels and cache-independent motion recordings."""
import sys,bpy,os,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_h import *
import eyelid_b,live_h,transport_h
from inertia_h import *
FACE=['轻眨眼','眉梢','笑意','微露齿']
CLIPS=['H 01 · 抬手与浅笑','H 02 · 转身与回摆']
SOURCE=['源 01 · 抬手与浅笑','源 02 · 转身与回摆']
SKIRT='06 百褶裙 · 18 道'
def expression_controls(r):
 for name in FACE:
  tip=s.id_properties_ui(name).as_dict().get('description','')
  set_prop(r,name,float(s[name]),tip)
 ids=[*bpy.data.node_groups,*bpy.data.shape_keys,*[m.node_tree for m in bpy.data.materials if m.node_tree]]
 for obj in ids:
  ad=obj.animation_data
  if not ad:continue
  for f in ad.drivers:
   for v in f.driver.variables:
    for t in v.targets:
     if t.id==s and t.data_path in ('["'+k+'"]' for k in FACE):
      path=t.data_path;t.id_type='OBJECT';t.id=r;t.data_path=path
 for k in FACE:del s[k]
 r.update_tag()
def lip_curve(r,z,d):
 a=ob[LIP];base=a.data.shape_keys.key_blocks[0]
 i,j=z['weights'][LIP]
 k=a.shape_key_add(name='露齿 · 唇弧过渡',from_mix=False)
 k.data.foreach_set('co',np.asarray(d['base'][i:j]+np.load(TMP/'lipguard.npy'),dtype='f').ravel())
 k.relative_key=base
 driver(k,'value','4*u*(1-u)',{'u':prop_var(r,'微露齿')})
 a.data.update()
def guard(r,z,d):
 set_prop(r,'裙褶让位',1.,'随大腿方向顶开局部裙褶。大幅跨步和坐姿仍需另作适配。')
 a=ob[SKIRT];base=a.shape_key_add(name='A-Pose · 立褶',from_mix=False)
 i,j=z['weights'][SKIRT]
 shapes=dict(np.load(TMP/'protection.npz'))
 for k,info in readj(TMP/'support.json').items():
  block=a.shape_key_add(name=k,from_mix=False)
  block.data.foreach_set('co',np.asarray(d['base'][i:j]+shapes[k],dtype='f').reshape(-1))
  block.relative_key=base;block.slider_max=1.8
  vs={t:('ROT',r,info['bone'],'ROT_'+t.upper(),'LOCAL_SPACE','QUATERNION')for t in 'wxyz'}
  vs['m']=prop_var(r,'裙褶让位')
  driver(block,'value','m*('+info['formula']+')',vs)
 a.data.update()
def new_action(r,label,data,cyc):
 a=bpy.data.actions.new(label)
 a.use_fake_user=True;a.use_cyclic=cyc
 slot=a.slots.new(id_type='OBJECT',name=r.name);layer=a.layers.new('表演')
 strip=layer.strips.new(type='KEYFRAME');bag=strip.channelbags.new(slot)
 def sample(keys,Q,prop):
  d=tangents(Q,cyc)
  for j,k in enumerate(keys):
   for i in range(Q.shape[2]):
    path='pose.bones["'+str(k)+'"].'+prop
    # Static zero channels are recorded at the ends to allow switching clips without retaining offsets.
    y=Q[:,j,i]
    if y.max()-y.min()<1.e-10:
     f=bag.fcurves.new(path,index=i,group_name=str(k))
     f.keyframe_points.insert(1,float(y[0]));f.keyframe_points.insert(len(y),float(y[-1]))
    else:curve(bag,str(k),path,i,y,1,d[:,j,i])
 sample(data['qkeys'],data['q'],'rotation_quaternion')
 sample(data['lkeys'],data['t'],'location')
 for i,k in enumerate(data['expressions']):
  y=data['exp'][:,i];dy=tangents(y,cyc)
  # Bound the blink near its stops to avoid a pose-space overshoot between two keys.
  dy[(y<.00005)|(y>.99997)]=0
  curve(bag,'表情','["'+str(k)+'"]',0,y,1,dy)
 a.update_tag()
 return a
def reset_offsets(r,z):
 for k in z['controls']:
  c=r.pose.bones[k].constraints[BAKE]
  for axis in 'xyz':setattr(c,'to_min_'+axis,0.)
def live_mode(r,enable):
 for k in SWITCH:r[k]=bool(enable)
 r.update_tag()
def rest(r,z,draw=False):
 choose(r,None);reset_offsets(r,z)
 for k in FACE:r[k]=0. if k=='轻眨眼' else 1.
 live_mode(r,True)
 s.frame_start=1;s.frame_end=150;pose(r,z['pose'] if draw else None)
def action(r,z,i,live=False):
 j=i-1
 a=bpy.data.actions[(SOURCE if live else CLIPS)[j]]
 choose(r,a);live_mode(r,live)
 s.frame_start=1;s.frame_end=int(round(a.frame_range[1]));frame(1)
 return a
def chapter(i):
 return [[(1,'侧目'),(19,'眨眼'),(37,'抬手'),(65,'靠近'),(82,'托腮'),(94,'微露齿'),(115,'原画姿势')],[(1,'站稳'),(25,'预备'),(42,'向左'),(56,'眨眼'),(74,'转向右'),(103,'回正'),(145,'循环端')]][i-1]
def mark(i):
 s.timeline_markers.clear()
 if i>0:
  for f,k in chapter(i):s.timeline_markers.new(k,frame=f)
def install_actions(r,z):
 P=configuration(s)
 live_mode(r,False)
 for i in (1,2):
  data=dict(np.load(TMP/f'act{i}.npz'));a=new_action(r,SOURCE[i-1],data,i==2)
  choose(r,a);s.frame_end=len(data['q'])
  F=gather(s,r,1,s.frame_end)
  steps=solve(P,F,30.,a.use_cyclic)
  delta=length(steps-data['answer']).max()*1000.
  print('Controller consistency',i,round(delta,7),'mm',flush=True)
  assert delta<.025
  np.save(TMP/f'Y{i}.npy',steps)
  b=a.copy();b.name=CLIPS[i-1];b.use_fake_user=True
  write_motion(b,P,steps,1)
  b['说明']='含原姿势、表情及衣发曲线。两项实时开关关闭时读取烘焙值。'
  a['说明']='手调姿势与表情。两项实时开关打开时从第一帧顺播，或用内置文本生成烘焙副本。'
  for t in [a,b]:
   for j,tag in chapter(i):t.pose_markers.new(tag).frame=j
  action(r,z,i);frame(56)
  print('activated',r.animation_data.action.name,'duration',s.frame_end,'face',[(k,round(r[k],3))for k in FACE])
  rest(r,z)
  live_mode(r,False)
 rest(r,z)
def prepare():
 z=readj(archive);u=dict(np.load(TMP/'weights.npz'))
 C=collection('07 骨骼与衣发')
 r=rigbones(z,C)
 set_prop(r,'西装随动',1.,'按上臂和肘部角度调整袖下、弯肘厚度和布褶。')
 weights(z,r,u);correct(z,r,u);guard(r,z,u)
 from shoulder_b import corrected
 corrected(r,z,u)
 pose(r)
 eyelid_b.install();expression_controls(r);lip_curve(r,z,u)
 s.render.fps=30;s.render.fps_base=1.;s.frame_start=1;s.frame_end=150
 transport_h.install(r,z);pose(r)
 live_h.install(r,z);pose(r)
 check(r,z,u,'base','zeroB')
 rest(r,z,True);check(r,z,u,'target','chinB')
 rest(r,z)
 install_actions(r,z)
 return r,z
if __name__=='__main__':
 r,z=prepare();save(TMP/'tape.blend')
