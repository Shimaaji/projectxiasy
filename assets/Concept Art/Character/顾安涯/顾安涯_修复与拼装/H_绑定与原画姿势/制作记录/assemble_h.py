"""Publish one scene per entry point, retaining an independently editable rest rig in all scenes."""
import os,sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ik_h import *
from delivery_h import *
from still_h import tests
from inertia_h import SWITCH
from mathutils import Euler
order={'A':0,'P':0,'G':1,'T':2}
def text_block(name,string):
 a=bpy.data.texts.new(name);a.write(string);a.use_fake_user=True;a.use_module=False;a.cursor_set(0,character=0)
 return a
def guide(k,r):
 base={'A':'无激活动作。模型保持原来的 A-Pose，长发和服装都开启了实时响应。','P':'无激活动作。已摆出原画手势。左手食指靠近下巴，右手自然落在身后。可直接继续调整。','G':'当前加载 H 01。第 19 帧闭眼，第 82 帧托腮，第 94 帧露出齿白，第 115 帧可停下看原画姿势。','T':'当前加载 H 02。左右移重心时保持脚底落地。第 145 帧接回第 1 帧，制作循环用第 1 至 144 帧。'}[k]
 for a in list(bpy.data.texts):bpy.data.texts.remove(a)
 text_block('00  顾安涯 · 先看这里',f"""顾安涯   /   H      {TITLE[k]}

{base}

▎看模型
材质预览或 F12 可以看到发内挑染、虹膜、唇色和制服笔触。默认使用正面相机。
主图按立绘的长焦取景，A-Pose 用正交相机。数字键盘 0 切换相机与工作视图。
相机集合保留上一版 A 姿取景。H 开头的机位供当前版本使用。
场景自定义属性保留光色、发内挑染、瞳底紫光、瞳面映光、鞋袜与褶面调节。
角色校服原图和 A-Pose 正面图已打包，图像编辑器可以直接选择。

▎改姿势
选中 GuAnya_Rig。用 Shift + Alt + Z 开启叠加层。
Ctrl + Tab 进入姿态模式。骨架数据属性中按区域切换骨骼集合。红、蓝分左右，角色左手在正面画面的右边。
root 移动全身，hips 控制重心。手指从 .01 到 .03，拇指到小指可单独调整。forearm.roll 控制袖口和前臂旋转。
骨架的对象属性中，轻眨眼、眉梢、笑意、微露齿分别调整四个表情通道。静帧可直接拖动。
动作文件中这些值已有关键帧。若要重画，请先复制动作，或从无动作的母版开始。
西装随动、裙褶让位、肩背托发默认为 1。关掉后能看清各自的修形作用。

▎手脚拖动
两份静帧都已把手脚 IK 控制器对准当前姿势。默认使用 FK。
在骨架数据中打开『10  手脚 IK 与极向』，把相应腕或踝的 IK 值从 0 设成 1。
移动 IK.hand 或 IK.foot 控制末端。Pole 控制肘、膝弯曲方向。手腕位置落在袖口，手掌转轴稍向前。
若自己改过 FK，先在无动作工程的姿态模式选中对应肢体，手动运行文本 03 重新匹配。
不要把四个开关直接套到正在播放的 FK 动作上。伸直的手臂和腿没有额外拉伸。

▎衣发和动作
见文本 01。日常播放和 F12 无需执行脚本。
本版保留 115 件角色网格和可编辑四边面。材质与物理在 Blender 中制作，其他引擎需要重新适配。
""")
 text_block('01  动作与物理',"""H 01 与 H 02     /     30 帧每秒

单独的动作工程打开就能顺播或拖帧。空格播放，Shift + 左方向键回到开头。
H 开头的动作已记录衣发偏移。两项实时开关都关闭时读取这些曲线。
源 01 和源 02 是同一套身体和表情，保留手调发形。打开两项实时开关，从首帧顺播可重算。
把两个模式混合时，头发和服装独立选择各自的来源，偏移不会重复叠加。
骨架对象的后发、耳前、裙褶和下摆四个摆幅可在 0 与 1 之间调节。0 保留身体跟随和手调外形。
控制曲线分组中，惯性前缀是附加位移，原来的骨骼变换仍可分别编辑。

H · 衣发求解 读取腰胯、胸廓与头部的实际运动，将惯性分成切向和径向，再由分区弹簧求解。
手动移动角色请用 root 骨。保留原始米制比例，不要把求解点、参考与控制器形状一起移动。
顺序播放依赖模拟区缓存。反复拖帧、乱序渲染或倒放请使用 H 版曲线。
新动作可在文本编辑器运行 02，生成包含附加运动的副本。脚本不会自动保存。
循环动作需要一个与开头匹配的终止帧，烘焙时会预热。实时从静止起步，首圈与预热结果有细微差别。

骨架上的修形和幅度限制用于减轻常见接触。新的大跨步、弯腰、落座或高速旋转需要重新检查。
尤其是袖口经过耳前长发、颊侧与食指、裙侧与手背的位置。细节和检查范围见同目录使用说明。
""")
 for name,filename in [('02  将衣发写入动作副本.py','inertia_h.py'),('03  匹配所选手脚的 IK.py','ik_tools.py')]:
  text_block(name,(W/filename).read_text(encoding='utf-8'))
