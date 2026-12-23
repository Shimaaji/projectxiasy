from atlas import *
def edgepairs(q):
    e=np.stack([q.ravel(),np.roll(q,-1,axis=1).ravel()],1)
    _,i,c=np.unique(np.sort(e,axis=1),return_counts=True,return_inverse=True,axis=0)
    j=np.argsort(i)
    assert c.max()<=2,c.max()
    return j[(c.cumsum()-1)[c==2]],j[(c.cumsum()-2)[c==2]]
def partition(q,uv,ids,limit=1.e-8):
    i,j=edgepairs(q)
    a=uv.reshape(-1,2);b=np.roll(uv,-1,axis=1).reshape(-1,2)
    sel=(ids[i//4]==ids[j//4])&(lens(a[i]-b[j])<limit)&(lens(a[j]-b[i])<limit)
    i,j=i[sel]//4,j[sel]//4
    return connected_components(coo_matrix((np.ones(len(i)),(i,j)),shape=(len(q),)*2),directed=False)
def islands(p):
    n,k=partition(p.q,p.uv,p.ids)
    for i in range(n):yield np.flatnonzero(k==i)
def part_norm(p,f):
    x=p.v[p.q[f]]
    return unit(np.cross(x[:,2]-x[:,0],x[:,3]-x[:,1]).sum(0))
def loop_cut(q,uv,ids,limit=1.e-8,extra=None):
    # Each UV island gets its own vertex array for parametrisation.
    i,j=edgepairs(q)
    a=uv.reshape(-1,2);b=np.roll(uv,-1,axis=1).reshape(-1,2)
    sel=(ids[i//4]==ids[j//4])&(lens(a[i]-b[j])<limit)&(lens(a[j]-b[i])<limit)
    if extra is not None:sel &=~extra(i,j)
    i,j=i[sel],j[sel]
    u=np.r_[i,j];v=np.r_[j,i];v=np.where(v%4==3,v-3,v+1)
    n,k=connected_components(coo_matrix((np.ones(len(u)),(u,v)),shape=(q.size,)*2),directed=False)
    idx=np.empty(n,int);idx[k]=q.ravel()
    return idx,k.reshape(-1,4)
def canon(u,area=1.):
    u=u-u.mean((0,1));detu=qa(u).sum()/4
    if detu<0:u[...,0]*=-1.
    return u*np.sqrt(area/max(abs(detu),1e-15))
def sdev(x,u):
    # Ratio of principal scales of the mapping, weighted by surface area.
    a=x[:,2]-x[:,0];b=x[:,3]-x[:,1]
    s=u[:,2]-u[:,0];t=u[:,3]-u[:,1]
    A=lens(np.cross(a,b));B=abs(orient(s,t))
    # Frobenius norm of inverse times scale
    d=(lens(a)**2*lens(t)**2+lens(b)**2*lens(s)**2-2.*(a*b).sum(1)*(s*t).sum(1))/np.maximum(1e-24,A*B)
    anisotropic=np.arccosh(np.maximum(d/2,1))
    density=np.log(np.maximum(1e-12,B/np.maximum(A,1e-12)))
    return anisotropic,density,A
def score(x,u):
    d,s,w=sdev(x,u)
    return np.sqrt(np.average(d*d+s*s*.17,weights=w**.63))

