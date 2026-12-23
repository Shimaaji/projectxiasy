"""Extra time samples inside the foot keys, without using the solved foot targets to position the character."""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assemble_i import *
def scan(k,rate,tag,lo,hi,saved):
 r=ob[RIG] if saved else activate(k)
 objs=[[o for o in s.objects if o.name.startswith('12 ') and o.name.endswith('.'+x)] for x in ['L','R']]
 assert [len(a) for a in objs]==[2,2]
 vs=[[np.empty((len(o.data.vertices),3),'f')for o in grp]for grp in objs]
 t0=time.perf_counter()
 rows=[];prev=None
 for t in np.arange(lo*rate,hi*rate+1)/float(rate):
  frame(float(t));dg=bpy.context.evaluated_depsgraph_get()
  U=[]
  for grp,V in zip(objs,vs):
   for o,v in zip(grp,V):
    a=o.evaluated_get(dg);a.data.vertices.foreach_get('co',v.ravel())
    if not a.matrix_world.is_identity:v[:]=v@np.asarray(a.matrix_world)[:3,:3].T+np.asarray(a.matrix_world)[:3,3]
   U.append(np.vstack(V).astype(float)*1000.)
  if prev is None:prev=U
  entry=[]
  for v,w in zip(U,prev):
   i=np.argmin(v[:,2]+w[:,2])
   entry.append([v[:,2].min(),length(v[i,:2]-w[i,:2]),v[i,0],v[i,1]])
  prev=U;rows.append(entry)
 m=np.array(rows)
 np.savez_compressed(stage()/f'{tag}_{k}_sole.npz',floor=m,rate=rate,lo=lo,hi=hi)
 print(k,lo,hi,'samples',len(m),'floor',m[...,0].min(0).round(4),'elapsed',round(time.perf_counter()-t0,2),flush=True)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 for q in args[2:]:
  k,*params=q.split(':')
  scan(k,int(args[1]),args[0],int(params[0])if params else 1,int(params[1])if len(params)>1 else NFR[k],len(args)==3 and os.getenv('RESTORED')=='1')
