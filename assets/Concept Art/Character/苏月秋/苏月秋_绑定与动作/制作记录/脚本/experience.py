import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
"""Project workspace. A clean model viewport and a separate animation workspace with controls."""
def layout(rig):
    for s in bpy.data.screens:
        if s.name!='Animation':continue
        views=sorted([a for a in s.areas if a.type=='VIEW_3D'],key=lambda a:a.width)
        for i,a in enumerate(views):
            z=a.spaces.active;r=z.region_3d
            r.view_location=(0.,.01,.813);r.view_perspective='ORTHO'
            ang,el=((0.,0.)if i==0 else(-25.,7.))
            r.view_rotation=Matrix(view(ang,el).T).to_quaternion()
            z.lens=50.;r.view_distance=1.37*max(a.width/a.height,1.)
            z.overlay.show_overlays=(i!=0);z.overlay.show_bones=True;z.overlay.show_object_origins=False
            z.overlay.show_outline_selected=False
            z.shading.type='MATERIAL'
        for a in s.areas:
            if a.type=='DOPESHEET_EDITOR':
                z=a.spaces.active
                z.ui_mode='ACTION'
                z.dopesheet.show_only_selected=True
                # Activate this specific area while updating its sidebar in a background process.
                with bpy.context.temp_override(screen=s,area=a):
                    z.show_region_ui=False
            if a.type=='PROPERTIES':a.spaces.active.context='DATA'
    doc=bpy.data.texts.get('00 · 苏月秋 · 使用说明')
    if doc:bpy.data.texts.remove(doc)
    return bpy.data.texts.new('00 · 苏月秋 · 绑定使用说明')
def manual(doc,edition):
    doc.clear()
    doc.write('苏月秋   /   '+{'master':'A 字绑定母版','stand':'放松站姿','motion':'动作检查'}[edition]+'\n\n')
    doc.write({'master':'无动作。用这份创建新姿势，或追加动作检查文件里的动作。','stand':'无动作。当前是可编辑的放松姿势。若要从静置 A 字开始，请直接打开绑定母版。','motion':'''30 fps，空格播放。连播在动作间直接切换。
  1 – 90       呼吸站立          91 – 186    原地走，3 圈
187 – 274     原地跑，4 圈     275 – 366    坐下
367 – 463     回身招手         464 – 596    左右回望
597 – 697     鞠躬             698 – 788    整理左肩带

Animation 工作区的动作编辑器可切换十一个动作。
01 和 02 带根位移，04 和 05 原地。03 坐下会显示 96 集合的独立坐凳。
体态、鬓发、挂件、带子和衣摆都以骨骼关键帧记录，保留了中间采样。
走跑循环的末帧重复首姿，连播时省略。更换动作后按所选动作设置结束帧。'''}[edition])
    doc.write('''

场景与操作
03 是试背全身。01 是不背书包的校服，02 从同一套角色生成描边。
这三个场景使用同一骨架，姿态和当前动作联动。04 为独立书包与画具的静态参考。
Layout 显示材质，右上角打开叠加可见控制器。Animation 左侧看效果，右侧调整。
选 SYQ_Rig，Ctrl Tab 进入姿态模式。在骨架数据属性内开关骨骼集合。
00 地面总控，01 躯干和头，02 手臂，03 双腿，05 分指，18 视线。
04 的四个 IK 骨各自有 IK 属性，默认 0 为 FK。使用 1 时，控制手或脚的位置和朝向。
06 两侧鬓发按长度跟随头与胸，07 翘辫。原发束引导线用于修改静止造型。
08 两圈可整体调整裙和衣摆。09 内衬与领结，10 裙片，11 开衫。
12 书包、兔子和挂件，13 肩带，14 腋下织带，15 扣环。16 与 17 是辅助层。
半弯肘膝、发束、开衫与背带具有基础随动。新动作仍需检查抬腿、抬肩与转头。
hem.Root 的自定义属性控制分段布料修形，名称末尾是单独动作的参考帧。新姿势默认 0。
收臂、侧倾、前抬及大角度转头的局部修形由骨骼驱动，无需手动打帧。
保留服装和两只兔子的静态留量形态键，默认值为 1。
原腰腿网格有深苔绿内搭材质。材质 05「校服内搭与腿」节点「内搭开关」可切换。
所有贴图已打包。模型使用米制。无需插件或启用脚本。
动作版自带可隐藏的小凳。01、02 场景没有书包，整理肩带请看 03。
走跑 RM 版本沿负 Y 移动。相机固定，连播则使用原地版本。
序列以逐帧和分帧求值为准。连续预览的帧率取决于本机负载。''')
