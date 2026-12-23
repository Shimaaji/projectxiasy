"""Screen extents on the evaluated meshes. Inspect the full body and the tracked hair and pleats independently."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from orbit_b import *
from assay_h import shapes_of,verts
def main(k):
 r=ob[RIG];assert r.animation_data.action.name==title(k)
 sh=shapes_of(r);parts=list(sh['ranges'].values())
 V=np.empty((sh['nv'],3),'f');F=np.empty((sh['nf'],3),'i')
 draw=np.zeros(len(V),bool)
 draw[parts[6][0]:parts[6][1]]=1;draw[parts[63][0]:]=1
 # Track the ends of long hair and the full garment. The side view is a deliberate waist close-up.
 for name,(i,j) in sh['ranges'].items():ob[name].data.vertices.foreach_get('co',V[i:j].ravel())
 tails=draw&(V[:,2]<1.0);head=draw&(V[:,2]>=1.0)
 azimuth=['saved','A','B','W']+(['R','S'] if k in ['link','cut']else [])
 result={tag:[]for tag in azimuth}
 for i in range(1,NFR[k]+1):
  frame(i);dg=bpy.context.evaluated_depsgraph_get();verts(sh,dg,V,F)
  r1=V*1000.
  for tag in azimuth:
   if tag=='saved':
    c=s.camera.evaluated_get(dg)
    rot=np.asarray(c.matrix_world)[:3,:3];center=np.asarray(c.matrix_world)[:3,3]*1.e3
    w,h=s.render.resolution_x,s.render.resolution_y;z=c.data.ortho_scale*1000.*min(1.,h/w)
   else:
    (w,h),(center,z,az,el)=(track if tag in ['R','S']else shot)(k,i,r,tag)
    a,e=math.radians(az),math.radians(el)
    rot=np.array([[math.cos(a),-math.sin(e)*math.sin(a)],[math.sin(a),math.sin(e)*math.cos(a)],[0.,math.cos(e)]])
   v=r1 if tag!='S'else r1[tails]
   extents=[]
   for dim,extent in enumerate((w,h)):
    pos=np.einsum('ij,j->i',v,rot[:,dim]) - rot[:,dim]@center
    delta=0.
    if tag=='W' and k in LOOPS:
     delta=rot[1,dim]*(-1220. if k=='walk'else -2010.)*(LOOPS[k]-1)
    extents.extend([.5+(pos.min()+min(0.,delta))*h/(z*extent),.5-(pos.max()+max(0.,delta))*h/(z*extent)])
   result[tag].append(extents)
 stats={}
 for tag,rows in result.items():
  A=np.array(rows);stats[tag]=dict(left_right_bottom_top_fraction=A.min(0),at=A.argmin(0)+1)
  print(k,tag,stats[tag],flush=True)
 writej(stage()/('lens_'+k+'.json'),stats)
if __name__=='__main__':main(sys.argv[-1])