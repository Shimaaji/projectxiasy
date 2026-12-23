"""Complement the BVH contacts with double-precision shared-plane and near-parallel overlap tests.
Uses the saved loop triangles and input coordinates in mm. Areas are measured projected
onto the first face (symmetric for coplanar triangles)."""
from artsuite import *
import shapely as sh,numba
from collections import defaultdict
@numba.njit(cache=True)
def sweep(lo,hi,idx,n,tol,cosine):
    ou=[]
    for ii in range(len(idx)):
        i=idx[ii]
        for jj in range(ii+1,len(idx)):
            j=idx[jj]
            if lo[j,2]>hi[i,2]+tol:break
            if lo[j,0]>hi[i,0]+tol or lo[i,0]>hi[j,0]+tol:continue
            if lo[j,1]>hi[i,1]+tol or lo[i,1]>hi[j,1]+tol:continue
            dot=n[i,0]*n[j,0]+n[i,1]*n[j,1]+n[i,2]*n[j,2]
            if abs(dot)<cosine:continue
            ou.append((i,j))
    return np.array(ou,np.int64)
def data(m):
    xyz=[];names=[];faceid=[]
    for i,p in enumerate(m.parts):
        t=p.q.ravel()[p.params['split']]
        xyz.append(p.v[t]*1.35);names.extend([i]*len(t));faceid.extend(range(len(t)))
    return np.vstack(xyz),np.array(names),np.array(faceid)
def coincident(m,tag):
    tri,obj,tid=data(m)
    n=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
    lo=tri.min(1);hi=tri.max(1)
    ab=sweep(lo,hi,lo[:,2].argsort(),n,.05,np.cos(np.deg2rad(5.)))
    print('candidates',len(ab),flush=True)
    dist=[];areas=[];ids=[]
    for k in range(0,len(ab),65000):
        i,j=ab[k:k+65000].T
        # Test separated triangles on the same or parallel planes. Shared edges
        # and shared vertices have zero area unless the two surfaces fold back.
        ii=np.arange(len(i))
        project=np.argmax(abs(n[i]),axis=1)
        axes=(project[:,None]+[1,2])%3
        a=np.take_along_axis(tri[i],axes[:,None,:],axis=2)
        b=np.take_along_axis(tri[j],axes[:,None,:],axis=2)
        # Fast strict bbox pretest in the dominant plane.
        cand=(np.minimum(a.max(1),b.max(1))-np.maximum(a.min(1),b.min(1))>1.e-9).all(1)
        idx=np.where(cand)[0]
        if not len(idx):continue
        p,q=sh.polygons(a[idx]),sh.polygons(b[idx])
        # Drop common sides without interior crossing.
        hit=sh.relate_pattern(p,q,'T********')
        if not hit.any():continue
        geom=sh.intersection(p[hit],q[hit]);idx=idx[hit]
        ar=sh.area(geom)/abs(n[i[idx],project[idx]])
        valid=ar>1.e-8
        if not valid.any():continue
        idx=idx[valid];ar=ar[valid];geom=geom[valid]
        xy,kid=sh.get_coordinates(geom,return_index=True)
        pairs=np.array([i[idx],j[idx]]).T
        h=[]
        flat=project[idx][kid];ax=axes[idx][kid]
        for which in [0,1]:
            v=pairs[kid,which]
            v0=tri[v,0]
            nn=n[v]
            H=(np.sum(v0*nn,1)-np.sum(xy*np.take_along_axis(nn,ax,axis=1),1))/nn[np.arange(len(v)),flat]
            h.append(H)
        delta=(h[0]-h[1])*abs(n[pairs[kid,0],flat])
        maxerr=np.zeros(len(idx))
        np.maximum.at(maxerr,kid,abs(delta))
        ids.append(pairs);areas.append(ar);dist.append(maxerr)
    pairs=np.vstack(ids);ar=np.concatenate(areas);de=np.concatenate(dist)
    i,j=pairs.T
    angle=abs(np.sum(n[i]*n[j],1))
    sel=de<.05
    ii0,jj0=pairs[sel].T
    # Keep the exact pairs for visibility tests without rounding.
    np.savez(D/f'near_{tag}.npz',pairs=pairs[sel],ar=ar[sel],gap=de[sel],cos=np.sum(n[ii0]*n[jj0],axis=1),ob=obj[pairs[sel]],fid=tid[pairs[sel]])
    def grouping(test):
        select=np.where(test)[0];d=defaultdict(list)
        for k in select:
            a,b=sorted(obj[pairs[k]])
            key=m.parts[a].params['outname']+' / '+m.parts[b].params['outname']
            d[key].append(k)
        stat=[]
        for key,lst in d.items():
            l=np.array(lst)
            largest=l[ar[l].argmax()]
            m0,m1=pairs[largest]
            stat.append(dict(pair=key,count=len(l),area_max_mm2=float(ar[l].max()),area_sum_mm2=float(ar[l].sum()),max_gap_mm=float(de[largest]),centroid_mm=tri[m0].mean(0).round(5).tolist(),examples=[(m.parts[obj[t]].params['outname'],int(tid[t]//2)) for t in [m0,m1]]))
        stat.sort(key=lambda item:-item['area_sum_mm2'])
        return dict(total=len(select),pairs=len(stat),area_sum_mm2=float(ar[select].sum()),reports=stat)
    exact=grouping((angle>1.-1.e-8)&(de<.0001))
    near=grouping((angle>np.cos(np.deg2rad(2.)))&(de<.02))
    less=grouping(de<.05)
    print(tag,'coplanar',exact['total'],exact['area_sum_mm2'],'2deg_20um',near['total'],near['area_sum_mm2'],'5deg_50um',less['total'],less['area_sum_mm2'],flush=True)
    print('largest near',str(near['reports'][:2])[:530],flush=True)
    savejson(C/(tag+'_coincident.json'),dict(triangles=len(tri),candidates=len(ab),exact=exact,near=near,broader=less))
if __name__=='__main__':
    for tag in ['main','alt']:coincident(reopened(tag),tag)