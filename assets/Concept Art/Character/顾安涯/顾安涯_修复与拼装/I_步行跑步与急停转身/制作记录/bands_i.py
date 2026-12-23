"""A small horizontal bending stiffness shared by the live Geometry Nodes graph and curve bake."""
import numpy as np
def band_table(keys):
 keys=list(keys);table=[];gain=[]
 for i,name in enumerate(keys):
  zone,side,row=name.split('.')
  j=int(side);k=int(row)
  def at(d):
   if zone=='locks':p=max(0,min(10,j+d))
   elif zone=='pleat':p=(j+d)%18
   else:return i
   return keys.index(f'{zone}.{p:02}.{k:02}')
  table.append([at(d) for d in [-2,-1,1,2]])
  gain.append((.48 if k==1 else 1.) if zone=='locks' else 1.)
 return np.array(table,np.int32),np.array(gain,dtype=float)
def response(P):
 # Per-band relaxation times in units of a 30 Hz step. A zero means follow with no extra delay.
 times=[]
 for name in P:
  zone,_,k=name.split('.')
  h=int(k)
  tau=.0
  if zone=='locks':tau=.36+1.33*np.clip((h-2.)/6.,0,1)**1.38
  if zone=='pleat':tau=.36+.14*h
  if zone=='jacket':tau=.55
  if zone.startswith('cascade'):tau=.49
  times.append(tau)
 return np.asarray(times,dtype=float)
def cohere(P,Y,period=0,rate=30.):
 indices,g=band_table(P)
 A,B,C,D=(Y[:,j,:]for j in indices.T)
 U=(Y*.326+(B+C)*.235+(A+D)*.102)*g[None,:,None]
 # Lowpass world-space deltas. Store the previous filtered position in the point simulation.
 tau=response(P)[:,None]
 alpha=1.-np.exp(-30./(rate*tau))
 prev=np.zeros_like(U[0])
 if period>0:
  for u in U[:period].tolist()*int(np.ceil(2.*rate/period)):
   prev=prev+alpha*(u-prev)
 T=[]
 for y in U:
  prev=prev+alpha*(y-prev)
  T.append(prev)
 out=np.asarray(T)
 if period==len(Y)-1:out[-1]=out[0]
 return out

def history_warm(F,period,rate,solve,P,cyc):
 if cyc or period<=0:return solve(P,F,rate,cyc)
 n=len(F['hips'])
 if n<=period:raise ValueError('预热所需的起步周期比当前动作长。请把动作的预热帧数改为 0。')
 wind={}
 for k,v in F.items():
  u=np.asarray(v)
  drift=u[period,:3,3]-u[0,:3,3];blocks=[]
  for j in range(int(np.ceil(3.5*rate/period)),0,-1):
   q=u[:period].copy();q[:,:3,3]-=drift*j;blocks.append(q)
  wind[k]=np.concatenate(blocks+[u])
 return solve(P,wind,rate,False)[-n:]
