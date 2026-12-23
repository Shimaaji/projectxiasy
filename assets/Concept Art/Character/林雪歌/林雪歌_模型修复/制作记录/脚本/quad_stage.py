from pathlib import Path
import sys, json, numpy as np, bpy, bmesh, math, re
from mathutils.bvhtree import BVHTree
from collections import Counter
W=Path(__file__).resolve().parents[1]
D=W/'缓存'
C=W/'检查'
O=W.parent
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='01 · 原始拆分与四边面'
sc.view_settings.view_transform='Standard'
sc.render.engine='BLENDER_EEVEE'
bpy.context.preferences.filepaths.save_version=0
def get(seq,field,k,dtype):
    a=np.empty(len(seq)*k,dtype)
    seq.foreach_get(field,a)
    return a.reshape(-1,k)
def save(path):
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
def sub(m):
    xy=get(m.vertices,'co',3,'f')
    vs=get(m.loops,'vertex_index',1,'i').ravel()
    es=get(m.loops,'edge_index',1,'i').ravel()
    edges=get(m.edges,'vertices',2,'i')
    fs=get(m.polygons,'loop_start',1,'i').ravel()
    size=np.diff(np.r_[fs,len(vs)])
    ind=np.arange(len(vs)); nex=ind+1;nex[fs+size-1]=fs
    prv=ind-1;prv[fs]=fs+size-1
    def mid(v):return np.add.reduceat(v,fs,axis=0)/size[:,None]
    vf=np.row_stack([xy,xy[edges].mean(1),mid(xy[vs])])
    face=np.column_stack((vs,es+len(xy),np.arange(len(fs)).repeat(size)+len(xy)+len(edges),es[prv]+len(xy)))
    tex=None
    if m.uv_layers:
        uv=get(m.uv_layers.active.data,'uv',2,'f')
        tex=np.stack([uv,(uv+uv[nex])*.5,mid(uv).repeat(size,0),(uv+uv[prv])*.5],axis=1).astype('f')
    return vf,face,tex
def make(v,f,u,n):
    m=bpy.data.meshes.new(n)
    m.from_pydata(v.tolist(),[],f.tolist())
    if u is not None:
        m.uv_layers.new(name='UVMap').data.foreach_set('uv',u.astype('f').ravel())
    m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    m.update()
    return m
log={}; aligned={}; obs={}
for s in 'hb':
    coll=bpy.data.collections.new('H · 头部 87' if s=='h' else 'B · 身体 49')
    sc.collection.children.link(coll)
    data=dict(np.load(D/('low_'+s+'.npz')))
    for k in sorted([k[:-1] for k in data if k.endswith('v')],key=lambda k:int(k[1:])):
        v=data[k+'v'][:,[1,0,2]].astype(float); v[:,1]*=-1
        if s=='h':v=(v+[.072,0,0])*.286+[0,-.008,.925]
        v*=1.35
        f=data[k+'f']; u=data.get(k+'u')
        n=s.upper()+' | '+k[1:].zfill(2)+' · tripo_part_'+k[1:]
        m=make(v,f,u,n+' source')
        bm=bmesh.new();bm.from_mesh(m); bm.normal_update()
        nf=len(bm.faces)
        bmesh.ops.join_triangles(bm,faces=list(bm.faces),cmp_uvs=(u is not None),angle_face_threshold=math.radians(27),angle_shape_threshold=math.radians(50),topology_influence=.55)
        j=len(bm.faces)
        bm.to_mesh(m); bm.free(); m.update()
        vs,faces,uv=sub(m)
        bpy.data.meshes.remove(m)
        m=make(vs,faces,uv,n)
        o=bpy.data.objects.new(n,m);coll.objects.link(o)
        o['源文件分件']=k
        o['说明']='原件同序顶点保留在起始段。先沿 UV 连续边择优合并三角面，再作一次线性四边化。未清理的回溯副本。'
        if s=='b':
            mat=bpy.data.materials.new(n)
            tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
            tex.image=bpy.data.images.load(str(next((D/'body').rglob('*_part_'+k[1:]+'_basecolor.png'))))
            tex.location=(-460,280)
            mat.node_tree.links.new(tex.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs[0])
            tex.image.pack()
            m.materials.append(mat)
        obs[k]=o
        log[k]={'nv':len(v),'triangles':len(f),'tri_pairs':nf-j,'quads':len(faces),'nv_quad':len(vs),'uv':len(m.uv_layers)}
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_distance=2.4
        a.spaces.active.region_3d.view_location=(0,0,.815)
        a.spaces.active.region_3d.view_rotation=(.70710678,.70710678,0,0)
        a.spaces.active.region_3d.view_perspective='ORTHO'
        a.spaces.active.shading.color_type='TEXTURE'
        a.spaces.active.overlay.show_overlays=False
bpy.context.view_layer.update()
save(W/'01_四边面_清理前.blend')
print('QUADS',len(obs),sum(x['quads'] for x in log.values()),flush=True)
trees={}; vs={}; tri={};bb={}
for k,o in obs.items():
    m=o.data
    v=get(m.vertices,'co',3,'f')
    f=get(m.loop_triangles,'vertices',3,'i')
    a,b,c=v[f].transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    edges=np.sort(np.concatenate([f[:,[i,(i+1)%3]] for i in range(3)]),1)
    edge_counts=np.unique(edges[:,0].astype(np.int64)*len(v)+edges[:,1],return_counts=True)[1]
    vs[k]=v;tri[k]=f
    bb[k]=v.min(0),v.max(0)
    trees[k]=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    selfpairs=np.asarray(trees[k].overlap(trees[k]),int).reshape(-1,2)
    selfpairs=selfpairs[selfpairs[:,0]<selfpairs[:,1]]
    selfpairs=selfpairs[~(f[selfpairs[:,0],:,None]==f[selfpairs[:,1],None,:]).any((1,2))]
    log[k].update(self_intersections=len(selfpairs),degenerate=int((area<1.e-13).sum()),boundary=int((edge_counts==1).sum()),nonmanifold_gt2=int((edge_counts>2).sum()),duplicate_vertex=int(len(v)-len(np.unique(v,axis=0))),duplicate_triangles=int(len(f)-len(np.unique(np.sort(f,axis=1),axis=0))))
hits={}
for i,k in enumerate(obs):
    for q in list(obs)[i+1:]:
        if (bb[k][0]>bb[q][1]).any() or (bb[q][0]>bb[k][1]).any():continue
        cuts=trees[k].overlap(trees[q])
        if len(cuts):hits[k+'-'+q]=len(cuts)
(C/'01_quad_contacts.json').write_text(json.dumps(dict(objects=log,cross=hits),indent=1),'utf8')
print('CONTACTS',len(hits),sorted(hits.items(),key=lambda j:-j[1])[:30])
print({k:sum(d[k] for d in log.values()) for k in log['h0']})
