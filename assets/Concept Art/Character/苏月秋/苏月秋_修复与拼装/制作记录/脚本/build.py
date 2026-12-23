from pathlib import Path
import bpy,sys,numpy as np,math,json
from mathutils import Vector,Quaternion
sys.path.insert(0,str(Path(__file__).parent))
from toon import *
from controllers import *
FILE=Path(__import__('os').environ.get('SYQ_BUILD_FILE',O/'苏月秋_四边面修复.blend'))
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
    sc.world=bpy.data.worlds.new('画布 · 暖白')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(*sRGB((248,244,239)),1.)
    sc.world.color=sRGB((248,244,239))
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
            r.view_perspective='ORTHO';r.view_location=(0.,0.,.801)
            r.view_rotation=Quaternion((1.,0.,0.),math.pi*.5)
            r.view_distance=2.65
def textnote():
    text=bpy.data.texts.new('00 · 苏月秋 · 使用说明')
    text.write("""苏月秋    /    校服与画具
工作比例含发顶约 1.60 m。正面朝 −Y，Z 轴朝上。
静态 A 字姿态。各层独立编辑，尚无人体骨架与蒙皮。
图像已打包，外部副本与 UV 线框位于「贴图」目录。

右上角选择场景
01    编辑人物，F12 正面。默认材质预览，切换到建模工作区可查看叠加层。
02    同一人物与实时反壳描边。可在描边修改器调整线宽。
03    书包试背，含沿开衫和袖窿单独放样的贴肩带。F12 从后侧观察。
04    书包原肩带、画夹与水彩盒。各道具分别以根空物体成组。
         旋转「水彩盒盖」空物体的局部 X 轴。0° 为当前打开，+123.96° 合上，
         −56.04° 摊平。Alt R 恢复。调色区和上合页会随盖转动。

05    独立头部与自然垂发，F12 正面。与校服版共用 48 件。两束垂发的发梢
         恢复到避让毛领之前的轮廓，单独提供引导线，只用于单独的头部，未适配开衫。

场景 01、02、03 共用人物。书包的包身和兔子在场景 03 与 04 间共用数据。
移动「光向」空物体控制分阶明暗和面部阴影。改变左右方向可观察脸颊和鼻影。
在大纲视图中点亮「90 · 发束引导线」内想调整的曲线，开启叠加层。
进入曲线编辑模式可移动点，保持控制点数量与顺序。修改器影响值 0 恢复基准形。
两侧长鬓发、小辫三束可调。细发丝、发圈与发夹各自独立，需配合手工调整。

UVMap 是主色贴图坐标。Face_SDF、矩形、draw 属于辅助投影。
发束保留 Flow 和 RootTip 属性。源网格沿用部分带 TripoID 点号与 TripoFace 面号，
从 1 编号，0 代表无单一对应。镜像件沿用另一侧原件的编号。原点可经过整形。
「补线」面属性中 0 为沿用面，1 为合并三角形，2 为局部四边化，3 为补片。
后发点属性「耳廓避让」记录左耳区修复位移，单位为米。顶点组可定位位移大于 0.01 mm 的区域。
衬衣「领座补面」点属性和「领座 · 新增点」顶点组标注背心与翻领间的补片。
头发根部、五官边缘、领口和配件相接处保留搭接。头颈分件，衣片保留开边。
导出可直接使用随附交换文件。重新导出请跳过引导线、相机与描边预览。
""")
def collect(name,parent,tag=0):
    col=bpy.data.collections.new(name);parent.children.link(col)
    if tag:col.color_tag='COLOR_0'+str(tag)
    return col
def empty(n,col,loc=(0,0,0),size=.048,typ='PLAIN_AXES'):
    o=bpy.data.objects.new(n,None);col.objects.link(o)
    o.empty_display_type=typ;o.empty_display_size=size;o.location=loc
    return o
def camera(col,name,az,el,ctr,height,sc=None):
    data=bpy.data.cameras.new('正交 · '+name)
    c=bpy.data.objects.new('预览 · '+name,data);col.objects.link(c)
    data.type='ORTHO';data.clip_start=.01;data.clip_end=120.
    setview(c,az,el,ctr,height)
    if sc:sc.camera=c
    return c
