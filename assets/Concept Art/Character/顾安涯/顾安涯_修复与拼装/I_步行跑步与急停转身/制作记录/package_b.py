"""Install cameras, internal documentation and self-contained tools, then save separate files."""
from pathlib import Path
import os,sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assemble_i import *
import stage_b
def note(text,content):
 t=bpy.data.texts.get(text)or bpy.data.texts.new(text)
 t.clear();t.write(content);t.cursor_set(0,character=0);t.use_module=False
def intro(k):
 if k=='rest':
  label='动作库　/　A-Pose'
  status='未激活动作。保持绑定静姿，长发实时与服装实时默认关闭，方便切到已烘焙动作。'
 else:
  label=CN[k]
  status='时间轴从首帧开始，空格播放，Shift 加左方向键回开头。当前镜头跟随真实位移。'
 return f'''顾安涯   /   I      {label}

{status}
已打包所有图像。播放和渲染无需插件、外部缓存或运行脚本。
材质预览可以看发色和制服，F12 可以看带彩线和足下投影的成片效果。

▎直接看动作
01 从容步行    每周期 32 帧，1.22 米
02 轻快跑步    每周期 20 帧，2.01 米
03 急停回身    第 41 帧制动，50 帧右跟换向，61 帧左脚接重，72 帧收步
04 侧切续跑    第 41 帧制动，49 帧换脚，随后向左约 90 度续跑
05 步行起跑与急停    第 65 帧起跑，130 帧制动，161 帧收步
步行、跑步另有“原地”版本。动作末尾保留了闭环帧，循环时跳过末帧。

▎改变角度
数字键盘 0 进出相机，进入相机后观看大范围位移最方便。
在“I · 演示地面及镜头”内可切换跟随 root 的观察相机。地面格距 0.5 米。
要隐藏辅助物，可切换该集合的视口与渲染开关。地面没有参与身体或衣发变形。

▎改动作
选中 GuAnya_Rig，在摄影表的动作编辑器中选择动作。播放范围与开关可运行文本 04 设置。
按 Shift + Alt + Z 切换叠加层，Ctrl + Tab 进姿态模式。
角色朝 -Y，.L 为角色左侧，.R 为角色右侧。root 控制实际位移及朝向。
保留 H 的手腕、脚踝 IK、眉眼、微露齿笑和控制器。转 IK 请先复制动作，再看文本 03。
'''
def instructions():
 return '''动作与物理　/　30 帧每秒

I 开头   ·   已记录惯性
长发实时和服装实时都关闭，动作内是手脚、表情、发束与服装的可编辑曲线。
常速、拖帧、倒放、单帧渲染都用同一份记录。步行和跑步的“原地”副本只取消根位移。
从容步行用第 1 至 32 帧播放，33 帧回到下一周期的起点。跑步对应 1 至 20 和 21 帧。

源 I 开头   ·   改动作
保留身体、表情、托发和裙褶支撑以及随转向幅度变化的慢摆。两项实时开关打开，
从第 1 帧顺播即可看几何节点响应。实时模拟从静止启动，行进动作的烘焙会预热。
实时版依赖播放历史，跳帧时请使用烘焙副本。H 与源 01、02 为前版动作。

调节方式
选骨架，在物体的自定义属性调整后发、耳前、裙褶、下摆的惯性强度。
这些开关和强度控制附加弹性，手调的接触保护与大幅随动仍留在位置通道。
下肢按四分之一帧采样，脚掌触地与离地另有细分点。
改动大步幅动作后要复查袖子内侧、发梢、裙褶内层及转身时的两腿。

文本 02   ·   将当前动作另存成带惯性曲线的副本
运行后不会写磁盘。保留原动作，切到副本，自动关实时。仅用于单动作，没有 NLA 混合。
若新动作开头不再是完整的匀速步态，请先把动作的“来步周期”属性设为 0。
文本 03   ·   匹配手脚 IK
文本 04   ·   切换动作后可用它设置范围、标记和实时开关
'''.replace('Fast motion 采用身体的四分之一帧采样','下肢按四分之一帧采样')
def utility():
 t=(H_SRC/'制作记录'/'inertia_h.py').read_text('utf-8').replace('顾安涯 H ·','顾安涯 I ·')
 t=t.replace('ok[0]=True','ok[0]=False').replace('and zero velocity.', 'and waits one update for velocity.')
 src=(WI/'bands_i.py').read_text('utf-8')
 t=t.replace('def bake():',src+'\n\ndef bake():')
 t=t.replace("  data=solve(P,seq,rate,a.use_cyclic)",'''  period=0 if a.use_cyclic else max(0,int(a.get("来步周期",0)))
  data=history_warm(seq,period,rate,solve,P,a.use_cyclic)
  data=cohere(P,data,last-first if a.use_cyclic else period,rate)''')
 assert 'data=cohere(P,data' in t
 return t
