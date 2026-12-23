import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
"""Reference drawings and weight maps only. All changes here are in an unsaved, background QA process."""
from snaps import camera,setup,snap,sc,rig
from real_scan import objs
out=D/'plates'
setup(sc)
sc.eevee.taa_render_samples=36
assert Path(bpy.data.filepath).resolve()==MASTER.resolve()
def shot(label,selected,ang,elev,ctr,scale,size):
    for j,o in objs.items():o.hide_render=j not in selected
    camera(sc,ang,elev,ctr,scale,size)
    snap(sc,out/(label+'.png'))
cam=[85,86,87,88,91,93,94]
badge=[89,90,92]
c=(-.139,-.155,.894)
d=(.004,-.188,1.025)
if not args or 'props'in args:
    for k,a,h in [('retro',-32.,4.),('frontq',3.,17.),('screen',144.,12.)]:
        shot(k,cam,a,h,c,.211,(1512,1104))
    shot('brass',cam,-31.,8.,(-.069,-.191,.961),.136,(1230,1020))
    shot('card',badge,-6.,4.,d,.209,(970,1540))
    shot('back',badge,148.,8.,d,.209,(970,1540))
    shot('holes',badge,-9.,14.,(.003,-.185,.965),.111,(1420,795))
if not args or 'bones'in args:
    recs={}
    for pb in rig.pose.bones:
        b=pb.bone
        pts=[]
        if pb.custom_shape:
            for sp in pb.custom_shape.data.splines:
                pts.append(dict(points=[list(b.matrix_local@pt.co.xyz)for pt in sp.points],cycle=sp.use_cyclic_u))
        recs[pb.name]=dict(root=b.head_local[:],tip=b.tail_local[:],color=b.color.custom.normal[:],collection=b.collections[0].name,visible=b.collections[0].is_visible,draw=pts)
    savejson(D/'widgets.json',recs)
    shot('posedRig',list(objs),-21.,8.,(0.,0.,.789),1.928,(1460,2240))
    shot('routes',[*cam,*badge,56,57,60,61,62,63,64,65,66,67,68],-14.,5.,(-.025,-.04,1.078),.842,(1400,1000))
    shot('armRig',[56,69],20.,22.,(.376,.012,.799),.258,(1350,986))
    shot('ponOrig',[47,48,49,50,51,52,53,54,55],68.,4.,(.16,.043,1.447),.46,(1220,1200))
    shot('hoodOrig',[57],5.,20.,(.001,.01,1.146),.69,(1472,940))
    shot('skirtOrig',[58],3.,15.,(.00,-.01,.762),.609,(1472,940))
    def heatmap(i,labels):
        o=objs[i];m=o.data
        key='WeightQA'
        attr=m.color_attributes.new(name=key,type='FLOAT_COLOR',domain='POINT')
        sel={g.index for g in o.vertex_groups if any(g.name.startswith(label) for label in labels)}
        w=np.array([sum(g.weight for g in v.groups if g.group in sel) for v in m.vertices])
        print(i,labels,float(np.max(w)),int(np.sum(w>0.)),flush=True)
        cmap=np.array([[27,47,84],[40,86,156],[24,154,174],[95,193,164],[247,216,91],[248,134,77],[211,62,66]])/255.
        col=np.stack([np.interp(w,[0.,.12,.23,.41,.62,.81,1.],r)for r in cmap.T],1)
        col=((col+.055)/1.055)**2.4
        attr.data.foreach_set('color',np.column_stack((col,np.ones(len(w)))).astype(np.float32).ravel())
        mat=bpy.data.materials.new('Weights · QA');mat.use_nodes=True
        nt=mat.node_tree;nt.nodes.clear()
        def node(tag):return nt.nodes.new('ShaderNode'+tag)
        result=node('OutputMaterial');illum=node('Emission');vc=node('VertexColor');vc.layer_name=key
        geo=node('NewGeometry');dp=node('VectorMath');dp.operation='DOT_PRODUCT';dp.inputs[1].default_value=(.35,-.48,.8)
        mad=node('Math');mad.operation='MULTIPLY_ADD';mad.inputs[1].default_value=.24;mad.inputs[2].default_value=.81
        nt.links.new(geo.outputs['Normal'],dp.inputs[0]);nt.links.new(dp.outputs['Value'],mad.inputs[0]);nt.links.new(mad.outputs[0],illum.inputs[1])
        nt.links.new(vc.outputs[0],illum.inputs[0]);nt.links.new(illum.outputs[0],result.inputs[0])
        for j in range(len(m.materials)):m.materials[j]=mat
    for i in [47,48,49,50,51,52]:heatmap(i,['ponytail.04','ponytail.05'])
    shot('ponMap',[47,48,49,50,51,52],68.,4.,(.16,.043,1.447),.46,(1220,1200))
    heatmap(57,['cape.Front2.L.'])
    shot('hoodMap',[57],5.,20.,(.001,.01,1.146),.69,(1472,940))
    heatmap(58,['skirt.Front2.L.'])
    shot('skirtMap',[58],3.,15.,(.00,-.01,.762),.609,(1472,940))
    heatmap(69,['index.'])
    shot('handMap',[69],20.,22.,(.376,.012,.799),.258,(1350,986))
