import bpy,bmesh,sys,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from paths import *
from scale_gu import *
from collision import *
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def separate(v,ix,n):
 p=np.arange(len(v))
 def parent(i):
  while p[i]!=i:p[i]=p[p[i]];i=p[i]
  return i
 pos=0
 for k in n:
  for i in range(1,k):
   a,b=parent(ix[pos]),parent(ix[pos+i]);p[max(a,b)]=min(a,b)
  pos+=k
 return np.unique([parent(i) for i in range(len(v))],return_inverse=True)[1].ravel()
def stats(obs):
 stats={}
 for o in obs:
  v,t=meshdata(o);m=o.data
  pos=arr(m.polygons,'loop_start');ix=arr(m.loops,'vertex_index');n=arr(m.polygons,'loop_total')
  nxt=np.arange(len(ix))+1;nxt[pos+n-1]=pos
  e=np.stack([ix,ix[nxt]],1);e,k=np.unique(np.sort(e,1),return_counts=True,axis=0)
  dup=len(t)-len(np.unique(np.sort(t,1),axis=0))
  stats[o.name]={'v':len(v),'face_types':dict(collections.Counter(n.tolist())),'boundary':int(sum(k==1)),'multi':int(sum(k>2)),'duplicate_triangles':int(dup)}
 return stats
allobs=[]
for code,gname in [('h0','01 头部'),('b0','02 身体')]:
 col=bpy.data.collections.new(gname);sc.collection.children.link(col)
 m=bpy.data.materials.new(code+' · Tripo');m.use_nodes=True
 tree=m.node_tree;tex=tree.nodes.new('ShaderNodeTexImage');tex.location=(-520,300);tex.image=bpy.data.images.load(str(TMP/(code+'.jpg')));tex.image.pack()
 tree.links.new(tex.outputs[0],tree.nodes.get('Principled BSDF').inputs[0])
 a=np.load(TMP/f'{code}_0.npz');v=a['v'][:,[1,0,2]]*[1000.,-1000.,1000.];v[:,2]-=v[:,2].min()
 v=place(v,code)*K
 ix=a['ix'];uv=a['uv'];n=a['n'];c=separate(v,ix,n)
 for i in range(c.max()+1):
  name=('H' if code=='h0' else 'B')+str(i).zfill(2)
  vs=c==i;loops=vs[ix];count=n[loops[n.cumsum()-1]]
  u,f=np.unique(ix[loops],return_inverse=True)
  fs=np.split(f.ravel(),np.cumsum(count)[:-1])
  me=bpy.data.meshes.new(name);me.from_pydata(v[u].tolist(),[],[q.tolist() for q in fs]);me.update()
  me.uv_layers.new(name='Tripo').data.foreach_set('uv',uv[loops].ravel())
  o=bpy.data.objects.new(name,me);col.objects.link(o);me.materials.append(m);allobs.append(o)
  me.shade_smooth()
bpy.context.view_layer.update()
report={}
for stage in ['source','simple_quads']:
 if stage=='simple_quads':
  # Simple split all face corners using edge and face midpoints, including source UV borders.
  for o in allobs:
   m=o.data;v=arr(m.vertices,'co',3,np.float32);n=arr(m.polygons,'loop_total')
   uv=arr(m.uv_layers.active.data,'uv',2,np.float32);ix=arr(m.loops,'vertex_index');pos=arr(m.polygons,'loop_start')
   nx=np.arange(len(ix))+1;nx[pos+n-1]=pos
   pr=np.argsort(nx);e,ei=np.unique(np.sort(np.c_[ix,ix[nx]],axis=1),axis=0,return_inverse=True);ei=ei.ravel()
   nv=np.vstack([v,v[e].mean(1),np.add.reduceat(v[ix],pos,axis=0)/n[:,None]])
   nf=np.stack([ix,len(v)+ei,len(v)+len(e)+np.arange(len(n)).repeat(n),len(v)+ei[pr]],1)
   nu=np.stack((uv,.5*(uv+uv[nx]),(np.add.reduceat(uv,pos,axis=0)/n[:,None]).repeat(n,axis=0),.5*(uv+uv[pr])),1)
   m.clear_geometry();m.from_pydata(nv.tolist(),[],nf.tolist());m.update()
   if not m.uv_layers:m.uv_layers.new(name='Tripo')
   m.uv_layers.active.data.foreach_set('uv',nu.astype('f').ravel());m.shade_smooth()
  bpy.context.view_layer.update()
 report[stage]={'objects':stats(allobs),'contacts':pair_report(allobs,TMP/(stage+'_pairs.npz'))}
 print(stage,'contacts',len(report[stage]['contacts']),flush=True)
 writej(D/'01_初始网格.json',report)
sc.name='只转四边面 · 保留缺陷用于比对'
bpy.context.preferences.filepaths.save_version=0
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  s=a.spaces.active;s.shading.color_type='TEXTURE';s.overlay.show_overlays=False;s.region_3d.view_distance=2.25;s.region_3d.view_rotation=(.7071068,.7071068,0,0);s.region_3d.view_location=(0,0,.825);s.region_3d.view_perspective='ORTHO'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'01_等比试拼_仅转四边面.blend'),compress=True)