def defaults():
 for c in bpy.data.collections:
  if c.name.endswith('校服 · H'):c.name=c.name[:-1]+'I'
 note('01  动作与物理',instructions())
 note('02  将衣发写入动作副本.py',utility())
 note('04  同步播放范围与开关.py',(WI/'select_i.py').read_text('utf-8'))
 s.render.fps=30;s.render.fps_base=1.;s.render.resolution_percentage=100
 s.render.use_persistent_data=False;s.render.threads_mode='AUTO';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.render.use_motion_blur=False
 s.cycles.use_denoising=False;s.cycles.samples=12;s.cycles.use_adaptive_sampling=False
 s.render.dither_intensity=.35
 r=ob[RIG];r['操作入口']='文本 00 查看动作与相机。文本 04 可在切换动作后同步时间轴。'
 bpy.ops.object.select_all(action='DESELECT')
 r.hide_set(False);r.select_set(True);bpy.context.view_layer.objects.active=r
 for a in bpy.context.screen.areas:
  if a.type=='VIEW_3D':
   sp=a.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='MATERIAL'
   sp.region_3d.view_camera_offset=(0.,0.);sp.region_3d.view_camera_zoom=17.
   sp.clip_start=.001;sp.clip_end=100.
 s.sync_mode='NONE'
def prepare():
 from margin_b import protect
 protect(ob)
 smooth_b.start_velocity(s);stage_b.setup();defaults()
def setup_view(k):
 r=ob[RIG];cam=ob['I · 动作主镜头']
 ground=ob[stage_b.FLOOR]
 if k=='rest':
  choose(r,None);live_mode(r,False)
  reset_offsets(r,dict(controls=configuration(s)));pose(r)
  for name in FACE:r[name]=0. if name=='轻眨眼'else 1.
  r['裙褶让位']=1.;r['肩背托发']=1.
  s.frame_start=1;s.frame_end=150;s.timeline_markers.clear()
  ground.hide_render=True;ground.hide_set(True)
  s.camera=ob['H 10 · A 姿正面'];s.render.resolution_x=1350;s.render.resolution_y=2400
  s.render.filepath='//渲染/I_静姿_'
 else:
  activate(k)
  ground.hide_render=False;ground.hide_set(False)
  s.camera=cam;s.render.resolution_x=1120;s.render.resolution_y=1440
  aim(cam,(0.,0.,839.),1864.,CAMERA[k],4.6,0,0,w=1120,H=1440)
  s.render.filepath='//渲染/I_'+TAG[k]+'_'
 for a in bpy.context.screen.areas:
  if a.type=='VIEW_3D':
   sp=a.spaces.active;sp.camera=s.camera
   sp.region_3d.view_perspective='ORTHO' if k=='rest'else 'CAMERA'
 s.name='顾安涯 · I · '+('动作库' if k=='rest' else CN[k])
 note('00  顾安涯 · 先看这里',intro(k))
 r.update_tag();frame(1);bpy.context.view_layer.update()
def export(items):
 prepare()
 root=release()
 for k in items:
  setup_view(k)
  file=root/namefile(k);file.parent.mkdir(exist_ok=True,parents=True)
  assert file.resolve().is_relative_to(root.resolve())
  save(file)
  print('stored',k,round(file.stat().st_size/1e6,1),'MB',flush=True)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
 export(args or ['rest',*KEYS])
