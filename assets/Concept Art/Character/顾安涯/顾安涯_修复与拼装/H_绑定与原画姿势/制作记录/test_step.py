"""Cross-check the live simulation with the embedded bake method, using true evaluated Blender bone matrices."""
import sys,bpy,os,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_h import *
from inertia_h import *
def dummy(r):
 for f in range(1,57):
  a=math.sin(math.pi*(f-2)/27.)**2 if 2<=f<=29 else 0.
  w=math.sin(math.pi*2*(f-2)/27.) if 2<=f<=29 else 0.
  for k,m in [('root',Vector([-.086*a,.008*w*a,-.015*a])),('head',Quaternion((1,0,0),.22*a)),('upper_chest',Quaternion((0,1,0),.095*w*a)),('hips',Quaternion((0,1,0),-.093*w*a))]:
   p=r.pose.bones[k];key='location' if k=='root' else 'rotation_quaternion'
   setattr(p,key,m);p.keyframe_insert(key,frame=f,group=k)
 s.frame_start=1;s.frame_end=56
 return r.animation_data.action
def base_delta(r,z):
 # Compare the world offset with each support's posed head, subtracting its editable manual translation.
 data=[]
 for k,p in z.items():
  b=r.pose.bones[k];pa=b.parent
  ws=pa.matrix@pa.bone.matrix_local.inverted()@b.bone.matrix_local@b.matrix_basis
  data.append(r.matrix_world.to_3x3()@(b.matrix.translation-ws.translation))
 return np.array(data)
def cross(r,first,last,debug=True):
 o=ob[REF];P=configuration(s)
 raw=[];v=[];m=[];ng=[]
 F={k:[] for k in SENSORS+['rig']}
 t0=time.perf_counter()
 for f in range(first,last+1):
  frame(f)
  dg=bpy.context.evaluated_depsgraph_get()
  u=o.evaluated_get(dg).data
  a=np.empty((len(P),3),'f')
  u.vertices.foreach_get('co',a.ravel());raw.append(a)
  def field(k):
   vals=np.zeros_like(a);u.attributes[k].data.foreach_get('vector',vals.ravel());return vals
  v.append(field('lag'))
  ng.append(field('previous') if 'previous'in u.attributes else a*0.)
  m.append(base_delta(r,P))
  for k in F:F[k].append(np.array((r if k=='rig' else ob['REF · '+k]).matrix_world))
  if debug and (f<7 or f%15==0):print('f',f,'max mm',round(float(length(a).max()*1000),4),'active',u.attributes['active'].data[0].value,'offset',np.round(m[-1][23]*1000,3),flush=True)
 F={k:np.stack(q) for k,q in F.items()}
 y,u,force,pos=solve(P,F,s.render.fps/s.render.fps_base,False,True)
 def err(q):return np.round(length(q).max()*1000,6)
 print('solve seconds',round(time.perf_counter()-t0,3),'signal',err(y),'sensor Δ',err(pos-ng),'internal Δ',err(u-v),'output Δ',err(y-raw),'result Δ',err(y-m),'matrix Δ',err(np.asarray(raw)-m),flush=True)
 byarea={q:np.array([k.startswith(q) for k in P])for q in AREAS}
 print('max Δ mm per zone',[(k,err(y[:,j]),err((y-m)[:,j]))for k,j in byarea.items()])
 return np.array(m),y,P
def compare_bake(r,F,Y,P):
 a=bake()
 M=[]
 for i in range(len(F)):
  frame(1+i);M.append(base_delta(r,P))
 M=np.array(M)
 print('bake Δ',np.max(length(F-M))*1000,'predict',np.max(length(Y-M))*1000,'ampl',np.max(length(M))*1000,flush=True)
if __name__=='__main__':
 r=ob[RIG];a=dummy(r)
 M,Y,P=cross(r,1,56)
 compare_bake(r,M,Y,P)
