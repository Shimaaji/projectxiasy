import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
from snaps import camera,snap,setup,frame
def plates():
    out=D/'plates';out.mkdir(exist_ok=True)
    first,ink=sorted(bpy.data.scenes,key=lambda s:s.name)
    test='draft'in args
    if 'native'in args:
        for s in (first,ink):
            bpy.context.window.scene=s
            if rig.animation_data and rig.animation_data.action:frame(s,'show',540.)
            snap(s,out/('native_'+s.name[:2]+'.png'))
    for s in [first,ink]:
        setup(s);s.eevee.taa_render_samples=16 if test else 48
    def expose(tag,key,t,az,el,ctr,scale,wh,scene=first):
        if not test and 'all'not in args and tag not in args:return
        if test and tag not in args:return
        s=scene
        bpy.context.window.scene=s
        frame(s,key,t)
        if test:wh=tuple(round(w*.43) for w in wh)
        camera(s,az,el,ctr,scale,wh)
        snap(s,out/(tag+('_draft'if test else'')+'.png'))
    if 'motion'in args:
        for n,s in enumerate([first,ink]):
            expose('portrait'+str(n),'review',76.,-12.,5.,(.008,-.079,1.279),.914,(1800,2120),s)
            expose('standing'+str(n),'idle',14.,0.,2.,(.0,0,.828),1.808,(1180,2352),s)
            expose('reverse'+str(n),'idle',14.,169.,3.,(.0,0,.828),1.808,(1180,2352),s)
        for n,az in enumerate([-38.,16.,-8.]):
            expose('camera'+str(n),'review',75.,az,5.,(-.002,-.087,1.253),.935,(1830,2140))
        expose('formal','idle',0.,-18.,4.,(-.049,-.15,1.039),.589,(1810,1810))
        expose('hands','review',78.,16.,12.,(-.008,-.325,1.04),.46,(2240,1470))
        expose('held','review',80.,-54.,11.,(-.025,-.27,1.035),.583,(2240,1470))
        expose('lace','idle',26.,13.,8.,(.004,-.15,1.124),.483,(1440,1820))
        expose('arm','greet',44.,37.,6.,(.085,-.028,1.269),.98,(1870,1760))
        expose('knee','sit',78.,-68.,4.,(.0,.149,.724),.992,(2200,1700))
        expose('flare','run',17.,155.,3.,(0.,-.004,.881),.983,(2030,1410))
        expose('heel','run',19.,-75.,6.,(0.,0.,.426),1.134,(2135,1680))
        expose('tail','greet',58.,119.,6.,(.03,-.02,1.387),.834,(1850,1450))
        for n,(k,t,az)in enumerate([('idle',3.,0.),('walk',28.,-45.),('run',17.,61.),('sit',81.,-51.),('greet',46.,-1.),('review',73.,-12.)]):
            expose('action'+str(n),k,t,az,3.,(.0,.082 if k=='sit' else -.061 if k=='review'else 0.,.835),1.81,(1210,1820))
    else:
        expose('rest','rest',0.,0.,1.,(0.,0.,.827),1.812,(1420,2230))
        expose('wireOB','rest',0.,-26.,5.,(0.,0.,.827),1.812,(1420,2230))
if __name__=='__main__':
    rig=bpy.data.objects['LXG_Rig']
    plates()