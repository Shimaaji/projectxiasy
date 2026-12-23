"""Pleat cross sections in mm. Each line runs over a visible leaf, the underfold and the next leading turn.
Build rest-space direction fields once. Project them on the *current* crease span, after the armature.
"""
import numpy as np
from pathlib import Path
import sys,os,time,json
ROOT=Path(os.environ.get('GUA_WORK',Path(__file__).parent.parent))/'scan'
def length(v):return np.linalg.norm(v,axis=-1)
def norm(v):return length(v)[...,None]
def unit(v):return v/np.maximum(norm(v),1.e-9)
def dot(a,b):return np.sum(a*b,-1,keepdims=True)
def lerp(a,b,w):return a+(b-a)*w
def clip(t):return np.clip(t,0.,1.)
def ease(x,a=0.,b=1.):
 t=clip((x-a)/(b-a))
 return t*t*(3.-2.*t)
def bundle(v):return np.asarray(v,float).reshape(-1,48,18,21,3)
def chords(v):
 start=v[:,:,:,0:1];end=np.roll(start,-1,axis=2)
 return start,end
def shape(v):
 a,b=chords(v)
 return np.concatenate((v,b),axis=3)
def basis(A,B,U):
 T=unit(B-A)
 N=unit(np.cross(T,U))
 Z=np.cross(N,T)
 return np.stack((T,N,Z),axis=-1)
def pos(X,M):return (M@X[...,None])[...,0]
def coord(X,M):return (X[...,None,:]@M)[...,0,:]
def geom(data):
 V=bundle(data)
 o,e=chords(V)
 S=shape(V)
 H=length(np.diff(S,axis=3));vertical=length(np.diff(V,axis=1))
 a=V[:,:,:,10]
 b=e[...,0,:]
 chord=length(b-o[...,0,:])
 gap=length(b-a)
 d=length(np.cross(unit(b-a),V[:,:,:,17]-a))
 return dict(h=H,v=vertical,exterior=H[...,:10].sum(-1),length=H.sum(-1),gap=gap,depth=d,span=chord)
def shells(X):return X.reshape(-1,48,378,3)
def metric(original,current,report=True):
 a,b=geom(original),geom(current)
 out={}
 for k in ['h','v','exterior','length']:
  u=b[k]/np.maximum(a[k],1.e-6)
  out[k]=np.percentile(u,[.05,2,50,98,99.95,100.])
 r=b['h']/a['h']
 out['outer']=np.percentile(r[:,12:39,:,:10],[.05,2,50,98,99.95,100.])
 if report:print('ratios',[(k,np.round(v,3).tolist())for k,v in out.items()],flush=True)
 return out
def vertical_ids():
 # Use the same external wall vector for the turned-up seam and its outside partner.
 lo=np.clip(np.arange(48)-7,11,38)
 hi=np.minimum(47,lo+14)
 return lo,hi
def frame(v):
 a,b=chords(v)
 lo,hi=vertical_ids()
 U=((a+b)[:,hi]-(a+b)[:,lo])
 return a,b,basis(a,b,U)
def constrained(tangent,w,t,soft=.007):
 # Minimize the sum of squared changes in unit tangent under the prescribed end separation.
 # A strictly convex compliance term avoids singular updates near a completely flat pleat.
 eye=np.eye(3)
 l=np.zeros_like(t)
 eye=eye.reshape((1,)*(l.ndim-1)+(3,3))
 for it in range(17):
  v=tangent+l
  d=norm(v)
  g=v/d
  X=(w*g).sum(-2,keepdims=True)+soft*l-t
  if abs(X).max()<1.e-10:break
  H=np.sum((w/d)[...,None]*(eye-g[...,None]*g[...,None,:]),axis=-3,keepdims=True)
  q=np.linalg.solve(H+soft*eye,X[...,None])[...,0]
  l-=q/np.maximum(1.,norm(q)/.66)
 p=w*(unit(tangent+l)+soft*l)
 P=np.concatenate((p[...,0:1,:]*0,np.cumsum(p,axis=-2)),axis=-2)
 R=np.cumsum(w,axis=-2)-w
 return P[...,:-1,:]+R*(t-P[...,-1:,:])
def hem_reference(X):
 V=shells(X)[0]
 strips=V[:11]
 edge=V[12:19]-V[11:18]
 offset=strips[:,None]-V[None,11:18]
 t=clip(dot(edge,offset)/dot(edge,edge))
 dist=length(offset-t*edge)
 ids=np.argmin(dist,axis=1)
 j=np.arange(378)[None]
 u=t[np.arange(11)[:,None],ids,j]
 return (ids+11)*378+j,u
