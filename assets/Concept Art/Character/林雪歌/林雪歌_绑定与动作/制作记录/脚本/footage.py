import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
"""Render the saved six-clip action, including actual half-frame evaluations. Timeline is one-based."""
from snaps import camera,snap,setup,rig
from take import CLIPS
def act(f):
    return next((k,f-x,x,y)for k,x,y in timeline['segments']if x<=f<y+1)
def params(f,key):
    k,t,x,y=act(f)
    hip=np.array(rig.pose.bones['hips'].head)
    head=np.array(rig.pose.bones['head'].head)
    torso=np.array(rig.pose.bones['upper_chest'].head)
    body=np.array(rig.pose.bones['camera.body'].head)
    root=np.array(rig.pose.bones['root'].head)
    # Centres are chosen from the rig. Sit follows the hip and head. No image warping or optical flow.
    if key=='main':
        return [(0.,2.,(.0,.0,.827),1.80,(660,1200)),(-87.,2.,(0.,.034,.827),1.80,(880,1200)),(161.,3.,(0.,0.,.827),1.80,(710,1200))]
    wh=(1120,1040)
    if k=='idle':
        a=(-11.,5.,(.016,-.023,1.327),.805)
        b=(139.,5.,(.01,.04,1.30),.864)
    if k=='walk':
        a=(-83.,2.,(0.,0.,.475),1.146)
        b=(17.,5.,(0.,-.067,1.016),.932)
    if k=='run':
        a=(-80.,4.,(0.,0.,.536),1.286)
        b=(157.,3.,(.0,.017,1.013),1.10)
    if k=='sit':
        pos=.22*torso+.78*hip
        a=(-73.,3.,(.0,float(hip[1])*.64+.065,float(pos[2])+.02),1.113)
        b=(24.,8.,(.0,float(hip[1])*.61-.066,float(pos[2])+.104),.976)
    if k=='greet':
        a=(-12.,6.,(.09,-.067,1.26),1.071)
        b=(126.,8.,(.051,.019,1.313),.896)
    if k=='review':
        w=ease(5.,46.,min(156.-t,t))
        p0=mix((-.06,-.156,1.07),(.0,-.16,1.162),w)
        a=(16.,6.,p0,.949)
        b=(-51.,13.,mix((-.119,-.096,.915),(-.038,-.29,1.07),w),float(.735-.125*w))
    return [(*a,wh),(*b,wh)]
def contact(s,f):
    deps=bpy.context.evaluated_depsgraph_get()
    pts=[]
    for i in (71,72):
        o=bpy.data.objects[spec[i]['name']].evaluated_get(deps)
        m=o.data
        raw=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',raw)
        p=raw.reshape(-1,3);z=p[:,2].min()
        toes=p[p[:,2]<z+.019]
        pts.append([*p[:,:2].mean(0),float(z),*toes[:,:2].mean(0)])
    return pts
def process(key,begin,end,example):
    out=D/('finished_'+key);out.mkdir(exist_ok=True)
    s=bpy.data.scenes['02 · 描边预览'if key=='main'else'01 · 林雪歌 · 校服']
    bpy.context.window.scene=s
    setup(s)
    s.eevee.taa_render_samples=16
    assert Path(bpy.data.filepath).resolve()==ANIM.resolve()and rig.animation_data.action.name==CLIPS['show']
    step=1. if key=='main'else .5
    frames=np.arange(begin,end+.001,step)if not example else [1.,91.,105.,192.,197.,204.,275.,301.,324.,352.,412.,499.,541.]
    for f in frames:
        ix=int(round((f-1.)/step))
        den=out/('%04d.json'%ix)
        if den.exists()and not example:continue
        s.frame_set(int(f),subframe=float(f%1))
        data={'key':key,'f':f,'index':ix,'segment':act(f),'feet':contact(s,f),'shots':params(f,key)}
        for j,(az,el,c,scale,size)in enumerate(data['shots']):
            path=out/('%04d_%d.png'%(ix,j))
            camera(s,az,el,c,scale,size);snap(s,path)
        savejson(den,data)
if __name__=='__main__':
    timeline=js(D/'timeline.json')
    example='test'in args
    for key in ['main','detail']:
        if key in args:
            parts=[float(t) for t in args if t.replace('.','').isdigit()]
            start,end=parts if parts else(1.,620. if key=='main'else 620.5)
            process(key,start,end,example)
