"""Flow chart and conformal base atlas. Kept separate deliberately."""
from flow_core import *
from pack_gu import pack,scalp,decorate,seam,orient,groups,strict
from scipy.optimize import minimize
from scipy.sparse import coo_matrix
import time
ATLAS='C_发色'
def haironly(m):
 return Model({k:a for k,a in m.items() if a['mat']=='hair'})
def winding(a):
 return 1 if a['q'][0,0] else -1
def visweights(m,verbose=True):
 v,q,ids=m.flatten();f=tris(q)
 samples=[(j,0)for j in range(0,360,15)]+[(j,32)for j in range(0,360,45)]+[(0,68),(90,65),(180,68),(270,65)]
 weight=np.zeros(len(v))
 for az,el in samples:
  w,h=604,916
  p=project(v,w,h,az,el,inv(np.array([0,43,440])),882./KX)
  ix,z,b=zrender(p,f,w,h);use=ix>=0
  key=1.6 if az in [0,90,180,270]and el==0 else .6 if el else 1.
  weight+=key*np.bincount(f[ix[use]].ravel(),weights=b[use].ravel(),minlength=len(v))
 info={}
 for i,(k,a) in enumerate(m.items()):
  if not a.get('cols'):continue
  w,h=a['cols'],a['rows']
  raw=weight[ids==i][:-2].reshape(h,w)
  # Prefer a column occluded across the length, including the crown and face.
  score=gaussian_filter1d(raw.sum(0),.72,mode='wrap')
  ix=int(np.argmin(score))
  r=score/np.maximum(1.,score.sum())
  info[k]=dict(index=ix,was=0,columns=w,before=round(r[0],7),after=round(r[ix],7),raw=np.round(score,3).tolist())
  if verbose:print(k,ix,'/',w,'%.4f %.4f'%(r[0],r[ix]))
 return dict(views=samples,scores=info)
def new_index(a,j):
 w,h=a['cols'],a['rows']
 f=winding(a)
 x=(np.arange(w+1)*f+j)%w
 q=a['q'][:(h-1)*w]
 col=((q%w-j)*f)%w
 col[(col==0)&(col.max(1)>1)[:,None]]=w
 row=q//w
 return x,row*(w+1)+col
def grid(a,j):
 g=rings(a);h,w=g.shape[:2];order,q=new_index(a,j)
 G=g[:,order,:];c=g.mean(1);s=arc(c)
 # Use surface arclength for the sides, centroid arclength for the flow strip.
 u=length(np.diff(G,axis=1))
 weights=np.gradient(s)
 du=np.average(u,axis=0,weights=weights)
 U=np.r_[0.,np.cumsum(du)/du.sum()]
 flow=np.stack(np.broadcast_arrays(U[None,:],(1.-s/s[-1])[:,None]),-1)
 ds=length(np.diff(G,axis=0)).mean(1)
 t=np.r_[0.,np.cumsum(ds)]
 # Lower bound on width protects texture support on the very last ring.
 S=np.c_[np.zeros(h),u.cumsum(1)]
 P=S[:,-1]
 shape=.957*P+.043*P.mean()
 xu=(S/np.maximum(P[:,None],1.e-9)-.5)*shape[:,None]
 Y=t[-1]-t
 a0=np.stack(np.broadcast_arrays(xu,Y[:,None]),-1)
 pos=G.reshape(-1,3)
 return pos,q,flow.reshape(-1,2),a0.reshape(-1,2),s
def jacobian(q3,u):
 d3=np.roll(q3,-1,1)-q3;d2=np.roll(u,-1,1)-u
 e1=d3;e2=-np.roll(d3,1,1)
 u1=d2;u2=-np.roll(d2,1,1)
 cross=length(np.cross(e1,e2));dot=(e1*e2).sum(-1)
 s1=length(e1);s2=length(e2)
 det=(u1[:,:,0]*u2[:,:,1]-u1[:,:,1]*u2[:,:,0])/cross
 tr=(s2*s2*(u1*u1).sum(-1)+s1*s1*(u2*u2).sum(-1)-2*dot*(u1*u2).sum(-1))/(cross**2)
 a=(.5*tr+np.sqrt(np.maximum(0.,(.5*tr)**2-det**2)))/np.maximum(abs(det),1.e-12)
 return a,det,cross
