from pathlib import Path
import bpy,sys
sys.path.insert(0,str(Path(__file__).parent))
import shoot as s
from shoot import views
from toon import *
def setup():
    print('Open',bpy.context.scene.name,[(sc.name,len(sc.objects)) for sc in bpy.data.scenes])
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            print(bpy.context.screen.name,space.shading.type,space.overlay.show_overlays,space.region_3d.view_distance)
    s.sc=bpy.data.scenes['02 · 描边预览']
    bpy.context.window.scene=s.sc
    bpy.context.view_layer.update()
def sidebody():
    pass
views.update({
    'head3':(43.,5.,(.033,-.019,1.412),.586,1100,1220),
    'top':(6.,52.,(.037,-.004,1.455),.586,1180,1088),
    'arm':(-7.,2.,(-.287,.0,.936),.524,983,1120),
    'armL':(9.,2.,(.287,.0,.936),.524,983,1120),
    'clasp':(7.,14.,(.0,-.028,1.226),.412,982,946),
    'neck':(-3.,-26.,(.0,-.02,1.274),.409,904,886),
    'waist':(6.,4.,(0.,-.016,.925),.628,1232,1030),
    'backH':(180,0,(.04,.03,1.438),.555,1022,1100),
    'rear3':(212.,6.,(-.019,.022,.828),1.842,1036,1778),
    'backU':(185.,5.,(.0,.0,1.078),1.009,1306,1076),
    'rearshoe':(-158.,5.,(-.116,.011,.139),.339,976,1042),
    'leg':(-26,3,(0.,0.,.422),.755,862,1224),
    'temp':(-52.,0.,(.017,-.018,1.411),.394,1032,987),
    'cam':(-46.,3.,(0.,.0,.843),1.855,996,1748),
})
if __name__=='__main__':
    setup()
    tag,*args=sys.argv[sys.argv.index('--')+1:]
    for view in args:
        s.render(tag+'_'+view,views[view],20,95)
