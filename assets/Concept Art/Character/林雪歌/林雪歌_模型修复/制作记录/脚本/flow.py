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
        if len(idx)<16 or p.mat=='Crown' or p.params['tag'] in ['TailCore','EntireTail']:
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
def guide(p):
    tag=p.params.get('tag')
    V=(p.v-[.8,-15,939])/.286
    x,y,z=V.T
    A=avg(p)
    if p.params.get('guided'):
        n,k=p.params['shape'];P=V[:n*k].reshape(n,k,3);c=P.mean(1)
        t=lengths(c)
        field=np.r_[np.repeat(t,k),0.,1.]
        flow=unit(np.gradient(c,axis=0))
        normal=unit((P-c[:,None,:]).reshape(-1,3))
        radial=np.vstack([normal,flow[0],flow[-1]])
        flow=np.vstack([np.repeat(flow,k,axis=0),flow[0],flow[-1]])
        phase=ring_points(k)
        phase=np.vstack([np.tile(np.stack([cos(phase),sin(phase)],-1),(n,1)),np.zeros((2,2))])
    elif tag=='Cap':
        axis=unit(np.array([.025,-.35,1.]))
        radial=unit((V-[0.,-12.,536.])/[334,358,354])
        field=np.arccos(np.clip(radial@axis,-1,1))/pi
        center=np.array([.025,-.35,1.])
        flow=unit((radial@axis)[:,None]*radial-axis)
        ex=unit(np.cross(np.array([0.,1.,0.]),axis));ey=np.cross(axis,ex)
        phase=unit(np.column_stack([radial@ex,radial@ey]))
        p.uv2['矩形']=hair_coordinate(p,V,field)
    else:
        M=mat(p,True)
        start={'Wisp1':[58,5,848],'Fringe2':[17,-188,769],'Fringe6':[10,-244,751],
           'N14':[151,33,809],'N17':[194,-18,789],'N19':[150,140,793],
           'N20':[149,101,844],'N18':[160,140,802],'TailCore':[142,21,854],'EntireTail':[142,21,854]}.get(tag)
        if start is None:start=V[np.argmax(z)]
        d=dijkstra(M,indices=np.argmin(lens(V-start)),directed=False)
        t=d/max(d.max(),1e-6)
        if not np.isfinite(t).all():t=np.divide(z.max()-z,np.ptp(z))
        # Blend geodesic and axial progress; follow the sweep into the tapered tips.
        t=smooth(t,A,10,.68)
        t=(t-t.min())/np.ptp(t)
        if tag in ['TailCore','EntireTail']:
            path=np.array([[133,11,864],[164,23,911],[234,54,938],[318,87,893],[380,112,786],[431,140,646],[444,155,508],[414,144,366],[387,124,227],[400,146,93],[482,167,21.]])
            C=resample(path,161);T=seq(len(C))
            t=T[cKDTree(C).query(V)[1]]
            t=smooth(t,A,6,.61)
        else:
            if tag.startswith('Fringe') or tag.startswith('Side') or tag in ['N8','N10']:
                t=t*.49+.51*(z.max()-z)/np.ptp(z)
            T=seq(51)
            w=np.exp(-((T[:,None]-t[None,:])/.068)**2)
            C=(w@V)/w.sum(1)[:,None]
            C=gaussian_filter1d(C,1.2,axis=0,mode='nearest')
        field=t
        tan=unit(np.gradient(C,axis=0))
        X=unit(np.cross(np.array([0.,1.,0.]),tan))
        if np.max(abs(tan[:,1]))>.96:X=frames(C,[-1.,0.,0.])[1]
        Y=unit(np.cross(tan,X))
        c=CubicSpline(T,C)(t);flow=unit(CubicSpline(T,tan)(t))
        radial=unit(V-c-flow*np.sum((V-c)*flow,1)[:,None])
        radial=unit(smooth(radial,A,2,.33))
        xx=CubicSpline(T,X)(t);yy=CubicSpline(T,Y)(t)
        phase=unit(np.stack([np.sum(radial*xx,1),np.sum(radial*yy,1)],1))
        p.uv2['矩形']=hair_coordinate(p,V,field)
    p.val('Flow',flow);p.val('Radial',radial)
    p.val('发根到发梢',field);p.val('绕轴',phase)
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
    S,g=buildscene(m.parts[:-1])
    T,h=buildscene([p for p in m.parts if sheet(p)!='Pony'])
    L=sphere(nrays).astype('f')
    for p in m.parts:
        R=S if sheet(p)!='Extra' else T
        N=p.attrs['法向'];A=avg(p)
        spread=11. if p.params.get('headpart') else 18.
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
def generate():
    from fitclothes import refine
    m=refine(Model.read('uvready'))
    f=np.load(D/'split.npz')
    for p in m.parts:
        p.params['split']=f[p.name]
        p.val('法向',norm(p.v,p.q.ravel()[p.params['split']]))
        A=avg(p,0.)
        p.val('柔化法向',unit(smooth(p.attrs['法向'],A,5 if p.mat not in ['Crown','Hair'] else 8,.57)))
        if p.mat in ['Crown','Hair']:guide(p)
        elif p.mat=='Face':
            v=(p.v-[.8,-15,939])/.286
            p.uv2['Face_SDF']=np.clip((v[p.q][...,[0,2]]-[-330.,100.])/[660.,718.],.002,.998)
        elif p.mat in ['Ink','Lid','Brow','Lips']:
            v=(p.v-[.8,-15,939])/.286
            p.uv2['draw']=np.clip((v[p.q][...,[0,2]]-[-238.,180.])/[476.,375.],.002,.998)
            p.uv2['矩形']=p.params['paintuv'].copy()
            if p.mat=='Ink':p.uv2['高光']=p.uv2['draw'].copy()
        for k,uv in p.uv2.items():assert np.isfinite(uv).all(),(p.name,k)
    print('AO',flush=True);ao(m)
    m.save('shapes')
if __name__=='__main__':generate()