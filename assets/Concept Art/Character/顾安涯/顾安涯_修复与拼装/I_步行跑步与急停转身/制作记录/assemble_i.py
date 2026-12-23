"""Create original Blender Actions in a copy of the approved H character. Never save to the source."""
import sys,os,time,bpy
from pathlib import Path
WI=Path(__file__).resolve().parent
H_SRC=Path(os.environ.get('GU_H',WI.parent.parent/'H_绑定与原画姿势'))
sys.path[:0]=[str(WI),str(H_SRC/'制作记录')]
from animate_h import *
from bands_i import cohere,history_warm
from catalog_i import KEYS,CN,TAG,title,marks,NFR,CAMERA,stage,release,namefile
from shoot_h import aim
from mathutils import Quaternion,Vector
import smooth_b
import draft_b
def samples(kind):
 D=dict(np.load(stage()/('scene_'+kind+'.npz')))
 for k in ['qkeys','lkeys','bkeys','expressions']:D[k]=D[k].tolist()
 return D
def slopes(v,cyc):
 if cyc:
  shift=v[-1]-v[0]
  drift=np.linspace(0.,1.,len(v)).reshape((-1,)+(1,)*(v.ndim-1))*shift
  return tangents(v-drift,True)+shift/(len(v)-1)
 dv=np.gradient(v,axis=0)
 # Opening in motion. Keep a one-sided velocity at the start and end.
 dv[0]=(-3*v[0]+4*v[1]-v[2])*.5
 dv[-1]=(3*v[-1]-4*v[-2]+v[-3])*.5
 return dv
def simple(bag,k,path,idx,value,n):
 f=bag.fcurves.new(path,index=idx,group_name=k)
 for fr in [1,n]:
  p=f.keyframe_points.insert(fr,float(value))
  p.interpolation='LINEAR'
 return f
def trace_curve(bag,k,path,idx,y,vel,n,times=None):
 if y.max()-y.min()<1.e-10:return simple(bag,k,path,idx,y[0],n)
 f=bag.fcurves.new(path,index=idx,group_name=k)
 points=f.keyframe_points;points.add(len(y))
 t=np.linspace(1.,float(n),len(y))if times is None else times
 step=np.diff(t)/3.;h=[np.r_[step[0],step],np.r_[step,step[-1]]]
 def setval(name,a,b):points.foreach_set(name,np.ascontiguousarray(np.column_stack([a,b]),'f').ravel())
 setval('co',t,y)
 for pt in points:
  pt.interpolation='BEZIER';pt.handle_left_type='FREE';pt.handle_right_type='FREE'
 for j,(attr,sg)in enumerate([('handle_left',-1.),('handle_right',1.)]):
  setval(attr,t+sg*h[j],y+sg*(vel[j] if vel.ndim==2 else vel)/3.)
 f.update()
 return f
def add_gains(bag,n,vals):
 for k,y in zip(['肩背托发','裙褶让位'],vals):simple(bag,'随动 · 姿态修形','["'+k+'"]',0,y,n)
def create(r,kind,D,baseline=False):
 cyc=bool(D['loop']);n=len(D['q'])
 a=bpy.data.actions.new(title(kind,True))
 a.use_fake_user=True;a.use_cyclic=cyc
 slot=a.slots.new(id_type='OBJECT',name=r.name);layer=a.layers.new('动作')
 bag=layer.strips.new(type='KEYFRAME').channelbags.new(slot)
 def record(keys,v,prop,omit=(),handles=None):
  dv=slopes(v,cyc) if handles is None else handles
  for j,k in enumerate(keys):
   if k in omit:continue
   path='pose.bones["'+k+'"].'+prop
   for i in range(v.shape[2]):trace_curve(bag,k,path,i,v[:,j,i],dv[...,j,i],n,None if handles is None else D['btime'])
 sub=D['bkeys']
 record(D['qkeys'],D['q'],'rotation_quaternion',sub)
 record(sub,D['subq'],'rotation_quaternion',handles=D['dq'])
 record(D['lkeys'],np.zeros_like(D['t'])if baseline else D['t'],'location',sub[:2])
 record(sub[:2],D['subt'],'location',handles=D['dt'])
 add_gains(bag,n,(1.,1.) if baseline else D['scale'])
 for j,k in enumerate(D['expressions']):
  y=D['exp'][:,j];dy=slopes(y,cyc)
  dy[(y<.00005)|(y>.99997)]=0
  trace_curve(bag,'表情','["'+k+'"]',0,y,dy,n)
 for j,label in marks(kind):a.pose_markers.new(label).frame=j
 a['来步周期']=int(D['warm'])
 a['用途']='身体、表情、随动和接触修正。开实时顺播，或在文本 02 记录一份独立副本。'
 a.update_tag()
 return a
def frozen(r,a,P,Y,kind):
 b=a.copy();b.name=title(kind);b.use_fake_user=True
 write_motion(b,P,Y,1)
 b['用途']='沿地面行进。关闭长发实时、服装实时即可自由拖动时间轴。'
 if kind in ['walk','run']:
  c=b.copy();c.use_fake_user=True;c.name=title(kind,False,True)
  root='pose.bones["root"].location'
  for f in action_bag(c).fcurves:
   if f.data_path!=root:continue
   for p in f.keyframe_points:
    p.co.y=0.;p.handle_left.y=0.;p.handle_right.y=0.
   f.update()
  c['用途']='原地循环。保留行进版的步频和摆动。末帧是下一周期首帧，循环播放时略过。'
  c.update_tag()
 return b
def install(items,baseline=False):
 r=ob[RIG];P=configuration(s)
 live_mode(r,False)
 for a in list(bpy.data.actions):add_gains(action_bag(a),int(a.frame_range[1]),(1.,1.))
 if not baseline:
  draft_b.replace_knees()
  smooth_b.connect(s,P)
 ledger={}
 for kind in items:
  D=samples(kind);n=len(D['q'])
  assert list(P)==D['lkeys'][2:]
  print('begin',kind,n,flush=True)
  a=create(r,kind,D,baseline)
  choose(r,a);s.frame_end=n
  F=gather(s,r,1,n)
  Y=history_warm(F,int(D['warm']),30.,solve,P,bool(D['loop']))
  if not baseline:
   Y=cohere(P,Y,int(D['warm']) or n-1)
   err=np.max(np.linalg.norm(Y-D['Y'],axis=-1))*1000.
   print('spring error in mm',kind,err,flush=True)
   assert err<.05
   ledger[kind]=float(err)
  b=frozen(r,a,P,Y,kind)
  choose(r,b);frame(1)
  print('frozen',kind,len(action_bag(b).fcurves),list(b.frame_range),flush=True)
 return ledger
def activate(kind,fixed=False,src=False,live=False):
 r=ob[RIG]
 choose(r,bpy.data.actions[title(kind,src,fixed)])
 live_mode(r,live)
 s.frame_start=1;s.frame_end=NFR[kind]-(kind in ('walk','run'))
 s.timeline_markers.clear()
 for i,label in marks(kind):s.timeline_markers.new(label,frame=i)
 frame(1)
 return r
def trial(args):
 start=time.perf_counter();baseline='old'in args
 items=[k for k in KEYS if k in args]or KEYS
 ledger=install(items,baseline)
 activate(items[-1])
 if not baseline:writej(stage()/'inertia.json',ledger)
 name='baseline'if baseline else 'test'
 save(stage()/(name+'.blend'))
 print('Created in',round(time.perf_counter()-start,2),'s',flush=True)
if __name__=='__main__':trial(sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else [])
