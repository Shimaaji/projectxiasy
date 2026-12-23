"""Single-joint motion suite read from the saved rig, plus four controller alignment checks."""
import sys,bpy,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assay_h import *
from ik_tools import *
from ik_h import LIMBS
def units(r):
 tests=readj(TMP/'reserve_probe.json')['cases'];rows=[]
 for k,v in tests.items():
  B=r.data.bones[k].matrix_local.to_3x3()
  for axis,nums in v.items():
   for x in nums:
    vector=B.col[0]if axis=='bend' else B.col[1] if axis=='roll' else axis.upper()
    m=B.transposed()@Matrix.Rotation(math.radians(x),3,vector)@B
    rows.append(dict(q={k:list(m.to_quaternion())},t={},label=(k,axis,x)))
 return rows
def experiment(label):
 r=ob[RIG]
 assert r.animation_data is None or r.animation_data.action is None
 probes=units(r)
 return run(label,1,probes=probes)
def test_ik(label):
 r=ob[RIG];z=readj(archive)
 initial,F=evaluated(r,z)
 data={}
 for limb,side in LIMBS:
  a,b,c,h,p,key=chain(limb,side);B=r.pose.bones[b];orig=B.head.copy();tip=B.tail.copy();C=r.pose.bones[c].matrix.copy()
  r[key]=1.;sync(r)
  data[key]=dict(joint_error_mm=(B.head-orig).length*1000,effector_error_mm=(B.tail-tip).length*1000,delta_end_deg=math.degrees(C.to_quaternion().rotation_difference(r.pose.bones[c].matrix.to_quaternion()).angle))
  assert data[key]['joint_error_mm']<.05
 switched,F=evaluated(r,z)
 for limb,side in LIMBS:
  a,b,c,h,p,key=chain(limb,side);B=r.pose.bones[b];J=r.pose.bones[h];orig=J.matrix.copy()
  dest=orig.copy();dest.translation+=Vector((.004 if side=='L' else -.004,-.012,.025))
  J.matrix=dest;sync(r)
  data[key]['moved_mm']=(B.tail-orig.translation).length*1000;data[key]['miss_mm']=(B.tail-dest.translation).length*1000.
  assert data[key]['miss_mm']<.078
  J.matrix=orig;sync(r)
 result=dict(controls=data,max_switch_vertex_mm=float(length(switched-initial).max()*1000.))
 print('IK test',result,flush=True)
 writej(TMP/(label+'_ik.json'),result)
 return result
if __name__=='__main__':
 mode,name=sys.argv[-2:]
 if mode=='pose':test_ik(name)
 if mode=='probe':experiment(name)
