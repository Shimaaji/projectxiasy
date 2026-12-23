"""Package the checked A-pose. Run on a separate .blend containing the F hair."""
import bpy,numpy as np,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import *
from scene_gu import camera_aim,K,Vector
from install_f import save_f
from collision import arr
FNAME='顾安涯_F_校服_A-Pose.blend'
def rgb(a):
 c=np.array(a)/255.
 return [*np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4),1.]
def code(k):
 if k.startswith('22 贴'):return (228,133,88)
 if k.startswith('24 '):return (182,114,85)
 if k.startswith('22 眉'):return (172,174,92)
 if k.startswith('22 刘海'):
  pal=[(229,207,142),(223,175,119),(204,143,121),(228,188,94),(194,193,130),(168,193,136),(203,196,144)]
  q=np.array(pal[int(k[6:8])-1],dtype=float)
  return q*(1.06 if '分梢' in k else .95)
 if k.startswith('23 '):return (61,169,162)
 if k.startswith('26 耳'):return (222,91,132)
 if k.startswith('26 '):return (149,121,180)
 if k.startswith('21 '):return (145,162,179)
 if k.startswith('20 '):return (92,90,82)
 return (119,139,153)
def regroup():
 C=bpy.data.collections
 fan=C['03.02 刘海'];long=C['03.03 鬓发'];tips=C['03.04 长鬓发']
 assert len(fan.objects)==14 and len(long.objects)==4 and len(tips.objects)==7
 for ob in list(long.objects):
  fan.objects.link(ob);long.objects.unlink(ob)
 for ob in list(tips.objects):
  if ob.name.startswith('23 '):
   long.objects.link(ob);tips.objects.unlink(ob)
 fan.name='03.02 前脸刘海';long.name='03.03 中分长束';tips.name='03.04 耳下细发'
 for coll,name,tag in [(fan,'前脸刘海','COLOR_03'),(long,'中分长束','COLOR_04'),(tips,'耳下细发','COLOR_06')]:
  coll.color_tag=tag
  for ob in coll.objects:ob['分区']=name
 assert len(fan.objects)==18 and len(long.objects)==2 and len(tips.objects)==5
 for obj in bpy.context.scene.objects:
  if obj.type!='MESH':continue
  if obj['分类']!='hair':continue
  obj.color=rgb(code(obj.name))
  if not obj.get('发束纵向段数'):continue
  w,h=int(obj['发束横向段数']),int(obj['发束纵向段数'])+1
  me=obj.data
  v=arr(me.vertices,'co',3,np.float32)
  assert len(v)==w*h+2 and np.isfinite(v).all()
  c=v[:h*w].reshape(h,w,3).astype('d').mean(1);s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
  length=s[-1];s=np.r_[np.repeat(s/length,w),0.,1.]
  obj['中心线长度_mm']=round(1000.*length,2)
  obj['发流说明']='弧长百分比。发根 0–14%，中段 14–76%，发梢 76–100%。'
  if obj.name.startswith('22 贴'):obj['发根对应']='22 刘海 07' if obj.name.endswith('L') else '22 刘海 01 · 分梢A'
  elif obj.name.startswith('24 '):obj['发根对应']='22 贴脸弧.'+obj.name[-1]
  elif obj.name.startswith('23 '):obj['发流说明']='单一闭合网格，从双拱到胸前发尖。可选发根、中段与发梢。'
  for key,mask in [('发根',s<=.14),('中段',(s>.14)&(s<.76)),('发梢',s>=.76)]:
   vg=obj.vertex_groups[key];vg.remove(list(range(len(v))))
   vg.add(np.flatnonzero(mask).tolist(),1.,'REPLACE')
  obj.vertex_groups.active_index=0
  assert all(len(v.groups)==1 for v in me.vertices)
  me.update()
def cameras(s):
 C=bpy.data.collections['06 观察相机']
 for title,az,code,d in [('13 刘海正面',0,'bangFront',-38.),('14 刘海左侧',90,'bangLeft',-4.),('15 刘海右侧',-90,'bangRight',-4.)]:
  name='取景 · '+title
  cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));C.objects.link(cam)
  cam.data.type='ORTHO';cam.data.show_passepartout=True;cam.data.passepartout_alpha=.9
  camera_aim(cam,(0.,d/1.338,(1629.35-260.)/1.338),534./1.338,az,0.,1882,3344)
  cam['取景代号']=code
  cam.data.display_size=.085
  cam.hide_render=True
