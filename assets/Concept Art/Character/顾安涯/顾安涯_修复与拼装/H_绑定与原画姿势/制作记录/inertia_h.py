"""顾安涯 H · 将当前动作的衣发惯性写到动作副本
在 Blender 文本编辑器手动运行，默认处理骨架当前独立动作，保留已有的身体、表演及手调发束曲线。
只在内存中切换到副本并关闭实时模式，不改动原动作，不写磁盘。
按姿势空间叠加，之后仍可用骨架属性控制各区域的权重。
"""
import numpy as np
SENSORS=['hips','upper_chest','head']
PARAMS=['rad','tan','wh','wd','k','damp','gain','cap','inside','lift','wind']
REF='H · 衣发求解'
RIG='GuAnya_Rig'
BAKE='衣发 · 曲线偏移'
LIVE='衣发 · 实时偏移'
SWITCH=['长发实时','服装实时']
AREAS={'locks':'后发摆幅','cascadeL':'耳前摆幅','cascadeR':'耳前摆幅','pleat':'裙褶摆幅','jacket':'下摆摆幅'}
def configuration(sc):
 o=sc.objects[REF]
 m=o.data
 group=[]
 for v in m.vertices:
  g=[o.vertex_groups[e.group].name for e in v.groups if e.weight>.99]
  if len(g)!=1:raise ValueError('求解点与衣发控制骨的对应关系已变动')
  group.append(g[0])
 if len(set(group))!=len(group):raise ValueError('求解点绑定重复')
 fields={k:[]for k in ['p']+PARAMS}
 P={}
 for i,key in enumerate(group):
  for k in fields:
   if k=='p':v=m.vertices[i].co
   else:
    f=m.attributes[k].data[i]
    v=f.vector if hasattr(f,'vector') else f.value
   fields[k].append(np.asarray(v,dtype=float).copy())
  P[key]={k:fields[k][-1]for k in fields}
 return P
def solve(P,F,rate=30.,cyclic=False,trace=False):
 """3D inertial forcing in the rotating frame. Implicit midpoint integration, metres.
 The same calculation runs in a Geometry Nodes simulation zone for live preview.
 """
 A={k:np.array([p[k]for p in P.values()],float)for k in ['p']+PARAMS}
 p=A['p'];K=A['k'][:,None];D=A['damp'][:,None]
 dt=1./float(rate)
 H,C,B=[np.array(F[k],float)for k in SENSORS];size=len(H);warm=0
 if cyclic:
  period=size-1
  repeats=int(np.ceil(3.5*rate/period))
  idx=np.r_[np.tile(np.arange(period),repeats),np.arange(period+1)]
  warm=repeats*period
  drift=(H[-1,:3,3]-H[0,:3,3])*np.linspace(0.,1.,size)[:,None]
  for M in [H,C,B]:M[:,:3,3]-=drift
  H,C,B=H[idx],C[idx],B[idx]
 def move(M,p):return (M[:,:3,:3]@p.T).transpose(0,2,1)+M[:,None,:3,3]
 shoulder=move(C,p)
 pos=shoulder+(move(B,p)-shoulder)*A['wd'][:,None]+(move(H,p)-shoulder)*A['wh'][:,None]
 vel=np.diff(pos,axis=0,prepend=pos[0:1])/dt
 ok=np.linalg.norm(vel,axis=2)<8.
 # At the scene start Geometry Nodes initializes the measured position and zero velocity.
 ok[0]=True
 acc=-np.diff(vel,axis=0,prepend=vel[0:1])/dt
 acc*=(ok & np.roll(ok,1,axis=0))[:,:,None]
 hips=A['wh']>.5;rad=A['rad'];tan=A['tan']
 if np.any(hips):acc[:,hips]=acc[:,hips]@H[:,:3,:3]
 if np.any(~hips):acc[:,~hips]=acc[:,~hips]@C[:,:3,:3]
 v=np.stack([np.sum(acc*rad,axis=2),np.sum(acc*tan,axis=2),acc[:,:,2]],2)
 force=v*A['gain']
 force[:,:,0]+=acc[:,:,2]*A['lift']
 x=np.zeros_like(p);vel=x.copy();store=[]
 coeff=dt/(1.+dt*.5*D+.25*dt*dt*K)
 for j,f in enumerate(force):
  delta=(vel+.5*dt*(f-K*x))*coeff
  x=(x+delta)*ok[j,:,None]
  vel=(delta*(2./dt)-vel)*ok[j,:,None]
  store.append(x)
 raw=np.asarray(store)
 u=raw/np.where(raw<0.,A['inside'],A['cap'])
 y=raw/np.sqrt(1.+u*u)
 q=rad*y[:,:,0:1]+tan*y[:,:,1:2];q[:,:,2]+=y[:,:,2]+y[:,:,0]*A['wind']
 world=q.copy()
 if np.any(hips):world[:,hips]=q[:,hips]@H[:,:3,:3].transpose(0,2,1)
 if np.any(~hips):world[:,~hips]=q[:,~hips]@C[:,:3,:3].transpose(0,2,1)
 result=world[warm:]
 if 'rig' in F:result=result@np.linalg.inv(np.array(F['rig'])[:,:3,:3]).transpose(0,2,1)
 if cyclic:result[-1]=result[0].copy()
 if trace:return result,raw[warm:],force[warm:],pos[warm:]
 return result
