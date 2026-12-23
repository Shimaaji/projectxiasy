"""Fair the midlines of the edited fringe with fixed end positions and measured clearances."""
from anchors_f import *
from parting_eval import *
def fair_fringe(m,init=False,factor=1.,verbose=False):
 keys,T,p,q,ids=full(m)
 if init:
  vertex_pairs(m,'fringe')
  mid_pairs(m,'midF')
 ia,fa,na,da=read_contacts(keys,'fringe')
 ib,fb,nb,db=read_contacts(keys,'midF')
 ix,coef,N,d=np.r_[np.c_[ia,ia[:,0]],ib],np.r_[np.c_[fa,fa[:,0]*0.],fb],np.r_[na,nb],np.r_[da,db]
 group_index=np.full(len(p),-1)
 blocks=[];forces=[];indices={};total=0
 for k in paths(m):
  if not k.startswith(('22 ','24 ','26 ','25 风')):continue
  g=proj(rings(m[k]));n,w=g.shape[:2];c=g.mean(1);s=arc(c)
  strength=7.2 if k.startswith('22 ') else (10.7 if k.startswith('24 ') else 11.5)
  if k.startswith(('22 刘海 01','22 刘海 07')):strength=9.6
  if k.startswith('22 眉'):strength=8.6
  if k.startswith('26 耳'):strength=12.
  power=factor*strength*(.59+.41*R(s,0.,19.)*R(s[-1]-s,0.,21.))
  # Keep the start and end, and the opening of the swept ridge above the fringe.
  E,mass=fair_matrix(s,power,k2=.397,k3=1.02,d1=.0)
  wt=1.+5.6*R(s,21.,0.)+6.*R(s[-1]-s,15.,0.)
  if k.startswith('22 刘海'):
   wt+=1.4*R(c[:,2],117.,80.)
  wv=E+np.diag(mass*wt)
  # Displacements in the middle section only. Eliminate both end constraints analytically.
  H=wv[1:-1,1:-1]
  rhs=(-E@c)[1:-1]
  blocks.append(csc_matrix(H));forces.append(rhs)
  row=np.r_[-1,total+np.arange(n-2),-1]
  group_index[ids==keys.index(k)]=np.r_[np.repeat(row,w),-1,-1]
  indices[k]=row
  total+=n-2
 H=block_diag(blocks,format='csc');rhs=np.vstack(forces)
 invdiag=1./np.sqrt(H.diagonal());M=diags(invdiag)
 keep=(d<4.1)&(group_index[ix]>=0).any(1)
 ix,coef,N,d=ix[keep],coef[keep],N[keep],d[keep]
 rr,cc=np.nonzero(group_index[ix]>=0)
 W=csr_matrix((coef[rr,cc],(rr,group_index[ix[rr,cc]])),shape=(len(d),total))@M
 A=hstack([W.multiply(u[:,None])for u in N.T],format='csr')
 b=np.minimum(.203,d*.81)-d
 K=M@H@M
 mat=block_diag([K,K,K],format='csc')
 from scipy.sparse.linalg import spsolve
 base=(spsolve(H,rhs)/invdiag[:,None]).T.ravel()
 adj=constrained_fit(mat,A,b-A@base,verbose)
 pack={}
 delta=np.vstack([(base+adj).reshape(3,-1).T*invdiag[:,None],np.zeros(3)])
 for k,row in indices.items():
  g=proj(rings(m[k]));dv=delta[row]
  if verbose:print(k,'change',round(length(dv).max(),3))
  pack[k]=g+dv[:,None]
 print('millimetres moved',np.quantile(length(delta)*MM,[0.,.5,.95,1.]).round(4))
 return apply(m,pack)
def final_edge(m):
 # Give the tucked-back plane clearance in the 3/4 view. Its trailing edge bends behind
 # the seam from the front lock. The lower edge of the ear stays uncovered.
 ret={}
 for sd,sg in zip('LR',[1.,-1.]):
  name='24 鬓角.'+sd
  g=proj(rings(m[name]))
  x=np.abs(g[:,:,0]);t=g[:,:,2];u=(x-x.min(1)[:,None])/np.ptp(x,axis=1)[:,None]
  amp=np.exp(-((t-182.2)/18.9)**2) * R(t,137.,160.)*R(t,229.,200.)
  r=(2.45 if sg>0 else 1.51)
  g[:,:,0]+=sg*amp*r*u**1.63
  g[:,:,1]+=amp*(2.1 if sg>0 else 2.48)*u**1.8
  ret[name]=g
 return apply(m,ret)
def arcstat(g):
 s=arc(g.mean(1));L=s[-1]
 z=np.linspace(0.,L,round(L*MM/3.)+1)
 q=CubicSpline(s,g)(z)
 u=bend(q.mean(1));v=bend(q);t=unit(np.diff(q.mean(1),axis=0))
 z=z[1:-1];p=(z>max(12.,.17*L))&(z<L-max(14.,.15*L))
 dx=length(np.diff(t,n=2,axis=0))*1000.
 return np.percentile(dx[p[1:]],95),np.percentile(v[p],95),np.percentile(u[p],95)
def summary(m):
 a=load()
 for k in paths(m):
  g0,g1=[arcstat(proj(rings(q[k])))for q in [a,m]]
  if g1[0]>g0[0] or g1[1]>g0[1] or k.startswith(('24 ','22 刘海 01','22 眉')):
   print(k,np.round(g0,2),np.round(g1,2))
if __name__=='__main__':
 m=fair_fringe(Model().load('wrap2'),'init' in sys.argv,float(sys.argv[2]),'verbose' in sys.argv)
 m=final_edge(m)
 quality(m,True);stress(m,True);summary(m)
 tag=sys.argv[1];m.dump(tag,False)
 if 'show' in sys.argv:savekey(tag,1);savekey(tag,0)
