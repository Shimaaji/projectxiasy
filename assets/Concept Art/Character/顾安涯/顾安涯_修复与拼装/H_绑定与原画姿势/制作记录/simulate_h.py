"""Predict Blender Preserve Volume including the local hemisphere choice. Final collision tests are always performed on re-opened actual meshes."""
from field_h import *
from intersect_h import inspect,merge,hits
import numba as nb
@nb.njit(cache=True)
def warp(v,I,w,dual,dq=True):
 n=len(v);U=np.empty_like(v)
 for i in range(n):
  r=0.;x=0.;y=0.;z=0.;t=0.;u=0.;a=0.;b=0.
  xx,yy,zz=v[i];ox=0.;oy=0.;oz=0.
  for j in range(I.shape[1]):
   c=w[i,j]
   if c<=0:break
   q=dual[I[i,j]]
   if dq:
    if q[0]*r+q[1]*x+q[2]*y+q[3]*z<0:c=-c
    r+=q[0]*c;x+=q[1]*c;y+=q[2]*c;z+=q[3]*c
    t+=q[4]*c;u+=q[5]*c;a+=q[6]*c;b+=q[7]*c
   else:
    ox+=c*(q[8]*xx+q[9]*yy+q[10]*zz+q[17]);oy+=c*(q[11]*xx+q[12]*yy+q[13]*zz+q[18]);oz+=c*(q[14]*xx+q[15]*yy+q[16]*zz+q[19])
  if dq:
   f=2./(r*r+x*x+y*y+z*z)
   ex=(y*zz-z*yy);ey=z*xx-x*zz;ez=x*yy-y*xx
   ox=xx+f*(r*ex+y*ez-z*ey+r*u-x*t+y*b-z*a)
   oy=yy+f*(r*ey+z*ex-x*ez+r*a-y*t+z*u-x*b)
   oz=zz+f*(r*ez+x*ey-y*ex+r*b-z*t+x*a-y*u)
  U[i,0]=ox;U[i,1]=oy;U[i,2]=oz
 return U
def as_q(M,t):
 rot=Rot.from_matrix(M).as_quat(scalar_first=True)
 d=np.c_[-np.sum(t*rot[:,1:],1),rot[:,0:1]*t+np.cross(t,rot[:,1:])]*.5
 return np.c_[rot,d,M.reshape(-1,9),t]
def quats(p):return as_q(np.stack([p.M[k]for k in p.b.names]),np.stack([p.T[k]for k in p.b.names]))
class Skin:
 def __init__(self,bd,keys=None):
  self.m=bd.m if keys is None else {k:bd.m[k]for k in keys}
  self.v,self.I,self.w,self.s=bd.array(keys)
  self.bd=bd;self.b=bd.b
  self.u=merge(self.m)
 def model(self,V):return {k:dict(self.m[k],v=V[sl])for k,sl in self.s.items()}
 def warp(self,p,v=None,dq=True):
  return warp(self.v if v is None else v,self.I,self.w,quats(p),dq)
 def check(self,p,verbose=True,v=None,dq=True):
  V=self.warp(p,v,dq);c=self.model(V);return c,inspect(c,0,verbose)
 def strain(self,p):
  e=edges(self.u[1])
  def dist(v):return length(v[e[:,1]]-v[e[:,0]])
  return dist(self.warp(p))/np.maximum(dist(self.v),1e-5)
def sample():
 m=read('H');b=Skeleton().core(m);bd=Binder(m,b).load();sk=Skin(bd)
 return m,b,bd,sk
if __name__=='__main__':
 m,b,d,sk=sample()
 p=Pose(b);q=p.set('root',rot(Z,152),np.array([244,29,53])).sets()
 v=sk.warp(q)
 print(np.max(abs(p.at('root',sk.v)-v)))
 print('warm')
 t=time.perf_counter()
 for i in range(10):v=sk.warp(q)
 print('warp delay',(time.perf_counter()-t)*100)
 t=time.perf_counter();sk.check(p);print('scan delay',time.perf_counter()-t)
