"""Generate light, clearly identified reference meshes ONLY for the offline WebGL comparison."""
from base import *
import fast_simplification as fs, time, gc,cv2
from scipy.spatial import cKDTree
def proxy(tag):
    t=time.time()
    d=np.load(D/(tag+'high.npz'))
    q=d['tri'];p=d['v']
    _,idx,inv=np.unique(np.rint(p*1.e7).astype('i').view('V12').ravel(),return_index=True,return_inverse=True)
    tri=inv.astype('i')[q];del inv
    ok=(np.diff(np.sort(tri,axis=1),axis=1)>0).all(1)
    print(tag,'weld',len(p),len(idx),'tri',len(tri),ok.sum(),'time',round(time.time()-t,1),flush=True)
    v,f=fs.simplify(p[idx].astype(float),tri[ok],target_count=465000 if tag=='H' else 356000,agg=5)
    v=v.astype('f');f=f.astype('i')
    print(tag,'simplified',len(v),len(f),'time',round(time.time()-t,1),flush=True)
    n=norm(v,f)
    # Colour per vertex is sampled only for visual reference, not to rebake the artwork.
    tree=cKDTree(p[idx])
    dist,nn=tree.query(v,k=3,workers=5)
    uv=d['uv'][idx[nn]]
    img=np.asarray(tex(tag))
    h,w=img.shape[:2]
    col=np.vstack([cv2.remap(img,np.ascontiguousarray((u*[w,-h]+[-.5,h-.5]).astype('f')),None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for u in np.array_split(uv,16)])
    weights=1./((dist+.00009)**1.56)
    c=np.rint((col*weights[:,:,None]).sum(1)/weights.sum(1)[:,None]).astype('u1')
    np.savez(D/(tag+'view.npz'),v=v,f=f,n=n,c=c)
    print(tag,'vertex colors',round(time.time()-t,1),flush=True)
def assess(tag):
    from render import Preview
    d=np.load(D/(tag+'view.npz'))
    ref=np.load(D/(tag+'high.npz'))
    g=Preview({0:(ref['v'],ref['tri'],None,ref['n']),1:(d['v'],d['f'],None,d['n'])})
    stats=[];thumb=[]
    for a,b in [(0,0),(90,0),(-90,0),(180,0),(-28,11),(142,19)]:
        frames=[];depth=[]
        for i in [0,1]:
            im,z=g.draw(a,b,(1400,1400),1.1,(0,0,.5),pick=[i],shade=1.,bg=(255,255,255),depth=True)
            im.thumbnail((305,305));frames.append(im);depth.append(z)
        x,y=depth
        I=(x>-2)&(y>-2);U=(x>-2)|(y>-2)
        stats.append({'azimuth':a,'elevation':b,'silhouette_IoU':I.sum()/U.sum(),'depth_mm_percentiles_50_95_99':np.percentile(abs(x-y)[I],[50,95,99])*(.346 if tag=='H' else .401)*1340})
        thumb.extend(frames)
    g.close()
    grid(thumb,4).save(D/(tag+'approx.jpg'),quality=96)
    print(tag,'min IoU',min(x['silhouette_IoU'] for x in stats),'worst p95',max(x['depth_mm_percentiles_50_95_99'][1] for x in stats),flush=True)
    return {'part':'头部' if tag=='H' else '书包','source_triangles':len(ref['tri']),'preview_triangles':len(d['f']),'samples':stats}
if __name__=='__main__':
    for tag in sys.argv[1:] or 'HK':
        proxy(tag);gc.collect()
    items=[assess(tag) for tag in 'HK']
    savejson(C/'审模页_高模轻量副本.json',{'用途':'仅用于离线网页旋转比对。核对近似副本与原始高模，Blender 工程与高模对照底图不使用轻量副本。','method':'Six orthographic views. 1400 px, common framing. Absolute depth percentiles over intersecting silhouettes.','parts':items})

