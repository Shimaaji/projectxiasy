"""Read Xia Shiyan rest geometry for foot proportions. The sampled reference is not part of the output mesh."""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from paths import *
from collision import arr
import numpy as np,hashlib
def collect():
 s=bpy.context.scene
 items={};store={}
 sel=sorted([o for o in s.objects if o.type=='MESH' and (o.name[:2] in ('07','08','09','10') or '虹膜' in o.name or '瞳' in o.name)],key=lambda o:o.name)
 for o in sel:
  h=o.name;A=np.array(o.matrix_world)
  m=o.data
  v=(arr(m.vertices,'co',3,np.float32)@A[:3,:3].T+A[:3,3])*1e3
  ident=str(len(items));store['v'+ident]=v
  store['f'+ident]=arr(m.loop_triangles,'vertices',3)
  items[h]={'id':ident,'min':v.min(0).round(2).tolist(),'max':v.max(0).round(2).tolist(),'dim':np.ptp(v,0).round(2).tolist(),'polys':len(m.polygons),'mat':[a.name for a in m.materials][:2]}
  if h[:2] in ('08','10') or '虹膜' in h or '瞳' in h:print(h,items[h]['polys'],*np.round([v.min(0),v.max(0),np.ptp(v,0)],1))
 np.savez(TMP/'xia_foot.npz',**store)
 writej(TMP/'xia_foot.json',{'project':Path(bpy.data.filepath).name,'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'items':items})
if __name__=='__main__':collect()
