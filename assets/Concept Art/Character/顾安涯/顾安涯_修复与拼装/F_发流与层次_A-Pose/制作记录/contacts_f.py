"""Coupled section fairing subject to closest-surface clearance constraints."""
from fit_f import *
import time,osqp
from scipy.sparse import csr_matrix,csc_matrix,block_diag,diags,vstack,hstack,kron,eye
def relevant(m):
 return paths(m)+[k for k,a in m.items() if not a.get('cols') and (proj(a['v'])[:,2].min()<840.)]
def full(m):
 keys=relevant(m);T=len(paths(m));v,q,ids=m.flatten(keys)
 p=proj(v)
 return keys,T,p,q,ids
def vertex_pairs(m,suffix='main',both=True):
 keys,T,p,q,ids=full(m);st=time.time()
 sets=[]
 # Use one surface per target and both choices of quad diagonal.
 for i,k in enumerate(keys):
  vi=np.where(ids==i)[0];a=p[vi]
  lo,hi=a.min(0),a.max(0)
  cand=(ids!=i)&(ids<T if i>=T else True)
  rad=20. if hi[2]>300 else 6.5
  top=np.where(p[:,2]<148.,5.,np.where(p[:,2]<235.,10.,rad))
  select=np.where(cand&np.all((p>=lo-top[:,None])&(p<=hi+top[:,None]),1))[0]
  if not len(select):continue
  x=p[select];f=m[k]['q'].astype('int64')
  for z in ([0,1] if both else [0]):
   tri=tris(np.roll(f,z,axis=1))
   d,j,hit=igl.point_mesh_squared_distance(x,a,tri)
   keep=d<top[select]**2
   if not keep.any():continue
   ind=select[keep]
   n=p[ind]-hit[keep];d=length(n);n=unit(n)
   vv=vi[tri[j[keep]]]
   wt=igl.barycentric_coordinates(hit[keep],*[p[v0] for v0 in vv.T])
   sets.append((np.column_stack([ind,vv]),np.column_stack([np.ones(len(ind)),-wt]),n,d))
 indices,weights,n,d=[np.concatenate(v) for v in zip(*sets)]
 assert np.all(np.isfinite(weights))
 # No self constraint on a single lock. Verified separately after solve.
 print('nearest contacts',len(d),'distance percentiles',np.percentile(d,[0,1,5,25,50,100]).round(4),'time',time.time()-st,flush=True)
 np.savez(TMP/('contacts_'+suffix+'.npz'),keys=keys,indices=indices,weights=weights,n=n,d=d)
def read_contacts(keys,suffix):
 z=np.load(TMP/('contacts_'+suffix+'.npz'))
 assert keys==list(z['keys'])
 return [z[i]for i in ['indices','weights','n','d']]
def mid_pairs(m,suffix='mid'):
 keys,T,p,q,ids=full(m);st=time.time()
 # Orthogonal, longitudinal and both diagonal edges.
 valid=q[ids[q[:,0]]<T]
 cand=np.concatenate([valid[:,j] for j in [[0,1],[1,2],[2,3],[3,0],[0,2],[1,3]]])
 e=np.unique(np.sort(cand,1),axis=0)
 e=e[length(p[e[:,0]]-p[e[:,1]])>.53]
 centre=p[e].mean(1);kinds=ids[e[:,0]]
 sets=[]
 for j,k in enumerate(keys):
  vi=np.flatnonzero(ids==j);a=p[vi]
  s=np.flatnonzero((kinds!=j)&((centre>=a.min(0)-3.)&(centre<=a.max(0)+3.)).all(1))
  if not len(s):continue
  vv=m[k]['q'].astype('int64')
  mid=a[vv].mean(1);r=length(a[vv]-mid[:,None]).max(1)
  d0=cKDTree(mid).query(centre[s])[0]
  s=s[d0<r.max()+3.4]
  for z in [0,1]:
   f=tris(np.roll(vv,z,axis=1))
   d,which,hit=igl.point_mesh_squared_distance(centre[s],a,f)
   u=d<2.75**2
   if not u.any():continue
   ind=s[u];n=centre[ind]-hit[u];d=length(n)
   vv0=vi[f[which[u]]]
   wt=igl.barycentric_coordinates(hit[u],*[p[v0] for v0 in vv0.T])
   sets.append((np.c_[e[ind],vv0],np.column_stack([np.full((len(ind),2),.5),-wt]),unit(n),d))
 ix,coef,n,d=[np.concatenate(v) for v in zip(*sets)]
 print('midpoint constraints',len(d),np.percentile(d,[0,25,50,100]),'time',time.time()-st,flush=True)
 np.savez(TMP/('contacts_'+suffix+'.npz'),keys=keys,indices=ix,weights=coef,n=n,d=d)
def trialspace(s,h,r=None):
 # Local cubic basis, adapt knot intervals to arclength and bandwidth. Four active controls.
 speed=1./np.maximum(h*1.03,2.)
 v=np.r_[0.,np.cumsum(.5*(speed[1:]+speed[:-1])*np.diff(s))]
 n=int(np.ceil(v[-1]))+1
 t=np.r_[[0.]*3,np.interp(np.linspace(0.,v[-1],n),v,s),[s[-1]]*3]
 return BSpline.design_matrix(s,t,3).toarray()
