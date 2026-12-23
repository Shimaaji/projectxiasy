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
            r.view_location=(0.,-.03,.839);r.view_perspective='ORTHO'
            ang,el=((0.,0.)if i==0 else(-25.,7.))
            r.view_rotation=Matrix(view(ang,el).T).to_quaternion()
            z.lens=50.;r.view_distance=1.414*max(a.width/a.height,1.)
            z.overlay.show_overlays=(i!=0);z.overlay.show_bones=True;z.overlay.show_object_origins=False
            z.overlay.show_outline_selected=False
            z.shading.type='MATERIAL'
        for a in s.areas:
            if a.type=='DOPESHEET_EDITOR':
                z=a.spaces.active
                z.ui_mode='ACTION'
                z.dopesheet.show_only_selected=True
                z.show_region_ui=False
            if a.type=='PROPERTIES':a.spaces.active.context='DATA'
    doc=bpy.data.texts.get('00 · 林雪歌 · 使用说明')
    if doc:
        s=doc.as_string()
        doc.clear()
        doc.write('林雪歌   /   基础校服   ·   四边面与材质说明\n\n'+s[s.index('主版保留了'):].replace('本文件含 85 个分件。模型为 A 字静态姿态，尚未绑定。','精修版 85 件，配件 10 件。所有角色部件已绑定。'))
        doc.name='02 · 原始网格与发束'
    return bpy.data.texts.new('00 · 绑定使用说明')
def manual(doc,edition):
    extra={'master':'A 字母版没有动作。姿态清零会回到此状态。可从动作检查工程追加动作。','stand':'放松站姿是静态骨骼姿态，不含关键帧。清除姿态变换时，也要处理默认隐藏的骨骼集合。','motion':'''30 fps   ·   打开默认是六段连播。分段间直接切换，行走和跑步在连播中原地循环。
    1 – 90      呼吸站立          91 – 186    原地走，3 圈
  187 – 274     原地跑，4 圈    275 – 366    坐到凳子上
  367 – 463     回身招手        464 – 620    拿起相机查看背屏

在 Animation 的动作编辑器上方切换单项动作，从第 1 帧开始。
01 与 02 带 root 位移，04 与 05 原地。循环首尾姿态相同，RM 末帧带位移，连续播放时省略末帧。
03 坐下自带坐凳开关。凳子只用作接触检查，独立放在 96 集合中。
动作是加密取样的姿态关键帧。改动时可复制动作，选一段关键帧做整体调整。
当前动作的衣角、发梢、蝴蝶结和带子都烘焙在骨骼上。若要做大幅度新动作，请重调这些链。'''}[edition]
    doc.clear()
    doc.write('林雪歌   /   基础校服   ·   '+{'master':'A 字绑定母版','stand':'放松站姿','motion':'动作检查'}[edition]+'\n\n'+extra+'''

布局与控制
Layout 默认关闭叠加显示。可点视图右上角的叠加按钮显示控制器。Animation 左侧看成像，右侧调骨骼。
选 LXG_Rig，Ctrl Tab 进入姿态模式。在骨架数据面板点开相应骨骼集合。
00 全身根骨在地面。01 从骨盆到头，02 与 03 是双臂、双腿的 FK。05 每根手指三段。
04 手脚 IK 默认关闭。选中 IK_hand 或 IK_foot 的目标，在骨骼自定义属性将 IK 调到 1。
新做的 FK 姿态转 IK 前，需让目标对齐手脚。示例动作已同步记录了目标位置。
06 马尾主链分五段，07 五束卷梢各两段。17 左右眼单独控制视线，请小角度调节。
08 披肩、裙摆与外套各有总环。09 披肩与两条 ribbon 带尾、10 裙摆、11 外套下摆可再逐区调整。
12 相机、卡套和调节扣是刚性件。18 层自动分摊小幅移动，13 和 14 可微调带子。
15 是扭转和关节过渡。16 层辅助衣物随动和转头时的马尾让位。\n97 集合中的面光和发丝转向节点跟随骨骼。
带子和服装不会自动避让所有新动作。场景 02 仅附加描边。9 张图已打包。
''')
    doc.current_line_index=0
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='TEXT_EDITOR':area.spaces.active.text=doc