def action_bag(a):
 if a is None:raise ValueError('请先在动作编辑器给 GuAnya_Rig 分配一个动作。')
 if len(a.slots)!=1 or len(a.layers)!=1 or len(a.layers[0].strips)!=1 or len(a.layers[0].strips[0].channelbags)!=1:raise ValueError('请选一个独立的单槽单层动作。')
 return a.layers[0].strips[0].channelbags[0]
def choose(r,a):
 ad=r.animation_data_create()
 ad.action=a
 if a:ad.action_slot=a.slots[0]
 r.update_tag()
def gather(sc,r,first,last):
 seq={k:[]for k in SENSORS+['rig']}
 for f in range(first,last+1):
  sc.frame_set(f)
  for k in SENSORS:
   seq[k].append(np.asarray(sc.objects['REF · '+k].matrix_world,dtype=float).copy())
  seq['rig'].append(np.array(r.matrix_world,dtype=float))
 return {k:np.asarray(v) for k,v in seq.items()}
def tangents(seq,cyclic=False):
 if not cyclic:
  d=np.gradient(seq,axis=0)
  d[0]=0.
  return d
 q=seq[:-1];d=(np.roll(q,-1,axis=0)-np.roll(q,1,axis=0))*.5
 return np.concatenate([d,d[0:1]],axis=0)
def curve(bag,name,path,index,data,first=1,dv=None):
 f=bag.fcurves.new(path,index=index,group_name=name)
 n=len(data);k=f.keyframe_points;k.add(n);t=first+np.arange(n)
 k.foreach_set('co',np.ascontiguousarray(np.column_stack((t,data)),dtype='f').ravel())
 for pt in k:
  if dv is not None:
   pt.interpolation='BEZIER';pt.handle_left_type='FREE';pt.handle_right_type='FREE'
  else:pt.interpolation='LINEAR'
 if dv is not None:
  for attr,sg in [('handle_left',-1.),('handle_right',1.)]:
   h=np.column_stack((t+sg/3.,data+sg*dv/3.))
   k.foreach_set(attr,np.ascontiguousarray(h,'f').ravel())
 f.update()
 return f
def clean(a):
 bag=action_bag(a)
 for f in list(bag.fcurves):
  if BAKE in f.data_path:bag.fcurves.remove(f)
def write_motion(a,P,Y,first=1):
 clean(a);bag=action_bag(a)
 d=tangents(Y,a.use_cyclic)
 for i,key in enumerate(P):
  for j,axis in enumerate('xyz'):
   path='pose.bones["'+key+'"].constraints["'+BAKE+'"].to_min_'+axis
   curve(bag,'惯性 · '+key,path,0,Y[:,i,j],first,d[:,i,j])
 a['衣发']='已记录附加曲线。关闭长发实时与服装实时可自由拖帧，幅度仍能在骨架上调整。'
 a.update_tag()
def bake():
 import bpy
 sc=bpy.context.scene;r=sc.objects[RIG]
 ad=r.animation_data
 a=ad.action if ad else None
 bag=action_bag(a)
 if ad.use_nla and any(not t.mute and len(t.strips) for t in ad.nla_tracks):raise ValueError('请先关闭 NLA 混合，只计算一个动作。')
 if any(any(k in f.data_path for k in SWITCH) for f in bag.fcurves):raise ValueError('请在副本里移除实时开关的关键帧。')
 first,last=[round(x) for x in a.frame_range]
 if last-first<2:raise ValueError('请至少提供三个整数帧。')
 rate=sc.render.fps/sc.render.fps_base;P=configuration(sc)
 prev=sc.frame_current,sc.frame_subframe;mode=[r[k]for k in SWITCH];b=None;prior=a.use_fake_user
 try:
  for k in SWITCH:r[k]=False
  r.update_tag()
  seq=gather(sc,r,first,last)
  for k,T in seq.items():
   if not np.isfinite(T).all() or abs(T[:,:3,:3].transpose(0,2,1)@T[:,:3,:3]-np.eye(3)).max()>.0025:raise ValueError('请使用原始米制尺寸，避免缩放骨架和受力参考。')
   if a.use_cyclic:
    drift=seq['hips'][-1,:3,3]-seq['hips'][0,:3,3]
    if abs(T[-1,:3,:3]-T[0,:3,:3]).max()>.007 or (k!='rig'and np.linalg.norm(T[-1,:3,3]-T[0,:3,3]-drift)>.004):raise ValueError('循环动作需要包含回到原姿态的终止帧。')
  data=solve(P,seq,rate,a.use_cyclic)
  b=a.copy();full='衣发 · '+a.name
  while len(full.encode('utf-8'))>58:full=full[:-1]
  b.name=full;b.use_fake_user=True
  write_motion(b,P,data,first)
  a.use_fake_user=True
  choose(r,b);sc.frame_set(prev[0],subframe=prev[1]);bpy.context.view_layer.update()
  print('完成',b.name,'从',first,'到',last,'帧。原动作已保留。')
  return b
 except Exception:
  choose(r,a);a.use_fake_user=prior
  for k,x in zip(SWITCH,mode):r[k]=x
  r.update_tag();sc.frame_set(prev[0],subframe=prev[1])
  if b:bpy.data.actions.remove(b)
  raise
if __name__=='__main__':bake()
