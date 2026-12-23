"""Pose-space armpit, elbow and sleeve suspension. Offsets are in mesh space before skinning."""
from acting_h import *
COAT='05 西装与衬衫领';LEG='02 腰腿与足弓';SKIRT='06 百褶裙 · 18 道'
def shoulder(ss,v,bd,mode=0):
 sg=1 if ss=='L' else -1
 x,y,z=v.T;X=x*sg
 # Smoothly gather the cloth away from the body where the sleeve and bodice meet.
 mask=bd.weights[COAT]['upper_arm.'+ss]+bd.weights[COAT]['forearm.'+ss]
 return np.stack([mask*sg*R(z,1334,1234)*R(z,1060,1170)*R(X+.39*(z-1180),216.,122.),y*0,z*0],1)
def apply(sk,p,AL=43.,AR=35.,mode=0):
 v=sk.v.copy()
 if COAT in sk.s:
  q=v[sk.s[COAT]]
  q+=AL*shoulder('L',q,sk.bd,mode)+AR*shoulder('R',q,sk.bd,mode)
 return sk.warp(p,v)
def view(data,inst,s,limit=3):
 from diagnose_h import show
 r=show(s,inst,limit=limit,alt=data)
 return r
