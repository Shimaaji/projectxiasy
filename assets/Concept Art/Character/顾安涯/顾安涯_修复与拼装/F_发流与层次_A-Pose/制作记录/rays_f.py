"""Measure neighbouring layers on the actual 3D hair, never in screen-space UV."""
from flow_core import *
from fit_f import backkey,frontkey
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import time
def column(m):
 hair=[k for k,a in m.items() if a['mat']=='hair']
 keys=hair+[k for k in m if k not in hair]
 v,q,ids=m.flatten(keys)
 return keys,len(hair),proj(v)*[1.,1.,-1.],q,ids
def geometric(p,q):
 p0=p[q]
 t=np.cross(np.roll(p0,-1,1)-p0,np.roll(p0,1,1)-p0)
 n=np.zeros_like(p);np.add.at(n,q.ravel(),unit(t).reshape(-1,3))
 return unit(n)
def sample_light(m,ns=288):
 st=time.time()
 keys,T,p,q,ids=column(m)
 f=tris(q).astype('i');mat=ids[f[:,0]]
 sc=EmbreeScene();geo=TriangleMesh(sc,np.ascontiguousarray(p,dtype='f'),f)
 use=np.where(ids<T)[0];P=p[use]
 norm0=geometric(p,q)[use]
 count=len(P);kind=ids[use]
 fields=np.zeros((count,8))
 # Hemisphere rays integrate diffuse occlusion plus separate near-field and four lateral shadows.
 # No horizon weight comes from the UV, column number or the repeating brush texture.
 weights=np.zeros((count,5))
 origin=np.ascontiguousarray(P+.022*norm0,dtype='f')
 lamp=unit(np.array([[.82,-.81,.62],[-.82,-.81,.62],[.83,.66,.52],[-.83,.66,.52]]))
 bent=np.zeros_like(P);trans=np.zeros((count,3))
 for i in range(ns):
  z=2.*(i+.5)/ns-1.;r=sqrt(1.-z*z);ang=i*2.399963229728653
  D=np.array([r*cos(ang),r*sin(ang),z])
  dot=norm0@D
  j=np.flatnonzero(dot>.028)
  ray=sc.run(np.ascontiguousarray(origin[j]),np.array([D],dtype=np.float32),output=1)
  ix=ray['primID'];d=ray['tfar'].astype('d')
  hit=mat[ix];other=(hit!=kind[j])&(hit<T)&(ix!=-1)
  selfhit=(hit==kind[j])&(ix!=-1)
  short=other*np.exp(-d/5.8)
  occlude=(other+.24*selfhit)*np.exp(-d/23.5)
  mask=1.-(other+.31*selfhit)*np.exp(-d/50.)
  u=dot[j]**.86
  weights[j,0]+=u
  fields[j,0]+=u*short
  fields[j,1]+=u*occlude
  fields[j,2]+=u*(1.-mask)
  fields[j,3]+=u*np.exp(-d/11.4)*(hit>=T)*(ix>=0)
  bent[j]+=D[None,:]*(u*mask)[:,None]
  l=(np.maximum(lamp@D,0.)**4.25)[None,:]*(.27+.73*u[:,None])
  fields[j,4:]+=l*((other+.18*selfhit)*np.exp(-d/44.))[:,None]
  weights[j,1:]+=l
  trans[j]+=np.c_[u*(d>95.),u*other*R(d,24.,2.),u*other*R(d,6.,.0)]
 fields[:,:4]/=weights[:,0:1]
 fields[:,4:]/=np.maximum(weights[:,1:],.00001)
 trans/=weights[:,0:1]
 print('ray tests',count,ns,'time',round(time.time()-st,1),'sec',flush=True)
 assert np.isfinite(fields).all()
 np.savez(TMP/'radiance.npz',names=keys[:T],ids=kind,field=fields,N=norm0,Nb=unit(bent),extra=trans,p=P,ns=ns)
