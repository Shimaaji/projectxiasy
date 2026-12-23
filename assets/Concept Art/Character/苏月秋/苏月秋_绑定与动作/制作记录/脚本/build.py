"""Build the three packed Blender files in a fresh Blender process. See the production notes."""
import sys,os,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Matrix,Vector
import controls,binding,follow_light,knit,experience,take,seat
args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else[]
out=Path(args[0]).resolve() if args else D/'trial'
out.mkdir(exist_ok=True,parents=True)
if not bpy.data.filepath:
    source = D/'输入'/SRC.name
    bpy.ops.wm.open_mainfile(filepath=str(source if source.is_file() else SRC),use_scripts=False)
source=Path(bpy.data.filepath).resolve()
if source.name != SRC.name or out in [S.resolve(), source.parent]:
    raise ValueError('请选择修复底模和新的重建目录。')
import hashlib
with source.open('rb') as fp:
    if hashlib.file_digest(fp,'sha256').hexdigest()!='26938b0c2111d99b8c620110f7af35963b80a8ad9c154bdb738f7ee0f9dd7940':
        raise ValueError('修复底模与本版绑定数据不匹配。')
for item in (MASTER,STAND,ANIM):
    if (out/item.name).exists():
        raise FileExistsError(out/item.name)
meta=jread(D/'rig.json');buf=np.load(D/'rig.npz')
sc=bpy.data.scenes[2];bpy.context.window.scene=sc
assert sc.name.startswith('03')
for old in list(bpy.data.scenes)[4:]:bpy.data.scenes.remove(old)
scenes=list(bpy.data.scenes)[:3]
def newcol(name):
    col=bpy.data.collections.new(name)
    for scene in scenes:scene.collection.children.link(col)
    return col
rigcoll=newcol('00 · 骨架与控制器')
widgets=newcol('98 · 控制器图形');widgets.hide_render=True;widgets.hide_select=True;widgets.hide_viewport=True
bpy.context.view_layer.update()
rig=controls.build_rig(meta,rigcoll,widgets)
print('rig ready',len(rig.pose.bones),len(widgets.objects),flush=True)
import motion_fields
motion_fields.initialize(rig,meta)
objects={}
for r in meta['rows']:
    i=r['id']
    o=objects[i]=sc.objects[r['name']]
    if o.data.users>1:o.data=o.data.copy()
    binding.bind(o,r,meta,buf,rig)
knit.inner(objects[70],buf['knit'])
print('bound',len(objects),flush=True)
bpy.context.view_layer.update()
trackers=newcol('97 · 面光与发丝转向')
follow_light.attach(rig,objects,meta,trackers)
for scene in scenes:
    for vl in scene.view_layers:
        for o in trackers.objects:o.hide_set(True,view_layer=vl)
        for o in bpy.data.collections['99 · 预览'].objects:o.hide_set(True,view_layer=vl)
        vl.objects.active=rig;rig.select_set(True,view_layer=vl)
    scene.render.fps=30;scene.render.fps_base=1.
    scene.frame_start=1;scene.frame_end=120;scene.frame_set(1)
    scene.render.filepath='//预览/渲染_'
    scene.render.use_file_extension=True;scene.render.image_settings.file_format='PNG'
    scene.sync_mode='NONE';scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.
    scene.render.use_motion_blur=False
    scene.render.resolution_x=1560;scene.render.resolution_y=2160;scene.render.resolution_percentage=100
    cam=scene.camera;cam.data.type='ORTHO';cam.data.ortho_scale=1.80
    r=view(-20. if scene==sc else 0.,4. if scene==sc else 0.)
    cam.rotation_euler=Matrix(r.T).to_euler();cam.location=Vector((0.,.014,.812))+Vector(r[2])*5.
for s in bpy.data.screens:
    for a in s.areas:
        if a.type=='VIEW_3D':
            z=a.spaces.active
            z.overlay.show_relationship_lines=False
            z.overlay.show_floor=False;z.overlay.show_axis_x=False;z.overlay.show_axis_y=False
            z.overlay.show_cursor=False;z.overlay.show_outline_selected=False
            z.overlay.show_object_origins=False;z.overlay.show_text=False
            z.overlay.show_extras=False;z.overlay.show_overlays=False
            z.clip_start=.005;z.clip_end=100.
            if 'Layout'in s.name:
                z.region_3d.view_perspective='ORTHO'
                z.region_3d.view_distance=1.44*max(a.width/a.height,1.);z.region_3d.view_location=(0.,0.,.812)
                z.region_3d.view_rotation=Matrix(view(-13,3).T).to_quaternion()
                z.shading.type='MATERIAL'
        if a.type=='PROPERTIES'and 'Layout'in s.name:a.spaces.active.context='DATA'
rig['01 · 操作']='选中 SYQ_Rig，开启叠加显示，Ctrl+Tab 进入姿态模式。'
rig['02 · 校服']='08 总控，09 内衬与领结，10 裙片，11 开衫下摆。'
rig['03 · 书包']='12 包与兔子，13 肩带，14 腋下织带，15 两侧扣。'
rig['04 · 动作']='动作版在动作编辑器切换，30 fps。手脚 IK 自定义属性默认 0。'
rig['05 · 模型']='苏月秋 · 保留发束引导 · Blender 5.3 · 米'
rig['06 · 修形']='选 hem.Root 在骨骼自定义属性中调整动作修形。新动作默认 0。'
bpy.context.view_layer.update()
rig['Seat_Hide']=1.
rig.id_properties_ui('Seat_Hide').update(min=0.,max=1.,description='0 显示坐凳，1 隐藏。仅演示版内有凳。')
guide=experience.layout(rig)
def save(path,k):
    experience.manual(guide,k)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/path.name),compress=True,relative_remap=False)
if 'actions_only'not in args:save(MASTER,'master')
ch=take.localize(rig,meta,'idle')['channels'][0]
for i,b in enumerate(meta['bones']):
    name=b['name'];p=rig.pose.bones[name]
    if name in meta['constraints'] or name.endswith('.Root'):continue
    if not p.bone.use_connect:p.location=ch[i,:3]
    p.rotation_quaternion=ch[i,3:]
bpy.context.view_layer.update()
if 'actions_only'not in args:save(STAND,'stand')
for p in rig.pose.bones:p.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
if 'noactions'not in args:
    stool=seat.finish(rig,newcol('96 · 坐姿参照 · 不属于角色'),objects)
    acts=take.library(rig,meta)
    save(ANIM,'motion')
