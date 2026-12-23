from pathlib import Path
import bpy,sys,numpy as np,math,json
from mathutils import Vector,Quaternion
sys.path.insert(0,str(Path(__file__).parent))
from toon import *
from controllers import *
FILES={'main':'林雪歌_四边面精修.blend','alt':'林雪歌_原马尾精修对照.blend'}
def path(kind):return (O if kind=='main' else O/'对照版本')/FILES[kind]
def writeattr(m,name,domain,tt,data):
    attr=m.attributes.new(name,tt,domain)
    arr=np.ascontiguousarray(data,'i' if tt=='INT' else 'f').ravel()
    attr.data.foreach_set('vector' if tt=='FLOAT_VECTOR' else 'value',arr)
def setview(camera,az,el,ctr,height):
    t,b=math.radians(az),math.radians(el)
    camera.location=Vector(ctr)+Vector((math.sin(t)*math.cos(b),-math.cos(t)*math.cos(b),math.sin(b)))*4.8
    camera.rotation_euler=(Vector(ctr)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=height
def prefs(sc,withmat=True):
    sc.render.engine='BLENDER_EEVEE'
    sc.render.resolution_x=1440;sc.render.resolution_y=2070
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.film_transparent=False
    sc.eevee.taa_render_samples=32;sc.eevee.taa_samples=12
    sc.eevee.use_shadows=False
    sc.view_settings.view_transform='Standard'
    sc.view_settings.look='None'
    sc.view_settings.exposure=0.
    sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='METERS'
    sc.world=bpy.data.worlds.new('画布 · 霜色')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(*sRGB((240,244,244)),1.)
    sc.world.color=sRGB((240,244,244))
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type!='VIEW_3D':continue
            space=area.spaces.active
            space.overlay.show_overlays='Layout' not in scr.name
            space.overlay.show_floor=False;space.overlay.show_axis_x=False;space.overlay.show_axis_y=False
            space.shading.light='FLAT';space.shading.color_type='TEXTURE'
            space.shading.show_cavity=False;space.shading.show_specular_highlight=False
            space.shading.show_object_outline=False
            if withmat and 'Layout' in scr.name:space.shading.type='MATERIAL'
            space.shading.use_scene_world=True;space.shading.use_scene_world_render=True
            space.shading.use_scene_lights=True;space.shading.use_scene_lights_render=True
            space.shading.studiolight_background_alpha=1.
            space.shading.studiolight_background_blur=.7
            space.clip_start=.003;space.clip_end=100.;space.lens=56.
            r=space.region_3d
            r.view_perspective='ORTHO';r.view_location=(0.,0.,.826)
            r.view_rotation=Quaternion((1.,0.,0.),math.pi*.5)
            r.view_distance=2.68
def textnote(kind,counts):
    t=bpy.data.texts.new('00 · 林雪歌 · 使用说明')
    desc='主版保留了 Tripo 马尾上段。卷梢分为五束，可分别编辑。' if kind=='main' else '对照版采用 Tripo 原马尾连续网格，整束可进编辑模式调整。'
    t.write(f"""林雪歌   /   基础校服   ·   四边面精修

{desc}
本文件含 {counts} 个分件。模型为 A 字静态姿态，尚未绑定。
1 Blender 单位为一米。含雪花高度约 1.65 米，这是工作比例。
贴图已内置。外置 PNG 放在同套交付的「贴图」目录中。

浏览
场景 01 用于编辑和导出。场景 02 用同一组物体实时生成彩色描边，适合看效果。
右上角场景下拉菜单可以切换。场景 02 的描边控制器有整体线宽参数，导出时请选场景 01。
材质预览可显示分阶明暗。F12 为正面，渲染使用 Eevee。
侧栏选择「预览」内的光向空物体，移动其位置可检查不同方向的面部阴影。
要查看编辑点或曲线，可点击视图右上角的叠加层按钮，也可以切换到建模工作区。

网格
UVMap 用于绘制颜色。Face_SDF、矩形、draw 与高光是辅助坐标。
发束的 Flow、Radial 和发根到发梢属性保留方向信息。
由新增四边面来源保留的原始点带有 TripoID。编号从 1 开始，0 表示新增点。
发壳四处窄缝已合并，TripoJoin 记录同一个点的另一原始编号。
面属性「补线」中 0 表示沿用，1 表示并三角，2 表示局部四边化，3 表示补片。
所有眼睛、眉睫、扣饰仍可单独调整。衣领、发根、鞋沿和袖口保留必要交接。

发束
展开「90 · 发束引导线」，点亮要编辑的曲线，进入曲线编辑模式。
四条轨迹按内沿、外沿、前脊、后脊排列。移动点时可开启比例编辑。
请保留控制点数量和顺序。发束修改器的影响值 0 可恢复基准形状。
如需删除或重排拓扑，可先在副本中应用引导修改器，再更改网格。
""")
def build(kind,light=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene;sc.name='01 · 林雪歌 · 校服'+(' / 原马尾' if kind=='alt' else '')
    prefs(sc)
    metadata=json.loads((D/('package_'+kind+'.json')).read_text('utf8'))
    data=dict(np.load(D/('package_'+kind+'.npz')))
    materials={};imgs={};groups={};controls=[];obs=[]
    def collect(name,parent):
        col=bpy.data.collections.new(name);parent.children.link(col);return col
    root=collect('林雪歌 · 四边面',sc.collection)
    cols={k:collect(k,root) for k in sorted(set(row['group'] for row in metadata))}
    guides=collect('90 · 发束引导线',sc.collection)
    guides.hide_render=True;guides.color_tag='COLOR_05'
    pre=collect('99 · 预览',sc.collection)
    pre.color_tag='COLOR_03';root.color_tag='COLOR_04'
    for i,(k,c) in enumerate(cols.items()):c.color_tag='COLOR_0'+str(5 if i<2 else 4 if i<6 else 3 if i<8 else 6)
    sun=bpy.data.objects.new('光向 · 平移这里改变光向',None)
    sun.empty_display_type='SPHERE';sun.empty_display_size=.16;sun.location=light or (3.5,-5.55,5.5)
    sun.lock_rotation=(True,True,True);sun.lock_scale=(True,True,True);pre.objects.link(sun)
    sun['说明']='角色正面是 -Y。平移空物体控制分阶明暗和脸部阴影方向。'
    cd=bpy.data.cameras.new('正交 · 全身');cam=bpy.data.objects.new('预览 · 全身',cd)
    pre.objects.link(cam);cd.type='ORTHO';cd.clip_start=.01;cd.clip_end=120.
    setview(cam,0.,0.,(0,0,.826),1.782)
    sc.camera=cam
    c2=cd.copy();c2.name='正交 · 近景';cc=bpy.data.objects.new('预览 · 近景',c2);pre.objects.link(cc)
    setview(cc,-18.,5.,(.033,-.026,1.424),.703)
    hairgroup=make_hair_group()
    def tex(name,raw=False):
        if name not in imgs:
            src=T/name
            img=bpy.data.images.load(str(src),check_existing=True)
            if raw:img.colorspace_settings.name='Non-Color'
            img.name=name
            img.pack()
            # Save a valid local path even if the artist later chooses to unpack.
            img.filepath=('//' if kind=='main' else '//../')+'贴图/'+name
            imgs[name]=img
        return imgs[name]
    for entry in metadata:
        k=str(entry['id'])+'_';name=entry['name']
        m=bpy.data.meshes.new(name+' · Q')
        v=data[k+'V'];q=data[k+'Q']
        m.from_pydata(v.tolist(),[],q.tolist())
        m.update();assert not m.validate(),name
        o=bpy.data.objects.new(name,m)
        cols[entry['group']].objects.link(o)
        obs.append(o)
        o['基础部件']=entry['orig'];o['类型']=entry['mat']
        o['来源']=entry['src'];o['贴图']=entry['image']
        if entry['tag']:o['发束']=entry['tag']
        key=entry['family'],entry['atlas']
        if key not in materials:materials[key]=make_material(entry,groups,tex,sun)
        mat=materials[key];m.materials.append(mat)
        m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool))
        for u in entry['uvs']:
            lyr=m.uv_layers.new(name=u,do_init=False)
            lyr.uv.foreach_set('vector',data[k+'uv'+u].ravel())
        m.uv_layers.active_index=0;m.uv_layers[0].active_render=True
        for h,(dom,tp) in entry['attrs'].items():
            writeattr(m,h,dom,tp,data[k+'attr'+h])
        for vgn in entry['groups']:
            vg=o.vertex_groups.new(name=vgn)
            vg.add(data[k+'grp'+vgn].tolist(),1.,'REPLACE')
        E=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',E.ravel())
        E.sort(axis=1)
        seam=data[k+'seams']
        enc=lambda ar:ar[:,0].astype('int64')*len(v)+ar[:,1]
        marked=np.isin(enc(E),enc(seam))
        m.edges.foreach_set('use_seam',marked)
        m.update()
        if k+'N' in data:
            # Custom split normals are independent of topology and can be cleared in Edit Mode.
            assert np.isfinite(data[k+'N']).all()
            m.normals_split_custom_set_from_vertices(data[k+'N'].tolist())
        if 'guide' in entry:controls.append(bind(o,entry,data[k+'rails'],guides,hairgroup))
    for o in obs:o.select_set(False)
    bpy.context.view_layer.objects.active=obs[0]
    for c in controls+[cam,cc]:
        c.hide_set(True)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    for o in obs:
        for mod in o.modifiers:
            if mod.type!='NODES':continue
            me=o.evaluated_get(dg).data
            A=np.empty(len(o.data.vertices)*3,'f');B=np.empty(len(me.vertices)*3,'f')
            me.vertices.foreach_get('co',A);o.data.vertices.foreach_get('co',B)
            err=np.max(abs(A-B))
            assert err<2.e-6,(o.name,err)
    textnote(kind,len(metadata))
    sc['模型类型']='静态 · A-Pose · 全四边面'
    sc['工作比例']='含发饰约 1.65 m'
    from outline import make_lines
    lineScene=make_lines(sc,root)
    assert bpy.context.scene==sc
    print('Packed',len(imgs),'meshes',len(obs),'mat',len(materials),'controllers',len(controls),flush=True)
    file=path(kind);file.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
    return sc
if __name__=='__main__':
    for name in sys.argv[sys.argv.index('--')+1:]:build(name)