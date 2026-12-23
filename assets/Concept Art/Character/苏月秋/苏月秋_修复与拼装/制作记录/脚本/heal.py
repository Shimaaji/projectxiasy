from quadfix import *
from inter import *
import scipy.sparse as sp
def adjmat(v,f,kind='edge'):
    if isinstance(f,np.ndarray):
        e=np.column_stack((f.ravel(),np.roll(f,1,axis=1).ravel()))
        e=np.unique(np.sort(e,axis=1),axis=0)
    else:e=np.array(list(incidence(f)),int)
    w=np.ones(len(e))
    if kind=='inv':w=1./np.maximum(.25,lens(v[e[:,0]]-v[e[:,1]]))
    M=sp.coo_matrix((w,(e[:,0],e[:,1])),shape=(len(v),len(v))).tocsr()
    M=M+M.T
    return sp.diags(1./np.maximum(1.e-12,M@np.ones(len(v))))@M
def spread(m,mask,n=2,falloff=.55):
    x=np.array(mask,float);y=x.copy();a=m.copy();a.data[:]=1
    for j in range(n):
        z=falloff**(j+1)
        x=(a@x>0).astype(float)
        y=np.maximum(y,z*x)
    return y
def relax(p,mask,steps=1,amount=.42,edges=1,fall=.4,mu=None):
    M=adjmat(p.v,p.q)
    w=spread(M,np.array(mask),edges,fall)[:,None]*amount
    for j in range(steps):
        p.v+=w*(M@p.v-p.v)
        if mu is not None:p.v-=mu*w*(M@p.v-p.v)
def resolve(p,it=14,strength=.41,nbr=.33,verbose=False,enabled=None):
    m=adjmat(p.v,p.q)
    last=0
    for i in range(it+1):
        bad,hits=info(p)
        if verbose:print(p.name,i,len(bad),len(hits))
        if (not len(bad) and not len(hits)) or i==it:break
        marker=np.zeros(len(p.v));marker[p.q[np.unique(np.r_[bad,hits.ravel()])]]=1.
        w=spread(m,marker,2,nbr)*strength
        if enabled is not None:w*=enabled
        p.v+=(m@p.v-p.v)*w[:,None]
        if (marker==last).all() and i>8:
            p.v+=(m@p.v-p.v)*w[:,None]*.7
        last=marker
    if len(bad)+len(hits) and it:
        loc=np.unique(np.r_[bad,hits.ravel()])
        xyz=p.v[p.q[loc]].mean(1)
        print(p.name,'pending',len(bad),len(hits),np.r_[xyz.min(0),xyz.max(0)].round(2))
    return p
def rimloops(f):
    if isinstance(f,np.ndarray):f=f.tolist()
    edges=incidence(f)
    rim=[(a,b) for x in f for a,b in zip(x,x[1:]+x[:1]) if len(edges[edge(a,b)])==1]
    nexts=defaultdict(list);prev=defaultdict(list)
    for a,b in rim:nexts[a].append(b);prev[b].append(a)
    def follow(a):
        loop=[]
        while a in nexts:
            loop.append(a)
            lst=nexts[a];b=lst.pop()
            if not lst:del nexts[a]
            if b==loop[0]:return loop
            a=b
        return []
    out=[]
    while nexts:
        ring=follow(next(iter(nexts)))
        if ring:out.append(ring)
    return sorted(out,key=len,reverse=True)
def filltiny(v,f,u,l,o,lim=4):
    count=0
    for ring in rimloops(f):
        n=len(ring)
        if n>lim or n<3:continue
        # A fresh UV island is allocated for every inserted patch.
        lab=500+count;count+=1
        if n<=4:
            f.append(ring[::-1]);t=ring_points(n);u.append(np.c_[.5+.45*cos(t),.5+.45*sin(t)])
            l.append(lab);o.append(-2)
        else:
            c=len(v);v=np.vstack([v,v[ring].mean(0)])
            t=ring_points(n)
            a=np.c_[.5+.45*cos(t),.5+.45*sin(t)]
            for j in range(n):
                f.append([ring[j],ring[j-1],c]);u.append(np.array([a[j],a[j-1],[.5,.5]]));l.append(lab);o.append(-2)
    return v,f,u,l,o
