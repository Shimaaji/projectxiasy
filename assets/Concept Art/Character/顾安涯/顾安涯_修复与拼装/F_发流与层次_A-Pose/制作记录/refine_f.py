"""Lock-wise curvature pass in the projected head frame with both diagonal checks."""
from final_shape import *
from marks_f import *
def polishall(m,scale=1.,fine='last',init=True):
 keys,T,p,q,ids=full(m)
 if init:
  vertex_pairs(m,fine);mid_pairs(m,fine+'mid')
 ia,fa,na,da=read_contacts(keys,fine)
 ib,fb,nb,db=read_contacts(keys,fine+'mid')
 ix,coef,N,d=np.r_[np.c_[ia,ia[:,0]],ib],np.r_[np.c_[fa,fa[:,0]*0.],fb],np.r_[na,nb],np.r_[da,db]
 H=[];force=[];indices={};count=0
 group_index=np.full(len(p),-1)
 for ii,k in enumerate(paths(m)):
  if not k.startswith(('22 ','24 ','26 ','23 ','25 外')):continue
  g=proj(rings(m[k]));h,w=g.shape[:2];c=g.mean(1);s=arc(c);t=c[:,2]
  v=7.6
  if k.startswith('24 '):v=10.65
  if k.startswith('26 '):v=12.9
  if k.startswith('22 贴'):v=10.82
  if k.startswith('23 '):v=10.6+7.*R(t,135.,268.)
  if k.startswith('25 '):v=13.7+5.*R(t,164.,295.)
  if k.startswith('22 刘海 07'):v=9.24
  strength=v*scale*(.44+.56*R(s,0.,25.)*R(s[-1]-s,0.,26.))
  E,mass=fair_matrix(s,strength,.38,1.04,.0)
  wt=1.+7.7*R(s,14.,0.)+5.25*R(s[-1]-s,17.,0.)
  if k.startswith(('23 ','25 外')):wt+=13.*R(t,106.,78.)+13.*R(t,333.,483.)
  W=E+np.diag(mass*wt)
  use=(s>1.)&(s<s[-1]-1.)
  if k.startswith(('23 ','25 外')):use&=(t>64.)&(t<456.)
  row=np.full(h,-1,dtype=int);row[use]=count+np.arange(use.sum())
  indices[k]=row
  group_index[ids==ii]=np.r_[np.repeat(row,w),-1,-1]
  H.append(csc_matrix(W[use][:,use]));force.append((-E@c)[use]);count+=use.sum()
 H=block_diag(H,format='csc');rhs=np.vstack(force)
 dv=1./np.sqrt(H.diagonal());V=diags(dv)
 keep=(d<4.3)&(group_index[ix]>=0).any(1)
 ix,coef,N,d=ix[keep],coef[keep],N[keep],d[keep]
 rr,cc=np.nonzero(group_index[ix]>=0)
 W=csr_matrix((coef[rr,cc],(rr,group_index[ix[rr,cc]])),shape=(len(d),count))@V
 A=hstack([W.multiply(u[:,None])for u in N.T],format='csr')
 gap=np.where((ids[ix]>=T).any(1),.44,.24)
 b=np.minimum(gap,d*.77)-d
 main=np.array([k.startswith('23 ')for k in keys])[ids[ix]]
 wis=np.array([k.startswith('26 ')for k in keys])[ids[ix]]
 z=main.any(1)&wis.any(1)
 b[z]=np.maximum(b[z],.157-d[z])
 K=V@H@V
 mat=block_diag([K,K,K],format='csc')
 from scipy.sparse.linalg import spsolve
 base=(spsolve(H,rhs)/dv[:,None]).T.ravel()
 adj=constrained_fit(mat,A,b-A@base)
 delta=np.vstack([(base+adj).reshape(3,-1).T*dv[:,None],np.zeros(3)])
 out={}
 for k,row in indices.items():
  a=delta[row];g=proj(rings(m[k]))
  out[k]=g+a[:,None]
  if 'debug'in sys.argv:print(k,'delta',length(a).max().round(3))
 return apply(m,out)
def tie(m):
 k='24 鬓角.R'
 g=proj(rings(m[k]));s=arc(g.mean(1))
 shift=pull(m,k,g,['22 贴脸弧.R'])[0]
 g+=.45*shift*R(s[:,None,None],20.,0.)
 return apply(m,{k:g})
def run(tag,src,scale,init=True):
 m=tie(Model().load(src))
 m=polishall(m,scale,src+'q',init)
 edits={}
 for k in paths(m):
  if not k.startswith('26 '):continue
  g=proj(rings(m[k]));s=arc(g.mean(1))
  sh=pull(m,k,g,['23 耳前长束.'+k[-1]])[0]
  if length(sh)>.315:
   edits[k]=g+unit(sh)*max(0.,length(sh)-.243)*R(s[:,None,None],22.,0.)
 apply(m,edits)
 quality(m,True);stress(m,True)
 m.dump(tag,False);root_stats(m,.37)
 if 'vis'in sys.argv:
  exam(m,tag,1);exam(m,tag,0);reveal(m,tag)
 summary(m)
if __name__=='__main__':run(sys.argv[2],sys.argv[1],float(sys.argv[3]),'init'in sys.argv)