def relax(a,g,sigma=.93,span=.76):
 if not a.get('cols'):return lap(g,a['q'],.4,2)
 w=a['cols'];h=a['rows']
 r=g[:-2].reshape(h,w,-1)
 # Cyclic horizontally, never leaking a value from another island.
 z=gaussian_filter1d(gaussian_filter1d(r,span,axis=1,mode='wrap'),sigma,axis=0,mode='nearest')
 return np.vstack([z.reshape(-1,z.shape[-1]),z[[0,-1]].mean(1)])
def hull(m):
 # Smooth support function of horizontal sections. This normal belongs to the overall hair mass.
 keys,T,p,q,ids=column(m)
 rows=np.where(ids<T)[0];P=p[rows];x,d,z=P.T;t=-z
 n=192;az=np.arange(n)*2.*pi/n;U=np.stack([np.sin(az),np.cos(az)],1)
 isback=np.asarray([backkey(k) or k.startswith('25 ') for k in keys])[ids[rows]]
 step=2.
 H=np.full((450,n),-1.e3,dtype='f')
 for i,k in enumerate(keys[:T]):
  a=m[k]
  if not a.get('cols'):continue
  G=proj(rings(a))
  # Interpolate between rings before estimating slice support.
  for r in [0.,.25,.5,.75]:
   pts=(G[:-1]*(1.-r)+G[1:]*r).reshape(-1,3)
   if not backkey(k):pts=pts[pts[:,2]<213.]
   if not len(pts):continue
   u=np.rint(pts[:,2]/step).astype(int)
   pp=pts[:,:2]@U.T
   # Binned maximum with a small gradient-tolerant window.
   for i0 in range(0,len(pts),600):
    for a0 in range(-1,2):
     np.maximum.at(H,u[i0:i0+600]+a0,pp[i0:i0+600])
 # The face and forelock stop belonging to the outer envelope below the ear.
 idx=np.arange(len(H))
 for j in range(n):
  mask=H[:,j]>-500
  H[:,j]=np.interp(idx,idx[mask],H[mask,j])
 Hn=gaussian_filter(H,[2.55,2.1],mode=('nearest','wrap'))
 Hb=gaussian_filter(H,[8.8,4.2],mode=('nearest','wrap'))
 H=Hn*(1.-R(idx[:,None]*step,101.,247.))+Hb*R(idx[:,None]*step,101.,247.)
 derivative=np.clip(np.gradient(H,step,axis=0),-2.4,4.7)
 U3=np.c_[U,np.zeros(n)]
 mass=np.zeros_like(P)
 depth=np.zeros_like(t)
 for i in range(0,len(t),1024):
  ix=np.arange(i,min(len(t),i+1024))
  bi=t[ix]/step;j=np.floor(bi).astype(int)
  g=(bi-j)[:,None];k0=1.-g
  val=(P[ix,:2]@U.T-(H[j]*k0+H[j+1]*g))
  dn=derivative[j]*k0+derivative[j+1]*g
  val/=np.sqrt(1.+dn*dn)
  high=val.max(1)
  soft=3.3+5.6*R(t[ix],185.,618.)
  wt=np.exp((val-high[:,None])/soft[:,None])
  N=wt@U3;N[:,2]=np.sum(dn*wt,1)
  mass[ix]=unit(N);depth[ix]=high
 # Add polar support where a horizontal slice of the crown is ill-conditioned.
 cap=P.copy();cap[:,1]-=13.;cap[:,2]+=165.
 sphere=unit(cap*[1.,.97,.88])
 u=R(t,97.,54.)[:,None]
 mass=unit(mass*(1.-u)+sphere*u)
 depth=np.maximum(depth,-7.*R(t,44.,94.)-100.*R(t,77.,133.))
 return mass,depth
if __name__=='__main__':
 m=Model().load('charted')
 if 'hull' in sys.argv:
  mass,depth=hull(m)
  np.savez(TMP/'hull.npz',normal=mass,depth=depth)
  print('support',np.percentile(depth,[0,10,50,90,100]),flush=True)
 if 'rays' in sys.argv:
  sample_light(m,int(sys.argv[-1]))
