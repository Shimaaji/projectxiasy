import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
"""Removable display furniture, included in the demonstration only."""
def finish(rig,collection,objects):
    pts=[];quads=[];regions=[]
    def sweep(profile,n=64,anchor=lambda z:(0.,280.)):
        # Flat ends with concentric quads. Rim and feet are rounded with a short turned profile.
        layers=[]
        for z,r,material in profile:
            x,y=anchor(z)
            ids=np.arange(n)+len(pts);t=np.arange(n)*2.*math.pi/n
            pts.extend(np.column_stack((x+r*np.cos(t),y+r*np.sin(t),np.full(n,z))).tolist())
            if layers:
                lo=layers[-1]
                quads.extend(np.column_stack((lo,np.roll(lo,-1),np.roll(ids,-1),ids)).tolist())
                regions.extend([material]*n)
            layers.append(ids)
        for end in [0,-1]:
            ids=layers[end];z,_,mat=profile[end]
            x,y=anchor(z);o=len(pts);pts.append((x,y,z))
            for i in range(0,n,2):
                q=[ids[i],ids[i+1],ids[(i+2)%n],o]
                quads.append(q if end else q[::-1]);regions.append(mat)
    sweep([(335,62,0),(335,164,0),(336,171,0),(339,176,0),(345,178,0),(353,178,0),(355,179,2),(358,179,2),(360,177,0),(361,143,0),(361,66,0)])
    sweep([(361.06,72,1),(361.06,160,1),(362,171,1),(365,181,1),(370,187,1),(376,189,1),(383,189,1),(384,189.5,4),(386,189.5,4),(387,188.6,1),(393,184,1),(398,175,1),(399.8,164,1),(399.8,75,1)])
    for sx,sy in [(1,1),(1,-1),(-1,-1),(-1,1)]:
        def anchor(z):
            t=z/335.
            return sx*(121.-29.*t),280.+sy*(121.-29.*t)
        sweep([(0,7,3),(0,13,3),(1,15,3),(3,15.3,3),(13,15.8,3),(16,16.5,2),(20,16.5,2),(21,16,0),(295,21,0),(307,23,0),(332,23,0),(334.96,20,0),(334.96,9,0)],n=20,anchor=anchor)
    name='道具 | 坐姿参照 · 400 mm'
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata((np.asarray(pts)*.001).tolist(),[],quads);mesh.update();mesh.validate()
    obj=bpy.data.objects.new(name,mesh);collection.objects.link(obj)
    mesh.polygons.foreach_set('material_index',np.array(regions,np.int32))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(quads),bool))
    mesh.set_sharp_from_angle(angle=.78)
    for i,(label,c)in enumerate([('榉木',(183,143,103)),('绒布',(142,156,128)),('黄铜',(223,183,118)),('脚垫',(101,80,64)),('包边',(122,134,109))]):
        source=objects[77 if i==2 else 69].active_material
        mat=source.copy();mat.name='预览 · 凳 / '+label
        t=mat.node_tree
        for a in list(t.nodes):
            if a.type in ('UVMAP','TEX_IMAGE'):t.nodes.remove(a)
        u=next(a for a in t.nodes if a.type=='GROUP')
        rgba=(*(((np.array(c)/255.+.055)/1.055)**2.4),1.)
        u.inputs[0].default_value=rgba;mat.diffuse_color=rgba
        mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index',np.array(regions,np.int32))
    obj.hide_select=True
    rig['Seat_Hide']=1.
    rig.id_properties_ui('Seat_Hide').update(min=0.,max=1.,description='坐姿参照，0 显示，1 隐藏。只有演示版带此凳。')
    for prop in ['hide_render','hide_viewport']:
        f=obj.driver_add(prop);drv=f.driver;drv.type='AVERAGE'
        a=drv.variables.new();a.name='seat';a.type='SINGLE_PROP';a.targets[0].id=rig;a.targets[0].data_path='["Seat_Hide"]'
    return obj
