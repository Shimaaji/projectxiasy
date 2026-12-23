from coplanar import *
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
def rays(m,tag):
    tri,obj,tid=data(m)
    d=dict(np.load(D/('near_'+tag+'.npz')))
    pa=d['pairs']
    n=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
    mesh=trimesh.Trimesh(tri.reshape(-1,3),np.arange(len(tri)*3).reshape(-1,3),process=False)
    engine=RayMeshIntersector(mesh,scale_to_box=False)
    dirs=np.array([view(a,b)[2] for b in [-70,-50,-30,-18,-8,0,8,18,30,50,70] for a in range(0,360,10)]+[[0.,0.,1.],[0.,0.,-1.]])
    samples=[];idx=[];centers=[]
    for cid,(i,j) in enumerate(pa):
        ax=np.argmax(abs(n[i]));sel=np.delete(np.arange(3),ax)
        ol=sh.intersection(sh.Polygon(tri[i][:,sel]),sh.Polygon(tri[j][:,sel]))
        xy=np.array(ol.exterior.coords[:-1])
        centroid=np.array(ol.centroid.coords)
        uv=np.vstack([centroid,centroid+.73*(xy-centroid)])
        for face in [i,j]:
            p=np.zeros((len(uv),3));p[:,sel]=uv
            p[:,ax]=(np.sum(n[face]*tri[face,0])-np.dot(p,n[face]))/n[face,ax]
            samples.extend(p);idx.extend([cid]*len(uv))
            if face==i:centers.append(p[0])
    samples=np.array(samples);idx=np.array(idx);centers=np.array(centers)
    rx,dx=np.mgrid[:len(samples),:len(dirs)].reshape(2,-1)
    # Shoot through points sampled inside BOTH triangles. All skin and cloth are treated double-sided.
    x=dirs[dx]
    ri=engine.intersects_first(samples[rx]+2200*x,-x)
    out=[]
    for cid,(i,j) in enumerate(pa):
        mask=idx[rx]==cid
        r=(ri==i)|(ri==j)
        vv=mask&r
        show=len(np.unique(dx[vv]))
        which=np.unique(ri[vv])
        near=bool(d['gap'][cid]<.02 and abs(d['cos'][cid])>np.cos(np.deg2rad(2.)))
        def describe(t):
            return m.parts[obj[t]].params['outname']
        item=dict(pair=[describe(t) for t in [i,j]],quad=[int(tid[t]//2) for t in [i,j]],area_mm2=float(d['ar'][cid]),gap_mm=float(d['gap'][cid]),normal_dot=float(d['cos'][cid]),center_mm=centers[cid].tolist(),near=near,ray_samples=int(mask.sum()),angles_hitting_faces=show,faces_seen=[describe(t) for t in which],sample_directions=dirs[np.unique(dx[vv])[:2]].tolist(),same_object=obj[i]==obj[j])
        item['same_object']=bool(item['same_object'])
        out.append(item)
        if near or (show and item['area_mm2']>1.):print(cid,str(item['pair']),'faces',item['quad'],'area',round(item['area_mm2'],4),'seen',show,'by',item['faces_seen'],'strict?',near)
    print('angles',len(dirs),'rays',len(rx),'total',len(out),'visible',sum(it['angles_hitting_faces']>0 for it in out),'near visible',sum(it['near'] and it['angles_hitting_faces']>0 for it in out))
    savejson(C/('visibility_'+tag+'.json'),dict(sample_angles=len(dirs),rays=len(rx),cases=out))
if __name__=='__main__':
    for tag in sys.argv[1:] or ['main','alt']:rays(reopened(tag),tag)