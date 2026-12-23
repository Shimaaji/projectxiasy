"""顾安涯 · 匹配手腕与脚踝 IK
在姿态模式选中要匹配的一侧手臂或腿上的任意骨，再从文本编辑器运行。
脚本将目标和弯曲极点移到当前 FK 位置。每条链使用骨架属性独立切换。
不改变已激活的动作，不写磁盘。建议在静置绑定或托腮单帧工程上使用。
"""
import bpy,math
from mathutils import Vector,Matrix
CHAINS={'arm':('upper_arm','forearm','hand','elbow','腕'),'leg':('thigh','shin','foot','knee','踝')}
IKC='双节 · 拖动';ORIENT='末端 · 朝向'
def chain(limb,side):
 a,b,c,d,w=CHAINS[limb]
 tail='.'+side
 return a+tail,b+tail,c+tail,'IK.'+c+tail,'Pole.'+d+tail,('左' if side=='L' else '右')+w+' IK'
def sync(r):r.update_tag();bpy.context.view_layer.update()
def place(r,limb,side):
 a,b,c,h,pole,key=chain(limb,side)
 A,B,C,T,P=[r.pose.bones[n] for n in (a,b,c,h,pole)]
 start,mid,tip=A.head.copy(),B.head.copy(),B.tail.copy()
 d=(tip-start).normalized()
 n=mid-start-d*(mid-start).dot(d)
 if n.length<.00005:n=Vector((0,.1 if limb=='arm'else -.1,0))
 n.normalize()
 m=C.matrix.copy();m.translation=tip;T.matrix=m
 q=P.matrix.copy();q.translation=mid+n*(.241 if limb=='arm'else .311);P.matrix=q
 x,z=A.matrix.col[0].xyz,A.matrix.col[2].xyz
 angle=math.atan2(n.dot(z),n.dot(x))
 sync(r)
 return angle
def match(r,limb,side,enable=True):
 a,b,c,h,pole,key=chain(limb,side)
 if r[key]>.0001:raise ValueError('请先用 FK 摆放，再作匹配。'+key)
 q=place(r,limb,side)
 r.pose.bones[b].constraints[IKC].pole_angle=q
 if enable:r[key]=1.
 sync(r)
 return q
def selected():
 r=bpy.context.scene.objects['GuAnya_Rig']
 active=r.animation_data
 if active and (active.action or any(len(t.strips)>0 and not t.mute for t in active.nla_tracks)):
  raise ValueError('请在无激活动作的绑定母版或原画单帧上匹配。')
 keys={b.name for b in r.pose.bones if b.select}
 pairs=[]
 for limb in CHAINS:
  for side in ['L','R']:
   *names,prop=chain(limb,side)
   if set(names)&keys and r[prop]<.0001:pairs.append((limb,side))
 if not pairs:raise ValueError('请在姿态模式选中一条尚未切换到 IK 的手臂或腿。')
 r.data.collections_all['10  手脚 IK 与极向'].is_visible=True
 for limb,side in pairs:
  match(r,limb,side);print('已匹配',chain(limb,side)[-1])
if __name__=='__main__':selected()
