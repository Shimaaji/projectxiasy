from drape_g import *
from transfer_g import encode
import igl,trimesh
from scipy.spatial.transform import Rotation
def flat(p):
 x,y,z=p.T;X=abs(x)
 u=(X-240.)*.48-(z-651.)*.877
 h=(X-240.)*.877+(z-651.)*.48
 s=np.arctan2(y-14.,h+2.)*25.
 return np.c_[u,s],np.hypot(y-14.,h+2.)
def norm1(v):
 return v/np.linalg.norm(v)
def frame(d,n):
 d=norm1(d-(d@n)*n)
 return np.stack([d,np.cross(n,d),n],1)
def surf(a,side):
 v=a['v'];q=a['q'];p=a['org']['paintRest']
 xy,r=flat(p)
 local=(p[:,0]*side>150.)&(xy[:,0]>-65.)&(xy[:,0]<10.)&(xy[:,1]>-24.)&(xy[:,1]<58.)&(r>21.6)
 q=q[local[q].all(1)]
 f=tris(q)
 A,B,C=xy[f].transpose(1,0,2)
 inv=np.linalg.inv(np.stack([B-A,C-A],axis=2))
 def sample(u,s):
  b,c=np.einsum('ijk,ik->ij',inv,[u,s]-A).T
  hits=np.nonzero(np.minimum(np.minimum(b,c),1-b-c)>=-1e-6)[0]
  if not len(hits):raise RuntimeError((u,s,float(np.max(np.minimum(np.minimum(b,c),1-b-c)))))
  i=hits[np.argmax(r[f[hits]].mean(1))];w=[1.-b[i]-c[i],b[i],c[i]]
  return np.dot(w,v[f[i]]),norm1(np.dot(w,a['attrs']['柔化法线'][f[i]]))
 return sample,q
from cuff_pattern import CUFF_CENTER,CUFF_TURN
from contact_g import shade_local
def relocate(m):
 a=m[COAT];v=a['v']
 buttons=[]
 def nearby_gap(position,n,f):
  _,index,x=igl.point_mesh_squared_distance(np.ascontiguousarray(position),v,f)
  return ((position-x)@n).min()
 for sign,k in [(1,'L'),(-1,'R')]:
  xy,q=surf(a,sign);F=[tris(q),tris(np.roll(q,1,1))]
  for j,(u,t) in enumerate(CUFF_CENTER,1):
   name=f'09 袖扣 {j}.'+k;buttons.append(name)
   b=m[name];V=b['v']
   p,n0=xy(u,t)
   Z=t+CUFF_TURN
   x,n=xy(u,Z)
   z=n0=norm1(V[-1]-V[-2])
   def axes(y,n):
    return frame(xy(u+3.,y)[0]-xy(u-3.,y)[0],n)
   Q=axes(Z,n)@axes(t,n0).T
   assert np.linalg.det(Q)>.999999
   moved=(V-V[-2])@Q.T+x+.45*n
   f=tris(b['q'])
   samples=np.concatenate([moved,moved[f].mean(1),moved[b['q']].mean(1)])
   gap=0.
   for _ in range(3):
    gap+=.099-min(nearby_gap(samples+gap*n,n,t2) for t2 in F)
   b['v']=moved+gap*n
   b['attrs']['柔化法线']=b['attrs']['柔化法线']@Q.T
   print(name, 'position mm', ((x+gap*n)*K*1000).round(3),'normal',n.round(3),'min. clearance mm',round(min(nearby_gap(samples+gap*n,n,t2) for t2 in F)*K*1000.,3))
 p=a['org']['paintRest'];xy,r=flat(p)
 w=R(abs(p[:,0]),154.,192.)*R(xy[:,0],-65.,-44.)*R(xy[:,0],6.,2.)*R(r,19.,22.)
 shade_local(m,{COAT:w,**{k:1. for k in buttons}},nray=512)
 return buttons
if __name__=='__main__':
 m=Model().load('palm')
 keys=relocate(m)
 testboth(m)
 m.dump('wrist',False)
 encode(m,keys,'buttons')
 encode(m,[COAT],'suit')