def ui(s):
 for ob in list(bpy.context.selected_objects):ob.select_set(False)
 bpy.context.view_layer.objects.active=bpy.data.objects['22 刘海 04']
 for sc in bpy.data.screens:
  if not sc.name.startswith(('Layout','Modeling')):continue
  for ar in sc.areas:
   if ar.type!='VIEW_3D':continue
   sp=ar.spaces.active;rv=sp.region_3d;rv.view_perspective='ORTHO'
   rv.view_rotation=Vector((0,1,0)).to_track_quat('-Z','Y')
   rv.view_location=Vector((0.,-20.,(1629.35-277.)/1.338))*K
   rv.view_distance=.835
   sp.overlay.show_ortho_grid=False;sp.overlay.show_extras=False
   if sc.name.startswith('Layout'):
    sp.shading.type='MATERIAL'
    sp.shading.use_scene_world=True
    sp.shading.use_scene_lights=False
    sp.shading.show_object_outline=False
   else:
    rv.view_location=Vector((0.,-20.,(1629.35-208.)/1.338))*K
    rv.view_distance=.596
    sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='OBJECT'
    sp.shading.show_specular_highlight=False;sp.shading.show_object_outline=False
    sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
    sp.shading.curvature_ridge_factor=.45;sp.shading.curvature_valley_factor=.71
    sp.overlay.show_text=True
 s.render.filepath='//我的渲染/顾安涯_F_校服_A-Pose.png'
def notes(s):
 s.name='顾安涯 | F · 校服 A-Pose'
 s['工作版本']='F · 前脸刘海与中分长束 · 校服 A 姿'
 s['光色切换']='场景属性 > 自定义属性 > 原画光色。0 为基础色，1 为设定光色。两端共用 F 版发材质。'
 s['发束分区']='03.02 前脸刘海 18 件，03.03 中分长束 2 件，03.04 耳下细发 5 件。'
 s['供图核对']='Layout 为材质近景，Modeling 为分束色。取景 13、14、15 分别为正面和左右侧面。'
 t=bpy.data.texts['00  顾安涯 · 阅读我']
 t.clear();t.write("""顾安涯   /   F   /   校服 A 姿

布局 Layout　默认材质近景。首次载入需等待着色器编译。按数字键盘 0 进入全身相机，F12 看分色和合成描边。
建模 Modeling　按对象显示发束分色。淡黄是主刘海和分梢，橙色是贴脸短束，棕色是鬓角，青色是两条长束。

在大纲视图展开「03 头发」。
03.02 前脸刘海　18 个独立网格，含贴脸短束和鬓角。右键集合选择对象，再按数字键盘 / 可单独查看，再按一次返回。
03.03 中分长束　左右各一整束，由发顶形成双拱，沿耳前连续落到胸前。
03.04 耳下细发　长束的次级细缕，分叉位置在耳下。
03.05 到 03.08 为后发、枕下内层、外发与发尾细缕。03.01 是头发内底。

「06 观察相机」中选中相机后按 Ctrl 加数字键盘 0。13 是刘海正面，14 是角色左侧，15 是右侧。01 是全身正面。
01 已打包 A 姿设定图，默认关闭。在相机数据属性里打开背景图像可做半透明叠对。F12 不会渲染背景图。

编辑发束时可在顶点组里选发根、中段、发梢。UVMap 是独占底色和光泽。矩形是复用的发流坐标，发根 V=1，发梢 V=0。
发色材质中的「发流与层次」提供发束阴影、发冠高光、顺发细纹、内层透光与发缘反光等控制。
场景自定义属性「原画光色」在基础与原画光色之间过渡。材质使用自发光分色。主光方向在「全身共用光向」内，普通灯不会直接改变亮度。
刘海投影和相邻遮光按本版静态 A 姿计算。大幅改动发束位置后需要重算。全套贴图和全身设定图已打包。
发束引导 .hairmesh 是另存的可编辑控制曲线。造型、UV、贴图、材质和分区以这里保存的 Blender 网格为准。
本版未绑定、无动作及物理。校服为组合表面，没有独立的整套服下身体。
""")
def run():
 s=bpy.context.scene
 assert len(s.objects)==113 and len([im for im in bpy.data.images if im.packed_file])==15
 regroup();cameras(s);ui(s);notes(s)
 bpy.context.view_layer.update()
 save_f(DEST/FNAME)
if __name__=='__main__':run()
