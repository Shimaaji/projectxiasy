import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
from real_scan import *
def target(name,turn_on):
    pb=rig.pose.bones[name];pb['IK']=float(turn_on)
    rig.update_tag();bpy.context.view_layer.update()
def data():
    sc.frame_set(sc.frame_current,subframe=sc.frame_subframe)
    deps=bpy.context.evaluated_depsgraph_get();arm=rig.evaluated_get(deps)
    return {p.name:np.array(p.matrix)for p in arm.pose.bones}
def err(a,b):
    diff=np.linalg.norm(a[:3,3]-b[:3,3])*1000.
    ang=math.degrees(2*math.asin(min(1.,np.linalg.norm(a[:3,:3]-b[:3,:3])/math.sqrt(8.))))
    return [round(float(diff),4),round(ang,4)]
def activate():
    chains=js(D/'rig.json')['ik']
    checks=[]
    times=[('rest',0)]if not bpy.data.actions else[('idle',0),('walk',6),('run',9),('sit',74),('greet',53),('review',18),('review',76)]
    for k,t in times:
        view_frame(k,t)
        before=data()
        for name in chains:target(name,1.)
        after=data()
        print(k,t,[(i,err(after[p['effector']],before[p['effector']]),err(after[p['joint']],before[p['joint']]))for i,p in chains.items()],flush=True)
        for name in chains:target(name,0.)
        dd=data()
        print('return',max(err(dd[k],before[k])[0]for k in dd))
        checks.append([k,t,{i:[err(after[p[v]],before[p[v]])for v in ['effector','joint','base']]for i,p in chains.items()}])
    moves={}
    if not bpy.data.actions:
        for name,c in chains.items():
            p=rig.pose.bones[name];target(name,1.)
            p.location.y=-.025;p.location.x=.005
            now=data()
            print(name,'constraint',[(a.type,a.influence)for a in rig.pose.bones[c['joint']].constraints],err(now[c['effector']],now[name]),err(now[c['joint']],before[c['joint']]))
            moves[name]={'effector_error_mm_deg':err(now[c['effector']],now[name]),'joint_motion_mm_deg':err(now[c['joint']],before[c['joint']])}
            p.location=(0.,0.,0.);target(name,0.)
    savejson(A/('IK_'+('motion' if bpy.data.actions else'master')+'.json'),dict(toggle=checks,moves=moves))
if __name__=='__main__':activate()