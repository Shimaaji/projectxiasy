from ink import *
from heal import rimloops,adjmat,finish,improve,relax,info
from collections import defaultdict
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
def layout_rings(p):
    loops=rimloops(p.q)
    assert list(map(len,loops))==[324,54,19,17,10,6]
    return loops[2:]
def dual(p,s,t):
    # path through quads terminating at two boundary edges
    E=np.sort(np.c_[p.q.ravel(),np.roll(p.q,-1,1).ravel()],1)
    u,k,c=np.unique(E,axis=0,return_inverse=True,return_counts=True);order=np.argsort(k)
    first=np.r_[0,c.cumsum()[:-1]]
    a=order[first[c==2]]//4;b=order[first[c==2]+1]//4
    ix={tuple(z):i for i,z in enumerate(u)}
    d={(min(i,j),max(i,j)):tuple(v) for i,j,v in zip(a,b,u[c==2])}
    A=coo_matrix((np.ones(len(a)),(a,b)),shape=(len(p.q),)*2).tocsr()
    def f(i):return order[first[ix[tuple(sorted(i))]]]//4
    x,y=f(s),f(t)
    dx,j=dijkstra(A,indices=x,directed=False,return_predecessors=True)
    q=[y]
    while q[-1]!=x:q.append(j[q[-1]])
    q=q[::-1]
    edges=[tuple(s)]+[d[min(i,l),max(i,l)] for i,l in zip(q,q[1:])]+[tuple(t)]
    return q,edges
def split_pairs(p,r,edge,anchor):
    n=len(r)
    y=np.array(r)
    if edge is not None:
        y=np.insert(y,edge+1,-1)
        if anchor>edge:anchor+=1
    k=len(y)//2
    u=np.roll(y,-anchor);pairs=np.c_[u[1:k],u[:k:-1]]
    v=p.v
    if edge is not None:v=np.vstack([p.v,p.v[[r[edge],r[(edge+1)%n]]].mean(0)])
    return pairs,lens(v[pairs[:,0]]-v[pairs[:,1]])
def plans(p):
    r1,r2,r3,r4=layout_rings(p)
    for r,anchor in zip([r1,r2,r3,r4],[3,14,2,1]):
        cases=[]
        for j in range(len(r)) if len(r)%2 else [None]:
            a,d=split_pairs(p,r,j,anchor)
            cases.append((d.mean(),j,d,a))
        for mean,j,d,a in sorted(cases)[:3]:
            print(len(r),j,d.round(2))
        print('pairs', sorted(cases)[0][-1].tolist())
    for j,k in [(6,14),(7,14),(5,14),(8,15),(6,16),(5,0)]:
        u,v=dual(p,[r1[j],r1[(j+1)%19]],[r2[k],r2[(k+1)%17]])
        print(j,k,len(u),np.array(u),len([z for z in range(len(v)-1) if set(v[z])&set(v[z+1])]))
if __name__=='__main__':
    p=next(p for p in Model.read('uvready').parts if p.mat=='Crown')
    plans(p)

def key(e):return tuple(sorted(e))
def split_path(p,walks):
    v=list(p.v);qs=list(p.q)
    native=p.params['native'];F=list(native['kept_faces']);M=list(native['edits']);labels=list(p.ids);charts=list(p.params['chart'])
    atlases=[list(p.uv),list(p.params['paintuv']),list(p.uv2['Tripo 4K'])]
    e2id={}
    altered=[]
    V0=len(v)
    for faces,edges in walks:
        mids=[]
        for edge in edges:
            assert key(edge) not in e2id
            e2id[key(edge)]=len(v)
            mids.append(len(v));v.append(p.v[list(edge)].mean(0))
        for i,fi in enumerate(faces):
            assert fi not in altered
            altered.append(fi)
            a,b=mids[i:i+2];e1,e2=[set(e) for e in edges[i:i+2]]
            q=p.q[fi]
            u=np.where(np.isin(q,list(e1))&np.isin(np.roll(q,-1),list(e1)))[0][0]
            t=np.roll(np.arange(4),-u)
            A,B,C0,D0=q[t]
            if set([C0,D0])==e2:
                V=[A,B,C0,D0,a,b]
                idx=np.array([[0,4,5,3],[4,1,2,5]])
                w=np.array([[.5,.5,0,0],[0,0,.5,.5]])
            else:
                if B in e2:
                    t=np.roll(t,-1)
                    A,B,C0,D0=q[t];a,b=b,a
                assert D0 in (e1|e2)
                V=[A,B,C0,D0,a,b,len(v)]
                idx=np.array([[0,4,6,5],[4,1,2,6],[6,2,3,5]])
                w=np.array([[.5,.5,0,0],[.5,0.,0.,.5],[4./9,2./9,1./9,2./9]])
                v.append(w[-1]@p.v[q[t]])
            geom=np.asarray(V)[idx]
            qs[fi]=geom[0];qs.extend(geom[1:]);M[fi]=2
            for target in atlases:
                us=np.asarray(target[fi])[t]
                tex=np.vstack([us,w@us])[idx]
                target[fi]=tex[0];target.extend(tex[1:])
            for z in [F,M,labels,charts]:z.extend([z[fi]]*(len(idx)-1))
    p.v=np.asarray(v);p.q=np.asarray(qs)
    p.uv,p.params['paintuv'],p.uv2['Tripo 4K']=[np.array(g) for g in atlases]
    p.ids=np.asarray(labels);p.params['chart']=np.asarray(charts)
    native['kept_faces']=np.asarray(F);native['edits']=np.asarray(M)
    p.attrs['TripoID']=np.pad(p.attrs['TripoID'],((0,len(v)-V0),(0,0)))
    return e2id