def cameras():
 C=collection('06.1 H · 原画与动作',bpy.data.collections['06 观察相机'])
 shots=[
 ('H 01 · 原画正面',tests['hero'][1]),('H 02 · 浅笑',((7,-55,1468),455,1.8,2.4,0,3520)),
 ('H 03 · 肩袖与手势',((6,-35,1313),794,2.7,2.15,0,4360)),
 ('H 04 · 左前侧',((0,-5,1281),851,42,2,0,3980)),
 ('H 05 · 右前侧',((0,-5,1281),851,-39,2,0,3980)),
 ('H 06 · 转身',((0.,-6.,820),1752,0,4.35,0,6000)),
 ('H 07 · 后发与裙摆',((0.,0.,820),1734,180,0)),
 ('H 08 · 右侧',((0,-4,823),1736,-90.,0)),('H 09 · 左侧',((0,-4,823),1736,90.,0)),
 ('H 10 · A 姿正面',((0.,0.,825),1754)),('H 11 · A 姿眉眼',((0.,-6.,1490),393,0,1.))]
 for name,view in shots:
  m=bpy.data.cameras.new(name);cam=ob.new(name,m);C.objects.link(cam)
  aim(cam,*view,w=1080,H=1920);m.display_size=.085;m.passepartout_alpha=.92
  cam.hide_render=True;cam.hide_set(True)
def images():
 a=bpy.data.images.load(str(ART/'原画参考'/'顾安涯（校服）.png'),check_existing=False)
 a.name='参考 · 顾安涯校服立绘';a.pack();a.use_fake_user=True
def paths(k):
 rel='//../' if order[k] else '//'
 for a in bpy.data.images:
  if a.source!='FILE':continue
  root='对照/原画参考' if a.name.startswith('参考') else '贴图'
  path=root+'/'+a.filepath.replace(chr(92),'/').rsplit('/',1)[-1]
  assert (OUT/path).is_file(),path
  assert a.packed_file is not None,a.name
  a.filepath_raw=rel+path
  for packed in a.packed_files:packed.filepath=a.filepath
def set_ui(r,k):
 s.camera=ob[{'A':'H 10 · A 姿正面','P':'H 01 · 原画正面','G':'H 01 · 原画正面','T':'H 06 · 转身'}[k]]
 s.render.resolution_x=1350;s.render.resolution_y=2400;s.render.resolution_percentage=100
 s.render.filepath='//渲染/H_'+k+'_'
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.render.use_file_extension=True
 s.render.threads_mode='AUTO';s.render.use_persistent_data=False;s.cycles.device='CPU';s.cycles.samples=10
 s.sync_mode='NONE' if k in ('A','P') else 'FRAME_DROP'
 s.name='顾安涯 | H · '+TITLE[k]
 s['工作版本']='H · 眉眼、托腮手势与衣发物理'
 s['状态']='已绑定 · '+TITLE[k]
 s['供图核对']='H 01 全身长焦，H 02 至 H 05 核对表情与袖口，H 06 至 H 09 核对动作，H 10 与 H 11 为 A 姿。'
 s['说明']='Shift + Alt + Z 显示骨架。GuAnya_Rig 的对象自定义属性内调节表情和衣发，详见文本 00。'
 s['表情与衣发']='在骨架 GuAnya_Rig 的对象自定义属性中调整。'
 r['操作入口']='选骨架，Shift + Alt + Z 显示控制器，Ctrl + Tab 进入姿态模式。使用说明在文本 00。'
 r['正面']='角色朝 -Y，.L 是角色左侧。移动整个人请用 root。'
 select(r)
 for bone in r.pose.bones:bone.select=False
 r.data.bones.active=r.data.bones['hips']
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='TEXT_EDITOR':area.spaces.active.text=bpy.data.texts['00  顾安涯 · 先看这里']
   if area.type=='PROPERTIES'and screen==bpy.context.screen:area.spaces.active.context='OBJECT'
   if area.type!='VIEW_3D':continue
   v=area.spaces.active;reg=v.region_3d
   if not reg:continue
   v.clip_start=.002;v.clip_end=70;v.lens=50
   v.overlay.show_overlays=screen!=bpy.context.screen
   v.overlay.show_extras=False;v.overlay.show_relationship_lines=False
   v.overlay.show_floor=False;v.overlay.show_axis_x=False;v.overlay.show_axis_y=False;v.overlay.show_axis_z=False
   v.overlay.show_cursor=False;v.overlay.show_bones=True
   v.shading.color_type='TEXTURE';v.shading.light='FLAT'
   reg.view_rotation=Euler((math.pi/2,0.,0.)).to_quaternion()
   reg.view_location=Vector((0.,0.,.823));reg.view_distance=2.09;reg.view_perspective='ORTHO'
   if screen==bpy.context.screen:
    v.shading.type='MATERIAL';v.camera=s.camera
    if k!='A':
     reg.view_perspective='CAMERA';reg.view_camera_zoom=2.5;reg.view_camera_offset=(0.,0.)
def write():
 mkdir();z=readj(archive);r=ob[RIG]
 ar=r.data
 bpy.data.collections['顾安涯  |  校服 · A 姿势'].name='顾安涯  |  校服 · H'
 cameras();images()
 for k in 'APGT':
  take=order[k]
  rest(r,z,k=='P')
  for limb,side in LIMBS:match(r,limb,side,False)
  if take:action(r,z,take)
  guide(k,r);mark(take);paths(k)
  set_ui(r,k)
  frame(1);bpy.context.view_layer.update()
  save(POSES[k])
if __name__=='__main__':write()
