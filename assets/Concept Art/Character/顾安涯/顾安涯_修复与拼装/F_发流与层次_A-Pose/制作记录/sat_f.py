"""Separate cross sections on fair, whole-lock paths, preserving the order of the layers."""
from contacts_f import *
from analysis_geo import slice3
def coords(m,k,sg):
 a=m[k]
 return proj(a['v'])*[sg,1.,1.],tris(a['q'])
def outerloop(p,f,y):
 r=p[f,2]
 u=f[(r.min(1)<=y+1.e-8)&(r.max(1)>=y-1.e-8)]
 if not len(u):return np.empty((0,2))
 e=np.vstack([u[:,[0,1]],u[:,[1,2]],u[:,[2,0]]])
 x=p[e[:,0]];d=p[e[:,1]]-x
 t=(y-x[:,2])/np.where(abs(d[:,2])>1.e-10,d[:,2],1.e-10)
 v=(t>=-1.e-7)&(t<=1.0000001)
 return (x[v,:2]+d[v,:2]*t[v,None])
def projdist(U,V,angles=None):
 a=np.linspace(-np.pi,np.pi,213) if angles is None else angles
 N=np.c_[np.cos(a),np.sin(a)]
 lo=(V@N.T).min(0);hi=(U@N.T).max(0)
 sep=lo-hi
 j=np.argmax(sep)
 return sep[j],N[j]
def matrix(m,sg,items,targets,r0=.75,r1=4.0,debug=False):
 x={}
 O={}
 B=[];indices={};P=[];K=[];starts={};basis={};names=[]
 surf={}
 for k in set(items)|set([t for a in targets.values() for t in a]):
  X,F=coords(m,k,sg)
  tri=X[F,2]
  surf[k]=X,F,tri.min(1),tri.max(1)
 # restrict to two orthogonal translations per loop
 n=0
 for k,params in items.items():
  smooth,pen,center=params
  g=proj(rings(m[k]));c=g.mean(1);t=c[:,2];s=arc(c);starts[k]=(t[0],t[-1])
  h=smooth*(.54+.46*R(s,0.,21.)*R(s[-1]-s,0.,21.))
  A=np.eye(len(s))
  E,mm=fair_matrix(s,h,.74,.935,.54)
  M=(1.+2.*R(s,10.,0.)+11.*R(s[-1]-s,16.,0.))*pen
  Hp=A.T@(E+np.diag(mm*M))@A
  B.append(Hp)
  N=A.shape[1];indices[k]=np.arange(n,n+N)
  n+=N
  basis[k]=(t,A)
  assert np.all(np.diff(t)>.01)
  O[k]=g
  K.append(-center*A.T@E@(c[:,:2]*[sg,1.]))
 def row(k,y):
  w=np.zeros(n)
  if k not in indices:return w
  t,A=basis[k]
  i=np.clip(np.searchsorted(t,y),1,len(t)-1)
  u=np.clip((y-t[i-1])/(t[i]-t[i-1]),0.,1.)
  w[indices[k]]=A[i-1]*(1.-u)+A[i]*u
  return w
 def profile(k,y):
  V,F,t0,t1=surf[k]
  ch=(t0<=y+1.e-7)&(t1>=y-1.e-7)
  if not ch.any():return np.empty((0,2))
  xx=outerloop(V,F[ch],y)
  if k.startswith(('20 ','01 ')):xx=xx[(xx[:,0]>16.)&(xx[:,1]<.0)]
  return xx
 for k,refs in targets.items():
  t0,t1=starts[k]
  ys=np.unique(np.r_[np.arange(t0,t1,r0),basis[k][0],t1])
  stats={}
  for y in ys:
   U=profile(k,y);a=row(k,y)
   if not len(U):continue
   for ref,params in refs.items():
    V=profile(ref,y)
    if not len(V)or np.any(U.min(0)>V.max(0)+r1)or np.any(U.max(0)<V.min(0)-r1):continue
    z,ang,join=params
    sep,N=projdist(U,V,ang)
    if sep>r1:continue
    v=a-row(ref,y)
    con=-np.r_[N[0]*v,N[1]*v]
    K0=z-sep
    if sep<-8.:print('separation error',k,ref,round(y,1),round(sep,1))
    P.append((con,K0,k,ref,y,sep))
    if join and y==t0:
     P.append((-con,sep-max(z+.12,.24),k,ref,y,sep))
    if ref not in stats or sep<stats[ref][1]:stats[ref]=(y,sep,*N)
  if debug:print(k,{k1:np.array(u).round(2).tolist()for k1,u in stats.items()})
 H=linalg.block_diag(*B)
 A=np.vstack([p[0]for p in P]);b=np.array([p[1]for p in P])
 y=linalg.solve(H,np.vstack(K),assume_a='pos')
 init=y.T.ravel()
 ii=1./np.sqrt(np.diag(H))
 C=csr_matrix(A*np.tile(ii,2)[None,:])
 H=csc_matrix(H*ii[:,None]*ii[None,:])
 q=constrained_fit(block_diag([H,H],format='csc'),C,b-A@init,False)
 delta=(init+q*np.tile(ii,2)).reshape(2,n).T
 ret={}
 for k in items:
  t,a=basis[k]
  shift=(a@delta[indices[k]])*[sg,1.]
  if debug:
   print(k,'max',np.max(abs(shift),0).round(2),'start',shift[0].round(2),'end',shift[-1].round(2))
  g=O[k].copy();g[:,:,:2]+=shift[:,None,:]
  ret[k]=g
 return ret
def solvefan(m,sg,debug=False):
 sd='L' if sg>0 else 'R'
 k='22 贴脸弧.'+sd;k2='24 鬓角.'+sd
 anchor='22 刘海 07' if sg>0 else '22 刘海 01 · 分梢A'
 fan=[k for k in paths(m)if k.startswith('22 刘海')and(k[7] in ('567' if sg>0 else '123'))]
 a='23 耳前长束.'+sd
 items={k:(9.,1.,.36),k2:(10.3,.8,.47)}
 # Relative order of the two successive ends in the profile is known.
 targets={k:{x:(.232,None,x==anchor)for x in fan}, k2:{x:(.28,None,False)for x in fan}}
 for q in targets:
  for name in ['01 头型与颈部','20 贴头发底',a]:
   targets[q][name]=(.37 if q==k else .27,None,False)
 targets[k2][k]=(.222,np.linspace(-1.86,.33,146),True)
 return apply(m,matrix(m,sg,items,targets,debug=debug))
if __name__=='__main__':
 from marks_f import exam,reveal
 m=Model().load(sys.argv[1])
 for sg in (1,-1):solvefan(m,sg,True)
 quality(m,True);stress(m,False)
 m.dump(sys.argv[2],False);exam(m,sys.argv[2],1);exam(m,sys.argv[2],0)
