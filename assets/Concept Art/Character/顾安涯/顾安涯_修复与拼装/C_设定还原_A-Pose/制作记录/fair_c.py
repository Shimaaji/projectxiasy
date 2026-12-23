"""Improve angular quality in small inherited transition patches without changing connectivity."""
from fit_c import *
def sines(t):
 u=np.roll(t,-1,axis=1)-t;v=np.roll(t,1,axis=1)-t
 n=np.cross(u,v);nn=unit(n.sum(1))
 sine=np.sum(n*nn[:,None],2)/(np.linalg.norm(u,axis=2)*np.linalg.norm(v,axis=2))
 return sine,nn
def optimize_area(a,limit=.15,want=.142):
 V=a['v'].copy();Q=a['q']
 orig=sines(V[Q])[0];nstart=int(np.sum(orig<want))
 move=0.
 for j in range(3):
  P=a['v'].copy()
  s,nn=sines(P[Q]);sl=np.unique(Q[np.min(s,1)<want])
  if not len(sl):break
  use=np.isin(Q,sl).any(1)
  n=nn[use,None];q=Q[use];idx,inv=np.unique(q,return_inverse=True)
  q=inv.reshape(q.shape);live=np.searchsorted(idx,sl)
  x0=P[idx].copy();ref=V[idx]
  # Normal displacements cost more than tangential redistribution.
  no=unit(norm(P,tris(Q)))[sl]
  t=x0[q];e=np.linalg.norm(np.roll(t,-1,1)-t,axis=2)
  shortest=np.full(len(idx),2.)
  np.minimum.at(shortest,q.ravel(),np.minimum(e,np.roll(e,1,axis=1)).ravel())
  scale=np.clip(shortest[live],.11,1.82)[:,None]
  def loss(X):
   x=x0.copy()
   delta=X.reshape(-1,3)*scale
   x[live]=ref[live]+delta
   p=x[q];u=np.roll(p,-1,1)-p;v=np.roll(p,1,1)-p
   A=np.maximum(np.sum(u*u,axis=2),1.e-15)
   B=np.maximum(np.sum(v*v,axis=2),1.e-15)
   den=1./np.sqrt(A*B)
   proj=np.sum(np.cross(u,v)*n,axis=2)*den
   diff=np.minimum(0.,proj-want)
   d0=(np.cross(v,n)*den[...,None]-u*(proj/A)[...,None])*diff[...,None]
   d1=(np.cross(n,u)*den[...,None]-v*(proj/B)[...,None])*diff[...,None]
   grad=np.roll(d0,1,1)+np.roll(d1,-1,1)-d0-d1
   g=np.zeros_like(x);np.add.at(g,q.ravel(),grad.reshape(-1,3))
   dn=(delta*no).sum(1)
   val=np.sum(diff**2)+.0098*np.sum(X**2)+.13*np.sum(dn*dn)
   g0=scale*(g[live]+.13*dn[:,None]*no)+.0098*X.reshape(-1,3)
   return .5*val,g0.ravel()
  lim=np.minimum(limit/scale,.293).repeat(3)
  fit=minimize(loss,((P[sl]-V[sl])/scale).ravel(),method='L-BFGS-B',bounds=list(zip(-lim,lim)),jac=True,options={'maxiter':115,'ftol':1.e-13,'gtol':1.e-8})
  a['v'][sl]=V[sl]+scale*fit.x.reshape(-1,3)
 end=sines(a['v'][Q])[0];move=np.max(np.linalg.norm(a['v']-V,axis=1))*1000*K
 update(a)
 return {'min_sine_before':round(float(orig.min()),6),'min_sine_after':round(float(end.min()),6),'below_before':nstart,'below_after':int(np.sum(end<want)),'max_mm':round(float(move),5)}
def refine_corner(m):
 for k,lim,w in [(CNAME,.03,.039),(HNAME,.063,.074),('03 手.L',.044,.091),('03 手.R',.044,.091)]:
  print(k,optimize_area(m[k],lim,w),flush=True)
 return m
if __name__=='__main__':
 m=refine_corner(Model().load('align'))
 inspect_all(m)
 m.dump('neat',False)
