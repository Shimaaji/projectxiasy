from layout import *
from scipy.sparse.csgraph import dijkstra
from embreex import rtcore_scene,mesh_construction
from scipy.ndimage import gaussian_filter1d
def graph(p,diag=False):
    q=p.q
    E=np.c_[q.ravel(),np.roll(q,-1,axis=1).ravel()]
    if diag:E=np.vstack([E,np.c_[q.ravel(),np.roll(q,-2,axis=1).ravel()]])
    return np.unique(np.sort(E,axis=1),axis=0).T
def mat(p,diag=False):
    i,j=graph(p,diag);return coo_matrix((lens(p.v[i]-p.v[j]),(i,j)),shape=(len(p.v),)*2).tocsr()
def avg(p,inv=0.):
    i,j=graph(p)
    w=lens(p.v[i]-p.v[j])**(-inv)
    A=coo_matrix((np.tile(w,2),(np.r_[i,j],np.r_[j,i])),shape=(len(p.v),)*2).tocsr()
    return (A.multiply(1./np.maximum(A.sum(1),1.e-10))).tocsr()
def smooth(x,A,k=2,t=.52):
    for _ in range(k):x=mix(x,A@x,t)
    return x
def hair_coordinate(p,x,field):
    vals=np.empty((*p.uv.shape[:2],2))
    for key in np.unique(p.params['chart']):
        idx=np.flatnonzero(p.params['chart']==key)
        uv=p.uv[idx]
        v,q=tid(uv)
        t=np.zeros(len(v));t[q]=field[p.q[idx]]
        # Rotate each secondary island with increasing V towards its root.
        d=v-v.mean(0)
        az=unit(np.linalg.lstsq(d,-(t-t.mean()),rcond=None)[0])
        if lens(az)<1.e-6:az=np.array([0.,1.])
        flat=d@np.column_stack(([az[1],-az[0]],az))
        flat-=flat.min(0);flat/=np.maximum(flat.max(0),1.e-9)
        if len(idx)<16 or p.params.get('zone') in ('cap','tuft'):
            vals[idx]=flat[q]
            continue
        # Harmonic square map for the long locks. End rows are placed at extrema.
        from heal import rimloops
        try:loop=max(rimloops(q),key=len)
        except:vals[idx]=flat[q];continue
        y=flat[loop];n=len(loop)
        # walk CCW, extrema define the end and side boundaries
        a=np.argmin(y[:,0]+y[:,1]*2.8)
        k=np.roll(loop,-a);U,V=flat[k].T
        b=np.argmax(U-2.8*V)
        c=np.argmax(U+2.8*V);e=np.argmax(2.8*V-U)
        b=np.clip(b,1,n-3);c=np.clip(c,b+1,n-2);e=np.clip(e,c+1,n-1)
        k=np.r_[k,k[0]]
        out=flat.copy()
        corners=np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.],[0.,0.]])
        for j,(a0,b0) in enumerate(zip([0,b,c,e],[b,c,e,n])):
            line=k[a0:b0+1]
            out[line]=mix(corners[j],corners[j+1],lengths(v[line],)[:,None])
        E=np.unique(np.sort(np.c_[q.ravel(),np.roll(q,-1,axis=1).ravel()],1),axis=0)
        i,j=E.T
        w=1./np.maximum(lens(v[i]-v[j]),1.e-9)
        A=coo_matrix((np.tile(w,2),(np.r_[i,j],np.r_[j,i])),shape=(len(v),)*2).tocsr()
        import scipy.sparse as sp
        K=sp.diags(np.asarray(A.sum(1)).ravel())-A
        free=np.setdiff1d(np.arange(len(v)),loop)
        if len(free):out[free]=spsolve(K[free,:][:,free],-(K[free,:][:,loop]@out[loop]))
        if not np.isfinite(out).all() or np.sum(qa(out[q]).min(1)<-1.e-7)>len(q)*.12:out=flat
        vals[idx]=out[q]
    return vals
def sphere(n):
    k=np.arange(n);z=(k+.5)/n*2.-1.;a=k*pi*(np.sqrt(5.)-1)
    return xy(cos(a)*np.sqrt(1.-z*z),sin(a)*np.sqrt(1.-z*z),z)
def buildscene(parts):
    v=np.vstack([p.v for p in parts])
    f=np.vstack([p.q.ravel()[p.params['split']]+i for i,p in zip(np.cumsum([0]+[len(p.v) for p in parts]),parts)])
    S=rtcore_scene.EmbreeScene()
    G=mesh_construction.TriangleMesh(S,v.astype('f'),f.astype('i'))
    return S,G
def ao(m,nrays=212):
    S,g=buildscene(m.parts)
    
    L=sphere(nrays).astype('f')
    for p in m.parts:
        R=S
        N=p.attrs['法向'];A=avg(p)
        spread=11. if p.params.get('head') else 18.
        if p.mat in ['Sclera','Iris','Lid','Ink','Brow','Lips','Mouth']:spread=2.8
        src=(p.v+N*min(.27,.022*spread)).astype('f')
        out=[]
        for J,K in zip(np.array_split(src,1+len(src)//900),np.array_split(N,1+len(N)//900)):
            W=np.maximum(0.,np.einsum('ij,kj->ik',K,L))
            ii,jj=np.where(W>.0)
            resp=R.run(J[ii],L[jj],dists=np.full(len(ii),spread*4.5,'f'),output=1)['tfar']
            total=np.bincount(ii,weights=W[ii,jj],minlength=len(J))
            out.append(np.stack([np.bincount(ii,weights=np.exp(-resp/length)*W[ii,jj],minlength=len(J))/np.maximum(total,1e-5) for length in [spread*.37,spread,spread*2.]],1))
        val=np.vstack(out)
        p.val('遮蔽',smooth(val,A,2,.405))