def hem_coords(V,ref):
 X=V.reshape(len(V),-1,3);k,t=ref
 p=X[:,k];q=X[:,k+378]
 a=k//378*378;col=k%378
 b=lerp(p,q,t)
 def move(offset):
  n=a+(col+offset)%378
  return lerp(X[:,n],X[:,n+378],t)
 M=basis(move(-1),move(1),q-p)
 return b,M
def hem_apply(self,U):
 V=shells(U);P,M=hem_coords(V,self.ref)
 V[:,:11]=P+pos(self.rel,M)
 return V.reshape(U.shape)
def hem_init(self):
 V=shells(self.rest)
 self.ref=hem_reference(V)
 P,M=hem_coords(V,self.ref)
 self.rel=coord(V[:,:11]-P,M)
def small_edges(T):
 # Clamp two tight returns on the inside of the stitched hem. Longer faces receive more of the correction.
 V=shells(T.rest)[0]
 k=np.arange(11*378,dtype=np.int32).reshape(11,378)
 U=k%21
 step=np.where((U==0)|(U==10),1,np.where((U==1)|(U==11),-1,0))
 T.pair=k+step
 T.pair0=norm(V[:11]-V.reshape(-1,3)[T.pair])
 T.part=np.where(U==0,.6,np.where(U==1,.4,np.where(U==10,.4,.6)))[...,None]
def limit(T,corrected):
 X=shells(corrected)
 P=X[:,:11]
 d=P-X.reshape(len(X),-1,3)[:,T.pair]
 P+=d*T.part*(np.minimum(1.,T.pair0*1.025/np.maximum(norm(d),1e-9))-1.)
 return X.reshape(corrected.shape)
class Table:
 def __init__(self,V0,knots=(0.,.2,.4,.6,.8,1.),soft=.007):
  V0=bundle(V0)
  self.rest=V0
  hem_init(self);small_edges(self)
  o,e,M=frame(V0)
  U=coord(shape(V0)-o,M)
  d=norm(e-o)
  h=np.diff(U,axis=-2);l=norm(h)
  q=l.sum(axis=-2,keepdims=True)
  w=l/q
  arc=np.cumsum(w,axis=-2)-w
  # Additional take-up at the tip of shallow folds is limited by the actual material length.
  spare=q-d+.028*d
  self.knots=np.asarray(knots)
  self.arc=arc;self.d=d;self.spare=spare
  self.keys=[]
  self.U=U[...,:-1,:]
  for z in self.knots:
   target=(d+z*spare)*np.array([1.,0.,0.])
   g=constrained(h/l,w,target/q,soft)*q
   self.keys.append(g-target*arc)
  self.keys=np.concatenate(self.keys,axis=0)
 def open(self,v,gain=1.):
  V=bundle(v);o,e,M=frame(V)
  D=norm(e-o)
  z=clip((D-self.d)/self.spare)
  # Interpolating the deviation from a straightened crease keeps both endpoints attached.
  x=self.keys[0:1].copy()
  for i,(a,b)in enumerate(zip(self.knots,self.knots[1:])):
   x=x+(self.keys[i+1:i+2]-self.keys[i:i+1])*clip((z-a)/(b-a))
  X=x+D*self.arc*np.array([1.,0.,0.])
  W=ease(D/self.d,.994,1.09)
  result=lerp(V,o+pos(X,M),W)
  return lerp(v,limit(self,hem_apply(self,result.reshape(v.shape))),gain)
def load0():
 return np.load(ROOT/'mesh_j.npz')['skirt'].astype(float)
def clip_data(k):
 return np.load(ROOT/('base_'+k+'.npz'))
if __name__=='__main__':
 v=load0();T=Table(v);print('identity',np.max(abs(T.open(v)-v)))
 for kind in sys.argv[1:]or['run']:
  a=clip_data(kind)['skirt'].astype(float)
  metric(v,a);b=T.open(a);metric(v,b)
  A,B,C=map(geom,[v,a,b])
  for k in ('span','gap','exterior','length','depth'):print(k,*(round(float(x[k][j,12,14]),2)for j,x in [(0,A),(6,B),(6,C)]))
  print('disp',np.percentile(length(b-a),[50,95,100.]))
