from pathlib import Path
import bpy, os, numpy as np,json,collections
W=Path(__file__).resolve().parents[1];D=Path(os.environ['SYQ_CACHE']); C=W/'检查'
def get(seq,field,k,dtype):
    a=np.empty(len(seq)*k,dtype);seq.foreach_get(field,a)
    return a.reshape(-1,k)
log={}
for s,key in zip('hbkpa',['头部','身体','书包','画夹','颜料盒']):
    f=next((D/'raw').glob('*'+key+'*.fbx'));bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.fbx_import(filepath=str(f))
    bpy.context.view_layer.update()
    objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    data={}; infos=[]
    for j,o in enumerate(objs):
        m=o.data
        v=get(m.vertices,'co',3,'f');M=np.array(o.matrix_world)
        v=(v@M[:3,:3].T+M[:3,3]).astype('f')
        faces=get(m.loops,'vertex_index',1,'i').ravel()
        size=np.diff(np.r_[get(m.polygons,'loop_start',1,'i').ravel(),len(faces)]).astype('i')
        tri=get(m.loop_triangles,'vertices',3,'i');loops=get(m.loop_triangles,'loops',3,'i')
        assert np.linalg.det(M[:3,:3])>0
        d=dict(v=v,faces=faces,sizes=size,tri=tri,loops=loops)
        if m.uv_layers:d['uv']=get(m.uv_layers.active.data,'uv',2,'f')
        data.update({f'{j}_{k}':a for k,a in d.items()})
        infos.append(dict(name=o.name,vertices=len(v),faces=len(size),counts={int(k):n for k,n in collections.Counter(size).items()},material=[x.name for x in m.materials if x],min=v.min(0).tolist(),max=v.max(0).tolist(),uv=[a.name for a in m.uv_layers],matrix=M.tolist()))
    log[s]=dict(file=f.name,objects=infos,images=list(bpy.data.images.keys()))
    print(s,len(infos),infos[0],log[s]['images'][:3],flush=True)
    np.savez(D/(s+'.npz'),**data)
(C/'模型来源.json').write_text(json.dumps(log,ensure_ascii=False,indent=1),'utf8')
