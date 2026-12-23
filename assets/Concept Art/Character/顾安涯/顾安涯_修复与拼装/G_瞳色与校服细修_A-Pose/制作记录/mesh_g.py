import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from blender_g import *
def selection(o,groups):
 for key,mask in groups.items():
  ids=np.flatnonzero(mask)
  if len(ids):
   o.vertex_groups.new(name=key).add(ids.tolist(),1.,'REPLACE')
def setdata(mesh,k,a):
 v=a.ndim==2
 if k in mesh.attributes:mesh.attributes.remove(mesh.attributes[k])
 m=mesh.attributes.new(k,'FLOAT_VECTOR' if v else 'FLOAT','POINT')
 m.data.foreach_set('vector' if v else 'value',np.ascontiguousarray(a,dtype='f').ravel())
def setseams(me,q,uv):
 a=q.ravel();b=np.roll(q,-1,1).ravel();n=len(me.vertices)
 t=np.minimum(a,b).astype('int64')*n+np.maximum(a,b)
 sig=t.argsort();d=t[sig][:-1]==t[sig][1:]
 l=sig[:-1][d];r=sig[1:][d]
 u=uv.reshape(-1,2)
 ln=4*(l//4)+(l+1)%4;rn=4*(r//4)+(r+1)%4
 cut=np.any(u[l]!=u[rn],1)|np.any(u[ln]!=u[r],1)
 e=np.sort(arr(me.edges,'vertices',2),1).astype('int64')
 mark=np.isin(e[:,0]*n+e[:,1],t[l[cut]])
 me.edges.foreach_set('use_seam',mark)
def addmesh(k,kind,col,material,tex,v,q,uv,attrs,uvname='UVMap',groups=None,shade=True):
 assert k not in bpy.data.objects,k
 me=bpy.data.meshes.new(k)
 me.from_pydata(v.tolist(),[],q.tolist())
 me.update()
 assert not me.validate(verbose=True),k
 layer=me.uv_layers.new(name=uvname);layer.data.foreach_set('uv',np.ascontiguousarray(uv,'f').ravel())
 me.uv_layers.active_index=0;layer.active_render=True
 setseams(me,q,uv)
 for n,t in attrs.items():setdata(me,n,t)
 me.polygons.foreach_set('use_smooth',np.full(len(q),shade,dtype=np.bool_))
 me.materials.append(material)
 o=bpy.data.objects.new(k,me);col.objects.link(o)
 o['分类']=kind;o['底色图']=tex
 o.color=material.diffuse_color
 if groups:selection(o,groups)
 me.update()
 return o
def newcol(root,name,tag='NONE'):
 a=bpy.data.collections.new(name)
 root.children.link(a)
 if tag!='NONE':a.color_tag=tag
 return a
def remove_geo(o):
 me=o.data
 bpy.data.objects.remove(o,do_unlink=True)
 if me.users==0:bpy.data.meshes.remove(me)
def remove_orphans():
 for m in list(bpy.data.materials):
  if m.users==0:bpy.data.materials.remove(m)
 for j in range(3):
  for g in list(bpy.data.node_groups):
   if not g.users:bpy.data.node_groups.remove(g)
def readback(path):
 with np.load(path) as d:
  for j,(name,kind,attrs) in enumerate(zip(d['keys'].tolist(),d['kinds'].tolist(),d['attrs'].tolist())):
   def f(key):return d[str(j)+'_'+key]
   yield name,kind,f('v'),f('q'),f('uv'),{n:f(n)for n in attrs.split(' ') if n}