def basis(data,keys,ids,p,stiff=1.,modes=1):
 goal=p.copy();units=[];E=[];inds=[];q=0
 for i,k in enumerate(data):
  new,prior,anchor,s=data[k];h,w=new.shape[:2];ix=np.where(ids==i)[0]
  assert k==keys[i];v=np.vstack([new.reshape(-1,3),new[[0,-1]].mean(1)])
  goal[ix]=v
  c=prior.mean(1)
  scale=weightlen(c[:,2],s,k,stiff)
  # Corrections are long and smooth, penalized strongly near the hair part.
  A=trialspace(s,scale)
  L,mass=fair_matrix(s,scale,.9,.99,d1=.63)
  pen=(1.+24.*R(s,23.,0.)+6.*R(s[-1]-s,20.,0.))
  block=A.T@(L+np.diag(mass*pen))@A
  mul=.53 if k.startswith(('25 ','26 ','27 ')) or '分梢' in k or '眉梢' in k else .9 if k.startswith('28 ') else 1.
  E.append(csc_matrix(mul*.01*block));units.append(csr_matrix(A))
  inds.extend((q+np.r_[np.repeat(np.arange(h),w),0,h-1]).tolist());q+=h
 C=block_diag(units,format='csr')
 H=block_diag(E,format='csc')
 B=vstack([C[np.array(inds)],csr_matrix((len(p)-len(inds),C.shape[1]))],format='csr')
 # Uniformly scale the axes by per-control local mass.
 scale=1./np.sqrt(H.diagonal())
 B=B@diags(scale);C=C@diags(scale)
 H=diags(scale)@H@diags(scale)
 return goal,B,block_diag([H,H,H*1.42],format='csc'),C
def make_ineq(z,p,goal,B,ids,T,slack=.0):
 ix,coef,n,d=z
 # Protect the original order at crossings. Signed separation along original closest vector.
 dist=np.einsum('ij,ijk,ik->i',coef,goal[ix],n)
 # Half a millimetre at the garment for originally loose locks. Preserve narrow creases.
 gap=np.minimum(.57*d,np.where((ids[ix]>=T).any(1),.55,.265))
 b=gap-dist
 keep=b>-5.
 ix=ix[keep];coef=coef[keep];normal=n[keep]
 mat=csr_matrix((coef.ravel(),(np.arange(len(ix)).repeat(ix.shape[1]),ix.ravel())),shape=(len(ix),len(p)))@B
 return hstack([mat.multiply(u[:,None])for u in normal.T],format='csr'),b[keep],(ix,coef,normal,d[keep])
def constrained_fit(P,A,b,debug=False,relax=False):
 ids=np.arange(len(b))
 current=np.zeros(P.shape[0]);prior=set()
 # Cutting planes avoid flooding the QP with inactive constraints.
 for step in range(45):
  r=b-A@current
  if max(r)<.0012:break
  active=np.flatnonzero(r>.0006)
  # Start with the most important restrictions on each control interval.
  a=A[active];wgt=np.abs(a).tocsr()
  indices=np.asarray(wgt.argmax(1)).ravel()
  ix=np.lexsort([-r[active],indices])
  subset=ix[np.r_[True,np.diff(indices[ix])!=0]]
  prior.update(active[subset].tolist())
  sl=np.array(sorted(prior))
  if debug:print('qp',step,'active',len(active),'used',len(sl),'worst',np.round(max(r),4),flush=True)
  model=osqp.OSQP()
  matrix=A[sl].tocsc()
  if relax:
   H=block_diag([P,eye(len(sl))*relax],format='csc')
   use=hstack([matrix,eye(len(sl))],format='csc')
  else:H=P;use=matrix
  model.setup(P=H,q=np.zeros(H.shape[0]),A=use,l=b[sl],u=np.full(len(sl),np.inf),eps_abs=6.e-6,eps_rel=1.e-6,scaled_termination=True,verbose=False,max_iter=6000,polishing=True)
  if not relax:model.warm_start(x=current)
  result=model.solve(raise_error=False)
  if result.info.status_val not in (1,2,7):
   print(result.info.status,step,flush=True)
   if not relax:return constrained_fit(P,A,b,debug,3000.)
   break
  current=result.x[:P.shape[0]]
  if debug:print('   ',result.info.status, result.info.iter,round(result.info.prim_res,5),flush=True)
  if relax and step>4 and len(subset)<4:break
  if len(b)-len(active)<1 and step>5:break
 print('solved',step, 'constraints',len(prior),'residual',round(float(np.max(b-A@current)),6),flush=True)
 return current
def solve(tag='test0',init=False,mode=1.,rails=1.,stiff=1.,show=True,extra=None):
 start=time.time();m=load();keys,T,p,q,ids=full(m)
 if init:vertex_pairs(m)
 if not (TMP/'contacts_mid.npz').exists():mid_pairs(m)
 data=design(m,mode,rails)
 goal,B,H,C=basis(data,keys,ids,p,stiff)
 z=read_contacts(keys,'main')
 A,b,x=make_ineq(z,p,goal,B,ids,T)
 A2,b2,x2=make_ineq(read_contacts(keys,"mid"),p,goal,B,ids,T)
 A=vstack([A,A2],format="csr");b=np.r_[b,b2]
 print(len(p),'points',H.shape,A.shape,'constraints',np.sum(b>0),'worst',round(b.max(),3),'secs',round(time.time()-start,2),flush=True)
 if extra is not None:A,b=extra(A,b,keys,p,q,ids,goal,B)
 fit=constrained_fit(H,A,b,show)
 reg=B@fit.reshape(3,-1).T
 new=goal+reg
 for i,k in enumerate(keys[:T]):m[k]['v']=inv(new[ids==i])
 print('finished',round(time.time()-start,2),'elapsed, error',np.round(np.percentile(length(reg[:np.sum(ids<T)]),[50,95,100]),2))
 quality(m,True);stress(m,True)
 m.dump(tag,False)
 return m
if __name__=='__main__':solve(sys.argv[1],init='init' in sys.argv)
