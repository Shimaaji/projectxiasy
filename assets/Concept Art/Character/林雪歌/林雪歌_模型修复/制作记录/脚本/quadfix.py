from isle import *
import heapq
from collections import deque
from scipy.sparse import coo_matrix
def edge(a,b):return (a,b) if a<b else (b,a)
def face_edges(face):return [edge(a,b) for a,b in zip(face,face[1:]+face[:1])]
def incidence(faces):
    d=defaultdict(list)
    for i,q in enumerate(faces):
        for e in face_edges(q):d[e].append(i)
    return d
def samples(v,faces,section=True):
    e=incidence(faces)
    boundary=[k for k,l in e.items() if len(l)==1]
    h=defaultdict(list)
    for a,b in boundary:h[a].append(b);h[b].append(a)
    unseen=set(h);rings=[]
    while unseen:
        a=unseen.pop();L=[a]
        for k in L:
            for j in h[k]:
                if j in unseen:L.append(j);unseen.remove(j)
        rings.append(L)
    bad=[e0 for e0,inc in e.items() if len(inc)>2]
    val=[a for a,p in h.items() if len(p)!=2]
    if section:
        print(len(faces),'faces',sum(len(k)==3 for k in faces),'tris',len(boundary),'rim edges',len(bad),'multi',len(val),'pinch')
        for a in sorted(rings,key=len,reverse=True)[:9]:print('  ',len(a),np.r_[v[a].min(0),v[a].max(0)].round(1))
        if bad:print('multis',bad[:5])
    return rings,bad,val
def select_native(src,labs=None,comp=None,reject=None):
    if comp is not None:ids=np.flatnonzero(np.isin(src.comp,comp))
    elif labs is not None:ids=src.pick(labs)
    else:ids=np.arange(len(src.faces))
    if reject is not None:ids=ids[~np.isin(ids,reject)]
    return ids
def prepare(src,ids,min_length=0,maxfan=2,drop=None,only_main=False,clean=True):
    # Collapse only extremely short scan edges and retain provenance per point and corner.
    v=src.v.copy(); ix=np.arange(len(v))
    if min_length>0:
        ed=np.array(list(incidence([src.faces[i].tolist() for i in ids])))
        used=ed[lens(v[ed[:,0]]-v[ed[:,1]])<min_length]
        for a,b in used:
            ia,ib=ix[[a,b]]
            if ia!=ib:ix[ix==ib]=ia
    if drop is not None:ix=drop(v,ix)
    f=[];u=[];lab=[];orig=[];seen=set()
    for i in ids:
        face=ix[src.faces[i]]
        if clean:
            keep=np.flatnonzero(face!=np.roll(face,1));face=face[keep]
            if len(face)<3 or len(set(face))!=len(face):continue
            keys=tuple(sorted(face))
            if keys in seen:continue
            seen.add(keys)
            uv=src.uv[i][keep]
        else:uv=src.uv[i]
        lab.append(int(src.labels[i]));f.append(face.tolist());u.append(uv);orig.append(int(i))
    if only_main or maxfan:
        e=incidence(f); reject=set()
        if maxfan:
            for k,seqi in e.items():
                if len(seqi)>2:
                    # Keep the two largest surfaces with opposite traverse.
                    order=sorted(seqi,key=lambda i:-float(polyarea(v[f[i]])))
                    a,b=k
                    def along(i):return f[i][(f[i].index(a)+1)%len(f[i])]==b
                    pair=[order[0]]+[i for i in order if along(i)!=along(order[0])][:1]
                    reject.update(set(order)-set(pair))
        if only_main:
            adj=defaultdict(list)
            for k,ls in e.items():
                if len(ls)==2 and all(i not in reject for i in ls):a,b=ls;adj[a].append(b);adj[b].append(a)
            parts=set(range(len(f)))-reject;chunks=[]
            while parts:
                todo=[parts.pop()]
                for i in todo:
                    for j in adj[i]:
                        if j in parts:parts.remove(j);todo.append(j)
                chunks.append(todo)
            threshold=len(max(chunks,key=len)) if only_main is True else only_main
            for c in chunks:
                if len(c)<threshold:reject.update(c)
        if reject:
            f,u,lab,orig=[[x for j,x in enumerate(a) if j not in reject] for a in [f,u,lab,orig]]
    return v,f,u,lab,orig
def polyarea(x):
    return .5*lens(np.cross(x,np.roll(x,1,axis=0)).sum(0))
