import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
from real_scan import *
from mathutils import Euler
def perform(kind,bones,pr):
    for name,loc,angle in bones:
        pb=rig.pose.bones[name];base=rig.data.bones[name].matrix_local
        defR=Euler(tuple(math.radians(y)for y in angle)).to_matrix()
        pb.location=base.to_3x3().inverted()@Vector(loc)*.001
        pb.rotation_quaternion=(base.to_3x3().inverted()@defR@base.to_3x3()).to_quaternion()
    bpy.context.view_layer.update()
    v,f,R=capture()
    h=bvh(v,f)
    hits={str(k):len(v)for k,v in h.items()if k not in allowed}
    data={}
    for i in pr:
        length=elen(v[i],ed[i])/orig[i]
        data[i]=np.array([length.min(),np.quantile(length,.99),length.max()]).round(3).tolist()
    if hits:print(kind,hits,flush=True)
    for name,loc,angle in bones:rig.pose.bones[name].matrix_basis=Matrix.Identity(4)
    return {'transforms_mm_deg':bones,'limits':data,'hits':hits}
if __name__=='__main__':
  vr,fr,hr=rest();allowed=approved()
  ed={i:edges(objs[i])for i in ids}
  orig={i:elen(vr[i],ed[i])for i in ids}
  z=(0,0,0);moves=[('camera lift',[('camera.body',(6,-23,19),(-4,0,5))],[85,91]),
            ('lanyard',[('pass.card',(19,-10,5),(0,8,5))],[89,92]),
            ('spine',[('spine',z,(5,0,-11))],[56,91,92]),
            ('chest',[('upper_chest',z,(6,0,11))],[56,91,92]),
            ('head',[('head',z,(0,0,25))],[0,47,92]),
            ('pony',[('ponytail.02',z,(8,0,12))],[47,49]),
            ('arm',[('upper_arm.L',z,(-24,0,0))],[56,57,91]),
            ('leg',[('thigh.L',z,(-18,0,0))],[58,59,91])]
  out={label:perform(label,cmd,pr)for label,cmd,pr in moves}
  if 'wide'in args:
    from itertools import product
    for k in ('spine','upper_chest'):
        for a,b in [(3,8),(3,-8),(0,11),(0,-11),(-3,0),(4,0),(-2,-7),(-2,7),(5,-11),(6,11)]:
            s=k+str((a,b))
            out[s]=perform(s,[(k,z,(a,0,b))],[56,57,91,92])
    for x in [-1,1]:
        for dx,dy,dz in [(19,-10,5),(13,-21,0),(13,0,0),(14,-4,-2)]:
            s='pass'+str((x,dx,dy,dz))
            out[s]=perform(s,[('pass.card',(x*dx,dy,dz),(0.,8.*x,5.*x))],[89,90,92])
        for dx,dy,dz in [(6,-23,19),(18,-12,0),(0,-15,12),(8,-26,26)]:
            s='cam'+str((x,dx,dy,dz))
            out[s]=perform(s,[('camera.body',(x*dx,dy,dz),(-4.,0.,5.*x))],[85,86,91])
        for a in (4,8,12,16,20,24,26):
            s='head'+str(a*x)
            out[s]=perform(s,[('head',z,(0,0,x*a))],[0,47,51,52])
    savejson(A/'母版控制器试摆.json',out)
  print('tests',len(out),'nonempty',sum(bool(q['hits'])for q in out.values()),flush=True)
  savejson(D/('manual_'+args[0]+'.json'),out)