def weld(p,match):
    remap=np.arange(len(p.v));stay=np.ones(len(p.v),bool)
    ids=p.attrs['TripoID'][:,0].copy()
    alt=np.zeros_like(ids)
    for a,b in match:
        if ids[b]>0 and ids[a]==0:a,b=b,a
        assert stay[a] and stay[b] and a!=b
        remap[b]=a;stay[b]=False
        p.v[a]=(p.v[a]+p.v[b])*.5;alt[a]=ids[b]
    new=np.cumsum(stay)-1
    p.q=new[remap[p.q]];p.v=p.v[stay]
    p.val('TripoID',ids[stay]);p.val('TripoJoin',alt[stay])
    return new[remap]
def work(p,rings,plan):
    r1,r2,r3,r4=rings
    paths=[(r1[5:7],r2[14:16]),(r2[10:12],r2[11:13]),(r1[6:8],r1[13:15])][:plan]
    paths=[dual(p,*a) for a in paths]
    m=split_path(p,paths)
    loops=[]
    for r,base in zip(rings,[3,14,2,1]):
        k=[]
        for i,v in enumerate(r):
            k.append(v);e=key((v,r[(i+1)%len(r)]))
            if e in m:k.append(m[e])
        loops.append(np.roll(k,-k.index(r[base])))
    return loops
def probe(plan=3,verbose=True):
    p=next(p for p in Model.read('uvready').parts if p.mat=='Crown')
    orig=p.v.copy()
    loops=work(p,layout_rings(p),plan)
    match=np.vstack([np.c_[u[1:len(u)//2],u[:len(u)//2:-1]] for u in loops])
    k=weld(p,match)
    ids=k[np.concatenate(loops)]
    mask=np.isin(np.arange(len(p.v)),ids)
    def report():
        bad,hits=info(p)
        from seamscheck import wedge
        W=wedge(p.v,tris(p.q))
        print('lens',len(p.v),len(p.q),'rims',[len(r) for r in rimloops(p.q)],'bad',len(bad),len(hits),'wedges',len(W),'max move',lens(orig-p.v[k[:len(orig)]]).max()*1.35)
        if verbose:
            if len(bad):print('bad',bad[:20])
            if len(hits):print('hits',hits[:10])
            if len(W):print('W',W[:6])
    print('plan',plan,'UV',qa(p.uv).min(),'q',np.unique(np.bincount(p.q.ravel())[ids],return_counts=True))
    report()
    relax(p,mask,steps=2,amount=.28,edges=1,fall=.27)
    finish(p,steps=4);report()
    return p


def dissolve_two(p):
    # The two short dead ends each have a valence-two point inside a closed surface.
    # Collapse the two quads to one, retaining a local UV footprint and its exterior edge.
    rim=np.concatenate(rimloops(p.q))
    ids=np.setdiff1d(np.where(np.bincount(p.q.ravel())==2)[0],rim)
    assert len(ids) in (1,2)
    stay=np.ones(len(p.q),bool);vp=np.ones(len(p.v),bool)
    n=p.params['native']
    for v in ids:
        assert not p.attrs['TripoID'][v,0]
        a,b=np.flatnonzero((p.q==v).any(1))
        c=np.flatnonzero(p.q[a]==v)[0]
        corner=np.setdiff1d(p.q[b],p.q[a]);assert len(corner)==1
        p.q[a,c]=corner[0]
        stay[b]=False;vp[v]=False
        n['edits'][a]=3
    p.q=(vp.cumsum()-1)[p.q[stay]]
    p.ids=p.ids[stay];p.uv=p.uv[stay]
    for d,keys in [(p.params,['paintuv','chart']),(n,['kept_faces','edits']),(p.uv2,['Tripo 4K'])]:
        for z in keys:d[z]=d[z][stay]
    p.v=p.v[vp]
    for key in list(p.attrs):p.attrs[key]=p.attrs[key][vp]
    return p
def seal(p):
    p=dissolve_two(dissolve_two(probe_part(p)))
    finish(p,steps=8)
    bad,hits=info(p)
    assert not len(bad)+len(hits)
    return p
def probe_part(p):
    loops=work(p,layout_rings(p),3)
    match=np.vstack([np.c_[u[1:len(u)//2],u[:len(u)//2:-1]] for u in loops])
    k=weld(p,match)
    ids=k[np.concatenate(loops)]
    mask=np.isin(np.arange(len(p.v)),ids)
    relax(p,mask,steps=2,amount=.28,edges=1,fall=.27)
    finish(p,steps=4)
    return p
def fix_cap(m):
    p=next(p for p in m.parts if p.mat=='Crown')
    old=p.v.copy()
    seal(p)
    max_offset=cKDTree(p.v).query(old)[0].max()
    print('Crown',len(p.v),len(p.q),'loops',[len(t) for t in rimloops(p.q)],'max nearest mm',max_offset*1.35,flush=True)
    return m
def seal_test():
    from seamscheck import wedge
    from inter import collisions
    m=fix_cap(Model.read('uvready'));p=next(p for p in m.parts if p.mat=='Crown')
    f=m.parts[0]
    print('Face hits',f.name,collisions(p,f,True).shape,'wedges',wedge(p.v,tris(p.q)).shape)
    print('UV',qa(p.uv).min(),'valence',np.unique(np.bincount(p.q.ravel())[np.setdiff1d(np.arange(len(p.v)),np.concatenate(rimloops(p.q)))],return_counts=True))
    print('uv overlaps',overlaps(p.uv*4096,1.e-9)[0].shape)
    print('duplicated',len(p.v)-len(np.unique(p.v,axis=0)))
    m.save('sealtest')