def merge_tris(v,f,u,labs,orig):
    # Only pair nearly planar and well shaped triangles inside a single UV chart.
    tri=[i for i,x in enumerate(f) if len(x)==3]
    d=defaultdict(list);options=[]
    for i in tri:
        for j in range(3):
            a,b=f[i][j],f[i][(j+1)%3];d[a,b].append((i,j))
    for (a,b),p in d.items():
        if a>=b or (b,a) not in d or len(p)!=1 or len(d[b,a])!=1:continue
        i,h=p[0];j,k=d[b,a][0]
        if labs[i]!=labs[j]:continue
        if np.max(np.abs(u[i][[h,(h+1)%3]]-u[j][[(k+1)%3,k]]))>1.e-6:continue
        q=[a,f[j][(k-1)%3],b,f[i][(h-1)%3]]
        pu=np.array([u[i][h],u[j][(k-1)%3],u[j][k],u[i][(h-1)%3]])
        if len(set(q))!=4:continue
        e=np.roll(v[q],1,axis=0)-v[q];n=unit(np.cross(e,np.roll(e,-1,axis=0)))
        if np.min(n@unit(n.sum(0)))<.963:continue
        r=np.roll(pu,1,axis=0)-pu;c=r[:,0]*np.roll(r[:,1],-1)-r[:,1]*np.roll(r[:,0],-1)
        if c.min()*c.max()<=0:continue
        eu=unit(e);skew=np.max(np.abs((eu*np.roll(eu,1,axis=0)).sum(1)))
        if skew>.712 or lens(e).min()<.36*lens(e).max():continue
        score=skew+.28*np.log(lens(e).max()/lens(e).min())
        options.append((score,i,j,q,pu))
    covered=set();delete=set()
    for sc,i,j,q,pu in sorted(options):
        if i in covered or j in covered:continue
        covered.update((i,j));delete.add(j);f[i]=q;u[i]=pu;orig[i]=-1
    return [[x for i,x in enumerate(g) if i not in delete] for g in (f,u,labs,orig)]
def balance(v,f):
    # Each triangle gets a three-way split. Pair the remaining odd quadrilateral
    # perimeters by the shortest dual routes, without subdividing untouched panels.
    fe=[face_edges(q) for q in f]
    inc=incidence(f);splits={e for q,ee in zip(f,fe) if len(q)==3 for e in ee}
    splits.update(e for e,lst in inc.items() if len(lst)>2)
    odd={i for i,q in enumerate(f) if len(q)==4 and sum(e in splits for e in fe[i])%2}
    graph=defaultdict(list)
    for e,ii in inc.items():
        if e in splits:continue
        if len(ii)==1:graph[ii[0]].append((-1,e))
        elif len(ii)==2:
            a,b=ii;graph[a].append((b,e));graph[b].append((a,e))
        else:raise RuntimeError(('branching edge',e,ii))
    def path(i):
        q=deque([(i,())]);seen={i}
        while q:
            a,seq=q.popleft()
            inedge=seq[-1] if seq else next(e for e in fe[i] if e in splits)
            opp=fe[a][(fe[a].index(inedge)+2)%4]
            nxt=sorted(graph[a],key=lambda r:r[1]!=opp)
            for b,e in nxt:
                if b in seen:continue
                trail=seq+(e,)
                if b==-1 or b in odd:return b,trail
                seen.add(b);q.append((b,trail))
        return None,None
    queue=[]
    for i in sorted(odd):
        j,t=path(i)
        if j is None:raise RuntimeError(('no route',i,f[i]))
        heapq.heappush(queue,(len(t),i,j,t))
    while queue:
        k,i,j,t=heapq.heappop(queue)
        if i not in odd:continue
        if j!=-1 and j not in odd:
            j,t=path(i)
            if j is None:raise RuntimeError(('lost route',i))
            heapq.heappush(queue,(len(t),i,j,t));continue
        odd.remove(i)
        if j>=0:odd.remove(j)
        splits.symmetric_difference_update(t)
    assert all((len(g)+sum(e in splits for e in g))%2==0 for g in fe)
    return splits
