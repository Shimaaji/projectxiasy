import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []

"""High-flexion details from the evaluated meshes. Angles stay fixed per anatomical side."""
from real_scan import *
from snaps import setup,camera,snap
setup(sc)
out=D/'folds';out.mkdir(exist_ok=True)
base=rest()
checks=[('sit',46.5,56,True),('sit',47.,56,False),('run',18.25,57,True),('review',77.5,57,False),
    ('run',7.5,58,True),('sit',41.5,58,False),('run',16.25,59,False),('run',5.25,59,True),('review',83.5,69,False),
    ('review',33.5,70,False),('run',22.,91,False),('review',120.,91,True),('walk',21.5,92,False),('show',337.,92,True),('run',8.25,71,True)]
def stats(x,e0):
    e=elen(x,e0)
    return [float(np.min(e)),float(np.median(e)),float(np.max(e))]
rows=[]
for idx,(clip,t,i,ext)in enumerate(checks):
    view_frame(clip,t-1)
    v,f,R=capture();e=edges(objs[i]);r=elen(v[i],e)/elen(base[0][i],e)
    edge=e[np.argmax(r) if ext else np.argmin(r)].reshape(1,2)
    b=base[0][i][edge[0]].mean(0);p=v[i][edge[0]].mean(0)
    info=dict(clip=clip,frame=t,id=i,base_center_mm=b,posed_center_mm=p,edge=edge[0],old_mm=elen(base[0][i],edge)[0],new_mm=elen(v[i],edge)[0],ratios=[r.min(),r.max()])
    rows.append(info);print(idx,clip,t,i,*(np.round(y,1)for y in [b,p]),round(info['old_mm'],3),round(info['new_mm'],3),flush=True)
    side=1. if p[0]>=0 else -1.
    for j,(az,el) in enumerate([(side*65,6.),(side*128.,3.),(side*7.,9.)]):
        scale={69:.213,70:.213,91:.475,92:.39,56:.466,57:.49,58:.52,59:.57,71:.38}[i]
        camera(sc,az,el,p/1000.,scale,(820,688));snap(sc,out/(f'case{idx:02d}_{j}.png'))
savejson(A/'关节局部复核.json',rows)
