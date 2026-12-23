import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
from controls import build_rig
assert Path(bpy.data.filepath).resolve()==B.resolve()
assert sha(B)==js(D/'source_matches.json')['hash'], '请打开保存于原目录的精修静态主版'
from datetime import datetime
out=Path(os.environ.get('LXG_BUILD_DIR',W/'重建输出'/datetime.now().strftime('%Y%m%d-%H%M%S')))
out.mkdir(exist_ok=False,parents=True)
assert out.resolve()!=O.resolve()
print('Output',out,flush=True)
meta=js(D/'rig.json');buf=np.load(D/'rig.npz')
sc=bpy.context.scene
def newcol(name,parent=None):
    col=bpy.data.collections.new(name)
    if parent is None:
        for scene in bpy.data.scenes:scene.collection.children.link(col)
    else:parent.children.link(col)
    return col
def quiet(name):
    col=newcol(name);col.hide_viewport=True;col.hide_render=True;col.hide_select=True
    return col
rigcoll=newcol('00 · 动画控制')
widgets=quiet('98 · 控制器形状')
rig=build_rig(meta,rigcoll,widgets)
print('rig ready',len(rig.pose.bones),len(widgets.objects),flush=True)

import shutil
from functools import lru_cache
root=bpy.data.collections['林雪歌 · 四边面']
ccam=newcol('14 · 相机与皮背带',root);ccard=newcol('15 · 证件与颈绳',root)
(out/'贴图').mkdir()
for im in bpy.data.images:
    if not im.packed_file:continue
    dst=T/im.name;src=V/'贴图'/im.name
    assert dst.exists()and sha(dst)==sha(src)
    shutil.copy2(dst,out/'贴图'/im.name)
    im.filepath='//贴图/'+im.name
@lru_cache(None)
def load_tex(atlas):
    p=T/('LXG_08_相机与皮带.png'if atlas=='cam'else'LXG_09_证件与颈绳.png')
    shutil.copy2(p,out/'贴图'/p.name)
    im=bpy.data.images.load(str(p));im.pack()
    im.filepath='//贴图/'+p.name
    return im
@lru_cache(None)
def material(atlas,kind):
    src={'皮革':71,'金属':64,'玻璃':71,'织物':56,'卡套':56}[kind]
    m=bpy.data.objects[spec[src]['name']].active_material.copy()
    m.name=('08 · 相机 / 'if atlas=='cam'else'09 · 证件 / ')+kind
    t=m.node_tree
    base=next(n for n in t.nodes if n.type=='TEX_IMAGE')
    base.image=load_tex(atlas)
    group=next(n for n in t.nodes if n.type=='GROUP')
    group.inputs[1].default_value=1.028
    group.inputs[2].default_value=.78
    group.inputs[3].default_value=.58
    if len(group.inputs)>4:group.inputs[4].default_value={'皮革':.192,'金属':.48,'玻璃':.27}[kind]
    group.label='02  ·  '+kind
    m.diffuse_color=(.18,.08,.035,1.) if kind=='皮革'else (.76,.56,.31,1.)if kind=='金属'else (.86,.79,.61,1.)if atlas=='id'else(.285,.194,.112,1.)
    t.nodes.active=base
    return m
def attribute(m,name,typ,data):
    a=m.attributes.new(name,typ,'POINT')
    field='vector'if typ=='FLOAT_VECTOR'else'value'
    arr=np.tile(data,len(m.vertices)).astype(np.float32).ravel()
    a.data.foreach_set(field,arr)
def prop(r):
    i=r['id'];name=r['name']
    m=bpy.data.meshes.new(name)
    v=buf[f'{i}_v'];q=buf[f'{i}_q'];uv=buf[f'{i}_uv']
    m.from_pydata(v.tolist(),[],q.tolist());m.update()
    assert not m.validate(verbose=True)
    layer=m.uv_layers.new(name='UVMap')
    layer.uv.foreach_set('vector',uv.ravel())
    chart=buf[f'{i}_chart']
    m.attributes.new('UV分区','INT','FACE').data.foreach_set('value',chart)
    # Mark all patch borders and the closing edges of each developed strip.
    E={}
    for qq,tex in zip(q,uv):
        for j in range(4):
            a,b=qq[j-1],qq[j];e=tuple(sorted((a,b)))
            pair=tex[[j-1,j]] if a<b else tex[[j,j-1]]
            if e not in E:E[e]=pair
            elif E[e]is not None and np.max(abs(E[e]-pair))>1e-6:E[e]=None
    seam=np.array([E[e.key]is None for e in m.edges],bool)
    m.attributes.new('uv_seam','BOOLEAN','EDGE').data.foreach_set('value',seam)
    attr=m.attributes.get('sharp_face')
    if attr:m.attributes.remove(attr)
    m.set_sharp_from_angle(angle=math.radians(49 if i not in (89,90)else 41))
    attribute(m,'线宽','FLOAT',r['line']*.001)
    attribute(m,'描线色','FLOAT_VECTOR',(.091,.053,.041)if r['atlas']=='cam'else(.265,.173,.096))
    ob=bpy.data.objects.new(name,m)
    (ccam if r['atlas']=='cam'else ccard).objects.link(ob)
    kind=['皮革','玻璃','金属','金属','卡套','金属','皮革','织物','金属','金属'][i-85]
    m.materials.append(material(r['atlas'],kind))
    ob['装配']=r['bind']
    if i in (91,92):
        # Named rows for cuff shaping, without consuming any skin influences.
        wt=buf[f'{i}_wt'];ix=buf[f'{i}_idx']
        for j,name in enumerate(['camera.body','camera.buckle']if i==91 else['pass.card','upper_chest']):
            index=next(n for n,r0 in enumerate(meta['bones'])if r0['name']==name)
            ids=np.where(((ix==index)&(wt>.95)).any(1))[0]
            if len(ids):ob.vertex_groups.new(name=['折返','调节扣'if i==91 else'后领'][j]).add(ids.tolist(),1.,'REPLACE')
    return ob
