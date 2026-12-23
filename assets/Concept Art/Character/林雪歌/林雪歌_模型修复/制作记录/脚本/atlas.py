from meshlib import *
import shapely as sh
from scipy.sparse import coo_matrix,csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from collections import defaultdict,Counter
import rectpack as rp
def projects():
    m=Model.read('all1');alt=Model.read('all2')
    for p in alt.parts:
        if not m.get(p.name):m.add(p)
        else:
            a=m.get(p.name)
            assert np.max(abs(a.v-p.v))<.0001 and (a.q==p.q).all(),p.name
    return m
def orient(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def det(u):return orient(u[...,1,:]-u[...,0,:],u[...,2,:]-u[...,0,:])
def quadarea(v):
    return .5*lens(np.cross(v[...,2,:]-v[...,0,:],v[...,3,:]-v[...,1,:]))
def qa(u):
    d=np.roll(u,-1,axis=1)-u;return orient(d,np.roll(d,-1,axis=1))
def overlaps(u,tol=1.e-12):
    u=tris(u);ar=abs(det(u))
    pol=sh.polygons(u)
    i,j=sh.STRtree(pol).query(pol)
    ok=(i<j)
    i,j=i[ok],j[ok]
    # Intersection area or interior hits. Remove identical edges first.
    k=np.sum(np.any(np.all(u[i,:,None]==u[j,None,:,:],-1),-1),-1)
    shared=(k==2)
    if shared.any():
        ii,jj=u[i[shared]],u[j[shared]]
        eq=(ii[:,:,None,:]==jj[:,None,:,:]).all(-1)
        test=ii[np.arange(len(eq))[:,None],np.argsort(~eq.any(2),axis=1)[:,:2]]
        l=test[:,1]-test[:,0]
        s=orient(l,ii.mean(1)-test[:,0])*orient(l,jj.mean(1)-test[:,0])
        shared[shared]=s<=0.
        i,j=i[~shared],j[~shared]
    ok=sh.relate_pattern(pol[i],pol[j],'T********')
    i,j=i[ok],j[ok]
    ar=sh.area(sh.intersection(pol[i],pol[j]))
    return np.stack([i[ar>tol],j[ar>tol]],-1),ar[ar>tol]
def check(m):
    for p in m.parts:
        out=[]
        for idx in np.unique(p.ids):
            pick=p.ids==idx
            u=p.uv[pick].astype(float)
            d=qa(u); m0=np.sum(d.min(1)<0);m1=np.sum(d.max(1)>0)
            bad=np.sum(d.min(1)*d.max(1)<=0)
            a=quadarea(p.v[p.q[pick]])
            pairs,ar=overlaps(u)
            if bad or len(pairs) or min(m0,m1) or (p.mat in {'Face','Crown','Cape','Jacket','Legs','Skirt'} and len(u)>=30):
                out.append([int(idx),len(u),min(m0,m1),int(bad),len(pairs),np.round(u.reshape(-1,2).ptp(axis=0) if False else np.ptp(u.reshape(-1,2),axis=0),4).tolist(),int(a.sum())])
        if out:print(p.name,out)
if __name__=='__main__':check(projects())