import bpy,sys,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from toon import *
TABLE={
    'Face':(.71,(168,100,81)),'Hair':(.56,(72,131,145)),'Crown':(.62,(72,131,145)),
    'Snow':(.48,(176,126,107)),'Cape':(.81,(138,141,79)),'Jacket':(.77,(52,112,113)),
    'Collar':(.52,(157,133,101)),'Skirt':(.74,(44,51,42)),'Legs':(.74,(183,128,97)),
    'Hand':(.54,(185,123,101)),'Leather':(.67,(82,55,46)),'Sole':(.6,(59,45,39)),
    'Tie':(.43,(36,103,113)),'Ribbon':(.57,(141,149,81)),'Buckle':(.6,(161,134,91)), 'Keeper':(.43,(74,51,31)), 'Tongue':(.54,(81,59,38)), 'Pocket':(.28,(51,116,111)),'Brass':(.43,(137,95,49))}
def border_mat():
    m=bpy.data.materials.new('勾线 · 分区颜色')
    m.use_nodes=True;m.use_backface_culling=True
    m.diffuse_color=(*sRGB((72,131,145)),1.)
    t=m.node_tree;t.nodes.clear()
    n=Node(t)
    rgb=n.attr('描线色',0)
    a=n.new('ShaderNodeEmission','彩色轮廓')
    feed(t,a.inputs[0],rgb)
    out=n.new('ShaderNodeOutputMaterial')
    feed(t,out.inputs[0],a.outputs[0]);n.layout(out)
    return m
def stable_offset(m,w):
    # Narrow only where a fixed normal offset would fold a small face over its neighbour.
    # Both diagonals are considered, as the outline reverses winding.
    nv=len(m.vertices)
    if w==0:return np.zeros(nv,'f')
    v=np.empty((nv,3),'f');norm=np.empty_like(v)
    q=np.empty((len(m.polygons),4),'i')
    m.vertices.foreach_get('co',v.ravel());m.vertices.foreach_get('normal',norm.ravel())
    m.loops.foreach_get('vertex_index',q.ravel())
    v=v.astype(float);norm=norm.astype(float)
    f=q[:,[[0,1,2],[1,2,3],[2,3,0],[3,0,1]]].reshape(-1,3)
    def cross(P):
        a,b,c=P[f].transpose(1,0,2)
        return np.cross(b-a,c-a)
    before=cross(v)
    b2=np.sum(before**2,axis=1)
    amount=np.ones(nv,float)
    if '披肩' in m.name:
        # The embossed return in the original cloth is much shallower than a 0.8 mm line.
        # Taper the preview ink around that inset, leaving the actual hem untouched.
        x,y,z=v.T/.00135
        u=abs(x-3.86)
        inset=71.0-.364*(z-765.)
        bar=764.6+.188*(u-71.)+.00086*(u-71.)**2
        line0=np.maximum(abs(u-inset)*.94,np.maximum(764.-z,z-867.))
        line1=np.maximum(abs(z-bar),np.maximum(69.-u,u-146.))
        dst=np.maximum(np.minimum(line0,line1),y+71.)
        amount=np.minimum(amount,np.clip((dst-3.)/8.,.055,1.))
    ai=f[:,0];bi=f[:,1]
    for i in range(25):
        now=cross(v+norm*(amount*(w*1.37))[:,None])
        proj=np.sum(before*now,axis=1)
        bad=(proj<.22*b2)|(proj*proj<.098*b2*np.sum(now**2,1))
        if not np.any(bad):break
        amount[np.unique(f[bad])]*=.68
        for j in range(2):
            np.minimum.at(amount,ai,amount[bi]+.40)
            np.minimum.at(amount,bi,amount[ai]+.40)
    if np.any(bad):print('fine detail',m.name,bad.sum())
    return (amount*w).astype('f')
