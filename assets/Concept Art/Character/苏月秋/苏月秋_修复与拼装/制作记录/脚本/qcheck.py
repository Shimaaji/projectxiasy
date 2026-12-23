from pathlib import Path
import sys, json, numpy as np
from collections import defaultdict,Counter
import bpy
from mathutils.bvhtree import BVHTree
W=Path(__file__).resolve().parents[1];D=Path(__import__('os').environ['SYQ_CACHE']);C=D
def get(seq,field,k,dtype):
    a=np.empty(len(seq)*k,dtype)
    seq.foreach_get(field,a)
    return a.reshape(-1,k)
def qc(tag,obs,scale=1.):
    trees={}; vs={}; tri={};bb={};log={};ff={}
    for k,o in obs.items():
        m=o.data
        v=get(m.vertices,'co',3,'f').astype(float)
        M=np.array(o.matrix_world,dtype=float)
        v=((v@M[:3,:3].T+M[:3,3])*scale).astype('f')
        f=get(m.loop_triangles,'vertices',3,'i')
        assert len(f)==2*len(m.polygons) and all(len(t.vertices)==4 for t in m.polygons)
        a,b,c=v[f].transpose(1,0,2)
        area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
        q=get(m.loops,'vertex_index',1,'i').reshape(-1,4)
        e=np.column_stack((q.ravel(),np.roll(q,-1,1).ravel()))
        edge=np.sort(e,1)
        _,inv,counts=np.unique(edge[:,0].astype(np.int64)*len(v)+edge[:,1],return_inverse=True,return_counts=True)
        inv=inv.ravel()
        orientation=np.bincount(inv,weights=np.sign(e[:,0]-e[:,1]))
        vq=v[q].astype(float)
        ve=np.roll(vq,-1,axis=1)-vq
        ns=np.cross(ve,np.roll(ve,-1,axis=1))
        lenN=np.linalg.norm(ns,axis=-1)
        ref=ns.sum(1)
        dots=(ns*ref[:,None]).sum(-1)/np.maximum(1.e-24,lenN*np.linalg.norm(ref,axis=1)[:,None])
        concave=(dots<1e-5).any(1)
        vs[k]=v;tri[k]=f;ff[k]=q
        bb[k]=v.min(0),v.max(0)
        trees[k]=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
        selfpairs=np.asarray(trees[k].overlap(trees[k]),int).reshape(-1,2)
        selfpairs=selfpairs[selfpairs[:,0]<selfpairs[:,1]]
        selfpairs=selfpairs[~(f[selfpairs[:,0],:,None]==f[selfpairs[:,1],None,:]).any((1,2))]
        log[k]=dict(vertices=len(v),quads=len(q),self_intersections=len(selfpairs),degenerate=int((area<1.e-9).sum()),boundary=int((counts==1).sum()),nonmanifold_gt2=int((counts>2).sum()),inconsistent=int(((counts==2)&(orientation!=0)).sum()),duplicate_vertex=int(len(v)-len(np.unique(v,axis=0))),duplicate_triangles=int(len(f)-len(np.unique(np.sort(f,axis=1),axis=0))),concave=int(concave.sum()),min_area=float(area.min()/2),minimum_edge=float(np.linalg.norm(ve,axis=2).min()),q_bad=np.flatnonzero(concave)[:24].tolist(),self_quads=np.unique(selfpairs//2)[:24].tolist())
    np.savez(D/(tag+'_split.npz'),**{k:get(o.data.loop_triangles,'loops',3,'i') for k,o in obs.items()})
    hits={};specific={}
    for i,k in enumerate(obs):
        for q in list(obs)[i+1:]:
            if (bb[k][0]>bb[q][1]).any() or (bb[q][0]>bb[k][1]).any():continue
            cuts=trees[k].overlap(trees[q])
            if len(cuts):
                hits[k+' / '+q]=len(cuts)
                idx=np.asarray(cuts)[:,0]
                vp=vs[k][tri[k][idx]].reshape(-1,3)
                specific[k+' / '+q]=[len(cuts),vp.min(0).tolist(),vp.max(0).tolist()]
    allpts=np.vstack(list(vs.values()))
    allq=np.vstack([q+offset for q,offset in zip(ff.values(),np.cumsum([0]+[len(v) for v in vs.values()]))])
    _,inv=np.unique(allpts,axis=0,return_inverse=True)
    allq=np.sort(inv.ravel()[allq],axis=1)
    identical=len(allq)-len(np.unique(allq,axis=0))
    total={k:sum(d[k] for d in log.values()) for k in next(iter(log.values())) if isinstance(next(iter(log.values()))[k],int)}
    total['duplicate_quads_all_objects']=identical
    (C/(tag+'_qc.json')).write_text(json.dumps(dict(totals=total,objects=log,cross=hits,cross_extents=specific),ensure_ascii=False,indent=1),'utf8')
    print('CONTACTS',len(hits),total,flush=True)
    involved=set([x for k in hits for x in k.split(' / ')])
    print('No cuts',[k for k in obs if k not in involved])
    for k,l in log.items():
        if l['self_intersections']+l['concave']+l['nonmanifold_gt2']+l['inconsistent']>0:print(k,'si',l['self_intersections'],l['self_quads'][:12],'cc',l['concave'],l['q_bad'][:12],flush=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for tag in args:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        data=dict(np.load(D/(tag+'_qc.npz')))
        obs={}
        for name in data['names']:
            m=bpy.data.meshes.new(str(name))
            v,q=data[name+'v'],data[name+'q']
            m.from_pydata(v.tolist(),[],q.tolist())
            m.update()
            obs[str(name)]=bpy.data.objects.new(str(name),m)
        qc(tag,obs)

