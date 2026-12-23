import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
"""Pose-aware face SDF and per-strand highlights. Native nodes only."""
def attach(rig,objects,meta,col):
    trackers={};trees={}
    def source(k):
        if k not in trackers:
            o=bpy.data.objects.new('转向  ·  '+k,None);col.objects.link(o)
            o.parent=rig;o.parent_type='BONE';o.parent_bone=k
            bone=rig.data.bones[k]
            p=bone.matrix_local.copy();p.translation=bone.tail_local
            o.matrix_parent_inverse=p.inverted()
            o.empty_display_type='PLAIN_AXES';o.empty_display_size=.001
            o.hide_select=True;o.hide_render=True;trackers[k]=o
        return trackers[k]
    def geom(keys,face):
        cache=(tuple(keys),face)
        if cache in trees:return trees[cache]
        name='面光' if face else '发丝'if len(keys)==1 else '发束 · '+keys[-1]
        t=bpy.data.node_groups.new('月秋 · 随动 / '+name,'GeometryNodeTree')
        trees[cache]=t
        for d in ['INPUT','OUTPUT']:t.interface.new_socket(name='Geometry',in_out=d,socket_type='NodeSocketGeometry')
        def add(id,x,y,title=''):
            a=t.nodes.new(id);a.location=(x,y);a.label=title;a.width=174
            return a
        link=t.links.new
        node=add('NodeGroupInput',-80,315)
        out=add('NodeGroupOutput',1210,315)
        st=add('GeometryNodeStoreNamedAttribute',962,315,'头部光向'if face else '旋转发流向量');st.domain='POINT';st.data_type='FLOAT_VECTOR'
        st.inputs['Name'].default_value='SYQ.Head'if face else 'Flow'
        link(node.outputs[0],st.inputs[0]);link(st.outputs[0],out.inputs[0])
        if not face:
            attr=add('GeometryNodeInputNamedAttribute',-515,208);attr.data_type='FLOAT_VECTOR';attr.inputs['Name'].default_value='Flow'
        total=None
        for j,k in enumerate(keys):
            y=-j*515
            item=add('GeometryNodeObjectInfo',-254,y,k)
            item.transform_space='RELATIVE';item.inputs[0].default_value=source(k)
            if face:
                trans=add('FunctionNodeRotationToEuler',3,y)
                link(item.outputs['Rotation'],trans.inputs[0]);total=trans.outputs[0]
            else:
                trans=add('FunctionNodeRotateVector',3,y)
                link(attr.outputs[0],trans.inputs['Vector']);link(item.outputs['Rotation'],trans.inputs['Rotation'])
                result=trans.outputs[0]
                if len(keys)>1:
                    weight=add('GeometryNodeInputNamedAttribute',3,y-205,'蒙皮权重');weight.data_type='FLOAT';weight.inputs['Name'].default_value=k
                    vm=add('ShaderNodeVectorMath',245,y);vm.operation='SCALE'
                    link(result,vm.inputs[0]);link(weight.outputs[0],vm.inputs['Scale'])
                    result=vm.outputs[0]
                    if total is not None:
                        acc=add('ShaderNodeVectorMath',475,y+98);acc.operation='ADD'
                        link(total,acc.inputs[0]);link(result,acc.inputs[1])
                        result=acc.outputs[0]
                total=result
        if not face:
            vm=add('ShaderNodeVectorMath',715,40,'方向归一化');vm.operation='NORMALIZE'
            link(total,vm.inputs[0]);total=vm.outputs[0]
        link(total,st.inputs['Value'])
        return t
    for i,ob in objects.items():
        if i!=1 and 'Flow' not in ob.data.attributes:continue
        mod=ob.modifiers.new('跟随头部 · 面光'if i==1 else'跟随发丝 · 丝光','NODES')
        mod.node_group=geom(['head']if i==1 else meta['rows'][i-1]['used'],i==1)
    t=bpy.data.node_groups['月秋 · 面部 · 方向阴影']
    l=next(a for a in t.nodes if a.label=='主光方向')
    reroute=[w.to_socket for w in l.outputs[0].links if getattr(w.to_node,'operation','')!='DOT_PRODUCT']
    assert len(reroute)==2
    # Put additional nodes in a separate column above the previous layout.
    def node(id,x,y,title):
        a=t.nodes.new(id);a.location=(x,y);a.label=title;a.width=191
        a.use_custom_color=True;a.color=(.105,.3,.246);return a
    attr=node('ShaderNodeAttribute',-3680,1889,'头骨姿态');attr.attribute_name='SYQ.Head'
    tr=node('ShaderNodeVectorTransform',-3680,1600,'光向转入模型');tr.vector_type='VECTOR';tr.convert_from='WORLD';tr.convert_to='OBJECT'
    vr=node('ShaderNodeVectorRotate',-3390,1670,'光向转入头部');vr.rotation_type='EULER_XYZ';vr.invert=True
    t.links.new(l.outputs[0],tr.inputs[0]);t.links.new(tr.outputs[0],vr.inputs[0]);t.links.new(attr.outputs['Vector'],vr.inputs['Rotation'])
    for s in reroute:t.links.new(vr.outputs[0],s)
    t=bpy.data.node_groups['月秋 · 头发 · 丝光']
    T=next(a for a in t.nodes if getattr(a,'attribute_name','')=='Flow')
    links=[w.to_socket for w in T.outputs['Vector'].links]
    old=T.location.copy()
    tr=node('ShaderNodeVectorTransform',old.x,old.y,'发丝转入世界');tr.vector_type='VECTOR';tr.convert_from='OBJECT';tr.convert_to='WORLD'
    T.location.x-=260.
    t.links.new(T.outputs['Vector'],tr.inputs[0])
    for s in links:t.links.new(tr.outputs[0],s)
    bpy.context.view_layer.update()
    print('shading trackers',len(trackers),'max rest delta',max(float(np.max(abs(np.array(o.matrix_world)-np.eye(4))))for o in trackers.values()),flush=True)