def make_lines(sc,root):
    from build import writeattr
    for ob in root.all_objects:
        if ob.type!='MESH':continue
        val,c=TABLE.get(ob['类型'],(0.,(147,95,77)))
        m=ob.data
        writeattr(m,'线宽','POINT','FLOAT',stable_offset(m,val*.001))
        writeattr(m,'描线色','POINT','FLOAT_VECTOR',np.tile(sRGB(c),(len(m.vertices),1)))
    sc2=sc.copy()
    sc2.name='02 · 描边预览'
    sc2.use_fake_user=True
    assert root in list(sc2.collection.children)
    line=bpy.data.objects.new('描边 · 仅在场景 02 生效',bpy.data.meshes.new('描边控制 · 空载'))
    line['说明']='预览使用实时反壳描边。不要随模型导出。可在修改器里调整整体线宽。'
    line.hide_select=True
    sc2.collection.objects.link(line)
    assert line.name not in sc.objects
    t=bpy.data.node_groups.new('雪歌 · 预览轮廓','GeometryNodeTree')
    t.is_modifier=True
    socket(t,'几何','INPUT','Geometry')
    mult=socket(t,'整体线宽','INPUT','Float',1.05,0.,2.5)
    socket(t,'几何','OUTPUT','Geometry')
    n=Node(t)
    inp=n.new('NodeGroupInput','描边控制',(-1036,-365))
    col=n.new('GeometryNodeCollectionInfo','共享角色合集',(-1259,373))
    col.transform_space='ORIGINAL';feed(t,col.inputs['Collection'],root)
    real=n.new('GeometryNodeRealizeInstances','按角色当前形状生成',(-1010,374))
    feed(t,real.inputs['Geometry'],col.outputs['Instances'])
    width=n.new('GeometryNodeInputNamedAttribute','每个部件的线宽',(-1034,-32))
    width.data_type='FLOAT';width.inputs[0].default_value='线宽'
    value=width.outputs[0]
    off=n.math('LESS_THAN',value,.00001);off.node.location=(-792,-21)
    w=n.math('MULTIPLY',value,inp.outputs[1]);w.node.location=(-780,-290)
    mask=n.new('GeometryNodeDeleteGeometry','略去五官线条',(-528,375))
    mask.domain='FACE';mask.mode='ALL'
    feed(t,mask.inputs[0],real.outputs[0]);feed(t,mask.inputs['Selection'],off)
    N=n.new('GeometryNodeInputNormal','表面法线',(-558,-67))
    delta=n.vec('SCALE',N.outputs[0],w,'线宽');delta.node.location=(-346,-87)
    pos=n.new('GeometryNodeSetPosition','沿法线偏移',(-69,375))
    feed(t,pos.inputs[0],mask.outputs[0]);feed(t,pos.inputs['Offset'],delta)
    inv=n.new('GeometryNodeFlipFaces','反向表面',(159,374))
    feed(t,inv.inputs[0],pos.outputs[0])
    mat=n.new('GeometryNodeSetMaterial','只显示外沿',(379,375))
    feed(t,mat.inputs[0],inv.outputs[0]);feed(t,mat.inputs['Material'],border_mat())
    out=n.new('NodeGroupOutput','预览用轮廓',(592,375));feed(t,out.inputs[0],mat.outputs[0])
    mod=line.modifiers.new('预览 · 调整线宽','NODES');mod.node_group=t
    if hasattr(mod,'properties') and hasattr(mod.properties,'inputs'):getattr(mod.properties.inputs,mult.identifier).value=1.05
    else:mod[mult.identifier]=1.05
    bpy.context.window.scene=sc2
    bpy.context.view_layer.update()
    for o in sc2.objects:
        if o.type in ['CAMERA','CURVE']:o.hide_set(True)
    dg=bpy.context.evaluated_depsgraph_get()
    mesh=line.evaluated_get(dg).data
    count=sum(len(o.data.polygons) for o in root.all_objects if o['类型'] in TABLE)
    print('Outline polys',len(mesh.polygons),count,flush=True)
    assert len(mesh.polygons)==count and '描线色' in mesh.attributes
    bpy.context.window.scene=sc
    return sc2
if __name__=='__main__':
    import shoot as s
    sc=s.sc
    s.sc=make_lines(sc,bpy.data.collections['林雪歌 · 四边面'])
    bpy.context.window.scene=s.sc
    for a in ['face','front','rear','shoe','portrait']:s.render('gntest_'+a,s.views[a],16,84)