def build():
    from mathutils import Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    win=bpy.context.window
    sc=win.scene;sc.name='01 · 苏月秋 · 校服'
    prefs(sc)
    meta=json.loads((D/'package.json').read_text('utf8'))
    manifest=meta['entries'];units=meta['units'];data=dict(np.load(D/'package.npz'))
    mats={};images={};groups={};controls=[];meshes={};body=[]
    ref=collect('苏月秋 · 校服',sc.collection,4)
    guides=collect('90 · 发束引导线',sc.collection,5);guides.hide_render=True
    pre=collect('99 · 预览',sc.collection,3)
    sun=empty('光向 · 平移改变光向',pre,(3.25,-5.9,5.4),.13,'SPHERE')
    sun.lock_rotation=(True,)*3;sun.lock_scale=(True,)*3
    sun['说明']='平移控制明暗和面部投影，正面为 −Y。'
    camera(pre,'全身',0,0,(0,0,.801),1.716,sc)
    camera(pre,'近景',16,3,(.008,-.022,1.378),.586)
    hg=make_hair_group()
    def tex(name,raw=False):
        if name in images:return images[name]
        a=bpy.data.images.load(str(T/name),check_existing=True);a.name=name
        if raw:a.colorspace_settings.name='Non-Color'
        a.pack();a.filepath='//贴图/'+name;images[name]=a
        return a
    def mesh(entry):
        k=entry['key']
        if k in meshes:return meshes[k]
        name=entry['name']
        v=data[k+'v'].copy();q=data[k+'q']
        ctr=np.zeros(3,dtype='f')
        if entry['kind']!='body' or entry['mat'] in {'Btn','PinIvory','PinMetal','ShirtBtn','Iris','Brow','Sclera'}:
            ctr=(v.min(0)+v.max(0))/2.
            v-=ctr
        m=bpy.data.meshes.new(name+' · Q')
        m.from_pydata(v.tolist(),[],q.tolist())
        m.update();assert not m.validate(),name
        key=entry['family'],entry['image']
        if key not in mats:mats[key]=make_material(entry,groups,tex,sun)
        m.materials.append(mats[key])
        m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool))
        for u in entry['uvs']:
            lyr=m.uv_layers.new(name=u,do_init=False)
            lyr.uv.foreach_set('vector',data[k+'uv.'+u].ravel())
        m.uv_layers.active_index=0;m.uv_layers[0].active_render=True
        for dom,key,ty in entry['attrs']:writeattr(m,key,dom,ty,data[k+'attr.'+key])
        ix=np.empty(len(m.loops),'i');m.loops.foreach_get('edge_index',ix)
        seams=np.zeros(len(m.edges),bool);seams[ix[data[k+'seam']]]=True;m.edges.foreach_set('use_seam',seams)
        m.update()
        if entry['normal']:m.normals_split_custom_set_from_vertices(data[k+'normal'].tolist())
        meshes[k]=m,ctr
        return m,ctr
    def groups_for(kind,root,flag=''):
        names=sorted({r['group'] for r in manifest if r['kind']==kind})
        return {n:collect(flag+n,root,[1,7,3,3,2,4,4,5,7,4,5,2,3,5,3,2,6,2,3][int(n[:2])-1]) for n in names}
    def member(r,cols,parent=None,wear=False):
        m,ctr=mesh(r)
        o=bpy.data.objects.new(('试背 · ' if wear else '')+r['name'],m)
        cols[r['group']].objects.link(o)
        o['来源']=r['source'];o['类型']=r['mat'];o['贴图']=r['image'];o['索引']=r['key']
        o['部件']=dict(body='苏月秋',bag='书包',folio='画夹',case='水彩盒')[r['kind']]
        if r['strap']:o['肩带']='贴肩' if wear else '原型'
        if parent:o.parent=parent
        o.location=ctr
        if r['hinge']:
            o.location-=parent.location
            o['随盖']=True
        if wear:
            a=Matrix.Identity(4);a[1][2]=.108;o.matrix_parent_inverse=a
        if r['guide']:controls.append(bind(o,r,data[r['key']+'rail'],guides,hg))
        if '领座补面' in m.attributes:
            area=np.flatnonzero(data[r['key']+'attr.领座补面'].ravel()>.5)
            o.vertex_groups.new(name='领座 · 新增点').add(area.tolist(),1.,'REPLACE')
        if '耳廓避让' in m.attributes:
            moved=np.flatnonzero(np.linalg.norm(data[r['key']+'attr.耳廓避让'],axis=1)>.00001)
            o.vertex_groups.new(name='左耳避让 · 大于 0.01 mm').add(moved.tolist(),1.,'REPLACE')
        if 'TripoID' in m.attributes:
            tr=data[r['key']+'attr.TripoID'].ravel()>0
            for name,mask in [('源点 · 含整形',tr),('新增点',~tr)]:
                if mask.any():o.vertex_groups.new(name=name).add(np.flatnonzero(mask).tolist(),1.,'REPLACE')
        return o
    cols=groups_for('body',ref)
    for r in manifest:
        if r['kind']=='body':body.append(member(r,cols))
    sc['姿态']='静态 A-Pose';sc['工作比例']='含发顶约 1.60 m'
    bpy.context.view_layer.objects.active=body[0]
    def hide(c):
        win.scene=c
        for o in c.objects:
            if o.type in ['CURVE','CAMERA']:o.hide_set(True)
        bpy.context.view_layer.update()
    hide(sc)
    from outline import make_lines
    lineScene=make_lines(sc,ref)
    back=sc.copy();back.name='03 · 书包试背'
    bcol=collect('试背 · 包身与贴肩带',back.collection,5)
    cols=groups_for('bag',bcol,'试背 · ')
    wr=empty('书包 · 试背',bcol,(0.,(149.+.108*306*.401)*units['body'],602.*units['body']),.107)
    wr.rotation_euler.z=math.pi
    wr['说明']='与服装匹配的试背姿态。肩带独立，其余部件共用场景 04 的网格。'
    for r in manifest:
        if r['kind']=='bag' and r['strap']!='solo':member(r,cols,wr,True)
    camera(bcol,'试背',148.,5.2,(.023,.119,1.125),1.219,back)
    back.render.resolution_x=1680;back.render.resolution_y=1940
    hide(back)
    gear=bpy.data.scenes.new('04 · 书包与画具');prefs(gear)
    gear.render.resolution_x=2400;gear.render.resolution_y=1400
    lights=collect('99 · 道具预览',gear.collection,3)
    lights.objects.link(sun)
    camera(lights,'书包与画具',7.,12.,(-.063,0.,.264),1.268,gear)
    for j,(kind,name,loc,rot) in enumerate([('bag','书包与兔子',(-.347,0,.0),-7.),('folio','画夹',(.059,0,.082),-4.),('case','水彩盒',(.37,.0,.192),-7.)]):
        root=collect(name,gear.collection,[4,5,2][j])
        parent=empty('移动 · '+name,root,loc,.071);parent.rotation_euler.z=math.radians(rot)
        cols=groups_for(kind,root)
        if kind=='case':
            pivot=empty('水彩盒盖 · 局部 X 转轴',root,(0,0,84*units['case']),.059,'ARROWS')
            pivot.parent=parent
            pivot.lock_location=(True,)*3;pivot.lock_rotation=(False,True,True);pivot.lock_scale=(True,)*3
            co=pivot.constraints.new('LIMIT_ROTATION');co.name='合盖至摊平';co.owner_space='LOCAL'
            co.use_limit_x=True;co.min_x=math.radians(-56.04);co.max_x=math.radians(123.96)
            co.use_transform_limit=True;co.use_legacy_behavior=True;co.euler_order='XYZ'
            pivot['说明']='旋转局部 X 轴。0° 为当前开度，+123.96° 合上，−56.04° 摊平。'
            pivot.show_in_front=True
            camera(lights,'水彩盒',-6,45,(.37,-.021,.219),.248)
        for r in manifest:
            if r['kind']==kind and r['strap']!='wear':member(r,cols,pivot if r['hinge'] else parent)
    hide(gear)
    face=bpy.data.scenes.new('05 · 独立头部 · 自然垂发');prefs(face)
    face.render.resolution_x=1860;face.render.resolution_y=2130
    root=collect('苏月秋 · 头部与垂发',face.collection,4)
    guides=collect('90 · 头部发束引导线',face.collection,5);guides.hide_render=True
    lamps=collect('99 · 头部预览',face.collection,3);lamps.objects.link(sun)
    camera(lamps,'头部正面',0.,0.,(.004,-.016,1.364),.525,face)
    camera(lamps,'头部侧面',90.,0.,(.004,-.016,1.364),.525)
    variants={r['equivalent']:r for r in meta['portrait']}
    cols={}
    assert len(variants)==2
    for r,base in zip(manifest[:50],body[:50]):
        assert int(r['group'][:2])<=4 and r['mat']!='Neck'
        name=r['group']
        if name not in cols:cols[name]=collect('独立 · '+name,root,[1,7,3,3][int(name[:2])-1])
        if r['key'] in variants:
            a=member(variants[r['key']],cols)
            a['同拓扑']=base.name
            base['同拓扑']=a.name
        else:
            cols[name].objects.link(base)
            if '引导线' in base:guides.objects.link(bpy.data.objects[base['引导线']])
    hide(face)
    textnote()
    for c in [sc,lineScene,back,gear,face]:
        c.use_fake_user=True;win.scene=c
        for o in c.objects:o.select_set(False)
    win.scene=sc;bpy.context.view_layer.update()
    assert len(meshes)==len(manifest)+len(variants) and len(images)==9
    print('Packed',len(meshes),len(images),len(mats),len(controls),flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(FILE),compress=True,relative_remap=False)
if __name__=='__main__':build()