def convert(inputs,name,group,mat,src,merge=True,**kw):
    v,f,u,labs,orig=inputs
    f=list(f);u=list(u);labs=list(labs);orig=list(orig)
    initial=len(f);ntri=sum(len(q)==3 for q in f)
    if merge:f,u,labs,orig=merge_tris(v,f,u,labs,orig)
    split=balance(v,f)
    es=np.array(sorted(split),int).reshape(-1,2)
    mid={tuple(e):len(v)+i for i,e in enumerate(es)}
    pos=list(v)+list(v[es].mean(1))
    faces=[];uv=[];ids=[];origin=[];flags=[]
    for i,(g,U,idx) in enumerate(zip(f,u,labs)):
        edges=face_edges(g);mask=[j for j,e in enumerate(edges) if e in split]
        if not mask:
            faces.append(g);uv.append(U);ids.append(idx);origin.append(orig[i]);flags.append(int(orig[i]<0));continue
        n=len(g)
        newpos=(np.roll(U,-1,axis=0)+U)*.5
        vv=g+[mid.get(e,-1) for e in edges];uu=list(U)+list(newpos)
        if n==len(mask):
            vv.append(len(pos));pos.append(v[g].mean(0));uu.append(U.mean(0))
            patches=[[j,n+j,2*n,n+(j-1)%n] for j in range(n)]
        elif mask[1]-mask[0]==2:
            h=mask[0];r=(np.arange(4)+h)%4
            a,b,c,d=r.tolist();patches=[[a,n+a,n+c,d],[n+a,b,c,n+c]]
        else:
            h=mask[0] if mask[1]==mask[0]+1 else mask[1]
            a,b,c,d=((np.arange(4)+h)%4).tolist()
            vv.append(len(pos));pos.append(v[g].mean(0)*.75+v[g[b]]*.25)
            uu.append(U.mean(0)*.75+U[b]*.25)
            patches=[[a,n+a,8,d],[n+a,b,n+b,8],[8,n+b,c,d]]
        for face in patches:
            faces.append([vv[j] for j in face]);uv.append([uu[j] for j in face]);ids.append(idx);origin.append(orig[i]);flags.append(2)
    keep,new=np.unique(faces,return_inverse=True);new=new.reshape(-1,4)
    metadata=dict(kept_faces=np.array(origin,int),edits=np.array(flags,'i'),source=src,initial=initial,ntri=ntri,paired=initial-len(f),raw=len(v))
    p=Part(name,group,mat,src,np.array(pos)[keep],new,np.array(uv),np.array(ids),params={'native':metadata,**kw})
    p.val('TripoID',np.where(keep<len(v),keep+1,0))
    p.uv2['Tripo 4K']=p.uv.copy()
    return p
def native_part(s,labs,name,group,mat,comp=None,merge=True,reject=None,prep=None,edit=None,**kw):
    ids=select_native(s,labs,comp,reject)
    inp=prepare(s,ids,**(prep or {}))
    if edit is not None:inp=edit(*inp)
    return convert(inp,name,group,mat,s.s+(' · '+str(comp) if comp is not None else ' / '+','.join(str(x) for x in labs)),merge,**kw)
def stats(p):
    rec=p.params['native']
    print(p.name,p.report(),rec['initial'],'start',rec['paired'],'pairs',sum(rec['edits']==0),'untouched /',rec['initial']-rec['ntri'],'quads')
def cases(s):
    if s=='k':
        return dict(Jacket=[0,57,63,82,83,84,87,95],Cape=[2,25,27,35,50,52],Skirt=[1,91,94],Legs=[3,4,22,23,65],Collar=[5,15,89,102],Shirt=[44],BowL=[7,110],BowR=[6,100,101],Buckle=[8,39,42],Tie=[32,46,78],PocketL=[49,72,111],PocketR=[47])
    return dict(Cap=[0,32,109,110,111,114,116,117],Tail=[1],Face=[2,71,73,80,81,120,123,127,128,130,131],Snow=[5,12,37,40,52,53,64],SideL=[9,16,27],SideR=[10,15,25,145],Wisp1=[3],Wisp2=[14],Wisp3=[30,36],Fringe1=[4,35],Fringe2=[6],Fringe3=[7],Fringe4=[8,11,74,133,135],Fringe5=[13,55],Fringe6=[29,31],Fringe7=[34,101])
def test(key):
    s=Source(key);m=Model()
    for name,labs in cases(key).items():
        p=native_part(s,labs,name,'raw','draft',prep={'min_length':.04 if key=='k' else .13,'only_main':True})
        stats(p);m.add(p)
    m.save('direct'+key);qcache(m,'direct'+key)
if __name__=='__main__':
    for key in sys.argv[1:]:test(key)
