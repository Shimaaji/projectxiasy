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
def describe(p):
    out=[];g=0
    for f in sorted(islands(p),key=len,reverse=True):
        q=p.q[f]; i=p.ids[f[0]];v=p.v[q];u=p.uv[f]
        fl=qa(u)
        a=quadarea(v)
        bad=sum((fl.min(1)*fl.max(1)<=0))
        pairs,ar=overlaps(u)
        if len(f)>25 or bad or len(pairs):
            print('%4d %4d %5d %4d %4d %s %s %s'%(i,len(f),a.sum(),bad,len(pairs),str(v.min((0,1)).round(1)),str(v.max((0,1)).round(1)),str(np.ptp(u,(0,1)).round(3))))
        else:g+=1
    if g:print('other',g)
def viz(p,fname,scale=1190):
    import cv2
    img=np.full((scale+40,scale+40,3),247,'uint8')
    for i,f in enumerate(sorted(islands(p),key=len,reverse=True)):
        u=p.uv[f]*[scale,-scale]+[20,scale+20]
        color=tuple((np.array([30,70,90])+(i*53*np.array([1,3,2]))%130).tolist())
        cv2.polylines(img,u.astype('i'),True,color,1,cv2.LINE_AA)
    Image.fromarray(img).save(C/(fname+'.png'))
if __name__=='__main__':
    m=projects()
    for i in [0,25,28,47,56,58,65]:
        p=m.parts[i]
        print(i,p.name);describe(p);viz(p,'chart_%s'%i)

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
def export():
    m=projects()
    v=[];q=[];n=0
    for p in m.parts:
        if not p.params.get("native"): continue
        idx,t=loop_cut(p.q,p.uv,p.ids)
        v.append(p.v[idx]);q.append(t+n);n+=len(idx)
    np.savez(D/'unwrap.npz',v=np.vstack(v),q=np.vstack(q))
def uvtest(method):
    m=projects()
    d=np.load(D/('unwrap_'+method+'.npy'))
    n=0
    for p in m.parts:
        if not p.params.get('native'):continue
        p.uv=d[n:n+len(p.q)].astype(float);n+=len(p.q)
    return m


methods=['ANGLE_BASED','CONFORMAL','MINIMUM_STRETCH']
def uvsources(m):
    others=[uvtest(s) for s in methods]
    for idx,p in enumerate(m.parts):
        yield p, [p.uv]+[o.parts[idx].uv for o in others]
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
def test():
    m=projects()
    for p,us in uvsources(m):
        if not p.params.get('native'):continue
        for inds in sorted(islands(p),key=len,reverse=True):
            x=p.v[p.q[inds]]
            data=[]
            for u in us:
                z=canon(u[inds],quadarea(x).sum())
                bc=sum((qa(z).min(1)<1e-9))
                pairs,ar=overlaps(z,1e-9) if bc<max(50,.015*len(z)) else (range(9999),None)
                data.append('%4d:%4d %.2f'%(bc,len(pairs),score(x,z)))
            if any(d[:9]!='   0:   0' for d in data) or len(x)>600:
                print(p.name,p.ids[inds[0]],len(inds),'  '.join(data))
