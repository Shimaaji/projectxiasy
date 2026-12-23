import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
"""Build a new G from the unmodified F master in a fresh Blender process."""
from assemble_g import *
from see_g import cm,camera_aim
import math,hashlib
def cameras(s):
 parent=bpy.data.collections['06 观察相机']
 # Named cameras are framed for the default full-length render. The evidence pages have separate crops.
 for n,tag,a,b,c,h,az,el,tilt in [
 ('16 浅笑与紫瞳','portrait',0,-86,1478,367,0,0,0),
 ('17 原画倾角','portrait_tilt',1.7,-85,1495,420,0,0,-8.39),
 ('18 眼神左侧','iris',42,-77,1478,157,13,0,0),
 ('19 侧面表情','smile',0,-54,1472,333,34,2,0),
 ('20 盾徽绣线','gold',86,-88,1211,143,26,1,0),
 ('21 左袖侧扣','cuff_l',337,-3,933,245,79,21,0),
 ('22 右袖侧扣','cuff_r',-339,-3,933,245,-79,21,0),
 ('23 乐福鞋与袜口','feet',0,-14,144,646,31,16,0),
 ('24 鞋尖与鞋面','loafer',115,-34,111,347,17,26,0),
 ('25 长发内侧','inside',0,95,1108,824,0,0,0),
 ('26 后发与分梢','outside',0,82,1126,1258,175,4,0),
 ('27 西装与裙摆','uniform',0,-13,1031,876,9,2,0),
 ('28 左手戒指','ring_l',380,-10,843,216,4,-4,0)]:
  nm='取景 · '+n
  data=bpy.data.cameras.new(nm);data.type='ORTHO';data.display_size=.045
  cam=bpy.data.objects.new(nm,data);parent.objects.link(cam)
  cam['取景代号']=tag;cam.hide_render=True
  _,pos=cm(a,b,c,h,az,el)
  camera_aim(cam,*pos,1882,3344)
  if tilt:cam.rotation_euler.rotate_axis('Z',math.radians(tilt))
  if tag=='inside':cam['对照']='暂时只显示集合 03 头发，即可正面看发内丝色。'
 for ob in list(parent.objects):
  ob.hide_render=True
  ob.hide_set(False)
  ob.data.display_size=.055
  ob.show_in_front=False
 for scr in bpy.data.screens:
  for area in scr.areas:
   if area.type=='VIEW_3D':
    sp=area.spaces.active
    if scr.name in ['Layout','Modeling']:
     sp.overlay.show_extras=False
def fit_checks(s):
 from mathutils import Vector
 cams={o['取景代号']:o for o in s.objects if o.type=='CAMERA'}
 def fit(tag,fn,scale=1.12,shift=0.,override=None,cut=None):
  cam=cams[tag]
  if override:
   _,pos=cm(0,0,850,2100,*override)
   camera_aim(cam,*pos,1882,3344)
  view=cam.rotation_euler.to_matrix()
  v=np.vstack([arr(o.data.vertices,'co',3,np.float32) for o in s.objects if o.type=='MESH' and fn(o)])
  if cut is not None:v=v[cut(v)]
  p=(v-np.array(cam.location))@np.array(view)
  z=np.ptp(p[:,:2],axis=0)
  center=(p[:,:2].max(0)+p[:,:2].min(0))*.5
  cam.location+=view@Vector((center[0],center[1]+shift,0.))
  cam.data.ortho_scale=max(z[0]*3344./1882.,z[1])*scale
 def foot(o):return o.name[:2] in ['11','12','13','14']
 fit('shoes',lambda o:foot(o) and o.name.endswith('.R'),1.143,.009,(-7.,37.))
 fit('feet',foot,1.131,.023)
 fit('loafer',lambda o:foot(o) and o.name.endswith('.L'),1.14,.016,(32.,18.))
 fit('ring',lambda o:o.name=='03 手.L',1.21,.003)
 fit('ring_l',lambda o:o.get('分类')=='silver',2.16,-.005,(31.,0.))
 fit('tail',lambda o:o.get('分类')=='hair',1.09,.033,cut=lambda v:v[:,2]<1.09)
 fit('inside',lambda o:o.get('分类')=='hair',1.043,-.004)
