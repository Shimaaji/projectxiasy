"""Draping contact against the moving back and waistband. World-space prediction on the same dual
quaternion rig as the action bake. All units mm. A single response curve keeps nearby bands together.
"""
from move_j import *
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
from simulate_h import quats,warp
class Back:
 def __init__(self,z,b):
  w=np.load(TMP/'weights.npz')
  V=w['base']*1000.
  x,y,h=V.T
  mark=np.zeros(len(x),dtype='i')
  for k,a in z['weights'].items():
   if k.startswith(('21 ','25 ','27 ','28 ')):mark[slice(*a)]=1
   if k.startswith(('05 ','06 ')):mark[slice(*a)]=2
   if k.startswith(('03 ','04 ','07 ','08 ','09 ')):mark[slice(*a)]=3
  coat=np.flatnonzero((mark==2)&(y>24.)&(abs(x)<168.)&(h>730.)&(h<1205.))
  curtain=np.flatnonzero((mark==1)&(h<1155.)&(y>72.))
  arm=np.flatnonzero(((mark==3)|((mark==2)&(abs(x)>162.)))&(h<1250.))
  self.na=len(arm)
  i=np.r_[arm,coat,curtain]
  self.n=len(coat)+len(arm)
  self.pts=V[i];self.I=np.ascontiguousarray(w['idx'][i]);self.w=np.ascontiguousarray(w['weight'][i],dtype=float)
  self.response={};weights=np.zeros((len(b.names),3))
  for k in z['controls']:
   if not k.startswith('locks.'):continue
   j=int(k[-2:])
   amt=[0.,0.,0.,.065,.29,.61,.87,.96,1.][j]
   x=z['controls'][k]['rad'][0]
   falloff=[0.,0.,.115,.41,.72,.92,1.,1.,1.][j]
   u=np.array([amt,falloff*R(-x,.32,.935),falloff*R(x,.32,.935)])
   self.response[k]=u
   weights[b.n[k]]=u
  self.gain=np.sum(weights[self.I[self.n:]]*self.w[self.n:,:,None],axis=1)
 def gap(self,p):
  v=warp(self.pts,self.I,self.w,quats(p))
  v=(v-p.T['upper_chest'])@p.M['upper_chest']
  coat=v[self.na:self.n];arm=v[:self.na];hair=v[self.n:]
  d,ii=cKDTree(coat[:,::2]).query(hair[:,::2],k=3)
  margin=hair[:,1,None]-coat[ii,1]+.11*d
  g=np.maximum(self.gain[:,0,None],.22)
  # Allow rounded shoulders and the measured hem depth between face vertices.
  w=R(d,20.,9.)*R(g,.21,.48)
  goal=10.+5.*g
  mid=np.maximum((goal-margin)/g*w,0.).max()
  # Project the outside hair against sleeves and hands in shoulder XZ. Only the back envelope
  # is needed here, because all these locks fall behind the arms in the approved rest pose.
  r=self.gain[:,1:].sum(1)>.21
  Ha=hair[r]
  D,ind=cKDTree(arm[:,::2]).query(Ha[:,::2],k=2)
  space=Ha[:,1,None]-arm[ind,1]+.175*D
  press=[]
  for j in [1,2]:
   g=self.gain[r,j,None]
   v=R(D,17.,6.)*R(g,.20,.57)
   press.append(np.maximum((9.+2.*g-space)*v/np.maximum(g,.41),0.).max())
  return np.array([mid,*press])
def pressure(z,P,Y):
 back=Back(z,P[0].b)
 loads=[]
 for p,y in zip(P,Y):
  # Keep the contact support useful also with the supplemental springs disabled.
  loads.append(np.maximum(back.gap(p),back.gap(with_delta(z,p,y))))
 # Smooth a time-dilated envelope. Preserve the instantaneous clearance at impact.
 seat=maximum_filter1d(loads,size=5,axis=0,mode='nearest')
 radius=gaussian_filter1d(seat,1.33,axis=0,mode='nearest')
 delta=np.maximum(radius,np.array(loads))
 for p,u in zip(P,delta):
  for key,gain in back.response.items():
   a=gain@u
   if a>0.:p.set(key,D=p.D[key]+vec(0.,a,.115*(gain[1:]@u[1:])))
 return np.array([loads,delta])