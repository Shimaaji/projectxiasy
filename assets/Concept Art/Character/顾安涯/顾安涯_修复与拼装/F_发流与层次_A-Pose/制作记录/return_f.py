"""Couple neighbouring fringe patches via the actual separation of their return planes.
Only upper and mid crown sections can deform. Each loop can translate and change
its elliptic section. The control vectors vary along a cubic B-spline.
"""
from final_shape import *
from marks_f import *
from scipy.sparse.linalg import spsolve
def alias(k):
 if k.startswith('22 眉'):return 's'+k[-1]
 if k.startswith('22 刘海'):return k[7]+(k[-1] if '分梢'in k else '')
 return '-'
def contacts():
 return {
 ('1','1A'):(108.,160.,175.,.21),
 ('1','2'):(109.,162.,182.,.205),
 ('2','2A'):(97.,173.,188.,.078),
 ('2','sR'):(88.,164.,182.,.165),
 ('2A','3'):(101.,167.,184.,.136),
 ('3','4A'):(104.,169.,184.,.165),
 ('4','4A'):(103.,156.,174.,.19),
 ('4','4B'):(103.,163.,183.,.17),
 ('4B','5'):(102.,164.,181.,.158),
 ('5','6'):(101.,143.,161.,.165),
 ('5','sL'):(125.,153.,172.,.215),
 ('6','6A'):(105.,171.,185.,.078),
 ('6A','7'):(105.,162.,177.,.169),
 ('6','sL'):(99.,147.,162.,.171)}
def matrices(m,keys,p,ids,scale=1.):
 beta=0;vec=[];pen=[];allv=[]
 for i,k in enumerate(keys):
  if alias(k)=='-':continue
  g=proj(rings(m[k]));h,w=g.shape[:2];c=g.mean(1);s=arc(c)
  a=c[:,2]
  height=np.full(len(s),8.8)*scale
  A=trialspace(s,height)
  E,mass=fair_matrix(s,height,.88,.83,.73)
  trunk=k[-1]in '1234567'
  wt=1.7 if trunk else .77
  tr=np.arange(w)*2.*np.pi/w
  size=np.max(length(g-c[:,None,:]),axis=1)
  hold=R(a,80.,101.)*R(a,195.,171.)*R(s[-1]-s,3.,17.)
  h1=hold*R(size,.13,2.)
  w0=wt+R(a,111.,84.)*13.+R(a,171.,194.)*5.
  v=[]
  for j,mode in enumerate([np.ones(w),np.cos(tr),np.sin(tr)]):
   B=A*((hold if j==0 else h1)[:,None])
   L=A.T@(E+np.diag(mass*w0))@A
   L*=1.16 if j==0 else (.65 if trunk else 1.9)
   if k=='22 刘海 07' or alias(k)=='1A':L*=2.8
   v.append(np.einsum('ab,c->acb',B,mode).reshape(w*h,-1))
   pen.append(csc_matrix(L))
  C=np.column_stack(v)
  vec.append(csr_matrix(np.vstack([C,C[:w].mean(0),C[-w:].mean(0)])))
  allv.extend(np.where(ids==i)[0])
 H=block_diag(pen,format='csc')
 B=block_diag(vec,format='csr')
 scale=1./np.sqrt(H.diagonal())
 U=csr_matrix((np.ones(len(allv)),(np.array(allv),np.arange(len(allv)))),shape=(len(p),len(allv)))
 B=U@B@diags(scale)
 H=diags(scale)@H@diags(scale)
 return B,block_diag([H,H],format='csc')
def close(m,src,init=False,scale=1.,cap=1.,debug=False):
 keys,T,p,q,ids=full(m)
 if init:vertex_pairs(m,src+'Fg');mid_pairs(m,src+'FgM')
 ia,fa,na,da=read_contacts(keys,src+'Fg');ib,fb,nb,db=read_contacts(keys,src+'FgM')
 ix,coef,N,d=np.r_[np.c_[ia,ia[:,0]],ib],np.r_[np.c_[fa,fa[:,0]*0.],fb],np.r_[na,nb],np.r_[da,db]
 selected=np.array([alias(k)!='-'for k in keys])[ids]
 keep=selected[ix].any(1)&(d<5.1)&(p[ix[:,0],2]>71.)&(p[ix[:,0],2]<199.)
 ix,coef,N,d=ix[keep],coef[keep],N[keep],d[keep]
 B,H=matrices(m,keys,p,ids,scale)
 W=csr_matrix((coef.ravel(),(np.arange(len(d)).repeat(5),ix.ravel())),shape=(len(d),len(p)))@B
 A=hstack([W.multiply(u[:,None])for u in N.T[:2]],format='csr')
 b=np.minimum(.82*d,.136)-d
 # For each contact pair, take the narrowest separation once per 3 pixels of length.
 y=p[ix[:,0],2]
 short=np.array([alias(k)for k in keys])[ids];u=short[ix[:,0]];v=short[ix[:,2]]
 G=[];D0=[];index=[]
 for p1,p2 in [('6','6A'),('2','2A')]:
  mask=((u==p1)&(v==p2))|((u==p2)&(v==p1))
  b[mask]=np.minimum(.78*d[mask],.064)-d[mask]
 for (a,z),(lo,md,hi,gap)in contacts().items():
  sel=(((u==a)&(v==z))|((u==z)&(v==a)))&(y>=lo)&(y<=hi)&(abs(N[:,2])<.79)
  cand=np.flatnonzero(sel)
  if not len(cand):continue
  order=np.lexsort([d[cand],(y[cand]//2.4).astype('i')]);cand=cand[order]
  take=cand[np.r_[True,np.diff(y[cand]//2.4)>0]]
  if debug:print(a,z,len(take),np.round(np.percentile(d[take],[5,50,95]),2))
  target=np.minimum(gap-d[take],0.)*R(y[take],lo,.41*lo+.59*md)*R(y[take],hi,md)
  w=np.sqrt((65. if a in ['1','2','4']else 110.)*cap)
  index.extend(take.tolist());G.append(w*A[take]);D0.append(w*target)
 U=vstack(G,format='csr');g=np.concatenate(D0)
 M=H+U.T@U
 x=spsolve(M,U.T@g)
 if debug:print('maximum goal',np.max(abs(x)), 'min gap',np.min(A@x+d))
 out=x+constrained_fit(M,A,b-A@x,False)
 delta=B@out.reshape(2,-1).T
 ret={}
 for i,k in enumerate(keys):
  if alias(k)=='-':continue
  g=proj(rings(m[k]));z=delta[ids==i][:-2].reshape(*g.shape[:-1],2)
  g[:,:,:2]+=z;ret[k]=g
  if debug:print(k,'mm%6.3f'%length(z).max())
 return apply(m,ret)
if __name__=='__main__':
 src,tag=sys.argv[1:3]
 m=close(Model().load(src),src,'init'in sys.argv,float(sys.argv[3]),float(sys.argv[4]),'verbose'in sys.argv)
 quality(m,True);stress(m,True);m.dump(tag,False)
 root_stats(m,.38);summary(m)
 if 'vis'in sys.argv:exam(m,tag,1);exam(m,tag,0);reveal(m,tag)
