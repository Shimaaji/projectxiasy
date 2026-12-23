"""Localized as-rigid-as-possible relaxation of the jacket underarm and tight finger webs."""
from suit_h import *
from scipy.sparse.linalg import factorized
def edgestretch(A,U,e):
 return length(U[e[:,1]]-U[e[:,0]])/length(A[e[:,1]]-A[e[:,0]])
def arap(a,T,gain,iters=27,strength=25.,blur=0.,verbose=False):
 # Local-global energy with positive diagonal-cross springs on quads. The original mesh remains a quad mesh.
 q=a['q'];P=a['v']
 e=np.concatenate([edges(q),q[:,[0,2]],q[:,[1,3]]])
 weight=np.ones(len(e));weight[-len(q)*2:]=.47
 region=(gain>1.e-4)
 useful=region[e].any(1)
 uu=e[useful];z=np.unique(uu)
 remap=np.full(len(P),-1,'i');remap[z]=np.arange(len(z))
 V=P[z];U=T[z].copy();i,j=remap[uu].T;g=gain[z]
 ref=V[i]-V[j]
 d=length(ref);ref0=ref.copy()
 weight=weight[useful]
 weight*=np.clip(np.median(d)/d,.17,12.)**2.08
 A=sp.coo_matrix((weight,(i,j)),shape=(len(z),)*2).tocsr()
 A=A+A.T
 degree=np.asarray(A.sum(1)).ravel()
 rad=np.bincount(i,weight*d*d,minlength=len(V))+np.bincount(j,weight*d*d,minlength=len(V))
 anchor=rad/(strength**2*np.maximum(.000001,g)**2)
 L=sp.diags(degree)-A
 smooth=L.T@sp.diags(1./degree)@L
 solve=factorized((sp.diags(anchor)+L+blur*smooth).tocsc())
 root=anchor[:,None]*U
 idx=np.arange(len(i));C=sp.coo_matrix((np.tile(weight,2),(np.r_[i,j],np.r_[idx,idx])),shape=(len(V),len(i))).tocsr()
 S=sp.coo_matrix((np.r_[weight,-weight],(np.r_[i,j],np.r_[idx,idx])),shape=(len(V),len(i))).tocsr()
 for step in range(iters):
  now=U[i]-U[j]
  cov=(C@np.einsum('ij,ik->ijk',now,ref0).reshape(-1,9)).reshape(-1,3,3)
  left,sv,right=np.linalg.svd(cov)
  neg=np.linalg.det(left@right)<0;left[neg,:,2]*=-1;R=left@right
  ideal=np.einsum('eij,ej->ei',.5*(R[i]+R[j]),ref0)
  U=solve(root+S@ideal)
  if verbose and (step in [0,1,5,10] or step==iters-1):
   print('step',step,np.percentile(length(U[i]-U[j])/d,[0,.1,1,99,99.9,100]).round(3),'norm',length(U-T[z]).max().round(2))
 U[g<=1e-4]=T[z][g<=1e-4]
 result=np.zeros_like(T);result[z]=U-T[z]
 return result
def deltaback(sk,p,k,D):
 sl=sk.s[k];a=sk.v[sl];w=sk.w[sl];j=sk.I[sl];q=quats(p)
 i=length(D)>1e-7
 V=np.zeros_like(D)
 # Back project the correction through the local rigid part of dual quaternion skinning.
 M=np.stack([warp(a[i]+np.eye(3)[r],j[i],w[i],q)-warp(a[i],j[i],w[i],q) for r in range(3)],1)
 V[i]=np.einsum('rij,rj->ri',M,D[i])
 return V
def shoulder_mask(V):
 x,y,z=V.T
 main=R(x,71.,120.)*R(x,240.,171.)*R(z,1092.,1160.)*R(z,1323.,1247.)
 return main*(1.-R(y,-15.,-53.)*R(x,132.,107.))*R(y,-14.,12.)
def cuffshape(bd,s):
 v=bd.m[COAT]['v'];q=bd.m[COAT]['q'];b=bd.b
 u='upper_arm.'+s;f='forearm.'+s
 x,y,z=v.T;S=1 if s=='L' else -1
 rel=v-b.a[f]
 l,t,d=(rel@b.B[f]).T
 fore=bd.weights[COAT][f]+bd.weights[COAT]['forearm.roll.'+s]
 rise=R(t,14.,53.)*R(t,143.,100.)*fore
 normal=unit((l[:,None]*b.B[f][:,0]+d[:,None]*b.B[f][:,2]))
 # A bias fold behind the elbow and two smaller counter folds; fade before the press line.
 bend=ga(t-S*l*.32-85,9.)*1.44-ga(t-S*l*.36-73.,8.73)*1.28
 bend+=ga(t+S*l*.48-52,10.8)*1.83-ga(t+S*l*.49-59.5,9.48)*1.52
 return (rise*bend)[:,None]*normal
def base_target():
 m,b,d,p,u=final_init();new_weights(d,.805)
 u[2]+=16.
 arm(p,u);fold_L(p)
 return m,b,d,p,u
if __name__=='__main__':
 m,b,d,p,u=base_target()
 st=Skin(d)
 T=adjust(st,p,31,25,11,1.)
 x=st.model(T)
 print('before',inspect(x,0,False).keys())
 v=m[COAT]['v'];e=edges(m[COAT]['q']);mask=shoulder_mask(v)
 for n in [13.,29.,51.]:
  t=T.copy()
  delta=arap(m[COAT],x[COAT]['v'],mask,20,n,.006,False)
  t[st.s[COAT]]+=delta
  print(n,np.percentile(edgestretch(v,t[st.s[COAT]],e),[0,.01,1,99,99.99,100]).round(3))
  show(st,p,alt=t);save_v(st,t,'arp'+str(int(n)))
