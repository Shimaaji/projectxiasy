from meshlib import *
from numba import njit
@njit(cache=True)
def core_pair(lo,hi,sort,v,tri,orig,split_at,thr):
    out=[]
    for ii in range(len(sort)):
        i=sort[ii]
        for jj in range(ii+1,len(sort)):
            j=sort[jj]
            if lo[j,0]>hi[i,0]+thr:break
            if split_at>=0 and (i<split_at)==(j<split_at):continue
            if lo[i,1]>hi[j,1]+thr or lo[j,1]>hi[i,1]+thr or lo[i,2]>hi[j,2]+thr or lo[j,2]>hi[i,2]+thr:continue
            common=False
            for a in range(3):
                for b in range(3):
                    if tri[i,a]==tri[j,b]:common=True;break
            if common:continue
            hit=False
            for side in range(2):
                ia,ib=(i,j) if side==0 else (j,i)
                id1,id2,id3=tri[ib]
                bx,by,bz=v[id1]
                u1,u2,u3=v[id2,0]-bx,v[id2,1]-by,v[id2,2]-bz
                w1,w2,w3=v[id3,0]-bx,v[id3,1]-by,v[id3,2]-bz
                for k in range(3):
                    ka,kb=tri[ia,k],tri[ia,(k+1)%3]
                    ox,oy,oz=v[ka,0]-bx,v[ka,1]-by,v[ka,2]-bz
                    dx,dy,dz=v[kb,0]-v[ka,0],v[kb,1]-v[ka,1],v[kb,2]-v[ka,2]
                    hx,hy,hz=dy*w3-dz*w2,dz*w1-dx*w3,dx*w2-dy*w1
                    det=u1*hx+u2*hy+u3*hz
                    if abs(det)<1.e-12:continue
                    a=(ox*hx+oy*hy+oz*hz)/det
                    if a< -thr or a>1.+thr:continue
                    dx1,dy1,dz1=oy*u3-oz*u2,oz*u1-ox*u3,ox*u2-oy*u1
                    b=(dx*dx1+dy*dy1+dz*dz1)/det
                    if b< -thr or a+b>1.+thr:continue
                    t=(w1*dx1+w2*dy1+w3*dz1)/det
                    if t< -thr or t>1.+thr:continue
                    hit=True;break
                if hit:break
            if hit:
                if orig[i]<orig[j]:out.append((orig[i],orig[j]))
                else:out.append((orig[j],orig[i]))
    r=np.empty((len(out),2),np.int64)
    for i in range(len(out)):r[i,0],r[i,1]=out[i]
    return r
def pairs(v,f,orig=None,split=-1,thr=1e-7):
    if orig is None:orig=np.arange(len(f))
    tri=np.asarray(f,dtype=np.int64);V=np.asarray(v,dtype='d',order='C');orig=np.asarray(orig,np.int64)
    pp=V[tri];lo=pp.min(1);hi=pp.max(1)
    ordered=np.argsort(lo[:,0])
    out=core_pair(lo,hi,ordered,V,tri,orig,split,thr)
    return np.unique(out,axis=0)
def collisions(p,q=None,either=False):
    def alltri(a):
        f=tris(a.q)
        if either:f=np.vstack([f,tris(np.roll(a.q,-1,axis=1))])
        return f,np.tile(np.arange(len(a.q)),len(f)//len(a.q))
    f,ix=alltri(p)
    if q is None:return pairs(p.v,f,ix)
    h,jx=alltri(q)
    return pairs(np.vstack([p.v,q.v]),np.vstack([f,h+len(p.v)]),np.r_[ix,jx+len(p.q)],len(f))-[0,len(p.q)]
def info(p,do_self=True):
    x=p.v[p.q];k=np.roll(x,-1,1)-x
    cross=np.cross(k,np.roll(k,-1,axis=1))
    proj=(unit(cross)*unit(cross.sum(1))[:,None]).sum(-1)
    sint=(unit(cross.sum(1))[:,None]*np.cross(unit(k),np.roll(unit(k),-1,axis=1))).sum(-1)
    bad=np.where((proj.min(1)<.12)|(sint.min(1)<.025))[0]
    hits=collisions(p,either=True) if do_self else np.empty((0,2),int)
    return bad,hits
if __name__=='__main__':
    for s in sys.argv[1:]:
        for p in Model.read(s).parts:
            a,b=info(p)
            print(p.name,'bad',len(a),'hits',len(b),'locations',np.unique(p.ids[b]).tolist())
