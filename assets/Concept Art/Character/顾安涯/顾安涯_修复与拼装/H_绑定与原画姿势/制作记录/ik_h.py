"""Optional limb handles and pole controls for static editing. Raw FK actions remain the default."""
import sys,bpy,os,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animate_h import *
from ik_tools import *
LIMBS=[(x,y)for x in ['leg','arm']for y in ['L','R']]
def setup(r):
 sel=collection('07.3 控制器形状',r.users_collection[0])
 ar=r.data;ac=ar.collections.new('10  手脚 IK 与极向')
 select(r);bpy.ops.object.mode_set(mode='EDIT')
 for limb,side in LIMBS:
  a,b,c,h,pole,key=chain(limb,side);bones=ar.edit_bones
  t=bones.new(h);t.parent=bones['root'];t.use_deform=False
  x=bones[c];t.head=bones[b].tail.copy();t.tail=t.head+(x.tail-x.head).normalized()*.097;t.align_roll(x.z_axis);ac.assign(t)
  g=bones.new(pole);g.parent=bones['root'];g.use_deform=False
  top=bones[a].head;joint=bones[b].head;end=bones[b].tail
  ax=(end-top).normalized();l=(joint-top)-ax*(joint-top).dot(ax)
  g.head=joint+l.normalized()*(.241 if limb=='arm'else .311);g.tail=g.head+Vector((0,.047,0));g.align_roll(Vector((0,0,1)));ac.assign(g)
 bpy.ops.object.mode_set(mode='OBJECT')
 for limb,side in LIMBS:
  a,b,c,h,pole,key=chain(limb,side)
  for k in [h,pole]:
   ar.bones[k].color.palette='THEME02' if side=='L' else 'THEME09'
   r.pose.bones[k].lock_scale=(True,True,True)
  set_prop(r,key,0.,'0 用骨骼旋转，1 用 '+h+' 位置与旋转、'+pole+' 弯曲方向。')
  q=r.pose.bones[b].constraints.new('IK');q.name=IKC;q.target=r;q.subtarget=h
  q.use_stretch=False;q.chain_count=2;q.iterations=256;q.pole_target=r;q.pole_subtarget=pole
  driver(q,'influence','a',{'a':prop_var(r,key)})
  w=r.pose.bones[c].constraints.new('COPY_ROTATION');w.name=ORIENT;w.target=r;w.subtarget=h;w.mix_mode='REPLACE'
  driver(w,'influence','a',{'a':prop_var(r,key)})
 sync(r)
 for limb,side in LIMBS:match(r,limb,side,False)
 ac.is_visible=False
 return ac
def mat(a):return np.array(a.matrix)
def diff(r,limb,side):
 a,b,c,h,pole,key=chain(limb,side);A,B,C=[r.pose.bones[q]for q in [a,b,c]]
 r[key]=0.;sync(r);p=place(r,limb,side)
 orig=[mat(q)for q in [A,B,C]];v=B.tail.copy()
 q=B.constraints[IKC]
 r[key]=1.
 def radtest(rr):
  while rr<-math.pi:rr+=2*math.pi
  while rr>math.pi:rr-=2*math.pi
  q.pole_angle=rr;sync(r)
  errs=[]
  for j,x in enumerate([A,B,C]):
   U=mat(x);err=np.linalg.norm(U[:3,3]-orig[j][:3,3])*1000
   ang=(Matrix(orig[j]).to_quaternion().rotation_difference(x.matrix.to_quaternion())).angle
   errs.extend([err,math.degrees(ang)])
  return np.array(errs[1:]+[(v-B.tail).length*1000.])
 print(key,'relative',round(p,3),'target',r.pose.bones[h].head)
 print(*[radtest(t).round(3)for t in [0.,p,-p,math.pi+p,math.pi-p]])
 r[key]=0.;sync(r)
if __name__=='__main__':
 z=readj(archive);r=ob[RIG];ac=setup(r)
 for take in [False,True]:
  rest(r,z,take)
  for limb,side in LIMBS:diff(r,limb,side)