def qstats(m):
 body=[];flow=[];caps=[];ref=[];angle=[];neg=[];acc=[]
 for k in paths(m):
  a=m[k]
  w,h=a['cols'],a['rows'];nf=(h-1)*w
  q=a['q'][:nf];p=a['v'][q]
  u=a['uv'][:nf];uv=a['uvs']['矩形'][:nf]
  x,d,s=jacobian(p,u*4096.)
  pu,pd,_=jacobian(p,uv*np.array([length(np.roll(rings(a),1,1)-rings(a)).sum(1).mean(),arc(rings(a).mean(1))[-1]]))
  body.append(np.c_[x.ravel(),d.ravel(),s.ravel()])
  flow.append(np.c_[pu.ravel(),abs(pd).ravel(),s.ravel()])
  if (pd<0.).any():neg.append(k)
  dirs=unit(np.gradient(rings(a),axis=0))
  dot=(dirs*a['tan'][:-2].reshape(h,w,3)).sum(-1)
  angle.extend(np.degrees(np.arccos(np.clip(dot,-1.,1.))).ravel())
  v=1.-arc(rings(a).mean(1));vv=1.-(1.-v)/(1.-v[-1])
  acc.append(np.max(np.abs(uv[:,:,1]-vv[q//w])))
 def stat(W):
  r,d,area=np.vstack(W).T
  order=np.argsort(r);cut=area[order].cumsum()/area.sum()
  return {'stretch_q50_q90_q95_q99':np.percentile(r,[50,90,95,99]).round(5).tolist(),'surface_weighted':np.interp([.5,.9,.95,.99],cut,r[order]).round(5).tolist(),
      'area_density_ratio_95_5':round(float(np.percentile(d,95)/np.percentile(d,5)),5),'nonpositive':int((d<=0.).sum())}
 return dict(primary=stat(body),strip=stat(flow),negative_strip=neg,strip_max_arclength_error=float(max(acc)),rail_vs_tangent_q50_q95=np.round(np.percentile(angle,[50,95]),3).tolist())
def capchart(a,tip):
 v=a['v'];q=a['q'];h,w=a['rows'],a['cols']
 base=(h-1)*w
 ids=np.arange(base+tip*w//2,base+(tip+1)*w//2)
 x=q[ids]
 ang=np.arange(w)*2.*pi/w
 pos=np.zeros((len(v),2));pos[(h-1)*w*tip:(h-1)*w*tip+w]=np.stack([np.cos(ang),np.sin(ang)],1)
 circ=orient(pos[x]);assert corners(circ).min()>0
 return ids,circ*max(1.1,np.sqrt(area3(v[x]).sum()/pi)),circ*[.19,.003]+[.5,(.996 if tip==0 else .004)]
@njit(cache=True)
def inverse_l(L,Z,trans):
 # Banded triangular substitutions as a metric preconditioner.
 n=len(Z)
 out=Z.copy()
 if trans:
  for i in range(n-1,-1,-1):
   for j in range(1,min(L.shape[0],n-i)):
    out[i,0]-=L[j,i]*out[i+j,0]
    out[i,1]-=L[j,i]*out[i+j,1]
   out[i,0]/=L[0,i];out[i,1]/=L[0,i]
 else:
  for i in range(n):
   for j in range(1,min(L.shape[0],i+1)):
    out[i,0]-=L[j,i-j]*out[i-j,0]
    out[i,1]-=L[j,i-j]*out[i-j,1]
   out[i,0]/=L[0,i];out[i,1]/=L[0,i]
 return out
@njit(cache=True)
def metric_energy(p,ix,co,wt):
 # Each corner, including both diagonal choices, must be orientation-preserving.
 e=0.;g=np.zeros_like(p)
 for i in range(len(ix)):
  a,b,c=ix[i]
  ux=p[b,0]-p[a,0];uy=p[b,1]-p[a,1]
  vx=p[c,0]-p[a,0];vy=p[c,1]-p[a,1]
  A,B,C,D=co[i]
  r=A*(ux*ux+uy*uy)+B*(vx*vx+vy*vy)-2.*C*(ux*vx+uy*vy)
  det=(ux*vy-uy*vx)*D
  x=max(det,.06)
  x2=1./(x*x)
  factor=1.+x2
  if det<x:factor+=-2.*(det-x)*x2/x+2000.*(det-x)**2
  e+=wt[i]*(.5*r*factor-2.)
  scale=r*D*(x2/x-2000.*(det-x))
  gx=wt[i]*((A*ux-C*vx)*factor-scale*vy)
  gy=wt[i]*((A*uy-C*vy)*factor+scale*vx)
  hx=wt[i]*((B*vx-C*ux)*factor+scale*uy)
  hy=wt[i]*((B*vy-C*uy)*factor-scale*ux)
  g[b,0]+=gx;g[b,1]+=gy;g[c,0]+=hx;g[c,1]+=hy
  g[a,0]-=gx+hx;g[a,1]-=gy+hy
 return e,g
def minimize_uv(p,q,xy,scale=1.):
 ix=np.stack([q,np.roll(q,-1,1),np.roll(q,1,1)],2).reshape(-1,3)
 a,b,c=ix.T;v=p[b]-p[a];u=p[c]-p[a]
 cross=np.maximum(1.e-10,length(np.cross(v,u)))
 A,B,C,D=co=np.ascontiguousarray(np.stack([(u*u).sum(1),(v*v).sum(1),(u*v).sum(1),cross])/cross**2)
 wt=.25*(cross+.025*np.median(cross));wt=np.minimum(wt,np.percentile(wt,99.)*1.55)
 # The Dirichlet Hessian is banded when vertices follow the rows.
 n=len(xy)
 k=np.max(ix,1)-np.min(ix,1)
 L=np.zeros((k.max()+1,n))
 for x,y,z in [(a,a,A+B-2*C),(b,b,A),(c,c,B),(b,a,C-A),(c,a,C-B),(b,c,-C)]:
  np.add.at(L,(abs(x-y),np.minimum(x,y)),wt*z*2)
 # Tether transverse grain and islands gently to the initial seam.
 r=np.maximum(.001,scale/np.maximum(3.,np.ptp(xy[:,0])*.22)**2)
 pin=r*np.bincount(ix.ravel(),weights=wt.repeat(3),minlength=n)/3.
 L[0]+=pin
 factor=np.ascontiguousarray(linalg.cholesky_banded(L,lower=True))
 ix=np.ascontiguousarray(ix);values=np.ascontiguousarray(co.T)
 def fun(z):
  y=inverse_l(factor,z.reshape(-1,2),True)
  cost,g=metric_energy(xy+y,ix,values,wt)
  cost+=.5*np.sum(pin[:,None]*y*y)
  g+=pin[:,None]*y
  return cost,inverse_l(factor,g,False).ravel()
 res=minimize(fun,np.zeros(n*2),jac=True,method='L-BFGS-B',options={'maxiter':72,'gtol':1.e-6,'ftol':1.e-9,'maxls':25})
 uv=xy+inverse_l(factor,res.x.reshape(-1,2),True)
 assert corners(uv[q]).min()>0.
 return uv
def arrange(m,choices,write=True):
 m0=haironly(m);old=load()
 for k in paths(m):
  a=m[k];j=choices[k]['index']
  p,q,flow,initial,s=grid(a,j)
  uv=minimize_uv(p,q,initial)
  a['charts']=[(np.arange(len(q)),uv[q])]
  a['flowUV'][:len(q)]=flow[q]
  g=rings(a);h,w=g.shape[:2]
  a['length']=float(s[-1])
  a['flowfield'][:h*w]=flow.reshape(h,w+1,2)[:,((np.arange(w)-j)*winding(a))%w].reshape(-1,2)
  a['flowfield'][-2:]=[[.5,1.],[.5,0.]]
  # Evaluate tangents per longitudinal edge rather than repeating the axis on every vertex.
  c=g.mean(1)
  tan=tang(g,s);ax=tang(c,s)
  tan=unit(tan+.043*ax[:,None])
  a['tan']=np.vstack([tan.reshape(-1,3),ax[[0,-1]]])
  for tip in (0,1):
   ix,cap,st=capchart(a,tip)
   a['charts'].append((ix,cap))
   a['flowUV'][ix]=st
  if a['kind'] in ('bang','sidelock','temple','accent'):a['charts'][0][1][:]*=1.29
  if a['kind'] in ('wisp','sidefine'):a['charts'][0][1][:]*=1.055
  a['seamIndex']=j
  assert corners(a['flowUV']).min()>0,k
 for k,a in m0.items():
  if a['kind']=='inner':
   a['charts']=scalp(a)
   for ix,uv in a['charts']:uv*=.35
 stats=pack(m0,ATLAS)
 for a in m0.values():decorate(a)
 stats.update(E=qstats(old),F=qstats(m),notes='Base body Jacobian anisotropy = ratio of largest and smallest singular values at all four quad corners. Omits caps and scalp. Flow assessed after converting the shared unit tile to mean perimeter x length. Flow overlap between different locks is intentional.')
 print(stats['F'])
 if write:writej(D/'03_发流与UV.json',stats)
 return m
if __name__=='__main__':
 current=Model().load(sys.argv[1])
 a=readj(D/'02_接缝可见度.json')['scores']
 arrange(current,a)
 current.dump('charted',False)
