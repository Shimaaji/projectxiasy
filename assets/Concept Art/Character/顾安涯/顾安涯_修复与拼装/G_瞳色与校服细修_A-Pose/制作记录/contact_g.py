"""Ambient and soft directional shading, evaluated only on the edited pieces."""
from shadefields_g import *
def shade_local(m,regions,nray=384,skip=()):
 keys=[k for k in m if k not in skip]
 v,q,ids=m.flatten(keys)
 f=tris(q)
 sc=EmbreeScene();geo=TriangleMesh(sc,np.ascontiguousarray(v,dtype='f'),np.ascontiguousarray(f,dtype='i'))
 use=np.zeros(len(v))
 for name,weight in regions.items():use[ids==keys.index(name)]=weight
 pick=np.flatnonzero(use>0.)
 N=faces_normal(v,q)[pick];orig=np.ascontiguousarray(v[pick]+.011*N,dtype='f')
 accum=np.zeros((len(pick),3))
 def ray(index,L):
  result=sc.run(np.ascontiguousarray(orig[index]),np.asarray([L],dtype='f'),output=1)
  return np.where(result['primID']>=0,result['tfar'].astype(float),np.inf)
 for j in range(nray):
  z=2.*(j+.5)/nray-1.;d=sqrt(1.-z*z);a=j*2.39996323
  L=np.array([d*sin(a),-d*cos(a),z]);w=N@L-.04
  j0=np.nonzero(w>0)[0];D=ray(j0,L)
  accum[j0,0]+=w[j0]*(.35+.65/(1.+(D/51.)**1.65))*np.isfinite(D)
  accum[j0,1]+=w[j0]
 for j in range(29):
  d=sqrt((j+.5)/29.);a=j*2.39996323
  az=(52.+d*sin(a)*5.)*pi/180.;el=(36.+d*cos(a)*3.6)*pi/180.
  L=np.array([sin(az)*cos(el),-cos(az)*cos(el),sin(el)])
  D=ray(np.arange(len(orig)),L)
  accum[:,2]+=np.isfinite(D)/29.
 field=np.zeros((len(v),2))
 field[pick]=np.stack([accum[:,0]/np.maximum(accum[:,1],.0001),accum[:,2]],1)
 for name,weight in regions.items():
  a=m[name];t=np.broadcast_to(weight,(len(a['v']),))
  u=field[ids==keys.index(name)]
  old=np.stack([a['attrs'][s] for s in ['接触遮蔽','窗边投影']],1)
  u[t==0.]=old[t==0.]
  new=blend(old,lap(u,a['q'],.42,1),t)
  for j,k in enumerate(['接触遮蔽','窗边投影']):a['attrs'][k]=new[:,j]
