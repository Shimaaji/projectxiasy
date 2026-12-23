from pathlib import Path
import bpy,sys,os,json,numpy as np
from mathutils.bvhtree import BVHTree
D=Path(os.environ['SYQ_CACHE']);C=Path(__file__).resolve().parents[1]/'检查'
def diagnose(s):
    d={k[2:]:a for k,a in np.load(D/(s+'.npz')).items()}
    v=d['v'][:,[1,0,2]].astype(float)*1000;v[:,1]*=-1
    f=d['tri'];lab=np.load(D/(s+'_labels.npz')); comp=lab['comp'];tc=comp.repeat(d['sizes']-2)
    ct=np.arange(len(comp)).repeat(d['sizes']-2)
    a,b,c=v[f].transpose(1,0,2);area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    F=d['faces'];sz=d['sizes'];i0=np.cumsum(sz)-sz;ii=np.arange(len(F))+1;ii[i0+sz-1]=i0
    e=np.column_stack([F,F[ii]]);es=np.sort(e,axis=1)
    edges,ii,inv,counts=np.unique(es,axis=0,return_counts=True,return_index=True,return_inverse=True)
    inv=inv.ravel()
    flip=np.bincount(inv,weights=np.sign(e[:,1]-e[:,0]))
    bl=lab['vcomp'][edges[:,0]]
    tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    hits=np.array(tree.overlap(tree),int).reshape(-1,2)
    hits=hits[hits[:,0]<hits[:,1]];hits=hits[~(f[hits[:,0],:,None]==f[hits[:,1],None,:]).any((1,2))]
    intra=hits[tc[hits[:,0]]==tc[hits[:,1]]];cross=hits[tc[hits[:,0]]!=tc[hits[:,1]]]
    ii,nn=np.unique(np.sort(tc[cross],axis=1),axis=0,return_counts=True)
    report={}
    for i in np.unique(comp):
        h=intra[tc[intra[:,0]]==i]
        report[int(i)]={'boundary':int(((counts==1)&(bl==i)).sum()),'many':int(((counts>2)&(bl==i)).sum()),'flip':int(((counts==2)&(flip!=0)&(bl==i)).sum()),'self':len(h),'small':int((area[tc==i]<1.e-6).sum()),'selffaces':np.unique(ct[h]).tolist()}
    log=dict(parts=report,pairs={f'{a} {b}':int(n) for (a,b),n in zip(ii,nn)},vertices=len(v),faces=len(sz),duplicates=len(f)-len(np.unique(np.sort(f,axis=1),axis=0)),quad=int((sz==4).sum()),tri=int((sz==3).sum()))
    (C/(s+'-初检.json')).write_text(json.dumps(log,ensure_ascii=False,indent=1),'utf8')
    np.savez(D/(s+'-cuts.npz'),self=intra,cross=cross,counts=counts,edges=edges)
    print(s,'self',len(intra),'cross',len(cross),'pairs',len(ii),'dup',log['duplicates'],'bad',((counts==2)&(flip!=0)).sum(),(counts>2).sum(),'open',(counts==1).sum())
    print([(k,t['self'],t['many'],t['flip'],t['small']) for k,t in report.items() if t['self']+t['many']+t['flip']+t['small']])
for s in 'hbkpa':diagnose(s)
