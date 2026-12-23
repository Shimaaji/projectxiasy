from pathlib import Path
import numpy as np, json,bpy,sys
from mathutils.bvhtree import BVHTree
W=Path(__file__).resolve().parents[1];D=W/'缓存';C=W/'检查'
def measure(s):
    names=[];bb={};trees={};log={};tri={};sites={}
    d=np.load(D/('low_'+s+'.npz'));key=next(k[:-1] for k in d if k.endswith('v'))
    v=d[key+'v'][:,[1,0,2]]*1000;v[:,1]*=-1
    f=d[key+'f'];sz=d[key+'sizes'];ix=d[key+'faces'];uv=d[key+'uvs']
    lab=np.load(D/('native_'+s+'_lab.npy'));polys=lab[ix[np.r_[0,sz.cumsum()[:-1]]]]
    uvlab=np.load(D/('native_'+s+'_UV.npy')).repeat(sz-2)
    si_islands=[]
    for i in range(lab.max()+1):
        name=s+str(i);names.append(name)
        ft=f[lab[f[:,0]]==i]
        iv,inv=np.unique(ft,return_inverse=True)
        P=v[iv];F=inv.reshape(-1,3)
        a,b,c=P[F].transpose(1,0,2)
        area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
        q=F
        e=np.column_stack((q.ravel(),np.roll(q,-1,1).ravel()))
        edge=np.sort(e,1)
        ee,inv,counts=np.unique(edge[:,0].astype(np.int64)*len(P)+edge[:,1],return_inverse=True,return_counts=True)
        inv=inv.ravel()
        orientation=np.bincount(inv,weights=np.sign(e[:,0]-e[:,1]))
        tree=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
        sp=np.asarray(tree.overlap(tree),int).reshape(-1,2)
        sp=sp[sp[:,0]<sp[:,1]];sp=sp[~(q[sp[:,0],:,None]==q[sp[:,1],None,:]).any((1,2))]
        il=uvlab[lab[f[:,0]]==i]
        cr=np.sort(il[sp],axis=1)
        from collections import Counter
        pairs=Counter([tuple(int(x) for x in row) for row in cr])
        if pairs:si_islands.append((name,pairs.most_common()))
        keycut=np.unique(ft[sp]);sites[name+'cuts']=keycut
        co=np.intersect1d(np.arange(len(sz))[polys==i],np.where(sz==4)[0])
        qu=ix[np.r_[0,sz.cumsum()[:-1]][co,None]+np.arange(4)]
        ve=np.roll(v[qu],-1,axis=1)-v[qu]
        ns=np.cross(ve,np.roll(ve,-1,axis=1));ref=ns.sum(1)
        dots=(ns*ref[:,None]).sum(-1)/np.maximum(1.e-24,np.linalg.norm(ns,axis=-1)*np.linalg.norm(ref,axis=1)[:,None])
        log[name]=dict(n=len(P),quads=len(co),tris=int(((sz==3)&(polys==i)).sum()),euler=len(P)+len(q)-len(ee),boundary=int((counts==1).sum()),multi=int((counts>2).sum()),flip=int(((counts==2)&(orientation!=0)).sum()),si=len(sp),deg=int((area<1e-9).sum()),concave=int((dots<1e-5).any(1).sum()),duplicate=int(len(q)-len(np.unique(np.sort(q,axis=1),axis=0))))
        trees[name]=tree;bb[name]=P.min(0),P.max(0);tri[name]=ft
        if i<18:print(name,list(log[name].values()))
    hits={}
    for i,k in enumerate(names):
        for p in names[i+1:]:
            if (bb[k][0]>bb[p][1]).any() or (bb[p][0]>bb[k][1]).any():continue
            cuts=trees[k].overlap(trees[p])
            if len(cuts):
                hits[k+' / '+p]=len(cuts)
                sites[k+'_'+p]=np.unique(tri[k][np.array(cuts)[:,0]])
                sites[p+'_'+k]=np.unique(tri[p][np.array(cuts)[:,1]])
    totals={k:int(sum(z[k] for z in log.values())) for k in next(iter(log.values()))}
    (C/('native_'+s+'_raw.json')).write_text(json.dumps(dict(totals=totals,objects=log,cross=hits),indent=1,default=int),'utf8')
    np.savez(D/('native_'+s+'_sites.npz'),**sites)
    (C/('native_'+s+'_si.json')).write_text(json.dumps(si_islands,indent=1))
    for n,p in si_islands:print(n,p[:12])
for s in 'kj':measure(s)
