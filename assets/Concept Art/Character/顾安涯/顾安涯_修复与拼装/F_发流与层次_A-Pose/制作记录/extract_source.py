"""Read the saved A-Pose as numerical arrays, no Python state restored."""
from pathlib import Path
import os,sys,bpy,numpy as np,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import *
from collision import arr
def readback(prefix):
 scene=bpy.context.scene
 meta={'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'objects':{}}
 store={}
 for obj in sorted([a for a in scene.objects if a.type=='MESH'],key=lambda a:a.name):
  me=obj.data
  k=obj.name
  if not np.allclose(obj.matrix_world,np.eye(4)):raise RuntimeError(k)
  r=meta['objects'][k]={'id':str(len(meta['objects'])),'mat':obj['分类'],'uvs':[a.name for a in me.uv_layers],
          'zone':obj.get('分区'),'cols':obj.get('发束横向段数'),'rows':obj.get('发束纵向段数',-1)+1}
  j=r['id']
  store['v'+j]=arr(me.vertices,'co',3,np.float32)
  store['q'+j]=arr(me.loops,'vertex_index').reshape(-1,4)
  for i,layer in enumerate(me.uv_layers):
   store['u'+str(i)+'_'+j]=arr(layer.data,'uv',2,np.float32).reshape(-1,4,2)
  for attr in me.attributes:
   if attr.domain!='POINT' or attr.name.startswith('.') or attr.name=='position':continue
   if attr.data_type=='FLOAT_VECTOR':store['a'+j+'_'+attr.name]=arr(attr.data,'vector',3,np.float32)
   if attr.data_type=='FLOAT':store['a'+j+'_'+attr.name]=arr(attr.data,'value',1,np.float32)
  store['f'+j]=arr(me.loop_triangles,'vertices',3)
 print('MESHES',len(meta['objects']),'TAGS',len(store))
 print(scene.name,scene.render.engine,scene.camera.name, [a.name for a in bpy.data.images])
 print([a.name for a in bpy.data.node_groups])
 np.savez(TMP/(prefix+'.npz'),**store);writej(TMP/(prefix+'.json'),meta)
if __name__=='__main__':readback(sys.argv[-1])