def notes(s):
 s.name='顾安涯 | G · 校服 A-Pose'
 s['工作版本']='G · 瞳色、浅笑、长发挑染与校服细修'
 s['光色切换']='场景属性 > 自定义属性。原画光色与窗下暖影可单独调整。'
 s['供图核对']='取景 01 对照全身。16–19 看表情，20–22 看盾徽和袖侧，23–24 看鞋袜，25–26 看长发。'
 s['鞋袜说明']='04.01 为脚尖至袜口的双层白短袜。04.02、04.03 分别收纳左、右鞋。'
 for ob in s.objects:
  if ob.type=='MESH':
   assert ob['底色图'] and (TX/ob['底色图']).is_file(),ob.name
   if '另附曲线引导' in ob:ob['另附曲线引导']=ob['另附曲线引导'].replace('_F_','_G_')
   if ob.name.startswith('09 袖扣 '):ob['缝制位置']='贴近袖筒的外侧。与 D 图集中的扣眼和开衩线共用袖筒坐标。'
 t=bpy.data.texts['00  顾安涯 · 阅读我']
 t.clear()
 t.write("""顾安涯   /   G   /   校服 A 姿

Layout 打开材质近景。首次需要等待着色器编译。Modeling 按对象分色，便于检查前脸刘海与长束。F12 默认为正面全身，含合成描边。
在「06 观察相机」点选相机，用 Ctrl + 数字键盘 0 切换。01 相机带有已关闭的 A 姿正面背景图。13–15 看刘海，16–19 看表情，20–22 看校徽和双侧袖扣，23–24 看鞋，25–26 看发内和发梢。
单看发内时，在大纲中右键「03 头发」选取对象，再按数字键盘 / 进入局部视图。单看穿袜的脚时，关闭 04.02 和 04.03 的眼睛与渲染开关。

场景属性 > 自定义属性
原画光色和窗下暖影调节明暗。发内挑染影响内层青蓝、青绿和细缕。瞳底紫光、瞳面映光分别控制虹膜下部的紫光和上方的反光。
褶面明暗、鞋口遮光和皮鞋反光可以单独调节。用材质预览或渲染查看。材质为自发光卡通分色，主光方向在材质的「全身共用光向」节点组内，普通灯不会直接改变亮度。

前额和两侧贴脸短发在 03.02，共 18 个独立物件。03.03 是从双拱落下的两条中分长束，03.04 是耳下细发。分束和引导与 F 一致。
发束的 UVMap 承载独占纹理与挑染。矩形是可复用的顺发坐标，V 从 1 到 0。引导文件只用于曲线编辑，形体、贴图和 UV 以本工程为准。
头颈保留独立眼白材质和口周选区。「15 微笑」分唇心和左右嘴角。J、K、O 等贴图不用作单独显示的最终色。
西装有袖面褶线、背心罗纹、翻领、后腰和袋盖等选区。百褶裙保留 18 道分区，另有内贴边。织物光影与织物反射使用三通道，领口与裙料独立，详见各对象的「织物通道」说明。盾徽底布、金线和包边可以单独选择。
腿部连续延伸到连趾足型。袜口罗纹与袜身分件。每脚的乐福鞋含鞋面内衬、沿条鞋底、低跟、便士带、围缝与后跟压片。

所有贴图和相机对照图已打包。静态造型未绑定，无动作或物理。衣下没有独立的完整人台。刘海投影、袖扣、鞋袜近影和发内遮蔽基于当前 A 姿。大幅改动后需要重新计算。
""")
 t.cursor_set(0,character=0)
def save():
 s=scene
 assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='057235d4c7f97ee525c3792b33c44e21a6ee4e7becd3ca3439e6379905b345cd'
 all_parts()
 remove_orphans()
 bpy.context.view_layer.update()
 assert len(bpy.data.objects['01 头型与颈部'].material_slots)==2
 assert len(bpy.data.objects['01 头型与颈部'].vertex_groups)==6
 assert len([i for i in bpy.data.images if i.source=='FILE' and i.packed_file])==18
 assert len([o for o in s.objects if o.type=='MESH'])==115
 assert s.camera.get('取景代号')=='front' and abs(s.camera.data.ortho_scale-1.7399859)<.00001
 cameras(s)
 fit_checks(s)
 notes(s)
 s.render.filepath='//渲染/顾安涯_G_'
 s.render.use_persistent_data=False
 bpy.context.view_layer.update()
 bpy.context.preferences.filepaths.save_version=0
 path=DEST/'顾安涯_G_校服_A-Pose.blend'
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
 print('Saved G',hashlib.sha256(path.read_bytes()).hexdigest(),path.stat().st_size)
if __name__=='__main__':save()