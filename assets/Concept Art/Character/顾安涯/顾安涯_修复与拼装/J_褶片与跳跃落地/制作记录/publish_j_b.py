"""Deliver a rig plus independent copies of the chosen actions. No external resources on playback."""
from pathlib import Path
import bpy,sys,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_j_b import *
from package_b import note,defaults
import stage_b
from select_j import sync
from shoot_h import aim
WJ=Path(__file__).resolve().parent
def intro(k):
 what='动作库　/　A-Pose' if k=='rest' else '高抬膝跑步　/　I 02 复查'if k=='run' else CN[k]
 show='当前为绑定静姿。选中骨架，从动作编辑器里选择动作后可运行文本 04。'if k=='rest'else '直接按空格播放，Shift 加左方向键回到开头。数字键盘 0 可以进出相机。'
 return f'''顾安涯　/　J　　　{what}

{show}
每份文件都带着完整的 26 个动作和 19 张图像，画面可直接渲染，无需外部模拟缓存。
角色朝向 −Y，.L 是她的左侧。时间轴每秒 30 帧，标记标出蓄力、接地和回稳。

▎重点帧
J 01   轻跳与双脚落地　　　27 蹬离　34 腾空　40 接地　47 缓冲
J 02   前跃与错步落地　　　38 提左膝　46 左脚着地　48.5 右脚接地　52 压低
J 03   侧跳与重心回收　　　34 腾空　40 右脚着地　42 左脚接地　47 缓冲
J 04   下蹲与起身　　　　　47 下蹲　75 移重心　83 再次下压　106 起身
J 05   连续弹跳接蹲停　　　25 小跳　33 落地　43 再起跳　57 落地　89 蹲停
I 02   轻快跑步　　　　　　7 与 17 左右换腿，可对照两边的百褶

▎查看裙褶
选中“06 百褶裙 · 18 道”，在修改器“J · 百褶裙随动展开”中拖动“展开修正”。
默认 1。调到 0 可以对照同一动作、同一时刻的旧蒙皮。对照后请恢复 1。
切到 J · 衣发近景 可沿髋部跟拍。要看发尾，用 J · 背斜。

▎切换动作
选中 GuAnya_Rig，打开摄影表的动作编辑器。选好动作后，可手动运行文本 04 同步范围。
用文本 02 可将源动作另存为带惯性的曲线副本。更多操作见文本 01。
'''
def instructions():
 return '''顾安涯　/　衣发与动作

J 01 至 J 05 随动作保存身体、表情、接触让位和惯性曲线。保持两个实时开关关闭。
拖帧、倒放或只渲染其中一帧都能看到完整效果。落地后的空余时间保留给发尾和裙边。
H 的表演以及 I 的五组移动动作仍在。I 步行和跑步的末尾留一帧衔接，播放时跳过。

源 J 开头的动作保留手脚、提膝支撑、前襟让位、发尾下垂、气流和接触修正。
打开骨架上的长发实时、服装实时，从第 1 帧顺播。调整惯性后，可用文本 02 记录副本。
物理预览依赖播放历史。大幅改变姿态后要重新核对原动作里记下的肩袖、腰背和裙摆让位。

百褶裙的 18 个分区各自按实际跨度展开。裙脚内折边跟随外侧，展开后继续传递材质法向。
修正排在骨架之后、笔触和光带之前，适用于这里的旧动作和新动作。请保留 18,144 个顶点的顺序。
改变拓扑需要重建褶片数据。导入游戏引擎时，Blender 的修改器不会自动变成引擎里的布料求解。

文本 02   将衣发写入动作副本，当前 .blend 在内存中保留源动作，不写磁盘。
文本 03   匹配当前手脚的 IK。改动前可复制动作。
文本 04   在动作编辑器选好动作后使用，设置标记、实时开关、镜头和播放范围。
'''
def camera_bank():
 for name,az in [('动作主镜头',27),('正面',0),('侧面',88),('背斜',146),('衣发近景',-49)]:
  c=stage_b.camera('J · '+name,az,2250.,6.,pos=(0.,0.,985.))
  if name=='衣发近景':
   c.constraints[0].subtarget='hips'
   aim(c,(0.,-28.,93.),1235.,az,6.,0,0,w=1200,H=1440)
def context():
 assert len(bpy.data.actions)==26 and len(s.objects)>115
 camera_bank()
 defaults()
 note('01  动作与物理',instructions())
 note('04  同步播放范围与开关.py',(WJ/'select_j.py').read_text('utf-8'))
 r=ob[RIG];r['操作入口']='先看文本 00。选择动作后，文本 04 可设置镜头、标记、播放范围和实时开关。'
 for col in bpy.data.collections:
  if col.name.endswith('校服 · I'):col.name=col.name[:-1]+'J'
 m=ob[piece['skirt']].modifiers[1];m.show_expanded=True
 assert m.properties.inputs.Socket_1.value==1. and not list(m.node_warnings)
 s.render.fps=30;s.sync_mode='NONE';s.render.fps_base=1.
 bpy.context.preferences.filepaths.save_version=0
 bpy.context.view_layer.update()
def setup_view(k):
 r=ob[RIG];ground=ob[stage_b.FLOOR]
 if k=='rest':
  choose(r,None);live_mode(r,False)
  reset_offsets(r,dict(controls=configuration(s)));pose(r)
  for name in FACE:r[name]=0. if name=='轻眨眼'else 1.
  r['裙褶让位']=1.;r['肩背托发']=1.
  s.frame_start=1;s.frame_end=150;s.timeline_markers.clear()
  ground.hide_render=True;ground.hide_set(True)
  s.camera=ob['H 10 · A 姿正面'];s.render.resolution_x=1350;s.render.resolution_y=2400
  for a in bpy.context.screen.areas:
   if a.type=='VIEW_3D':
    sp=a.spaces.active;sp.camera=s.camera
    sp.region_3d.view_perspective='ORTHO'
  tag='动作库'
 else:
  activate(k);sync()
  if k=='run':
   for f,label in [(7,'右侧褶面展开'),(17,'左侧褶面展开')]:s.timeline_markers.new(label,frame=f)
  tag='高抬膝跑步' if k=='run' else CN[k]
 s.name='顾安涯 · J · '+tag
 s.render.filepath='//渲染/J_'+tag+'_'
 note('00  顾安涯 · 先看这里',intro(k))
 r.update_tag();frame(1);bpy.context.view_layer.update()
 assert bpy.context.view_layer.objects.active==r
def deliver(items):
 context()
 for k in items:
  setup_view(k)
  path=release()/namefile(k)
  assert path.resolve().is_relative_to(release().resolve())
  path.parent.mkdir(exist_ok=True,parents=True)
  save(path)
  print('saved',path.name,round(path.stat().st_size/1.e6,1),'MB',flush=True)
if __name__=='__main__':
 items=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
 deliver(items or ['rest',*KEYS,'run'])