def dev(p,n=0):
    a=p.params['native'];mask=p.attrs['TripoID'][:,0]>0
    return p.v[mask],p.attrs['TripoID'][mask,0].astype(int)-1
def status(m):
    for p in m.parts:
        a,b=info(p)
        rings=rimloops(p.q)
        print(p.name,len(p.q),'rim',[len(r) for r in rings][:10],'SI',len(b),'cc',len(a))
    for i,p in enumerate(m.parts):
        for q in m.parts[i+1:]:
            if (p.v.min(0)>q.v.max(0)).any() or (q.v.min(0)>p.v.max(0)).any():continue
            hits=collisions(p,q,either=False)
            if not len(hits):continue
            x=p.v[p.q[np.unique(hits[:,0])]].mean(1)
            print(p.name,'/',q.name,len(hits),np.r_[x.min(0),x.max(0)].round(1))
if __name__=='__main__':
    for name in sys.argv[1:]:
        m=Model.read(name)
        for p in m.parts:resolve(p)
        m.save('healed'+name)
        qcache(m,'healed'+name)

def improve(p,bound=.14,passes=4):
    from scipy.optimize import minimize
    M=adjmat(p.v,p.q)
    for _ in range(passes):
        P=p.v[p.q];e=np.roll(P,-1,1)-P;c=np.cross(e,np.roll(e,-1,1))
        n=unit(c.sum(1));margin=(n[:,None]*np.cross(unit(e),unit(np.roll(e,-1,1)))).sum(2)
        active=np.flatnonzero(margin.min(1)<bound*.7)
        if not len(active):break
        zone=np.unique(p.q[active])
        flags=np.zeros(len(p.v));flags[zone]=1.
        rings=(M@flags>0)|flags.astype(bool);mov=np.flatnonzero(rings)
        mask=(rings[p.q]).any(1)
        where=np.flatnonzero(mask);tri=p.q[where][:,np.array([[0,1,2],[1,2,3],[2,3,0],[3,0,1]])].reshape(-1,3)
        ref=n[where].repeat(4,axis=0)
        e0=lens(e[where]);cap=e0.mean(1).repeat(4)
        amag=np.maximum(np.maximum(cap**2*.018,.001),np.minimum((e0*np.roll(e0,-1,axis=1)).ravel(),cap**2*1.6))
        lmin=np.full(len(p.v),np.inf)
        np.minimum.at(lmin,p.q.ravel(),np.maximum(lens(e),.22).ravel())
        sc=np.maximum(lmin[mov],.25)
        base=p.v.copy()
        def func(delta):
            X=base.copy()
            d=delta.reshape(-1,3)
            X[mov]+=d*sc[:,None]
            a,b,c=X[tri].transpose(1,0,2)
            q=np.sum(ref*np.cross(b-a,c-a),axis=1)
            req=np.minimum(q/amag-bound,0.)
            tang=ref*(req/amag)[:,None]
            da=np.cross(b-c,tang);db=np.cross(c-a,tang);dc=np.cross(a-b,tang)
            g=np.zeros_like(X)
            np.add.at(g,tri.ravel(),np.stack([da,db,dc],1).reshape(-1,3))
            w=.008
            return .5*(np.sum(req**2)+w*np.sum(d*d)),(g[mov]*sc[:,None]+w*d).ravel()
        sol=minimize(func,np.zeros(3*len(mov)),jac=True,method='L-BFGS-B',options={'maxiter':42,'ftol':1.e-13})
        p.v[mov]+=sol.x.reshape(-1,3)*sc[:,None]
    return p
