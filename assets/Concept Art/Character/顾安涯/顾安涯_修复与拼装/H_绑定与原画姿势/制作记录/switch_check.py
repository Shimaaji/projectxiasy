"""Check native Blender FK -> IK matching and actual handles on both sides."""
import os,sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ik_h import *
from handles_h import assign
def take(r,z,k):
 rest(r,z,k==1)
 for aa,side in LIMBS:match(r,aa,side,False)
 V,T=evaluated(r,z)
 for limb,side in LIMBS:
  a,b,c,h,p,key=chain(limb,side)
  A,B,C=[r.pose.bones[t] for t in (a,b,c)]
  tip,orig=B.tail.copy(),B.head.copy()
  r[key]=1.;sync(r)
  old=r.pose.bones[h].matrix.copy()
  print(k,key,'elbow/knee',round((orig-B.head).length*1000,5),'effector',round((tip-B.tail).length*1000,6))
 allV,T=evaluated(r,z)
 print('full vertex change',length(V-allV).max()*1000.)
 for limb,side in LIMBS:
  a,b,c,h,p,key=chain(limb,side)
  B=r.pose.bones[b];orig=B.tail.copy();target=r.pose.bones[h]
  initial=target.matrix.copy()
  w=initial.copy();w.translation+=Vector((.004 if side=='L'else -.004,-.012,.025))
  target.matrix=w;sync(r)
  print(key,'shift',round((orig-B.tail).length*1000,4),'miss',round((w.translation-B.tail).length*1000,4))
  target.matrix=initial;sync(r)
 for limb,side in LIMBS:
  r[chain(limb,side)[-1]]=0.
 sync(r)
if __name__=='__main__':
 z=readj(archive);r=ob[RIG];ac=setup(r);assign(r)
 save(TMP/'handles.blend')
 for i in [0,1]:take(r,z,i)
