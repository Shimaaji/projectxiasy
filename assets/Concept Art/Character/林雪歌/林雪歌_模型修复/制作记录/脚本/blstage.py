import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from qcheck import *
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
sc.name='02 · 新版原网格四边化'
sc.view_settings.view_transform='Standard'
sc.render.engine='BLENDER_EEVEE'
data=dict(np.load(D/'newbase_qc.npz'))
attr=dict(np.load(D/'newbase_stage.npz'))
def setup(s):
    part='头部' if s=='j' else '身体'
    coll=bpy.data.collections.new(part+' · 保留来源')
    sc.collection.children.link(coll)
    mat=bpy.data.materials.new(part+' / 原始 4K')
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(next((D/('quad_head' if s=='j' else 'quad_body')).rglob('*.jpg'))))
    tex.location=(-480,290)
    mat.node_tree.links.new(tex.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs[0])
    tex.image.pack()
    return coll,mat
sources={s:setup(s) for s in 'jk'};obs={}
for n in data['names']:
    name=str(n);coll,mat=sources[name[0]]
    m=bpy.data.meshes.new(name)
    m.from_pydata((data[name+'v']*.00135).tolist(),[],data[name+'q'].tolist())
    m.uv_layers.new(name='UVMap').data.foreach_set('uv',attr[name+'uv'].ravel())
    m.attributes.new('TripoID','INT','POINT').data.foreach_set('value',attr[name+'id'].ravel())
    m.attributes.new('补线','INT','FACE').data.foreach_set('value',attr[name+'edit'].ravel())
    m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool))
    m.materials.append(mat);m.update()
    o=bpy.data.objects.new(name,m);coll.objects.link(o)
    for key,sel in [('01 原始点',attr[name+'id'].ravel()!=0),('02 补线点',attr[name+'id'].ravel()==0)]:
        if np.any(sel):o.vertex_groups.new(name=key).add(np.nonzero(sel)[0].tolist(),1.,'REPLACE')
    o['源包']=('头部' if name[0]=='j' else '身体')+'（四边面）.zip'
    o['用途']='按连通块拆分。保留原点、原 UV 与缺陷，供对照。TripoID 为原顶点序号加一，0 表示新增点。补线值 0 原面，1 拼面，2 加线。'
    obs[name]=o
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        s=a.spaces.active; r=s.region_3d;r.view_distance=2.45;r.view_location=(0,0,.824)
        r.view_rotation=(.70710678,.70710678,0,0);r.view_perspective='ORTHO'
        s.shading.color_type='TEXTURE';s.overlay.show_overlays=False
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(W/'02_新版四边面_保留原UV与全部顶点.blend'),compress=True)
qc('newbase',obs,scale=1/.00135)