objects={}
def bind(obj,r):
    i=r['id'];names=meta['bones']
    assert len(obj.data.vertices)==r['nv'] and len(obj.data.polygons)==r['nq']
    idx=buf[f'{i}_idx'];wt=buf[f'{i}_wt']
    assert np.allclose(wt.sum(axis=1),1.)
    old=len(obj.vertex_groups)
    assert not set(obj.vertex_groups.keys())&set(r['used'])
    groups={n:obj.vertex_groups.new(name=names[n]['name']) for n in np.unique(idx[wt>0.])}
    if len(groups)==1:next(iter(groups.values())).add(list(range(len(idx))),1.,'REPLACE')
    else:
        a,b=np.nonzero(wt>0)
        for vi,n,w in zip(a.tolist(),idx[a,b].tolist(),wt[a,b].tolist()):
            groups[n].add([vi],w,'REPLACE')
    obj.vertex_groups.active_index=old if old>0 else 0
    obj.parent=rig
    mod=obj.modifiers.new('雪歌 · 角色蒙皮','ARMATURE')
    mod.object=rig;mod.use_vertex_groups=True;mod.use_bone_envelopes=False;mod.use_deform_preserve_volume=False
    obj['LXG_ID']=i
for r in meta['rows']:
    obj=objects[r['id']]=bpy.data.objects[r['name']]if r['id']<85 else prop(r)
    bind(obj,r)
print('bound',len(objects),flush=True)
bpy.context.view_layer.update()

from follow_light import attach
trackers=newcol('97 · 面光与发丝转向')
attach(rig,objects,meta,trackers)
for scene in bpy.data.scenes:
    for vl in scene.view_layers:
        for o in trackers.objects:o.hide_set(True,view_layer=vl)
        for o in bpy.data.collections['99 · 预览'].objects:o.hide_set(True,view_layer=vl)
bpy.context.view_layer.update()

for scene in bpy.data.scenes:
    scene.render.fps=30;scene.render.fps_base=1.
    scene.frame_start=1;scene.frame_end=120;scene.frame_set(1)
    scene.render.filepath='//预览/渲染_'
    scene.render.use_file_extension=True;scene.render.image_settings.file_format='PNG'
    scene.sync_mode='NONE'
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.
    scene.render.use_motion_blur=False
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
                z.region_3d.view_distance=2.79;z.region_3d.view_location=(0.,0.,.82)
                z.shading.type='MATERIAL'
        if a.type=='PROPERTIES'and 'Layout'in s.name:a.spaces.active.context='DATA'
rig['01 · 操作']='选中 LXG_Rig，开启右上角叠加显示，再 Ctrl+Tab 进入姿态模式。'
rig['02 · 服装']='08 总环负责整体，09 / 10 / 11 逐片微调，16 层跟随四肢。'
rig['03 · 道具']='12 相机和证件总控，13 / 14 调两条带的弧线。'
rig['04 · 动作']='动作版在动作编辑器切换，30 fps。手脚 IK 的自定义属性默认 0。'
rig['05 · 模型']='精修主版 · 保留发束引导，Blender 5.3 · 米'
from experience import layout,manual
guide=layout(rig)
manual(guide,'master')
def save(path):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
save(out/MASTER.name)
from take import localize
ch=localize(rig,meta,'idle')['channels'][0]
for i,b in enumerate(meta['bones']):
    name=b['name'];p=rig.pose.bones[name]
    if name in meta['constraints'] or name.endswith('.Root'):continue
    if not p.bone.use_connect:p.location=ch[i,:3]
    p.rotation_quaternion=ch[i,3:]
bpy.context.view_layer.update()
manual(guide,'stand')
save(out/STAND.name)
for p in rig.pose.bones:p.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
if 'norun'not in args:
    from take import library
    import seat
    stool=seat.finish(rig,newcol('96 · 坐姿参照 · 不属于角色'))
    acts=library(rig,meta)
    manual(guide,'motion')
    save(out/ANIM.name)
