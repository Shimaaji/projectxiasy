"""Project a moving skirt cage onto the thigh envelopes, with bend and stretch limits."""
from actor_i import *
def rings(z):
 a=z['controls']
 return np.array([[a[f'pleat.{j:02}.{k:02}']['p'] for j in range(18)]for k in range(1,5)])*1000.
def next_(x,j=1):return np.roll(x,-j,axis=-2)
def norm0(v):return np.sqrt(np.sum(v*v,axis=-1,keepdims=True)+1e-10)
def tension(a,b,rest,s0,s1):
 v=b-a;d=norm0(v)
 f=(d/np.maximum(1.,rest))
 return v*(np.maximum(0.,1.-s1/f)+np.minimum(0.,1.-s0/f))
def fit(z,S,L,C,its=34):
 R0=rings(z)
 top=R0[0]*2.-R0[1];top[:,2]=924.
 R0=np.insert(R0,0,top,axis=0)
 H=(924.-R0[1:,:,2:3])/255.
 T=np.broadcast_to(R0,(len(S),)+R0.shape).copy()
 T[:,1:]+=C
 P=T.copy()
 # origin & direction of the two femora, in pelvis coordinates.
 J=np.array([[[[S[0].b.a['thigh.'+s]]] for s in SIDE]])
 D=np.stack([np.tan(L[...,1])*[1.,-1.],-np.tan(L[...,0]),np.full_like(L[...,0],-1.)],axis=-1)
 D=(D/norm0(D))[:,:,None,None,:]
 span=norm0(next_(R0)-R0)
 tall=norm0(np.diff(R0,axis=0))
 diag=norm0(next_(R0[1:])-R0[:-1])
 cross=norm0(next_(R0[:-1])-R0[1:])
 for j in range(its):
  a=j/its
  F=tension(P,next_(P),span,.90,1.15)
  step=.34*(F-next_(F,-1))
  F=tension(P[:,:-1],P[:,1:],tall,.96,1.06)
  step[:,:-1]+=.28*F;step[:,1:]-=.28*F
  for base,other,ref in [(slice(None,-1),slice(1,None),diag),(slice(1,None),slice(None,-1),cross)]:
   F=tension(P[:,base],next_(P[:,other]),ref,.87,1.17)
   step[:,base]+=.082*F;step[:,other]-=.082*next_(F,-1)
  U=P-R0
  step+=.064*(next_(U)+next_(U,-1)-2*U)
  step[:,1:-1]+=.112*(U[:,2:]+U[:,:-2]-2*U[:,1:-1])
  step[:,1:]+=(.053-.025*H)*(T[:,1:]-P[:,1:])
  P[:,1:]+=step[:,1:]
  # Project the cage out of tapered capsules. Remain on the visible side of each axis.
  Q=P[:,None,1:]-J
  t=np.sum(Q*D,axis=-1,keepdims=True)
  V=Q-D*np.clip(t,-12.,339.)
  d=norm0(V)
  radius=87.-.041*np.maximum(t-95.,0.)+5.*H
  # Deep folded valleys sit behind the centre of their supporting cage, especially near the slit.
  extra=16.*R(H,.40,.95)*R(-D[...,1:2],.17,.48)*R(-V[...,1:2]/d,.01,.50)
  radius+=extra
  eps=radius-d
  push=.5*(eps+np.sqrt(eps*eps+1.4))
  P[:,1:]+=.62*np.sum(push*V/d,axis=1)
 return P[:,1:]-R0[1:]
def soften(z,S,L,lowpass,cyc):
 # Neighbouring frames share hem lift. If averaging would remove the clearance paid for by a bent knee,
 # retain the local support normal and smooth the remaining response tangentially.
 p=rings(z)
 u=S.copy()
 for j in range(4):
  u[:,j]=lowpass(S[:,j],.615+.155*j,cyc)
 for side,sg in enumerate((1.,-1.)):
  a=L[:,side];D=np.stack([np.tan(a[:,1])*sg,-np.tan(a[:,0]),-np.ones(len(a))],axis=1)
  D=(D/norm0(D))[:,None,None,:]
  origin=np.array([76.75*sg,10.,877.])
  radial=p+S-origin;radial-=D*(radial*D).sum(axis=-1,keepdims=True)
  d=norm0(radial);n=radial/d
  e=(n*(S-u)).sum(axis=-1,keepdims=True)
  gain=R(d,128.,84.)*R(-D[...,1:2],.15,.4)
  keep=.5*((e-2.)+np.sqrt((e-2.)**2+1.22))*gain
  push=lowpass(n*keep,.885,cyc)
  u+=.70*push+.15*next_(push)+.15*next_(push,-1)
 return u
