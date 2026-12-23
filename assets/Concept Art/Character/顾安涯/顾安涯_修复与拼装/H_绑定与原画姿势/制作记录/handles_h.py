"""Wire controls. Hidden curve prototypes do not contribute to the hero mesh or any render."""
import bpy,math
from pathlib import Path
import numpy as np
from mathutils import Vector
def oval(a,b,axis=1,p=(0,0,0),n=32,tilt=0):
 r=np.linspace(0,2*math.pi,n+1)
 p=np.array(p,dtype=float)
 arr=np.zeros((len(r),3))
 ax,ay=[k for k in range(3) if k!=axis]
 arr[:,ax]=a*np.cos(r);arr[:,ay]=b*np.sin(r)
 arr[:,axis]=tilt*arr[:,ay]
 return (arr+p).tolist()
def diamond(s):
 return [[[s,0,0],[0,s,0],[-s,0,0],[0,-s,0],[s,0,0]],[[s,0,0],[0,0,s],[-s,0,0],[0,0,-s],[s,0,0]],[[0,s,0],[0,0,s],[0,-s,0],[0,0,-s],[0,s,0]]]
def box(w,d,a,b):
 def loop(z):return [[-w,a,z],[w,a,z],[w,b,z],[-w,b,z],[-w,a,z]]
 return [loop(d),loop(-d)]+[[[x,y,-d],[x,y,d]]for x in [-w,w]for y in [a,b]]
def line_shape(C,name,paths):
 c=bpy.data.curves.new('线框 · '+name,'CURVE')
 c.dimensions='3D';c.resolution_u=1
 for path in paths:
  sp=c.splines.new('POLY')
  sp.points.add(len(path)-1)
  for p,xyz in zip(sp.points,path):p.co=(*xyz,1.)
 o=bpy.data.objects.new('形状 · '+name,c)
 C.objects.link(o);o.hide_render=True;o.hide_select=True;o.hide_set(True);o.display_type='WIRE'
 return o
def assign(r):
 C=r.users_collection[0].children['07.3 控制器形状']
 q={}
 def setshape(n,k,strokes,local=False,width=1.45):
  if k not in q:q[k]=line_shape(C,k,strokes)
  b=r.pose.bones[n]
  b.custom_shape=q[k];b.use_custom_shape_bone_size=local
  b.custom_shape_wire_width=width
 setshape('root','整体',[oval(.29,.256,2),[(-.058,.246,0),(0,.324,0),(.058,.246,0)],[(0.,-.28,0.),(0.,-.226,0.)],[(-.314,0.,0.),(-.27,0.,0.)],[(.314,0.,0.),(.27,0.,0.)]],width=2.4)
 for name,w,d,a in [('hips',.172,.141,.017),('spine',.146,.114,.036),('chest',.154,.131,.027),('upper_chest',.163,.126,.064),('neck',.062,.055,.017),('head',.148,.142,.204)]:
  point=(0,a,0)
  setshape(name,name,[oval(w,d,1,point,40,-.088),[(0,a-.088*d,d),(0,a+.036-.088*d,d)],[(w,a,0.),(w+.018,a,0.)],[(-w,a,0.),(-w-.018,a,0.)]],width=2.1)
 for n,b in r.pose.bones.items():
  tag=n.split('.')[0]
  if tag=='IK':
   if n.startswith('IK.foot'):
    setshape(n,'脚踝 IK',box(.065,.038,-.035,.185),width=2.18)
   else:setshape(n,'手腕 IK',box(.047,.034,-.014,.098),width=2.18)
  elif tag=='Pole':setshape(n,'极向',diamond(.039),width=2.)
  elif tag in ['thumb','index','middle','ring','pinky']:
   setshape(n,'指节',[[(0,0,0),(-.132,.34,0),(0,.94,0),(.132,.34,0),(0,0,0)],[(0,0,0),(0,.31,.085),(0,.94,0)]],True,1.36)
  elif tag in ['upper_arm','forearm','thigh','shin','hand','clavicle','toe','foot']:
   if 'roll' in n:
    setshape(n,'手臂扭转',[oval(.047,.045,1,(0,.066,0)),[(0,.066,.045),(.007,.082,.045)]])
   else:
    a=.066 if tag in ('thigh','shin') else .094 if tag in ('upper_arm','forearm') else .13
    c=.88 if tag=='forearm' else .97
    setshape(n,tag,[[(0,0,0),(-a,.24,0),(0,c,0),(a,.24,0),(0,0,0)],[(0,0,0),(0,.24,a),(0,c,0),(0,.24,-a),(0,0,0)]],True,1.5)
  elif tag in ['locks','cascadeL','cascadeR','pleat','jacket']:
   setshape(n,'衣发短柄',diamond(.0098),width=1.32)
 return C
