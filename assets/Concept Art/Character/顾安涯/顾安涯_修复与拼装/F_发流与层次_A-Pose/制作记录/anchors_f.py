"""Longitudinal constraints for the junction between small strands and main locks."""
from root_check import *
def pull(m,k,g,parent):
 v,q,_=m.flatten(parent)
 p=proj(v);f=tris(q)
 ds,fi,ct=igl.point_mesh_squared_distance(np.ascontiguousarray(g.reshape(-1,3)),p,f)
 nearest=np.argmin(ds.reshape(len(g),-1),axis=1)+np.arange(len(g))*g.shape[1]
 delta=ct[nearest]-g.reshape(-1,3)[nearest]
 return delta
def optimize(m,pre,block,debug=False):
 keys,T,p,q,ids=full(m)
 ix,coef,N,d=pre
 affected=np.isin(ids[ix],[keys.index(k)for k in block]).any(1)
 ix=ix[affected];coef=coef[affected];N=N[affected];d=d[affected]
 # same offset for all points on a ring. The fitting energy acts on real arc-length.
 group_index=np.full(len(p),-1)
 hess=[];linear=[];solves={};total=0
 for k,(anchor,range_,length_,limit) in block.items():
  g=proj(rings(m[k]));n,w=g.shape[:2];c=g.mean(1);s=arc(c)
  vec=pull(m,k,g,anchor)
  a=length(vec)
  goal=unit(vec)*np.maximum(0.,a-.136)[:,None]
  if k.startswith(('25 风','26 掠','26 拂')):
   # Allow fine locks to lift away again outside the narrow temple.
   goal*=R(s,range_,range_*.27)[:,None]
   goal[:,2]*=(.36+.64*R(s,28.,1.))
   goal*=1.+.04*R(s,22.,1.)[:,None]
  else:
   goal*=R(s,range_,3.)[:,None]
   goal[:,2]*=.71
  wt=1.+3.*R(s,15.,0.)+115.*R(s,5.,0.)+12.*R(s,range_,range_*1.4)
  wt[-1]+=8.
  E,mass=fair_matrix(s,length_,.55,.76,.34)
  L=E+np.diag(mass*wt)
  rhs=mass[:,None]*wt[:,None]*goal
  # The first vertex loop must lie immediately beside its parent hair lock.
  row=total+np.arange(n);solves[k]=row
  group_index[ids==keys.index(k)]=np.r_[np.repeat(row,w),row[0],row[-1]]
  hess.append(csc_matrix(L))
  linear.append(rhs)
  total+=n
 H=block_diag(hess,format='csc')
 rhs=np.concatenate(linear)
 taper=1./np.sqrt(H.diagonal())
 K=diags(taper)
 L=K@H@K
 row,col=np.nonzero(group_index[ix]>=0)
 W=csr_matrix((coef[row,col],(row,group_index[ix[row,col]])),shape=(len(d),total))@K
 A=hstack([W.multiply(u[:,None])for u in N.T],format='csr')
 b=np.minimum(.20,.66*d)-d
 M=block_diag([L,L,L*3.5],format='csc')
 orig=linalg.solve(H.toarray(),rhs,assume_a='pos')/taper[:,None]
 shift=orig.T.ravel()
 out=constrained_fit(M,A,b-A@shift,debug)
 disp=(shift+out).reshape(3,-1).T*taper[:,None]
 pack={}
 for k,index in solves.items():
  g=proj(rings(m[k]));q=disp[index]
  pack[k]=g+q[:,None,:]
  if debug:print(k,np.round(q[:3],2).ravel(),np.round(length(q).max(),1))
 return apply(m,pack)
def targets2():
 block={}
 for sd in 'LR':
  master=['23 耳前长束.'+sd]
  for key,b,c in [('22 贴脸弧.',23.,7.2),('24 鬓角.',37.,8.6),('26 拂肩外丝.',145.,14.3),('26 耳前细束.',62.,10.2)]:
   block[key+sd]=(master,b,c,.19)
  block['28 耳后内层.'+sd]=(['21 后发 05.'+sd],44.,12.,.18)
  block['28 枕下内层.'+sd]=(['21 后发 01.'+sd],39.,12.,.18)
  block['25 风丝.'+sd]=(['21 后发 06.'+sd,'25 外弧细束.'+sd],121. if sd=='R' else 73.,15.,.2)
 block['26 掠肩短梢.R']=(['23 耳前长束.R'],141.,17.6,.26)
 return block
def anchor(m,init=True,detail=False):
 keys=full(m)[0]
 if init:vertex_pairs(m,'joint',True)
 if init:
  mid_pairs(m,'midJ')
 block=targets2()
 # Pad nearest point sets: one vertex or midpoint, three barycentric coefficients.
 ia,fa,na,da=read_contacts(keys,'joint')
 ib,fb,nb,db=read_contacts(keys,'midJ')
 pre=np.r_[np.c_[ia,ia[:,0]],ib],np.r_[np.c_[fa,fa[:,0]*0.],fb],np.r_[na,nb],np.r_[da,db]
 m=optimize(m,pre,block,detail)
 # Recompute relative position once both the shoulder lock and its companion have moved.
 k='26 掠肩短梢.R';g=proj(rings(m[k]));s=arc(g.mean(1))
 nearest=pull(m,k,g,['26 拂肩外丝.R'])
 delta=unit(nearest[0])*max(0.,length(nearest[0])-.208)
 return apply(m,{k:g+delta*R(s[:,None,None],23.,-.1)})
if __name__=='__main__':
 tag=sys.argv[2];m=anchor(Model().load(sys.argv[1]),'init' in sys.argv,'debug' in sys.argv)
 quality(m,True);stress(m,True)
 root_stats(m,.375)
 m.dump(tag,False)
 from parting_eval import savekey
 for mode in [0,1]:savekey(tag,mode)