def finish(p,pre=3,steps=5):
    improve(p,bound=.075,passes=pre)
    for j in range(steps):
        bad,hits=info(p)
        if not len(bad)+len(hits):break
        w=np.zeros(len(p.v));w[p.q[np.r_[bad,hits.ravel()]]]=1
        relax(p,w,steps=3,amount=.45,edges=2,fall=.38)
        improve(p,bound=.075)
    return p
def detach_fans(v,f,u,l,o):
    inc=incidence(f)
    links=defaultdict(list)
    for e,owners in inc.items():
        for i in e:links[i].extend(owners)
    for k,rows in links.items():
        rr=set(rows)
        if sum(rows.count(i)==1 for i in rr)==2 and len(rr)>1:continue
        comps=[]
        while rr:
            queue=[rr.pop()]
            for i in queue:
                for e in face_edges(f[i]):
                    if k in e:
                        for j in inc[e]:
                            if j in rr:queue.append(j);rr.remove(j)
            comps.append(queue)
        if len(comps)<2:continue
        for seq0 in sorted(comps,key=len)[0:-1]:
            center=np.vstack([v[f[i]] for i in seq0]).mean(0)
            for i in seq0:f[i][f[i].index(k)]=len(v)
            v=np.vstack([v,mix(v[k],center,.15)])
    return v,f,u,l,o
def lid(src,lab,center):
    ids=[]
    for i in src.pick([lab]):
        x=src.v[src.faces[i]];c=x.mean(0)
        if np.linalg.norm((c-center)/[160,110,16])>1.15:continue
        n=unit(np.cross(x[1]-x[0],x[2]-x[0]))
        if n[2]<-.68 and np.ptp(x,axis=0).max()>48:ids.append(i)
    return ids
def native_clean(s,labs,name,group,mat,comp=None,merge=True,reject=None,edit=None,lim=4,post=True,**kw):
    ids=select_native(s,labs,comp,reject)
    inp=prepare(s,ids,min_length=.1,only_main=True)
    if edit:inp=edit(*inp)
    inp=detach_fans(*inp)
    inp=filltiny(*inp,lim=lim)
    p=convert(inp,name,group,mat,s.s+(' · '+str(comp) if comp is not None else ' / '+','.join(str(x) for x in labs)),merge,**kw)
    a=p.attrs['TripoID'];a[a>len(s.v)]=0
    if post:finish(p)
    return p

def append_band(p,ring,P,chart,bridge=None):
    # Orient added faces against the directed free perimeter.
    n=len(ring);top=p.v[ring]
    rows=np.concatenate([top[None],np.array(P)],0)
    idx=np.r_[ring,len(p.v)+np.arange(rows[1:].size//3)]
    if bridge is not None:
        rows=np.concatenate([rows,p.v[bridge][None]],axis=0);idx=np.r_[idx,bridge]
    uv=uvgrid(lengths(top[np.r_[np.arange(n),0]]),seq(len(rows))).reshape(-1,2)[quads(len(rows),n+1)]
    q=flip(idx[quads(len(rows),n,True)])
    p.v=np.vstack([p.v,np.array(P).reshape(-1,3)])
    p.q=np.vstack([p.q,q]);p.uv=np.concatenate([p.uv,flip(uv)])
    p.ids=np.r_[p.ids,np.full(len(q),int(chart))]
    for k,x in p.attrs.items():p.attrs[k]=np.vstack([x,np.tile(x[ring],(len(P),1)) if k!='TripoID' else np.zeros((len(P)*n,x.shape[1]),'f')])
    for k,x in p.uv2.items():p.uv2[k]=np.concatenate([x,np.zeros_like(uv)],0)
    if 'native' in p.params:
        md=p.params['native']
        for k,t in [('kept_faces',-2),('edits',3)]:md[k]=np.r_[md[k],np.full(len(q),t)]
    return list(idx[-n:])

