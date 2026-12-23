"""Run after save, from a fresh background Blender process."""
from pathlib import Path
import sys,hashlib,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scene_gu import *
from collision import *
import bmesh
def sha(data):return hashlib.sha256(data).hexdigest()
def verify():
 path=Path(bpy.data.filepath)
 s=bpy.context.scene;obj=sorted((o for o in s.objects if o.type=='MESH'),key=lambda o:o.name)
 assert len(bpy.data.libraries)==0
 report=dict(blender=bpy.app.version_string,file=path.name,sha256=sha(path.read_bytes()),meshes=len(obj),
   cameras=sum(o.type=='CAMERA' for o in s.objects),defaultCamera=s.camera.name,materials=len(bpy.data.materials),textures={},objects={},faceType={},uv={})
 data={};allv=[];allf=[];n=0;allc=[];fcount=collections.Counter()
 for im in bpy.data.images:
  if im.source!='FILE':continue
  file=TX/Path(im.filepath.lstrip('/')).name
  assert im.packed_file and sha(im.packed_file.data)==sha(file.read_bytes()),im.name
  assert max(im.size)>0
  report['textures'][file.name]=dict(x=im.size[0],y=im.size[1],packedMatches=True,sha256=sha(im.packed_file.data))
 for i,o in enumerate(obj):
  name=o.name;m=o.data;m.calc_loop_triangles()
  assert not m.validate(verbose=False,clean_customdata=False)
  assert not o.hide_render and o.visible_get() and not o.modifiers
  v,f=meshdata(o)
  assert np.isfinite(v).all() and np.isfinite(np.array(o.matrix_world)).all()
  allv.append(v);allf.append(f+n);n+=len(v);allc.append(np.full(len(v),i,dtype='i'))
  m.calc_loop_triangles()
  lens=arr(m.polygons,'loop_total')
  fcount.update(lens.tolist());assert (lens==4).all()
  q=arr(m.loops,'vertex_index').reshape(-1,4)
  b=bmesh.new();b.from_mesh(m)
  at=dict(vertices=len(v),edges=len(b.edges),quads=len(q),uvSets=list(m.uv_layers.keys()),base=o['底色图'],kind=o['分类'],
    openEdges=sum(e.is_boundary for e in b.edges),wireEdges=sum(e.is_wire for e in b.edges),
    multiEdges=sum(len(e.link_faces)>2 for e in b.edges),reversedEdges=sum(e.is_manifold and not e.is_contiguous for e in b.edges),
    pinches=sum(not p.is_manifold for p in b.verts),seams=sum(e.seam for e in b.edges))
  b.free()
  P=v[q];u=np.cross(np.roll(P,-1,1)-P,np.roll(P,1,1)-P)
  at['nonconvex']=int(np.sum((u*u.sum(1)[:,None]).sum(2).min(1)<=0.))
  for mat in m.materials:
   assert mat and mat.use_nodes
   for node in mat.node_tree.nodes:
    if node.type=='UVMAP':assert node.uv_map in m.uv_layers,node.uv_map
    if node.type=='TEX_IMAGE':assert node.image and node.image.packed_file
    if node.type=='GROUP':assert node.node_tree
  for attr in m.attributes:
   if attr.data_type in ['FLOAT_VECTOR','FLOAT']:
    assert np.isfinite(arr(attr.data,'vector',3,np.float32) if attr.data_type=='FLOAT_VECTOR' else arr(attr.data,'value',1,np.float32)).all()
  assert m.uv_layers.active_index==0 and m.uv_layers[0].active_render
  for lay in m.uv_layers:assert np.isfinite(arr(lay.data,'uv',2,np.float32)).all()
  uv=arr(m.uv_layers[0].data,'uv',2,np.float32).reshape(-1,4,2)
  at['selectionGroups']=list(o.vertex_groups.keys())
  if o['分类']=='hair':assert len(at['selectionGroups'])==3
  if o['分类']=='hair' and not name.startswith('20 '):
   assert set(at['selectionGroups'])=={'发根','中段','发梢'}
   at['flowRegion']=int(o['分束高模对应'])
   at['longitudinal']=int(o['发束纵向段数']);at['circumference']=int(o['发束横向段数'])
  if o['分类']=='skirt':assert len(at['selectionGroups'])==20
  report['objects'][name]=at
  data['Q'+str(i)]=q;data['P'+str(i)]=v/K;data['U'+str(i)]=uv
  data['F'+str(i)]=f
 V=np.vstack(allv);F=np.vstack(allf);tri=V[F]
 report['boundsM']=[V.min(0).tolist(),V.max(0).tolist()]
 report['heightM']=float(np.ptp(V[:,2]));report['faceType']=dict(fcount)
 report['duplicateCoordinates']=len(V)-len(np.unique(V,axis=0))
 report['duplicateTriangles']=len(F)-len(np.unique(np.sort(F,1),axis=0))
 ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)*.5
 report['zeroAreaTriangles']=int((ar<1.e-16).sum())
 report['minTriangleArea_mm2']=float(ar.min()*1.e6)
 report['blenderContacts']=pair_report(obj,TMP/'saved_collisions.npz')
 report['total']={k:sum(a[k] for a in report['objects'].values()) for k in ['vertices','edges','quads','openEdges','pinches','multiEdges','wireEdges','reversedEdges','nonconvex']}
 print(report['total'],report['blenderContacts'][:4])
 np.savez(TMP/'saved.npz',**data)
 writej(TMP/'saved.json',report)
verify()
